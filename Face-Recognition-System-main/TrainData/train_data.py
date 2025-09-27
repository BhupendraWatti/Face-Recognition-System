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
    QMessageBox,
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QPixmap, QTransform, QIcon

# from TrainData.train_photo import FaceRecognitionTrainer
import face_recognition
import pickle
import os
import io
from PIL import Image
import numpy as np
import mysql.connector
import cv2


def connect_db():
    return mysql.connector.connect(**load_db_config())


class TrainData(QMainWindow):  # Changed from QWidget to QMainWindow
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Train Data")
        self.parent = parent
        self.process_image = FaceRecognitionTrainer(parent_window=self)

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
        self.train_on_new_data_btn = self.create_button("Train on New Data")
        self.train_on_entire_data_btn = self.create_button("Train on Entire Data")
        self.back_btn = self.create_button("Back")

        # Connect buttons to functions
        self.train_on_new_data_btn.clicked.connect(self.train_on_new_data)
        self.train_on_entire_data_btn.clicked.connect(self.train_on_entire_data)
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
        return button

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

    # Button action functions
    def train_on_new_data(self):
        # Train on new data (incremental training)
        self.process_image.train_model(incremental=True)

    def train_on_entire_data(self):
        # Train on all data (full retraining)
        self.process_image.train_model(incremental=False)

    def show_message_box(self, title, message, icon):
        """Show a message box with the given title, message, and icon."""
        msg_box = QMessageBox(self)  # Set parent to self to keep modal to this window
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(icon)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()  # This blocks until the user dismisses the dialog


class FaceRecognitionTrainer:
    def __init__(
        self,
        db_host='localhost',
        db_user='root',
        db_password='root',
        db_name='face_recognition_system',
        parent_window=None,
    ):
        """Initialize the face recognition trainer.

        Args:
            db_host (str): Database host
            db_user (str): Database username
            db_password (str): Database password
            db_name (str): Database name
            parent_window: Reference to the parent window for message boxes
        """
        # Load from environment by default, but allow overrides via args
        self.db_config = load_db_config()
        if db_host:
            self.db_config["host"] = db_host
        if db_user:
            self.db_config["user"] = db_user
        if db_password is not None:
            self.db_config["password"] = db_password
        if db_name:
            self.db_config["database"] = db_name
        self.ENCODINGS_FILE = "face_encodings.pkl"
        self.parent_window = parent_window

    def _get_db_connection(self):
        """Create and return a database connection."""
        return mysql.connector.connect(**self.db_config)

    def train_model(self, incremental=True):
        """Train face encodings on employee images stored in the database.

        Args:
            incremental (bool): If True, only new images are trained. If False, all images are re-trained.
        """
        connection = self._get_db_connection()
        known_encodings = []
        known_names = []
        already_processed_ids = set()

        # Load existing encodings if incremental training is enabled
        if incremental and os.path.exists(self.ENCODINGS_FILE):
            with open(self.ENCODINGS_FILE, "rb") as f:
                data = pickle.load(f)
                known_encodings = data["encodings"]
                known_names = data["names"]

                # If we have metadata about which image_ids were already processed, load it
                if "processed_image_ids" in data:
                    already_processed_ids = set(data["processed_image_ids"])

            print(f"Loaded {len(known_encodings)} existing encodings.")

        cursor = connection.cursor()

        if incremental:
            # Query to get only new images not previously processed
            query = """
            SELECT ei.image_id, ei.employee_id, ei.image_data 
            FROM employee_images ei
            ORDER BY ei.upload_time
            """
        else:
            # For full retraining, clear existing data
            known_encodings = []
            known_names = []
            already_processed_ids = set()
            query = """
            SELECT ei.image_id, ei.employee_id, ei.image_data 
            FROM employee_images ei
            ORDER BY ei.employee_id
            """

        cursor.execute(query)
        processed_image_ids = list(already_processed_ids)

        for image_id, employee_id, image_data in cursor.fetchall():
            # Skip already processed images in incremental mode
            if incremental and image_id in already_processed_ids:
                continue

            try:
                # Convert binary data to an image
                image = Image.open(io.BytesIO(image_data))
                # Convert PIL Image to numpy array for face_recognition
                np_image = np.array(image)

                # Get face encodings
                encodings = face_recognition.face_encodings(np_image, model="cnn")

                if encodings:
                    known_encodings.append(encodings[0])
                    known_names.append(employee_id)
                    processed_image_ids.append(image_id)
                    print(f"Processed image {image_id} for employee {employee_id}")
                else:
                    print(
                        f"Warning: No face detected in image {image_id} for employee {employee_id}"
                    )
            except Exception as e:
                print(f"Error processing image {image_id}: {str(e)}")

        cursor.close()
        connection.close()

        # Save updated encodings
        with open(self.ENCODINGS_FILE, "wb") as f:
            pickle.dump(
                {
                    "encodings": known_encodings,
                    "names": known_names,
                    "processed_image_ids": processed_image_ids,
                },
                f,
            )

        print(f"Training completed! {len(known_encodings)} total faces stored.")

        # Use the parent window's show_message_box method
        if self.parent_window:
            self.parent_window.show_message_box(
                "Model trained successfully",
                f"Training completed! {len(known_encodings)} total faces stored.",
                QMessageBox.Information,
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = QMainWindow()
    train_data = TrainData(main_window)
    train_data.show()
    sys.exit(app.exec_())
