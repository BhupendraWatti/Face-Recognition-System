import face_recognition
import pickle
import os
import io
from PIL import Image
import numpy as np
import mysql.connector
import cv2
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


class FaceRecognitionTrainer:
    def __init__(
        self,
        db_host="localhost",
        db_user="root",
        db_password="jarnee",
        db_name="face_recognition_system",
    ):
        """Initialize the face recognition trainer.

        Args:
            db_host (str): Database host
            db_user (str): Database username
            db_password (str): Database password
            db_name (str): Database name
        """
        self.db_config = {
            "host": db_host,
            "user": db_user,
            "password": db_password,
            "database": db_name,
        }
        self.ENCODINGS_FILE = "face_encodings.pkl"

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
        self.show_message_box(
            "Model trained successfully",
            f"Training completed! {len(known_encodings)} total faces stored.",
            QMessageBox.Information,
        )

    def show_message_box(self, title, message, icon):
        """Show a message box with the given title, message, and icon."""
        msg_box = QMessageBox()
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(icon)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()
