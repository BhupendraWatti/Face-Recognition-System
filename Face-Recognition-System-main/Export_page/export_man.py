import sys
import mysql.connector
import hashlib
import csv
import os
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QPixmap, QTransform, QIcon

from cryptography.fernet import Fernet

# from TrainData.train_photo import FaceRecognitionTrainer
import face_recognition
import pickle
import os
import io
from PIL import Image
import numpy as np
import mysql.connector
import cv2
import datetime
from config import load_db_config


def load_key():
    with open("encryption_key.key", "rb") as key_file:
        return key_file.read()


# Use the loaded key
SECRET_KEY = load_key()
cipher = Fernet(SECRET_KEY)


def encrypt_data(data):
    """Encrypt the given data using Fernet encryption."""
    return cipher.encrypt(data.encode()).decode()


def decrypt_data(encrypted_data):
    """Decrypt the given encrypted data using Fernet decryption."""
    return cipher.decrypt(encrypted_data.encode()).decode()


def connect_db():
    return mysql.connector.connect(**load_db_config())


class Export_data(QMainWindow):  # Changed from QWidget to QMainWindow
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Data Export")
        self.parent = parent
        # self.process_image = FaceRecognitionTrainer(parent_window=self)

        # Create central widget for QMainWindow
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout for central widget
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)  # Add margins

        button_layout = QHBoxLayout()
        button_layout.setAlignment(Qt.AlignCenter)  # Keep buttons centered

        # Buttons
        self.train_on_new_data_btn = self.create_button("Export Employee Data")
        self.train_on_entire_data_btn = self.create_button("Export Attendance Data")
        self.back_btn = self.create_button("Back")

        # Connect buttons to functions
        self.train_on_new_data_btn.clicked.connect(self.export_employee_data)
        self.train_on_entire_data_btn.clicked.connect(self.export_attendance_data)
        self.back_btn.clicked.connect(self.go_back)

        # Add buttons to layout
        button_layout.addWidget(self.train_on_new_data_btn)
        button_layout.addWidget(self.train_on_entire_data_btn)
        button_layout.addWidget(self.back_btn)

        # Add layouts to main layout
        main_layout.addStretch()
        main_layout.addLayout(button_layout)
        main_layout.addStretch()

        # Set window to maximize properly
        self.showMaximized()

        # Flag to track if we're closing voluntarily
        self.is_closing_requested = False

        # Set the export directory (relative to current working directory)
        self.export_dir = os.path.join(os.getcwd(), "exports")
        # Create the directory if it doesn't exist
        os.makedirs(self.export_dir, exist_ok=True)

    def create_button(self, text):
        """Helper function to create styled buttons"""
        button = QPushButton(text)
        button.setFixedSize(320, 80)
        button.setStyleSheet(
            """
            QPushButton {
                font-size: 22px;
                font-weight: bold;
                background-color:rgb(219, 191, 52);
                color: white;
                border-radius: 10px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color:rgb(41, 185, 99);
            }
            """
        )
        return button

    def export_employee_data(self):
        """Export employee data to CSV file with decryption"""
        try:
            conn = connect_db()
            cursor = conn.cursor(dictionary=True)

            # Execute query to get all employee data
            cursor.execute("SELECT * FROM employees")
            employees = cursor.fetchall()

            if not employees:
                QMessageBox.information(
                    self, "No Data", "No employee data found to export."
                )
                return

            # Create CSV file path
            csv_file_path = os.path.join(self.export_dir, "employee_data.csv")

            # Open CSV file for writing
            with open(csv_file_path, "w", newline="", encoding="utf-8") as csvfile:
                # Get column names from the first row
                fieldnames = employees[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                # Write header
                writer.writeheader()

                # Write data rows with decryption
                for employee in employees:
                    # Decrypt all fields except employee_id
                    decrypted_employee = {}
                    for key, value in employee.items():
                        if (
                            key != "employee_id"
                            and key != "id"
                            and key != "created_at"
                            and value is not None
                        ):
                            try:
                                decrypted_employee[key] = decrypt_data(value)
                            except Exception as e:
                                # If decryption fails, use the original value
                                decrypted_employee[key] = value
                        else:
                            decrypted_employee[key] = value

                    # Ensure Aadhaar number is a full 12-digit number
                    if (
                        "aadhaar" in decrypted_employee
                        and decrypted_employee["aadhaar"]
                    ):
                        decrypted_employee["aadhaar"] = str(
                            decrypted_employee["aadhaar"]
                        ).zfill(12)

                    writer.writerow(decrypted_employee)

            QMessageBox.information(
                self,
                "Success",
                f"Employee data exported successfully to {csv_file_path}",
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Error", f"Failed to export employee data: {str(e)}"
            )
        finally:
            if conn:
                conn.close()

    def export_attendance_data(self):
        """Export employee attendance data to CSV file"""
        try:
            conn = connect_db()
            cursor = conn.cursor(dictionary=True)

            # Execute query to get all attendance data
            cursor.execute("SELECT * FROM employee_attendance")
            attendance_records = cursor.fetchall()

            if not attendance_records:
                QMessageBox.information(
                    self, "No Data", "No attendance data found to export."
                )
                return

            # Create CSV file path
            csv_file_path = os.path.join(
                self.export_dir, "employee_attendance_data.csv"
            )

            # Open CSV file for writing
            with open(csv_file_path, "w", newline="", encoding="utf-8") as csvfile:
                # Get column names from the first row
                fieldnames = attendance_records[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                # Write header
                writer.writeheader()

                # Write data rows with date/time formatting
                for record in attendance_records:
                    # Format date/time fields if they exist
                    formatted_record = record.copy()
                    for key, value in record.items():
                        # Check if this is a date/time field and format it
                        if isinstance(value, (datetime.datetime, datetime.date)):
                            formatted_record[key] = value.strftime("%Y-%m-%d %H:%M:%S")

                    writer.writerow(formatted_record)

            QMessageBox.information(
                self,
                "Success",
                f"Attendance data exported successfully to {csv_file_path}",
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Error", f"Failed to export attendance data: {str(e)}"
            )
        finally:
            if conn:
                conn.close()

    def closeEvent(self, event):
        """Handles window close event."""
        if self.is_closing_requested:
            if self.parent:
                self.parent.show()
            event.accept()
        else:
            # This will prevent the window from closing if it's not requested by our code
            event.ignore()

    def go_back(self):
        """Handles going back to the main window."""
        self.is_closing_requested = True
        self.close()
        if self.parent:
            self.parent.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = QMainWindow()
    train_data = Export_data(main_window)
    train_data.show()
    sys.exit(app.exec_())
