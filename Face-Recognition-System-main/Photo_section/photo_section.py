import os
import time
import cv2
import face_recognition
import numpy as np
from PyQt5.QtWidgets import QMessageBox, QInputDialog


class FaceCapture:
    def __init__(self):
        self.DATASET_PATH = "face_data"
        self.ENCODINGS_FILE = "face_encodings.pkl"

        # Ensure dataset directory exists
        if not os.path.exists(self.DATASET_PATH):
            os.makedirs(self.DATASET_PATH)

    def capture_faces(self, parent_widget, name):
        """
        Captures face images for the given name.

        Args:
            parent_widget: The parent widget for showing message boxes
            name: The name of the person whose face is being captured
        """
        # Ask for camera index
        camera_options = ["Webcam (0)", "External Camera (1)"]
        camera_choice, ok = QInputDialog.getItem(
            parent_widget,
            "Select Camera",
            "Choose camera source:",
            camera_options,
            0,
            False,
        )

        if not ok:
            QMessageBox.information(
                parent_widget, "Cancelled", "Face capture cancelled."
            )
            return

        # Get camera index from selection (0 for default webcam, 1 for external)
        CAMERA_INDEX = 0 if "Webcam" in camera_choice else 1

        person_path = os.path.join(self.DATASET_PATH, name)

        if not os.path.exists(person_path):
            os.makedirs(person_path)

        # On Windows, prefer the DirectShow backend to avoid capture issues
        is_windows = os.name == "nt"
        preferred_indices = [CAMERA_INDEX] + [i for i in range(0, 4) if i != CAMERA_INDEX]
        cap = None
        opened_index = None
        for idx in preferred_indices:
            cap_try = cv2.VideoCapture(idx, cv2.CAP_DSHOW) if is_windows else cv2.VideoCapture(idx)
            # Try to set common properties to improve compatibility
            cap_try.set(cv2.CAP_PROP_CONVERT_RGB, 1)
            cap_try.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap_try.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            cap_try.set(cv2.CAP_PROP_FPS, 30)
            if cap_try.isOpened():
                cap = cap_try
                opened_index = idx
                break
            else:
                cap_try.release()

        if cap is None:
            QMessageBox.critical(
                parent_widget,
                "Camera Error",
                f"Unable to access any camera. Tried indices: {preferred_indices}",
            )
            return

        # Use the successfully opened index
        CAMERA_INDEX = opened_index

        window_name = "Adjustment cam"
        cv2.namedWindow(window_name)
        cv2.setWindowProperty(
            window_name, cv2.WND_PROP_TOPMOST, 1
        )  # Keep window on top

        QMessageBox.information(
            parent_widget,
            "Instructions",
            "Adjust your face position in the camera feed.\nPress 'Enter' to start capturing images.",
        )

        while True:
            ret, frame = cap.read()
            if not ret:
                QMessageBox.critical(
                    parent_widget, "Camera Error", "Could not access camera."
                )
                break

            cv2.imshow(window_name, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == 13:  # Enter key
                cv2.destroyWindow(window_name)  # Close the adjustment camera panel
                break

        count = 0
        QMessageBox.information(
            parent_widget,
            "Capturing",
            "Capturing 50 face images automatically. Stay in front of the camera...",
        )

        while count < 50:  # Capture 50 images
            ret, frame = cap.read()
            if not ret or frame is None or frame.size == 0:
                QMessageBox.warning(
                    parent_widget, "Capture Failed", "Failed to capture image"
                )
                break

            # Normalize to 8-bit, 3-channel RGB and make contiguous for dlib
            try:
                if frame.ndim == 2:
                    # Grayscale -> RGB
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
                elif frame.shape[2] == 4:
                    # BGRA -> RGB
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
                else:
                    # BGR -> RGB
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            except Exception:
                # Fallback: ensure we have 3 channels
                rgb_frame = frame[:, :, :3] if frame.ndim == 3 else cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)

            if rgb_frame.dtype != np.uint8:
                rgb_frame = cv2.convertScaleAbs(rgb_frame)

            rgb_frame = np.ascontiguousarray(rgb_frame)

            face_locations = face_recognition.face_locations(rgb_frame)

            if face_locations:
                for i, (top, right, bottom, left) in enumerate(face_locations):
                    # Expand box size to capture full face
                    top = max(0, top - 30)
                    bottom = min(frame.shape[0], bottom + 30)
                    left = max(0, left - 20)
                    right = min(frame.shape[1], right + 20)

                    face_img = frame[top:bottom, left:right]  # Crop face
                    img_name = os.path.join(person_path, f"{name}_{count}.jpg")
                    cv2.imwrite(img_name, face_img)
                    count += 1

                    # Draw a rectangle around the face
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

            # Show the camera feed in front with counter
            cv2.namedWindow("Face Capture", cv2.WINDOW_NORMAL)
            cv2.setWindowProperty("Face Capture", cv2.WND_PROP_TOPMOST, 1)

            # Add counter text to frame
            cv2.putText(
                frame,
                f"Captured: {count}/50",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Face Capture", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            time.sleep(0.3)  # Capture a face every 0.3 seconds

        cap.release()
        cv2.destroyAllWindows()

        QMessageBox.information(
            parent_widget, "Capture Complete", f"Face capturing completed for {name}!"
        )

        return count > 0  # Return True if at least one image was captured
