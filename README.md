# Vehicle Check – Number Plate Detection & Vehicle Details

An AI-powered vehicle verification application that detects vehicle number plates using YOLO, extracts registration numbers using OCR, and retrieves vehicle information from a MySQL database.

## Project Overview

Vehicle Check is a Python-based application built using Streamlit, YOLO, OpenCV, Tesseract OCR, and MySQL.

The application allows users to upload an image of a vehicle, detect its number plate, extract the registration number, and retrieve the corresponding vehicle details from the database.

## Features

- Vehicle number plate detection using YOLO.
- Number plate cropping and image preprocessing using OpenCV.
- Registration number extraction using Tesseract OCR.
- Indian vehicle registration number format validation.
- MySQL database integration for vehicle information retrieval.
- Streamlit interface for uploading images and displaying results.
- Vehicle information display, including owner name, phone number, location, and vehicle details.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web interface |
| YOLO | Number plate detection |
| OpenCV | Image processing |
| Tesseract OCR | Text extraction |
| MySQL | Vehicle information storage |
| PyMySQL | MySQL connectivity |

## Project Structure

```text
vehicle-check/
│
├── app.py
├── car_best.pt
├── requirements.txt
├── README.md
├── .gitignore
├── .env
│
└── database/
    └── schema.sql
```

The `.env` file is created locally and must not be uploaded to GitHub.


## MySQL Database Setup

MySQL is used to store vehicle registration details and retrieve the corresponding information after number plate recognition.

### 1. Install MySQL

Install MySQL Server and MySQL Workbench.

MySQL downloads:

https://dev.mysql.com/downloads/

MySQL Workbench:

https://dev.mysql.com/downloads/workbench/

Start the MySQL server and open MySQL Workbench.

Connect to your local MySQL server.

### 2. Create the database

Execute the following SQL query:

```sql
CREATE DATABASE IF NOT EXISTS car_register;

USE car_register;
```

This creates the database named `car_register` and selects it for use.

### 3. Create the vehicle_details table

Execute the following SQL query:

```sql
CREATE TABLE IF NOT EXISTS vehicle_details (
    registration_number VARCHAR(20) PRIMARY KEY,
    owner_name VARCHAR(100),
    phone VARCHAR(20),
    location VARCHAR(100),
    vehicle_name VARCHAR(100)
);
```

The table stores vehicle registration information.

| Column | Description |
|---|---|
| registration_number | Unique vehicle registration number |
| owner_name | Vehicle owner's name |
| phone | Owner's contact number |
| location | Registered vehicle location |
| vehicle_name | Vehicle name or model |

The registration number is the primary key and is used to retrieve the matching vehicle record.

If your existing MySQL table uses different column names, update the SQL queries in your application accordingly.

### 4. Insert sample vehicle records

You can insert fictional sample records to test the application.

```sql
INSERT INTO vehicle_details
(
    registration_number,
    owner_name,
    phone,
    location,
    vehicle_name
)
VALUES
(
    'KL07CB1234',
    'Sample Owner',
    '9876543210',
    'Kochi',
    'Hyundai Verna'
);
```

Add more sample records if required.

Make sure the registration numbers in your database match the format returned by your OCR process.

To check the records:

```sql
SELECT * FROM vehicle_details;
```

### 5. Configure MySQL credentials

Create a `.env` file in the project root.

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=car_register
```

Replace `your_mysql_password` with your actual MySQL password.

Do not upload this file to GitHub.

Add the following code to your application to establish the database connection:

```python
import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor
    )
```

Use `get_connection()` whenever your application needs to access the database.

## Running the Application

After installing the dependencies, configuring Tesseract OCR, and creating the MySQL database, run:

```bash
streamlit run app.py
```

The application will open in your browser.

Upload a vehicle image to detect the number plate and retrieve the matching vehicle details.

## Application Workflow

1. Upload a vehicle image.
2. YOLO detects the number plate.
3. OpenCV extracts and preprocesses the detected plate.
4. Tesseract OCR reads the registration number.
5. The extracted registration number is validated and normalized.
6. The application searches the MySQL database for the matching vehicle.
7. The corresponding vehicle information is displayed in Streamlit.

## Future Improvements

- Support for live camera-based number plate detection.
- Improved OCR accuracy for different lighting conditions.
- Vehicle information retrieval from a hosted database.
- Enhanced user interface and additional vehicle information.

## Important Notes

- The trained YOLO model file `car_best.pt` must be available in the project directory.
- MySQL Server must be running before launching the application.
- Tesseract OCR must be installed separately.
- This project uses a locally configured MySQL database. Other users must create their own database and configure their credentials.
- Use fictional sample data when sharing the project publicly.
- Do not upload database passwords, private vehicle records, or personal information to GitHub.

## Author

Aswathy S Nair
