import sys
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QGridLayout,
    QSizePolicy,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
)
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDateEdit
from PyQt5.QtCore import QDate
import mysql.connector
from datetime import datetime

from cryptography.fernet import Fernet
from config import load_db_config

from Photo_section.photo_section import FaceCapture
from face_rec.face_rec_fun import FaceEncodingManager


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


class Employee_Management(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.setWindowTitle("Employee Management System")
        # self.setGeometry(0, 0, 1900, 980)
        self.main_window = main_window
        self.showMaximized()  # Open in full window
        self.face_capture = FaceCapture()
        self.face_rec = FaceEncodingManager()

        self.var_employeee_id = ""
        self.var_employee_name = ""
        self.var_employee_email = ""
        self.var_employee_phone = ""
        self.var_employee_Aadhaar = ""
        self.var_employee_age = ""
        self.var_employee_dob = datetime.today().date()
        self.var_employee_gender = "Select Gender"
        self.var_photo_avl = "Availability"
        self.var_department = ""
        self.var_Address = ""

        # Main Layout
        main_layout = QHBoxLayout()

        # Left Label Frame
        self.left_label_frame = QFrame()
        self.left_label_frame.setFrameShape(QFrame.StyledPanel)
        self.left_label_frame.setFixedSize(949, 970)
        left_layout = QVBoxLayout()

        # Label Entries Frame (Container)
        self.label_entries_frame = QFrame()
        self.label_entries_frame.setFrameShape(QFrame.StyledPanel)
        self.label_entries_frame.setFixedSize(928, 615)
        label_entries_layout = QVBoxLayout()

        # Heading Label
        self.heading_label = QLabel("Employee Details")
        self.heading_label.setAlignment(Qt.AlignCenter)
        self.heading_label.setStyleSheet(
            """
            font-size: 28px;
            font-weight: bold;
            color: black;
            background-color: #ccc;
            border-radius: 10px;
            padding: 12px;
            margin-top: 14px;
            margin-bottom: 14px;
            text-align: center;
        """
        )
        self.heading_label.setFixedHeight(100)
        label_entries_layout.addWidget(self.heading_label)

        # Grid Layout for Labels & Entries
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)  # Set spacing between elements

        # Common style for labels
        label_style = """
            font-size: 18px;
            font-weight: bold;
            color: black;
            background-color: #ccc;
            border-radius: 10px;
            padding: 8px;
            text-align: center;
        """

        entry_style = """
                font-size: 18px;
                font-weight: bold;
                background-color: white;
                border-radius: 10px;
                padding: 8px;
            """

        # Row 0, Column 0-1
        self.label_A = QLabel("Employee Id: ")
        self.label_A.setStyleSheet(label_style)
        self.entry_A = QLineEdit()
        self.entry_A.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_A.setStyleSheet(entry_style)
        self.entry_A.setMinimumHeight(60)
        self.var_employeee_id = self.entry_A
        grid_layout.addWidget(self.label_A, 0, 0)
        grid_layout.addWidget(self.entry_A, 0, 1)

        # Row 0, Column 2-3
        self.label_B = QLabel("Employee Name: ")
        self.label_B.setStyleSheet(label_style)
        self.entry_B = QLineEdit()
        self.entry_B.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_B.setStyleSheet(entry_style)
        self.entry_B.setMinimumHeight(60)
        self.var_employee_name = self.entry_B
        grid_layout.addWidget(self.label_B, 0, 2)
        grid_layout.addWidget(self.entry_B, 0, 3)

        # Row 1, Column 0-1
        self.label_C = QLabel("Employee Email: ")
        self.label_C.setStyleSheet(label_style)
        self.entry_C = QLineEdit()
        self.entry_C.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_C.setStyleSheet(entry_style)
        self.entry_C.setMinimumHeight(60)
        self.var_employee_email = self.entry_C
        grid_layout.addWidget(self.label_C, 1, 0)
        grid_layout.addWidget(self.entry_C, 1, 1)

        # Row 1, Column 2-3
        self.label_D = QLabel("Employee Phone: ")
        self.label_D.setStyleSheet(label_style)
        self.entry_D = QLineEdit()
        self.entry_D.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_D.setStyleSheet(entry_style)
        self.entry_D.setMinimumHeight(60)
        self.var_employee_phone = self.entry_D
        grid_layout.addWidget(self.label_D, 1, 2)
        grid_layout.addWidget(self.entry_D, 1, 3)

        # Row 2, Column 0-1
        self.label_E = QLabel("Employee Aadhaar: ")
        self.label_E.setStyleSheet(label_style)
        self.entry_E = QLineEdit()
        self.entry_E.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_E.setStyleSheet(entry_style)
        self.entry_E.setMinimumHeight(60)
        self.var_employee_Aadhaar = self.entry_E
        grid_layout.addWidget(self.label_E, 2, 0)
        grid_layout.addWidget(self.entry_E, 2, 1)

        # Row 2, Column 2-3
        self.label_F = QLabel("Employee Age: ")
        self.label_F.setStyleSheet(label_style)
        self.entry_F = QLineEdit()
        self.entry_F.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_F.setStyleSheet(entry_style)
        self.entry_F.setMinimumHeight(60)
        self.var_employee_age = self.entry_F
        grid_layout.addWidget(self.label_F, 2, 2)
        grid_layout.addWidget(self.entry_F, 2, 3)

        self.label_G = QLabel("Employee DOB: ")
        self.label_G.setStyleSheet(label_style)

        self.entry_G = QDateEdit()
        self.entry_G.setCalendarPopup(True)
        self.entry_G.setDisplayFormat("dd/MM/yyyy")
        self.entry_G.setDate(QDate.currentDate())
        self.entry_G.setStyleSheet("font-size: 18px;")
        self.var_employee_dob = self.entry_G
        self.entry_G.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_G.setMinimumHeight(60)
        self.entry_G.setStyleSheet(
            """
            QDateEdit {
                font-size: 18px;
                font-weight: bold;
                background-color: white;
                border-radius: 10px;
                padding: 8px;
            }
            QCalendarWidget QWidget { 
                alternate-background-color: #5ea758;
            }
            QCalendarWidget QMenu {
                color: black;
                background-color: white;
            }
            QCalendarWidget QToolButton {
                color: black;
                background-color: #5ea758;
                font-size: 16px;
                font-weight: bold;
            }
            QCalendarWidget QSpinBox {
                color: black;
                background-color: white;
                font-size: 16px;
            }
        """
        )

        grid_layout.addWidget(self.label_G, 3, 0)
        grid_layout.addWidget(self.entry_G, 3, 1)

        self.label_H = QLabel("Employee Gender:")
        self.label_H.setStyleSheet(label_style)

        # QComboBox with Placeholder
        self.entry_H = QComboBox()
        self.entry_H.addItem("Select Gender")  # Placeholder
        self.entry_H.addItems(["Male", "Female", "Other"])  # Gender options
        self.entry_H.setCurrentIndex(0)  # Ensure placeholder is the default
        self.entry_H.setItemData(
            0, Qt.ItemIsEnabled, Qt.UserRole - 1
        )  # Disable the placeholder
        self.entry_H.setStyleSheet(entry_style)
        self.var_employee_gender = self.entry_H
        self.entry_H.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_H.setMinimumHeight(60)

        # Adding widgets to layout
        grid_layout.addWidget(self.label_H, 3, 2)
        grid_layout.addWidget(self.entry_H, 3, 3)

        # Row 4, Column 0-1
        self.label_I = QLabel("Photo Sample AVL: ")
        self.label_I.setStyleSheet(label_style)

        self.entry_I = QComboBox()
        self.entry_I.addItem("Availability")
        self.entry_I.addItems(["Available", "Not Available"])
        self.entry_I.setCurrentIndex(0)
        self.var_photo_avl = self.entry_I
        self.entry_I.setItemData(0, Qt.ItemIsEnabled, Qt.UserRole - 1)
        self.entry_I.setStyleSheet(entry_style)
        self.entry_I.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_I.setMinimumHeight(60)  # Make it a bit taller for a dropdown list

        grid_layout.addWidget(self.label_I, 4, 0)
        grid_layout.addWidget(self.entry_I, 4, 1)

        # Row 4, Column 2-3
        self.label_J = QLabel("Department: ")
        self.label_J.setStyleSheet(label_style)
        self.entry_J = QLineEdit()
        self.entry_J.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_J.setStyleSheet(entry_style)
        self.entry_J.setMinimumHeight(60)
        self.var_department = self.entry_J
        grid_layout.addWidget(self.label_J, 4, 2)
        grid_layout.addWidget(self.entry_J, 4, 3)

        self.label_K = QLabel("Address: ")
        self.label_K.setStyleSheet(label_style)
        self.entry_K = QLineEdit()
        self.entry_K.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.entry_K.setStyleSheet(entry_style)
        self.entry_K.setMinimumHeight(60)  # Make it a bit taller for address
        self.var_Address = self.entry_K
        grid_layout.addWidget(self.label_K, 5, 0)
        grid_layout.addWidget(self.entry_K, 5, 1, 1, 3)

        # Adjust spacing to ensure proper fit
        for i in range(6):  # 6 Rows
            grid_layout.setRowStretch(i, 1)
        for j in range(4):  # 4 Columns
            grid_layout.setColumnStretch(j, 1)

        label_entries_layout.addLayout(grid_layout)
        label_entries_layout.addStretch(1)

        self.label_entries_frame.setLayout(label_entries_layout)
        left_layout.addWidget(self.label_entries_frame)

        self.buttons_frame = QFrame()
        self.buttons_frame.setFrameShape(QFrame.StyledPanel)
        self.buttons_frame.setFixedSize(928, 315)

        # Grid Layout for Buttons
        buttons_layout = QGridLayout()

        # Creating buttons individually
        self.save_button = QPushButton("Save")
        self.update_button = QPushButton("Update")
        self.delete_button = QPushButton("Delete")
        self.clear_button = QPushButton("Clear")
        self.take_photo_button = QPushButton("Take Photo")
        self.back_button = QPushButton("Back")

        # Setting button sizes for consistency
        for btn in [
            self.save_button,
            self.update_button,
            self.delete_button,
            self.clear_button,
            self.take_photo_button,
            self.back_button,
        ]:
            btn.setFixedSize(200, 100)

        for btn in [
            self.save_button,
            self.update_button,
            self.delete_button,
            self.clear_button,
            self.take_photo_button,
            self.back_button,
        ]:
            btn.setStyleSheet(
                """
            QPushButton {
                font-size: 20px;
                font-weight: bold;
                color: black;
                background-color: #5ea758;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
                margin: 10px;
            }
            QPushButton:hover {
                background-color: #aad688;
            }
        """
            )

        self.save_button.clicked.connect(self.save_data)
        self.update_button.clicked.connect(self.update_data)
        self.delete_button.clicked.connect(self.delete_data)
        self.clear_button.clicked.connect(self.clear_fields)
        self.take_photo_button.clicked.connect(self.on_take_photo_button_clicked)
        self.back_button.clicked.connect(self.go_back)

        # Adding buttons to the grid layout
        buttons_layout.addWidget(self.save_button, 0, 0)
        buttons_layout.addWidget(self.update_button, 0, 1)
        buttons_layout.addWidget(self.delete_button, 0, 2)
        buttons_layout.addWidget(self.clear_button, 1, 0)
        buttons_layout.addWidget(self.take_photo_button, 1, 1)
        buttons_layout.addWidget(self.back_button, 1, 2)

        self.buttons_frame.setLayout(buttons_layout)
        left_layout.addWidget(self.buttons_frame)

        self.left_label_frame.setLayout(left_layout)
        main_layout.addWidget(self.left_label_frame)

        # Right Label Frame - Enhanced with Search Functionality
        self.right_label_frame = QFrame()
        self.right_label_frame.setFrameShape(QFrame.StyledPanel)
        self.right_label_frame.setFixedSize(949, 970)
        right_layout = QVBoxLayout()

        # Search Frame
        self.search_frame = QFrame()
        self.search_frame.setFrameShape(QFrame.StyledPanel)
        self.search_frame.setFixedSize(928, 250)
        search_layout = QVBoxLayout()

        # Search Heading
        self.search_heading = QLabel("Search Employee")
        self.search_heading.setAlignment(Qt.AlignCenter)
        self.search_heading.setStyleSheet(
            """
            font-size: 28px;
            font-weight: bold;
            color: black;
            background-color: #ccc;
            border-radius: 10px;
            padding: 12px;
            margin-top: 14px;
            margin-bottom: 14px;
            text-align: center;
            """
        )
        self.search_heading.setFixedHeight(100)
        search_layout.addWidget(self.search_heading)

        # Search Options Grid
        search_grid = QGridLayout()
        search_grid.setSpacing(15)

        # Common style for search widgets (matching left side)
        search_label_style = label_style
        search_entry_style = entry_style

        # Search By Label
        self.search_by_label = QLabel("Search By:")
        self.search_by_label.setStyleSheet(search_label_style)
        search_grid.addWidget(self.search_by_label, 0, 0)

        # Search Method Combo Box
        self.search_method = QComboBox()
        self.search_method.addItem("Select Method")
        self.search_method.addItems(["ID", "Email", "Phone", "Aadhaar"])
        self.search_method.setCurrentIndex(0)
        self.search_method.setItemData(0, Qt.ItemIsEnabled, Qt.UserRole - 1)
        self.search_method.setStyleSheet(search_entry_style)
        self.search_method.setMinimumHeight(60)
        search_grid.addWidget(self.search_method, 0, 1)

        # Search Input
        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("Enter value to search")
        self.search_entry.setStyleSheet(search_entry_style)
        self.search_entry.setMinimumHeight(60)
        search_grid.addWidget(self.search_entry, 0, 2)

        # Search Button
        self.search_button = QPushButton("Search")
        self.search_button.setStyleSheet(
            """
            QPushButton {
                font-size: 20px;
                font-weight: bold;
                color: black;
                background-color: #5ea758;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
                margin: 10px;
            }
            QPushButton:hover {
                background-color: #aad688;
            }
            """
        )
        self.search_button.setFixedSize(200, 60)
        self.search_button.clicked.connect(self.search_employee)
        search_grid.addWidget(self.search_button, 0, 3)

        # Show All Button
        self.show_all_button = QPushButton("Show All")
        self.show_all_button.setStyleSheet(
            """
            QPushButton {
                font-size: 20px;
                font-weight: bold;
                color: black;
                background-color: #5ea758;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
                margin: 10px;
            }
            QPushButton:hover {
                background-color: #aad688;
            }
            """
        )
        self.show_all_button.setFixedSize(200, 60)
        self.show_all_button.clicked.connect(self.show_all_employees)
        search_grid.addWidget(self.show_all_button, 1, 3)

        search_layout.addLayout(search_grid)
        self.search_frame.setLayout(search_layout)
        right_layout.addWidget(self.search_frame)

        # Results Frame
        self.results_frame = QFrame()
        self.results_frame.setFrameShape(QFrame.StyledPanel)
        results_layout = QVBoxLayout()

        # Results Table Heading
        # Results Heading
        self.results_heading = QLabel("Search Results")
        self.results_heading.setAlignment(Qt.AlignCenter)
        self.results_heading.setStyleSheet(
            """
            font-size: 28px;
            font-weight: bold;
            color: black;
            background-color: #ccc;
            border-radius: 10px;
            padding: 12px;
            margin-top: 14px;
            margin-bottom: 14px;
            text-align: center;
            """
        )
        self.results_heading.setFixedHeight(100)
        results_layout.addWidget(self.results_heading)

        # Results Table
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(11)
        self.results_table.setHorizontalHeaderLabels(
            [
                "ID",
                "Name",
                "Email",
                "Phone",
                "Aadhaar",
                "Age",
                "DOB",
                "Gender",
                "Is Photo Available",
                "Department",
                "Address",
            ]
        )

        # Set table properties
        header = self.results_table.horizontalHeader()
        header.setStyleSheet(
            "QHeaderView::section { background-color: #ccc; font-size: 16px; font-weight: bold; }"
        )
        header.setDefaultSectionSize(200)  # Ensures each column is at least 200px wide

        # Enable scrollbars
        self.results_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.results_table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

        # Allow column resizing
        header.setSectionResizeMode(QHeaderView.Interactive)

        self.results_table.setStyleSheet(
            "QTableWidget { font-size: 18px; font-weight: bold}"
        )

        # Connect double-click event to load data into employee details
        self.results_table.doubleClicked.connect(self.load_selected_data)

        results_layout.addWidget(self.results_table)

        self.results_frame.setLayout(results_layout)
        right_layout.addWidget(self.results_frame)

        self.right_label_frame.setLayout(right_layout)
        main_layout.addWidget(self.right_label_frame)

        self.setLayout(main_layout)

    def save_data(self):
        """Save employee data to the database with encryption."""
        # Get values from form fields
        employee_id = self.entry_A.text()  # Do not encrypt employee_id
        name = encrypt_data(self.entry_B.text())
        email = encrypt_data(self.entry_C.text())
        phone = encrypt_data(self.entry_D.text())
        aadhaar = encrypt_data(self.entry_E.text())
        age = encrypt_data(self.entry_F.text())

        # Get date in MySQL format (YYYY-MM-DD)
        dob_qdate = self.entry_G.date()
        dob = encrypt_data(dob_qdate.toString("yyyy-MM-dd"))

        gender = encrypt_data(self.entry_H.currentText())
        photo_avl = encrypt_data(self.entry_I.currentText())
        department = encrypt_data(self.entry_J.text())
        address = encrypt_data(self.entry_K.text())

        # Validate required fields
        if not employee_id or not name:
            self.show_message_box(
                "Error",
                "Employee ID and Name are required fields.",
                QMessageBox.Critical,
            )
            return

        if self.entry_H.currentText() == "Select Gender":
            self.show_message_box(
                "Error", "Please select a gender option.", QMessageBox.Critical
            )
            return

        if self.entry_I.currentText() == "Availability":
            self.show_message_box(
                "Error",
                "Please select photo availability option.",
                QMessageBox.Critical,
            )
            return

        try:
            # Connect to the database
            connection = mysql.connector.connect(**load_db_config())

            if connection.is_connected():
                cursor = connection.cursor()

                # Check if the employee already exists
                cursor.execute(
                    "SELECT id FROM employees WHERE employee_id = %s", (employee_id,)
                )
                existing_record = cursor.fetchone()

                if existing_record:
                    # Employee already exists, show error message
                    self.show_message_box(
                        "Error",
                        f"Employee with ID '{employee_id}' already exists in the database.",
                        QMessageBox.Critical,
                    )

                    # Clean up all folders in face_data directory
                    self.clean_face_data_folders()

                    cursor.close()
                    connection.close()
                    return

                # MySQL query to insert encrypted employee data
                sql = """INSERT INTO employees 
                        (employee_id, name, email, phone, aadhaar, age, dob, gender, photo_availability, department, address) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

                # Values to be inserted (employee_id not encrypted)
                values = (
                    employee_id,
                    name,
                    email,
                    phone,
                    aadhaar,
                    age,
                    dob,
                    gender,
                    photo_avl,
                    department,
                    address,
                )

                # Execute the query
                cursor.execute(sql, values)

                # Get the inserted employee's ID (auto-incremented)
                # db_employee_id = employee_id

                # Save images from folder to database
                self.save_employee_images(connection, employee_id, employee_id)

                # Commit the changes
                connection.commit()

                # Show success message
                self.show_message_box(
                    "Success",
                    f"Employee '{self.entry_B.text()}' with ID '{self.entry_A.text()}' has been saved successfully.",
                    QMessageBox.Information,
                )

                # Clear the form
                self.clear_fields()

                # Close cursor and connection
                cursor.close()
                connection.close()

        except mysql.connector.Error as error:
            # Show error message
            self.show_message_box(
                "Database Error",
                f"Failed to save employee data: {str(error)}",
                QMessageBox.Critical,
            )
            print(f"Database Error: {error}")

        except Exception as e:
            # Show general error message
            self.show_message_box(
                "Error",
                f"An unexpected error occurred: {str(e)}",
                QMessageBox.Critical,
            )
            print(f"Unexpected Error: {e}")

    def update_data(self):
        """Update employee data in the database with encryption."""
        # Get values from form fields
        employee_id = self.entry_A.text()  # Do not encrypt employee_id
        name = encrypt_data(self.entry_B.text())
        email = encrypt_data(self.entry_C.text())
        phone = encrypt_data(self.entry_D.text())
        aadhaar = encrypt_data(self.entry_E.text())
        age = encrypt_data(self.entry_F.text())

        # Get date in MySQL format (YYYY-MM-DD)
        dob_qdate = self.entry_G.date()
        dob = encrypt_data(dob_qdate.toString("yyyy-MM-dd"))

        gender = encrypt_data(self.entry_H.currentText())
        photo_avl = encrypt_data(self.entry_I.currentText())
        department = encrypt_data(self.entry_J.text())
        address = encrypt_data(self.entry_K.text())

        # Validate required fields
        if not employee_id:
            self.show_message_box(
                "Error",
                "Employee ID is required to update data.",
                QMessageBox.Critical,
            )
            return

        if self.entry_H.currentText() == "Select Gender":
            self.show_message_box(
                "Error", "Please select a gender option.", QMessageBox.Critical
            )
            return

        if self.entry_I.currentText() == "Availability":
            self.show_message_box(
                "Error",
                "Please select photo availability option.",
                QMessageBox.Critical,
            )
            return

        try:
            # Connect to the database
            connection = mysql.connector.connect(**load_db_config())

            if connection.is_connected():
                cursor = connection.cursor()

                # MySQL query to update employee data
                sql = """UPDATE employees SET 
                        name = %s, email = %s, phone = %s, aadhaar = %s, age = %s, 
                        dob = %s, gender = %s, photo_availability = %s, 
                        department = %s, address = %s 
                        WHERE employee_id = %s"""

                # Values to be updated
                values = (
                    name,
                    email,
                    phone,
                    aadhaar,
                    age,
                    dob,
                    gender,
                    photo_avl,
                    department,
                    address,
                    employee_id,  # employee_id not encrypted
                )
                self.save_employee_images(connection, employee_id, employee_id)
                # Execute the query
                cursor.execute(sql, values)

                # Check if any row was updated
                if cursor.rowcount > 0:
                    connection.commit()
                    # Show success message
                    self.show_message_box(
                        "Success",
                        f"Employee with ID '{employee_id}' has been updated successfully.",
                        QMessageBox.Information,
                    )
                    # Clear the form
                    self.clear_fields()
                else:
                    self.show_message_box(
                        "Info",
                        "No matching employee found to update.",
                        QMessageBox.Warning,
                    )

                self.save_employee_images(connection, employee_id, employee_id)
                # Close cursor and connection
                cursor.close()
                connection.close()

        except mysql.connector.Error as error:
            # Show error message
            self.show_message_box(
                "Database Error",
                f"Failed to update employee data: {str(error)}",
                QMessageBox.Critical,
            )
            print(f"Database Error: {error}")

        except Exception as e:
            # Show general error message
            self.show_message_box(
                "Error", f"An unexpected error occurred: {str(e)}", QMessageBox.Critical
            )
            print(f"Unexpected Error: {e}")

    def save_employee_images(self, connection, employee_folder_name, db_employee_id):
        """Save employee images from folder to database and then delete them"""
        import os
        import shutil
        from pathlib import Path

        # Path to the employee's folder
        employee_folder = Path(f"face_data/{employee_folder_name}")

        # Check if the folder exists
        if not employee_folder.exists():
            print(f"No image folder found for employee ID: {employee_folder_name}")
            return

        try:
            # Get all image files from the folder
            image_files = [
                f
                for f in employee_folder.glob("*")
                if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp")
            ]

            # If no images found
            if not image_files:
                print(
                    f"No images found in folder for employee ID: {employee_folder_name}"
                )
                return

            # Insert images into database
            cursor = connection.cursor()

            # Prepare SQL statement for inserting images
            insert_image_sql = """
                INSERT INTO employee_images (employee_id, image_data)
                VALUES (%s, %s)
            """

            images_saved = 0

            # Read and insert each image
            for img_path in image_files:
                try:
                    # Read image file as binary data
                    with open(img_path, "rb") as file:
                        image_data = file.read()

                    # Insert image into database
                    cursor.execute(insert_image_sql, (db_employee_id, image_data))
                    images_saved += 1

                except Exception as e:
                    print(f"Error saving image {img_path.name}: {str(e)}")

            # Commit changes to ensure images are saved
            connection.commit()

            print(
                f"Saved {images_saved} images for employee ID: {employee_folder_name} (DB ID: {db_employee_id})"
            )

            # Clean up all folders in face_data directory after successfully saving images
            self.clean_face_data_folders()

        except Exception as e:
            print(f"Error processing images: {str(e)}")
            raise e

    def clean_face_data_folders(self):
        """Delete all folders in the face_data directory"""
        import os
        import shutil
        from pathlib import Path

        # Path to the face_data directory
        face_data_dir = Path("face_data")

        if not face_data_dir.exists():
            print("Face data directory not found")
            return

        try:
            # Get all folders in the face_data directory
            folders = [f for f in face_data_dir.iterdir() if f.is_dir()]

            for folder in folders:
                try:
                    shutil.rmtree(folder)
                    print(f"Deleted folder: {folder.name}")
                except Exception as e:
                    print(f"Error deleting folder {folder.name}: {str(e)}")

            print(f"Cleaned up {len(folders)} folders from face_data directory")

        except Exception as e:
            print(f"Error cleaning face_data folders: {str(e)}")

    def update_data(self):
        """Update employee data in the database with encryption."""
        # Get values from form fields
        employee_id = self.entry_A.text()  # Do not encrypt employee_id
        name = encrypt_data(self.entry_B.text())
        email = encrypt_data(self.entry_C.text())
        phone = encrypt_data(self.entry_D.text())
        aadhaar = encrypt_data(self.entry_E.text())
        age = encrypt_data(self.entry_F.text())

        # Get date in MySQL format (YYYY-MM-DD)
        dob_qdate = self.entry_G.date()
        dob = encrypt_data(dob_qdate.toString("yyyy-MM-dd"))

        gender = encrypt_data(self.entry_H.currentText())
        photo_avl = encrypt_data(self.entry_I.currentText())
        department = encrypt_data(self.entry_J.text())
        address = encrypt_data(self.entry_K.text())

        # Validate required fields
        if not employee_id:
            self.show_message_box(
                "Error",
                "Employee ID is required to update data.",
                QMessageBox.Critical,
            )
            return

        if self.entry_H.currentText() == "Select Gender":
            self.show_message_box(
                "Error", "Please select a gender option.", QMessageBox.Critical
            )
            return

        if self.entry_I.currentText() == "Availability":
            self.show_message_box(
                "Error",
                "Please select photo availability option.",
                QMessageBox.Critical,
            )
            return

        try:
            # Connect to the database
            connection = mysql.connector.connect(**load_db_config())

            if connection.is_connected():
                cursor = connection.cursor()

                # MySQL query to update employee data
                sql = """UPDATE employees SET 
                        name = %s, email = %s, phone = %s, aadhaar = %s, age = %s, 
                        dob = %s, gender = %s, photo_availability = %s, 
                        department = %s, address = %s 
                        WHERE employee_id = %s"""

                # Values to be updated
                values = (
                    name,
                    email,
                    phone,
                    aadhaar,
                    age,
                    dob,
                    gender,
                    photo_avl,
                    department,
                    address,
                    employee_id,  # employee_id not encrypted
                )

                # Execute the query
                cursor.execute(sql, values)

                # Check if any row was updated
                if cursor.rowcount > 0:
                    # Commit employee data changes
                    connection.commit()

                    # Try to save employee images (this will commit again after saving images)
                    from pathlib import Path

                    employee_folder = Path(f"face_data/{employee_id}")
                    has_images = employee_folder.exists()

                    if has_images:
                        self.save_employee_images(connection, employee_id, employee_id)
                        image_msg = "Images updated."
                    else:
                        image_msg = "No new images found."

                    # Show success message
                    self.show_message_box(
                        "Success",
                        f"Employee with ID '{employee_id}' has been updated successfully. {image_msg}",
                        QMessageBox.Information,
                    )
                    # Clear the form
                    self.clear_fields()
                else:
                    self.show_message_box(
                        "Info",
                        "No matching employee found to update.",
                        QMessageBox.Warning,
                    )

                # Close cursor and connection
                cursor.close()
                connection.close()

        except mysql.connector.Error as error:
            # Show error message
            self.show_message_box(
                "Database Error",
                f"Failed to update employee data: {str(error)}",
                QMessageBox.Critical,
            )
            print(f"Database Error: {error}")

        except Exception as e:
            # Show general error message
            self.show_message_box(
                "Error", f"An unexpected error occurred: {str(e)}", QMessageBox.Critical
            )
            print(f"Unexpected Error: {e}")

    def show_message_box(self, title, message, icon):
        """Show a message box with the given title, message, and icon."""
        msg_box = QMessageBox()
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(icon)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()

    def dummy_command(self):
        print("Dummy Command")

    def clear_fields(self):
        """Clears all input fields directly."""
        # Clear all fields directly using their variables
        self.entry_A.clear()
        self.entry_B.clear()
        self.entry_C.clear()
        self.entry_D.clear()
        self.entry_E.clear()
        self.entry_F.clear()
        self.entry_G.setDate(QDate.currentDate())
        self.entry_H.setCurrentIndex(0)
        self.entry_I.setCurrentIndex(0)
        self.entry_J.clear()
        self.entry_K.clear()

        print("All fields cleared!")

    def delete_data(self):
        """Delete employee data from the database securely."""
        # Get Employee ID from form
        employee_id = self.entry_A.text()  # Do not encrypt employee_id

        # Validate required field
        if not employee_id:
            self.show_message_box(
                "Error",
                "Employee ID is required to delete data.",
                QMessageBox.Critical,
            )
            return

        try:
            # Connect to the database
            connection = mysql.connector.connect(**load_db_config())

            if connection.is_connected():
                cursor = connection.cursor()

                # First, fetch employee details before deleting
                sql_fetch = "SELECT name, email FROM employees WHERE employee_id = %s"
                cursor.execute(sql_fetch, (employee_id,))
                result = cursor.fetchone()

                if not result:
                    self.show_message_box(
                        "Info",
                        "No matching employee found to delete.",
                        QMessageBox.Warning,
                    )
                    cursor.close()
                    connection.close()
                    return

                # Decrypt retrieved details
                name = decrypt_data(result[0])
                email = decrypt_data(result[1])

                # Confirm deletion
                confirm = QMessageBox.question(
                    self,
                    "Confirm Deletion",
                    f"Are you sure you want to delete employee '{name}' (Email: {email}) with ID '{employee_id}'?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No,
                )

                if confirm == QMessageBox.No:
                    cursor.close()
                    connection.close()
                    return  # Cancel deletion

                # MySQL query to delete employee data
                sql_delete = "DELETE FROM employees WHERE employee_id = %s"
                cursor.execute(sql_delete, (employee_id,))

                # Check if any row was deleted
                if cursor.rowcount > 0:
                    connection.commit()
                    # Show success message
                    self.show_message_box(
                        "Success",
                        f"Employee '{name}' with ID '{employee_id}' has been deleted successfully.",
                        QMessageBox.Information,
                    )
                    # Clear the form
                    # self.employee_name = self.entry_B.text()
                    self.face_rec.delete_person_encoding(f"{employee_id}")
                    self.clear_fields()
                else:
                    self.show_message_box(
                        "Info",
                        "No matching employee found to delete.",
                        QMessageBox.Warning,
                    )

                # Close cursor and connection
                cursor.close()
                connection.close()

        except mysql.connector.Error as error:
            # Show error message
            self.show_message_box(
                "Database Error",
                f"Failed to delete employee data: {str(error)}",
                QMessageBox.Critical,
            )
            print(f"Database Error: {error}")

        except Exception as e:
            # Show general error message
            self.show_message_box(
                "Error", f"An unexpected error occurred: {str(e)}", QMessageBox.Critical
            )
            print(f"Unexpected Error: {e}")

    from datetime import datetime

    def search_employee(self):
        """Search for employee based on the selected method and input."""
        search_method = self.search_method.currentText()
        search_value = self.search_entry.text().strip()  # Remove extra spaces

        if search_method == "Select Method" or not search_value:
            self.show_message_box(
                "Error",
                "Please select a search method and enter a value",
                QMessageBox.Warning,
            )
            return

        try:
            # Connect to the database
            connection = mysql.connector.connect(**load_db_config())

            if connection.is_connected():
                cursor = connection.cursor()

                # Fetch all employee records
                query = """
                SELECT employee_id, name, email, phone, aadhaar, age, dob, gender, 
                    photo_availability, department, address 
                FROM employees
                """
                cursor.execute(query)
                employees = cursor.fetchall()

                # Clear the table
                self.results_table.setRowCount(0)

                # Map column names to indexes
                column_map = {
                    "ID": 0,
                    "Email": 2,
                    "Phone": 3,
                    "Aadhaar": 4,
                }

                search_col_index = column_map.get(search_method)
                if search_col_index is None:
                    self.show_message_box(
                        "Error",
                        f"Invalid search method: {search_method}",
                        QMessageBox.Critical,
                    )
                    return

                # Decrypt and filter records manually
                matching_employees = []
                for employee in employees:
                    decrypted_employee = []
                    for col_num, data in enumerate(employee):
                        if data:
                            try:
                                if col_num in [1, 2, 3, 4, 5, 9, 10]:
                                    # Decrypt: name, email, phone, aadhaar, age, department, address
                                    decrypted_value = decrypt_data(data)
                                    decrypted_employee.append(decrypted_value)

                                elif col_num == 0:
                                    # Do not decrypt employee_id
                                    decrypted_employee.append(data)

                                elif col_num == 6:  # DOB
                                    decrypted_dob = decrypt_data(data)
                                    try:
                                        # Format DOB from YYYY-MM-DD to DD/MM/YYYY
                                        date_obj = datetime.strptime(
                                            decrypted_dob, "%Y-%m-%d"
                                        ).date()
                                        formatted_dob = date_obj.strftime("%d/%m/%Y")
                                        decrypted_employee.append(formatted_dob)
                                    except ValueError:
                                        decrypted_employee.append("[Invalid Date]")

                                elif col_num in [7, 8]:  # Gender and Photo Availability
                                    try:
                                        decrypted_value = decrypt_data(data)
                                    except Exception:
                                        decrypted_value = (
                                            data  # If it's not encrypted, keep as is
                                        )
                                    decrypted_employee.append(decrypted_value)

                                else:
                                    decrypted_employee.append(
                                        data
                                    )  # No decryption needed
                            except Exception:
                                decrypted_employee.append("[Decryption Error]")

                    # Compare search value with decrypted data
                    if search_method == "ID":
                        if (
                            search_col_index < len(decrypted_employee)
                            and str(decrypted_employee[search_col_index])
                            == search_value
                        ):
                            matching_employees.append(decrypted_employee)
                    else:
                        if (
                            search_col_index < len(decrypted_employee)
                            and decrypted_employee[search_col_index].lower()
                            == search_value.lower()
                        ):
                            matching_employees.append(decrypted_employee)

                # Populate the table
                for row_num, employee in enumerate(matching_employees):
                    self.results_table.insertRow(row_num)

                    for col_num, data in enumerate(employee):
                        item = QTableWidgetItem(str(data) if data else "")
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                        self.results_table.setItem(row_num, col_num, item)

                # Show message
                if matching_employees:
                    self.show_message_box(
                        "Search Results",
                        f"Found {len(matching_employees)} employee record(s) matching '{search_value}'",
                        QMessageBox.Information,
                    )
                else:
                    self.show_message_box(
                        "No Results",
                        f"No employee records found matching '{search_value}'",
                        QMessageBox.Information,
                    )

                # Close cursor and connection
                cursor.close()
                connection.close()

        except mysql.connector.Error as error:
            self.show_message_box(
                "Database Error",
                f"Failed to search employee data: {str(error)}",
                QMessageBox.Critical,
            )
            print(f"Database Error: {error}")

        except Exception as e:
            self.show_message_box(
                "Error", f"An unexpected error occurred: {str(e)}", QMessageBox.Critical
            )
            print(f"Unexpected Error: {e}")

    def show_all_employees(self):
        """Display all employees in the table."""
        try:
            # Connect to the database
            connection = mysql.connector.connect(**load_db_config())

            if connection.is_connected():
                cursor = connection.cursor()

                # Query to get all employees (including photo_availability)
                query = "SELECT employee_id, name, email, phone, aadhaar, age, dob, gender, photo_availability, department, address FROM employees"
                cursor.execute(query)

                # Fetch all records
                employees = cursor.fetchall()

                # Clear the table
                self.results_table.setRowCount(0)

                # Define indices of encrypted columns except employee_id
                encrypted_columns = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
                
                # 1 = Name, 2 = Email, 3 = Phone, 4 = Aadhaar, 5 = Age, 6 = DOB, 7 = Gender, 8 = Photo Avail, 9 = Department, 10 = Address

                # Populate the table with the fetched (and decrypted) data
                for row_num, employee in enumerate(employees):
                    self.results_table.insertRow(row_num)

                    for col_num, data in enumerate(employee):
                        if data:
                            # Decrypt encrypted columns
                            if col_num in encrypted_columns:
                                try:
                                    data = decrypt_data(data)  # Decrypt data
                                except Exception:
                                    data = "[Decryption Error]"

                            # Fix Date of Birth (DOB) Formatting
                            if col_num == 6 and data:
                                try:
                                    date_obj = datetime.strptime(
                                        data, "%Y-%m-%d"
                                    ).date()
                                    formatted_date = date_obj.strftime("%d/%m/%Y")
                                    item = QTableWidgetItem(formatted_date)
                                except ValueError:
                                    item = QTableWidgetItem("[Invalid Date]")
                            else:
                                item = QTableWidgetItem(str(data) if data else "")

                            # Make item read-only
                            item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                            self.results_table.setItem(row_num, col_num, item)

                # Show message about the number of records found
                if employees:
                    self.show_message_box(
                        "Records Found",
                        f"Found {len(employees)} employee records.",
                        QMessageBox.Information,
                    )
                else:
                    self.show_message_box(
                        "No Records",
                        "No employee records found in the database.",
                        QMessageBox.Information,
                    )

                # Close cursor and connection
                cursor.close()
                connection.close()

        except mysql.connector.Error as error:
            self.show_message_box(
                "Database Error",
                f"Failed to fetch employee data: {str(error)}",
                QMessageBox.Critical,
            )
            print(f"Database Error: {error}")

        except Exception as e:
            self.show_message_box(
                "Error", f"An unexpected error occurred: {str(e)}", QMessageBox.Critical
            )
            print(f"Unexpected Error: {e}")

    def load_selected_data(self):
        """Load the selected employee data into the employee details form."""
        selected_row = self.results_table.currentRow()
        if selected_row >= 0:
            # Get data from the selected row
            emp_id = (
                self.results_table.item(selected_row, 0).text()
                if self.results_table.item(selected_row, 0)
                else ""
            )
            name = (
                self.results_table.item(selected_row, 1).text()
                if self.results_table.item(selected_row, 1)
                else ""
            )
            email = (
                self.results_table.item(selected_row, 2).text()
                if self.results_table.item(selected_row, 2)
                else ""
            )
            phone = (
                self.results_table.item(selected_row, 3).text()
                if self.results_table.item(selected_row, 3)
                else ""
            )
            aadhaar = (
                self.results_table.item(selected_row, 4).text()
                if self.results_table.item(selected_row, 4)
                else ""
            )
            age = (
                self.results_table.item(selected_row, 5).text()
                if self.results_table.item(selected_row, 5)
                else ""
            )
            dob = (
                self.results_table.item(selected_row, 6).text()
                if self.results_table.item(selected_row, 6)
                else ""
            )
            gender = (
                self.results_table.item(selected_row, 7).text()
                if self.results_table.item(selected_row, 7)
                else ""
            )
            photo_avl = (
                self.results_table.item(selected_row, 8).text()
                if self.results_table.item(selected_row, 8)
                else ""
            )
            department = (
                self.results_table.item(selected_row, 9).text()
                if self.results_table.item(selected_row, 9)
                else ""
            )
            address = (
                self.results_table.item(selected_row, 10).text()
                if self.results_table.item(selected_row, 10)
                else ""
            )

            # Populate the employee details form
            self.entry_A.setText(emp_id)
            self.entry_B.setText(name)
            self.entry_C.setText(email)
            self.entry_D.setText(phone)
            self.entry_E.setText(aadhaar)
            self.entry_F.setText(age)

            # Handle date conversion
            if dob:
                try:
                    day, month, year = map(int, dob.split("/"))
                    date = QDate(year, month, day)
                    self.entry_G.setDate(date)
                except (ValueError, AttributeError):
                    # If date format is not as expected, use current date
                    self.entry_G.setDate(QDate.currentDate())

            # Set gender in combo box
            gender_index = self.entry_H.findText(gender)
            if gender_index >= 0:
                self.entry_H.setCurrentIndex(gender_index)
            else:
                self.entry_H.setCurrentIndex(0)  # Default to "Select Gender"

            self.entry_J.setText(department)
            self.entry_K.setText(address)

            photo_avl_index = self.entry_I.findText(photo_avl)
            if photo_avl_index >= 0:
                self.entry_I.setCurrentIndex(photo_avl_index)
            else:
                self.entry_I.setCurrentIndex(0)

            print(f"Loaded data for employee ID: {emp_id}")

    def on_take_photo_button_clicked(self):
        """Triggered when 'Take Photo' button is clicked."""
        employee_id = self.entry_A.text().strip()

        if not employee_id:
            QMessageBox.warning(
                self, "Error", "Please enter Employee ID before capturing."
            )
            return

        # Call the face capture method with the employee ID as the name
        success = self.face_capture.capture_faces(self, employee_id)

        # if success:
        #     QMessageBox.information(
        #         self,
        #         "Success",
        #         f"Successfully captured faces for employee ID: {employee_id}",
        #     )
        # else:
        #     QMessageBox.warning(
        #         self, "Warning", f"No faces captured for employee ID: {employee_id}"
        #     )

    def closeEvent(self, event):
        """Handles window close event."""
        self.main_window.show()
        event.accept()

    def go_back(self):
        """Handles going back to the main window."""
        self.close()
        self.main_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = QMainWindow()
    employee_management = Employee_Management(main_window)
    employee_management.show()
    sys.exit(app.exec_())
