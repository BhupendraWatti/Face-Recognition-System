import face_recognition
import pickle
import os
import io
from PIL import Image

import numpy as np
import mysql.connector
import cv2


def train_model(db_connection, incremental=True):
    """Train face encodings on employee images stored in the database.

    Args:
        db_connection: Database connection object
        incremental (bool): If True, only new images are trained. If False, all images are re-trained.
    """

    ENCODINGS_FILE = "face_encodings.pkl"
    known_encodings = []
    known_names = []
    already_processed_ids = set()

    # Load existing encodings if incremental training is enabled
    if incremental and os.path.exists(ENCODINGS_FILE):
        with open(ENCODINGS_FILE, "rb") as f:
            data = pickle.load(f)
            known_encodings = data["encodings"]
            known_names = data["names"]

            # If we have metadata about which image_ids were already processed, load it
            if "processed_image_ids" in data:
                already_processed_ids = set(data["processed_image_ids"])

        print(f"Loaded {len(known_encodings)} existing encodings.")

    cursor = db_connection.cursor()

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

    # Save updated encodings
    with open(ENCODINGS_FILE, "wb") as f:
        pickle.dump(
            {
                "encodings": known_encodings,
                "names": known_names,
                "processed_image_ids": processed_image_ids,
            },
            f,
        )

    print(f"Training completed! {len(known_encodings)} total faces stored.")


def recognize_faces():
    """Recognize faces in real-time using stored encodings."""
    ENCODINGS_FILE = R"C:\Users\speed\Desktop\final\face_encodings.pkl"
    if not os.path.exists(ENCODINGS_FILE):
        print("No trained data found! Please run train_model() first.")
        return

    # Load stored face encodings
    with open(ENCODINGS_FILE, "rb") as f:
        data = pickle.load(f)
        known_encodings = data["encodings"]
        known_names = data["names"]

    cap = cv2.VideoCapture(2)

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame, model="CNN")
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        for (top, right, bottom, left), face_encoding in zip(
            face_locations, face_encodings
        ):
            matches = face_recognition.compare_faces(
                known_encodings, face_encoding, tolerance=0.4
            )
            name = "Unknown"

            if True in matches:
                match_idx = matches.index(True)
                name = known_names[match_idx]

            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(
                frame,
                name,
                (left, top - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="jarnee",
    database="face_recognition_system",
)

# train_model(connection)
recognize_faces()
