import streamlit as st
import ultralytics
import cv2
import pytesseract
import re
import numpy as np
import pymysql
from PIL import Image


# -------------------- CONFIGURATION --------------------

st.set_page_config(
    page_title="Check My Vehicle",
    page_icon="🚘",
    layout="centered"
)

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

model = ultralytics.YOLO("car_best.pt")


# -------------------- DARK BLUE THEME --------------------

st.markdown("""
<style>
.stApp {
    background-color: #071A33;
    color: white;
}

h1, h2, h3, p, label, span, div {
    color: white;
}

.main-title {
    text-align: center;
    color: #FFFFFF;
    font-size: 42px;
    font-weight: 700;
    margin-bottom: 8px;
}

.subtitle {
    text-align: center;
    color: #C8D8EA;
    font-size: 17px;
    margin-bottom: 25px;
}

div.stButton > button {
    background-color: #176BBA;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 600;
    width: 100%;
}

div.stButton > button:hover {
    background-color: #2589E8;
    color: white;
    border: none;
}

div[data-testid="stFileUploader"],
div[data-testid="stCameraInput"] {
    background-color: #102B4C;
    border-radius: 12px;
    padding: 12px;
}

.result-card {
    background-color: #102B4C;
    border: 1px solid #24527A;
    border-radius: 12px;
    padding: 18px;
    margin-top: 15px;
}

.plate-number {
    color: #7DD3FC;
    font-size: 28px;
    font-weight: bold;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)


# -------------------- APP HEADER --------------------

st.markdown(
    '<div class="main-title">🚘 Check My Vehicle</div>',
    unsafe_allow_html=True
)

st.image('Vehicle Check_ Scan and Verify.png')
st.markdown(
    """
    <div class="subtitle">
    Upload or capture a vehicle image to detect its number plate.
    Then select <b>Check Details</b> to retrieve the vehicle's
    registered information from the database.
    </div>
    """,
    unsafe_allow_html=True
)


# -------------------- DATABASE FUNCTION --------------------

def get_details(plate):
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="youyr_mysql_password",
        database="car_register",
        port=3306
    )

    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM vehicle_details WHERE plate_number = %s",
            (plate,)
        )
        result = cursor.fetchone()
        cursor.close()
        return result

    finally:
        conn.close()


# -------------------- NUMBER PLATE DETECTION --------------------

def detect(img):
    results = model([img])

    for res in results:
        boxes = res.boxes.xyxy.cpu().numpy()

        for box in boxes:
            x1, y1, x2, y2 = map(int, box)
            frame = img[y1:y2, x1:x2]

            data = pytesseract.image_to_data(
                frame,
                output_type=pytesseract.Output.DICT
            )

            value = "".join(data["text"]).upper()

            plate_match = re.search(
                r"[A-Z]{2}\d{1,2}[A-Z]{1,2}\d{4,5}",
                value
            )

            if plate_match:
                return plate_match.group()

    return None


# -------------------- IMAGE INPUT --------------------

upload_tab, camera_tab = st.tabs(["📁 Upload Image", "📷 Use Webcam"])

image_file = None

with upload_tab:
    uploaded_file = st.file_uploader(
        "Upload a vehicle image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:
        image_file = uploaded_file

with camera_tab:
    camera_file = st.camera_input("Capture a vehicle image")

    if camera_file is not None:
        image_file = camera_file


# -------------------- PROCESS IMAGE --------------------

if image_file is not None:
    image_bytes = image_file.getvalue()

    # Reset old results when a different image is selected
    if st.session_state.get("image_bytes") != image_bytes:
        st.session_state.image_bytes = image_bytes
        st.session_state.plate = None
        st.session_state.details = None
        st.session_state.details_checked = False

    image_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    st.image(image, channels="BGR", caption="Selected vehicle image")

    if st.button("🔍 Detect Number Plate"):
        with st.spinner("Detecting number plate..."):
            st.session_state.plate = detect(image)
            st.session_state.details = None
            st.session_state.details_checked = False

    if st.session_state.get("plate"):
        st.markdown(
            f"""
            <div class="result-card">
                <div style="text-align:center; color:#C8D8EA;">
                    Detected Number Plate
                </div>
                <div class="plate-number">
                    {st.session_state.plate}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button("📋 Check Details"):
            with st.spinner("Checking vehicle database..."):
                st.session_state.details = get_details(
                    st.session_state.plate
                )
                st.session_state.details_checked = True

        if st.session_state.get("details_checked"):
            details = st.session_state.details

            if details:
                st.success("Vehicle details found")

                st.markdown("### Registered Vehicle Details")
                st.write("**Owner Name:**", details[1])
                st.write("**Phone:**", details[2])
                st.write("**Location:**", details[3])
                st.write("**Vehicle:**", details[4])

            else:
                st.warning(
                    f"No vehicle details found for "
                    f"{st.session_state.plate}."
                )

    elif st.session_state.get("plate") is None and \
            st.session_state.get("image_bytes") == image_bytes:
        if st.session_state.get("detection_attempted"):
            st.error("Number plate not recognized.")
else:
    st.info("Upload an image or capture one using your webcam.")