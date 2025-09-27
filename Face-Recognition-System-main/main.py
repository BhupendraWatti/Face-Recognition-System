import sys
import mysql.connector
import hashlib
from config import load_db_config
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QPixmap, QTransform, QIcon
from EmployeeManagement.employee_management import Employee_Management
from TrainData.train_data import TrainData
from Attandance_Management.attandance_panel import AttendancePanel
from face_rec.face_rec_fun import FaceRecognitionAttendance
from Export_page.export_man import Export_data

# import icons


# MySQL Connection Function
# Enter your Own password
def connect_db():
    return mysql.connector.connect(**load_db_config())


# Function to hash password using SHA-256
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()



# Admin Panel
class AdminPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Administration Panel")
        self.setGeometry(700, 150, 600, 800)
        self.setWindowIcon(QIcon("images\\17973908.jpg"))

        # Background Image
        self.background_label = QLabel(self)
        pixmap = QPixmap("images\\17973908.jpg")
        self.background_label.setPixmap(pixmap)
        self.background_label.setScaledContents(True)

        # Buttons
        self.admin_page_btn = QPushButton("Admin Page", self)
        self.exit_btn = QPushButton("Exit", self)

        # Button Styles
        button_style = """
            QPushButton {
                font-size: 16px;
                font-weight: bold;
                color: white;
                background-color: #5ea758;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
                height: 80px;
                margin: 10px;
            }
            QPushButton:hover {
                background-color: #aad688;
            }
        """
        self.admin_page_btn.setStyleSheet(button_style)
        self.exit_btn.setStyleSheet(button_style)

        # Layout
        layout = QVBoxLayout(self)
        layout.addStretch()
        layout.addWidget(self.admin_page_btn, alignment=Qt.AlignCenter)
        layout.addWidget(self.exit_btn, alignment=Qt.AlignCenter)
        layout.addStretch()
        self.setLayout(layout)

        # Footer
        footer_layout = self.create_footer()
        layout.addLayout(footer_layout)

        self.setLayout(layout)

        # Button Actions
        self.admin_page_btn.clicked.connect(self.open_login_window)
        self.exit_btn.clicked.connect(self.exit_function)

    def exit_function(self):
        sys.exit()

    def create_footer(self):
        """Creates the footer with text and icon"""
        footer_layout = QHBoxLayout()
        footer_label = QLabel("Created by team BitsWave❤️")
        footer_label.setStyleSheet(
            "font-size: 16px; color: 	#FFC72C; font-weight: bold;"
        )

        # Load small image
        footer_icon = QLabel()
        footer_pixmap = QPixmap("images\\17973908.jpg")
        footer_icon.setPixmap(footer_pixmap)
        footer_icon.setFixedSize(30, 30)  # Adjust size if needed
        footer_icon.setScaledContents(True)

        footer_layout.addWidget(footer_icon)
        footer_layout.addWidget(footer_label)
        footer_layout.setAlignment(Qt.AlignCenter)
        return footer_layout

    def open_login_window(self):
        """Opens the Login Window when 'Admin Page' is clicked."""
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()  # Close Admin Panel

    def pass_function(self):
        print("Face Recognition button clicked (Functionality pending)")

    def resizeEvent(self, event):
        self.background_label.setGeometry(0, 0, self.width(), self.height())
        event.accept()


# Login Window
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login")
        self.setGeometry(700, 200, 500, 700)
        self.setStyleSheet(
            """
                font-size: 18px;
                font-weight: bold;
                color: black;
                background-color: lightgray;
                border-radius: 8px;
                padding: 8px;
                text-align: center;
            """
        )

        # Background Image
        self.background_label = QLabel(self)
        pixmap = QPixmap("images\\17973908.jpg")
        self.background_label.setPixmap(pixmap)
        self.background_label.setScaledContents(True)
        self.background_label.setGeometry(0, 0, self.width(), self.height())

        # Main Layout
        main_layout = QVBoxLayout()

        # Spacer at the top to push content to center
        main_layout.addStretch()

        # Username Layout
        username_layout = QHBoxLayout()
        self.username_label = QLabel("Username:")
        self.username_label.setFixedSize(120, 40)
        self.username_label.setStyleSheet(
            """ 
                font-size: 18px;
                font-weight: bold;
                color: black;
                background-color: #00ff43;
                border-radius: 10px;
                padding: 8px;
                text-align: center;
            """
        )
        self.username_input = QLineEdit()
        self.username_input.setFixedSize(200, 40)
        self.username_input.setStyleSheet(
            """
                font-size: 18px;
                background-color: white;
                border-radius: 10px;
                padding: 8px;
            """
        )
        username_layout.addWidget(self.username_label)
        username_layout.addWidget(self.username_input)
        username_layout.setAlignment(Qt.AlignCenter)
        main_layout.addLayout(username_layout)

        # Password Layout
        password_layout = QHBoxLayout()
        self.password_label = QLabel("Password:")
        self.password_label.setFixedSize(120, 40)
        self.password_label.setStyleSheet(
            """ 
                font-size: 18px;
                font-weight: bold;
                color: black;
                background-color: #00ff43;
                border-radius: 10px;
                padding: 8px;
                text-align: center;
            """
        )
        self.password_input = QLineEdit()
        self.password_input.setFixedSize(200, 40)
        self.password_input.setStyleSheet(
            """
                font-size: 18px;
                background-color: white;
                border-radius: 10px;
                padding: 8px;
            """
        )
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.authenticate)

        password_layout.addWidget(self.password_label)
        password_layout.addWidget(self.password_input)
        password_layout.setAlignment(Qt.AlignCenter)
        main_layout.addLayout(password_layout)

        # Login Button
        self.login_button = QPushButton("Login")
        self.login_button.setFixedSize(150, 40)
        self.login_button.setStyleSheet(
            """
                font-size: 18px;
                background-color: #00ff43;
                color: black;
                font-weight: bold;
                border-radius: 10px;
            """
        )
        self.login_button.clicked.connect(self.authenticate)
        main_layout.addWidget(self.login_button, alignment=Qt.AlignCenter)

        # Success Message Label (Initially Hidden)
        self.success_label = QLabel("")
        self.success_label.setAlignment(Qt.AlignCenter)
        self.success_label.setStyleSheet(
            "background-color: green; color: white; font-size: 16px; padding: 10px;"
        )
        self.success_label.setVisible(False)
        main_layout.addWidget(self.success_label)

        # Spacer to push the footer to the bottom
        main_layout.addStretch()

        # Footer
        footer_layout = self.create_footer()
        main_layout.addLayout(footer_layout)

        self.setLayout(main_layout)

    def create_footer(self):
        """Creates the footer with text and icon"""
        footer_layout = QHBoxLayout()
        footer_layout.setAlignment(Qt.AlignCenter)

        footer_label = QLabel("Created by team BitsWave❤️")
        footer_label.setStyleSheet("font-size: 16px; font-weight: bold; color: black;")

        # Load small image
        footer_icon = QLabel()
        footer_pixmap = QPixmap("images\\17973908.jpg")
        footer_icon.setPixmap(footer_pixmap)
        footer_icon.setFixedSize(36, 36)  # Adjust size if needed
        footer_icon.setScaledContents(True)

        footer_layout.addWidget(footer_icon)
        footer_layout.addWidget(footer_label)

        return footer_layout  # ✅ Return the footer so it gets added to the main layout

    def authenticate(self):
        username = self.username_input.text()
        password = self.password_input.text()
        hashed_password = hash_password(password)

        try:
            db = connect_db()
            cursor = db.cursor()

            query = "SELECT * FROM admin WHERE username = %s AND password_hash = %s"
            cursor.execute(query, (username, hashed_password))
            result = cursor.fetchone()

            if result:
                self.show_success_message()
            else:
                self.success_label.setText("Invalid Username or Password!")
                self.success_label.setStyleSheet(
                    "background-color: red; color: white; font-size: 16px; padding: 10px;"
                )
                self.success_label.setVisible(True)

            db.close()

        except mysql.connector.Error as err:
            self.success_label.setText(f"Database Error: {err}")
            self.success_label.setStyleSheet(
                "background-color: orange; color: white; font-size: 16px; padding: 10px;"
            )
            self.success_label.setVisible(True)

    def show_success_message(self):
        """Displays 'Login Successful' message and redirects smoothly"""
        self.success_label.setText("Login Successful! Redirecting...")
        self.success_label.setStyleSheet(
            "background-color: green; color: white; font-size: 16px; padding: 10px;"
        )
        self.success_label.setVisible(True)

        # Delay opening main window to allow smooth transition
        QTimer.singleShot(1000, self.open_main_window)

    def resizeEvent(self, event):
        """Resize background image dynamically when window size changes"""
        self.background_label.setGeometry(0, 0, self.width(), self.height())

    def open_main_window(self):
        """Opens Main Application Window and closes the Login Window"""
        self.main_window = MainWindow()
        self.main_window.show()
        self.close()  # Close login window


# Main Window
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Face Recognition System")
        self.setGeometry(0, 0, 1910, 980)
        self.face_rec = FaceRecognitionAttendance()
        # self.showMaximized()

        # Load and rotate the image counterclockwise by 90 degrees
        pixmap = QPixmap("images\\17973908.jpg")
        transform = QTransform().rotate(0)  # Rotate counterclockwise
        rotated_pixmap = pixmap.transformed(transform)

        # Set QLabel as background
        self.label = QLabel(self)
        self.label.setPixmap(rotated_pixmap)
        self.label.setGeometry(0, 0, self.width(), self.height())  # Make it fullscreen
        self.label.setScaledContents(True)  # Scale image to fit window

        # Main Layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)  # Add some spacing

        # Centered Buttons Layout
        button_layout = QHBoxLayout()
        button_layout.setAlignment(Qt.AlignCenter)  # Keep buttons centered

        # Buttons
        self.employee_management_button = self.create_button("Employee Management")
        self.training_button = self.create_button("Train Data")
        self.attendance_log_button = self.create_button("Attendance Panel")
        self.export_btn = self.create_button("Export Data")
        self.face_recognition_button = self.create_button("Face Recognition")
        self.exit_btn = self.create_button("Exit")

        # Add buttons to layout
        button_layout.addWidget(self.employee_management_button)
        button_layout.addWidget(self.training_button)
        button_layout.addWidget(self.attendance_log_button)
        button_layout.addWidget(self.export_btn)
        button_layout.addWidget(self.face_recognition_button)
        button_layout.addWidget(self.exit_btn)

        main_layout.addStretch()  # Push buttons to center
        main_layout.addLayout(button_layout)
        main_layout.addStretch()  # Push footer to bottom

        self.employee_management_button.clicked.connect(self.employee_management)
        self.training_button.clicked.connect(self.train_data)
        self.exit_btn.clicked.connect(self.exit_function)
        self.attendance_log_button.clicked.connect(self.attendance_panel_button_click)
        self.face_recognition_button.clicked.connect(
            self.face_rec.recognize_faces
        )  # Add face recognition button click event
        self.export_btn.clicked.connect(self.export_button_click)
        # Footer
        footer_layout = self.create_footer()
        main_layout.addLayout(footer_layout)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def train_data(self):
        self.train_data_window = TrainData(self)
        self.train_data_window.show()
        self.hide()

    def employee_management(self):
        self.employee_management_window = Employee_Management(self)
        self.employee_management_window.show()
        self.hide()

    def attendance_panel_button_click(self):
        self.attandance_page = AttendancePanel(self)
        self.attandance_page.show()
        self.hide()

    def export_button_click(self):
        self.export = Export_data(self)
        self.export.show()
        self.hide()

    def create_button(self, text):
        """Helper function to create styled buttons"""
        button = QPushButton(text)
        button.setFixedSize(280, 80)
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
        # button.clicked.connect(self.dummy)
        return button

    def create_footer(self):
        """Creates the footer with text and icon"""
        footer_layout = QHBoxLayout()
        footer_layout.setAlignment(Qt.AlignCenter)  # Keep footer centered

        # Footer Label
        footer_label = QLabel("Created by team BitsWave❤️")
        footer_label.setStyleSheet("font-size: 16px; font-weight: bold; color: black;")

        # Footer Icon
        footer_icon = QLabel()
        footer_pixmap = QPixmap("images\\17973908.jpg")
        footer_icon.setPixmap(footer_pixmap)
        footer_icon.setFixedSize(24, 24)  # Adjust size if needed
        footer_icon.setScaledContents(True)

        # Add icon and text
        footer_layout.addWidget(footer_icon)
        footer_layout.addWidget(footer_label)

        return footer_layout

    def exit_function(self):
        sys.exit()

    # def dummy(self):
    #     print("Dummy function executed")


# Run Application
def start_app():
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("images\\17973908.jpg"))
    admin_window = AdminPanel()
    admin_window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    start_app()
