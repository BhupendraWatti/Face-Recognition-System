import os
import pickle
import shutil
import cv2
import face_recognition
import numpy as np
import mysql.connector
import time
from datetime import datetime, timedelta
from PyQt5.QtWidgets import QMessageBox, QInputDialog, QApplication
from cryptography.fernet import Fernet
from config import load_db_config


def load_key():
    with open("encryption_key.key", "rb") as key_file:
        return key_file.read()


SECRET_KEY = load_key()
cipher = Fernet(SECRET_KEY)


def encrypt_data(data):
    """Encrypt the given data using Fernet encryption."""
    return cipher.encrypt(data.encode()).decode()


def decrypt_data(encrypted_data):
    """Decrypt the given encrypted data using Fernet decryption."""
    return cipher.decrypt(encrypted_data.encode()).decode()


class FaceEncodingManager:
    def __init__(
        self,
        encodings_file="face_encodings.pkl",
        dataset_path="dataset",
    ):
        self.ENCODINGS_FILE = encodings_file
        self.DATASET_PATH = dataset_path

    def delete_person_encoding(self, person_name):
        """Delete face encoding for a specific person.

        Args:
            person_name (str): The name of the person whose encoding should be deleted.
        """
        try:
            if not os.path.exists(self.ENCODINGS_FILE):
                return False, "No trained data found!"

            with open(self.ENCODINGS_FILE, "rb") as f:
                data = pickle.load(f)

            known_encodings = data["encodings"]
            known_names = data["names"]

            # Remove encodings for the specified person
            new_encodings = []
            new_names = []
            for encoding, name in zip(known_encodings, known_names):
                if name != person_name:
                    new_encodings.append(encoding)
                    new_names.append(name)

            # Save updated encodings
            with open(self.ENCODINGS_FILE, "wb") as f:
                pickle.dump({"encodings": new_encodings, "names": new_names}, f)

            # Delete images from dataset
            person_path = os.path.join(self.DATASET_PATH, person_name)
            if os.path.exists(person_path):
                shutil.rmtree(person_path)
                # return True, f"Deleted all images and encodings for {person_name}"
                print(f"Deleted all images and encodings for {person_name}")

            # return True, f"Successfully removed {person_name} from the system."
        except Exception as e:
            print(f"Error removing")


class FaceRecognitionAttendance:
    def __init__(
        self,
        encodings_file=r"face_encodings.pkl",
        db_config=None,
    ):
        self.ENCODINGS_FILE = encodings_file
        # Load DB config from env by default; allow explicit override via db_config
        self.db_config = db_config or load_db_config()
        self.last_attendance = {}  # Store last attendance time for each employee
        self.attendance_messages = {}  # Store attendance messages with timestamps
        self.id_to_name_map = {}  # Map numeric IDs to names

    def get_camera_index(self):
        """Get camera index from user using PyQt5 dialog. Returns 0 for default webcam, 1 for external."""
        # Ensure QApplication exists before creating dialogs
        app = QApplication.instance() or QApplication([])

        choice, ok = QInputDialog.getItem(
            None,
            "Select Camera",
            "Choose camera source:",
            ["Webcam (0)", "External Camera (1)"],
            0,
            False,
        )

        if not ok:
            return 0  # Default to webcam if cancelled

        # Map choice text to index
        return 0 if "Webcam" in choice else 1

    def show_message(self, title, message, is_error=False):
        """Show a PyQt5 message box."""
        msg_box = QMessageBox()
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(QMessageBox.Critical if is_error else QMessageBox.Information)
        msg_box.exec_()

    def load_id_to_name_map(self):
        """Load mapping of numeric IDs to names from database."""
        try:
            conn = mysql.connector.connect(**self.db_config)
            cursor = conn.cursor()

            cursor.execute("SELECT employee_id, name FROM employees")
            employees = cursor.fetchall()

            self.id_to_name_map = {}
            for emp_id, name in employees:
                try:
                    decrypted_name = decrypt_data(name)
                    self.id_to_name_map[decrypted_name] = emp_id
                    # Also add numeric ID mapping if name is numeric
                    if decrypted_name.isdigit():
                        self.id_to_name_map[decrypted_name] = emp_id
                except Exception as e:
                    print(f"Error decrypting name for ID {emp_id}: {str(e)}")

            print(f"Loaded ID to name map: {self.id_to_name_map}")

            cursor.close()
            conn.close()
            return True
        except mysql.connector.Error as err:
            print(f"Error loading ID to name map: {err}")
            return False

    def record_attendance(self, employee_id, name):
        """Record attendance in the database."""
        current_time = datetime.now()

        print(f"Attempting to record attendance for {name} (ID: {employee_id})")

        # Check if the employee has already signed in within the last specified time
        if employee_id in self.last_attendance:
            last_time = self.last_attendance[employee_id]
            time_diff = current_time - last_time
            print(f"Last attendance was {time_diff.total_seconds()} seconds ago")

            # Changed to 5 seconds for testing (should be 18 hours in production)
            if time_diff < timedelta(seconds=30):
                print("Skipping attendance - too recent")
                return False, f"{name} already marked attendance recently"

        try:
            conn = mysql.connector.connect(**self.db_config)
            cursor = conn.cursor()

            # Insert attendance record
            query = """
            INSERT INTO employee_attendance (employee_id, name, arrival_time, data_contained)
            VALUES (%s, %s, %s, %s) 
            """
            data_contained = "Face recognition attendance"

            # For the database, we need to encrypt the name
            encrypted_name = name

            cursor.execute(
                query, (employee_id, encrypted_name, current_time, data_contained)
            )
            conn.commit()
            print("Attendance record inserted successfully")

            # Update the last attendance time
            self.last_attendance[employee_id] = current_time

            cursor.close()
            conn.close()
            return True, f"Attendance marked for {name}"

        except mysql.connector.Error as err:
            print(f"Database error during attendance recording: {err}")
            return False, f"Database error: {err}"

    def get_employee_id_by_name(self, name):
        """Get employee ID from the database using name."""
        print(f"Looking for employee with name: {name}")

        # First check if we have a direct mapping
        if name in self.id_to_name_map:
            employee_id = self.id_to_name_map[name]
            print(f"Found employee ID from mapping: {employee_id}")
            return employee_id

        # If name is numeric, try to get employee directly by ID
        if name.isdigit():
            try:
                conn = mysql.connector.connect(**self.db_config)
                cursor = conn.cursor()

                query = "SELECT employee_id FROM employees WHERE employee_id = %s"
                cursor.execute(query, (name,))
                result = cursor.fetchone()

                cursor.close()
                conn.close()

                if result:
                    employee_id = result[0]
                    print(f"Found employee ID directly: {employee_id}")
                    return employee_id

                # If no direct match, try to find a match by name
                print(f"No direct match for ID {name}, trying to find by name...")

            except mysql.connector.Error as err:
                print(f"Database error looking up employee by ID: {err}")

        # Try to find by decrypted name
        try:
            conn = mysql.connector.connect(**self.db_config)
            cursor = conn.cursor()

            # Get all employees and check decrypted names
            query = "SELECT employee_id, name FROM employees"
            cursor.execute(query)
            results = cursor.fetchall()

            cursor.close()
            conn.close()

            print(f"Found {len(results)} employees in database")

            # Decrypt names and find match
            for employee_id, encrypted_name in results:
                try:
                    decrypted_name = decrypt_data(encrypted_name)
                    print(f"Comparing with: {decrypted_name}")

                    # Check for exact match
                    if decrypted_name == name:
                        print(f"Match found! Employee ID: {employee_id}")
                        return employee_id

                    # Try to match if name is numeric and decrypted_name is a string
                    if name.isdigit() and str(decrypted_name) == name:
                        print(f"Numeric ID match found! Employee ID: {employee_id}")
                        return employee_id

                except Exception as e:
                    print(f"Error decrypting name: {e}")
                    continue

            print("No matching employee found")
            return None  # No match found

        except mysql.connector.Error as err:
            print(f"Database Error: Error looking up employee: {err}")
            return None

    def get_employee_by_id(self, employee_id):
        """Get employee details from the database using ID."""
        try:
            conn = mysql.connector.connect(**self.db_config)
            cursor = conn.cursor(dictionary=True)

            query = "SELECT * FROM employees WHERE employee_id = %s"
            cursor.execute(query, (employee_id,))
            result = cursor.fetchone()

            cursor.close()
            conn.close()

            if result:
                try:
                    # Decrypt the name
                    result["name"] = decrypt_data(result["name"])
                except Exception as e:
                    print(f"Error decrypting name: {e}")

                return result
            return None

        except mysql.connector.Error as err:
            print(f"Database Error: Error looking up employee: {err}")
            return None

    def display_attendance_message(self, frame, message, color=(0, 255, 0)):
        """Display attendance message on the frame with a timer."""
        # Get the current time
        current_time = time.time()

        # Add the message to our dictionary with the current timestamp
        self.attendance_messages[message] = current_time

        # Display all messages that are less than 2 seconds old
        y_position = 30
        for msg, timestamp in list(self.attendance_messages.items()):
            if current_time - timestamp < 2:  # Show message for 2 seconds
                cv2.putText(
                    frame,
                    msg,
                    (10, y_position),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2,
                )
                y_position += 30
            else:
                # Remove old messages
                del self.attendance_messages[msg]

        return frame

    # def recognize_faces(self):
    #     """Recognize faces in real-time using stored encodings and record attendance."""
    #     # Load ID to name mapping
    #     self.load_id_to_name_map()

    #     if not os.path.exists(self.ENCODINGS_FILE):
    #         self.show_message(
    #             "Error", "No trained data found! Please run train_model() first.", True
    #         )
    #         return

    #     # Load stored face encodings
    #     try:
    #         print(f"Loading face encodings from {self.ENCODINGS_FILE}")
    #         with open(self.ENCODINGS_FILE, "rb") as f:
    #             data = pickle.load(f)
    #             known_encodings = data["encodings"]
    #             known_names = data["names"]

    #         print(f"Loaded {len(known_names)} face encodings")
    #         print(f"Names in encodings file: {known_names}")

    #         # Create a direct mapping for known IDs
    #         for name in known_names:
    #             if name not in self.id_to_name_map:
    #                 # Try to find this person in the database
    #                 employee_id = self.get_employee_id_by_name(name)
    #                 if employee_id:
    #                     self.id_to_name_map[name] = employee_id
    #                     print(f"Added mapping: {name} -> {employee_id}")

    #     except Exception as e:
    #         self.show_message("Error", f"Failed to load encodings: {str(e)}", True)
    #         return

    #     camera_index = self.get_camera_index()
    #     cap = cv2.VideoCapture(camera_index)

    #     if not cap.isOpened():
    #         self.show_message(
    #             "Camera Error", f"Failed to open camera at index {camera_index}", True
    #         )
    #         return

    #     print(f"Camera opened successfully at index {camera_index}")

    #     # Frame counter for frequency control - process 2 out of 3 frames
    #     frame_counter = 0
    #     # Flag to track if CNN mode is available
    #     cnn_available = True

    #     while True:
    #         ret, frame = cap.read()
    #         if not ret:
    #             continue

    #         # Process 2 out of every 3 frames (higher frequency than before)
    #         frame_counter = (frame_counter + 1) % 7
    #         process_this_frame = frame_counter != 0

    #         if process_this_frame:
    #             rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    #             # Resize frame to 1/5 size for faster processing
    #             small_frame = cv2.resize(rgb_frame, (0, 0), fx=0.2, fy=0.2)

    #             # Detect faces with error handling for CNN model
    #             try:
    #                 if cnn_available:
    #                     print("Attempting face detection with CNN model...")
    #                     face_locations = face_recognition.face_locations(
    #                         small_frame, model="cnn"
    #                     )
    #                 else:
    #                     face_locations = face_recognition.face_locations(
    #                         small_frame, model="hog"
    #                     )

    #                 # Scale back up face locations since frame was resized
    #                 face_locations = [
    #                     (top * 5, right * 5, bottom * 5, left * 5)
    #                     for (top, right, bottom, left) in face_locations
    #                 ]

    #             except Exception as e:
    #                 import traceback

    #                 print(f"Error using CNN model: {str(e)}")
    #                 print(traceback.format_exc())
    #                 print("Falling back to HOG model")
    #                 cnn_available = False  # Disable CNN for future frames
    #                 try:
    #                     # Try again with HOG model
    #                     face_locations = face_recognition.face_locations(
    #                         small_frame, model="hog"
    #                     )
    #                     # Scale back up face locations
    #                     face_locations = [
    #                         (top * 5, right * 5, bottom * 5, left * 5)
    #                         for (top, right, bottom, left) in face_locations
    #                     ]
    #                 except Exception as e2:
    #                     print(f"Error with HOG model as well: {str(e2)}")
    #                     face_locations = []  # Empty list if both methods fail

    #             if face_locations:
    #                 print(f"Detected {len(face_locations)} faces in frame")

    #             # Get face encodings for detected faces
    #             try:
    #                 face_encodings = face_recognition.face_encodings(
    #                     rgb_frame, face_locations
    #                 )
    #             except Exception as e:
    #                 print(f"Error getting face encodings: {str(e)}")
    #                 face_encodings = []

    #             for (top, right, bottom, left), face_encoding in zip(
    #                 face_locations, face_encodings
    #             ):
    #                 # Lower the tolerance for stricter matching (0.6 is default, lower is stricter)
    #                 tolerance = 0.4
    #                 matches = face_recognition.compare_faces(
    #                     known_encodings, face_encoding, tolerance=tolerance
    #                 )

    #                 if True in matches:
    #                     print(f"Face match found with tolerance {tolerance}")

    #                 name = "Unknown"
    #                 employee_id = None

    #                 if True in matches:
    #                     match_idx = matches.index(True)
    #                     name = known_names[match_idx]
    #                     print(f"Matched with name: {name}")

    #                     # First check if we have a direct mapping for this name
    #                     if name in self.id_to_name_map:
    #                         employee_id = self.id_to_name_map[name]
    #                         print(f"Found employee ID from map: {employee_id}")
    #                     else:
    #                         # Get employee ID from database using the name
    #                         employee_id = self.get_employee_id_by_name(name)

    #                         # If found, add to our mapping for future use
    #                         if employee_id:
    #                             self.id_to_name_map[name] = employee_id

    #                     # Record attendance if known person
    #                     if employee_id:
    #                         # Check if we should use the name from the database instead of encoding file
    #                         employee_info = self.get_employee_by_id(employee_id)
    #                         if employee_info and "name" in employee_info:
    #                             db_name = employee_info["name"]
    #                             print(
    #                                 f"Using database name: {db_name} instead of encoding name: {name}"
    #                             )
    #                             name = db_name

    #                         success, message = self.record_attendance(employee_id, name)
    #                         # Display temporary message on the frame
    #                         frame = self.display_attendance_message(frame, message)
    #                     else:
    #                         print(f"No employee ID found for name: {name}")
    #                         frame = self.display_attendance_message(
    #                             frame, f"No employee ID found for {name}", (0, 0, 255)
    #                         )

    #                 # Display name and ID if available
    #                 display_text = name
    #                 if name != "Unknown" and employee_id:
    #                     display_text = f"{name} (ID: {employee_id})"

    #                 cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
    #                 cv2.putText(
    #                     frame,
    #                     display_text,
    #                     (left, top - 10),
    #                     cv2.FONT_HERSHEY_SIMPLEX,
    #                     0.8,
    #                     (0, 255, 0),
    #                     2,
    #                 )

    #         # Display model type and frame processing info on the frame
    #         model_text = "Model: CNN" if cnn_available else "Model: HOG (CNN failed)"
    #         cv2.putText(
    #             frame,
    #             model_text,
    #             (10, frame.shape[0] - 30),
    #             cv2.FONT_HERSHEY_SIMPLEX,
    #             0.6,
    #             (255, 255, 255),
    #             1,
    #         )

    #         fps_text = f"Processing: {2/3*100:.0f}% of frames"
    #         cv2.putText(
    #             frame,
    #             fps_text,
    #             (10, frame.shape[0] - 10),
    #             cv2.FONT_HERSHEY_SIMPLEX,
    #             0.6,
    #             (255, 255, 255),
    #             1,
    #         )

    #         cv2.imshow("Face Recognition Attendance", frame)
    #         if cv2.waitKey(1) & 0xFF == ord("q"):
    #             break

    #     cap.release()
    #     cv2.destroyAllWindows()

    def recognize_faces(self):
        """Recognize faces in real-time using stored encodings and record attendance."""
        # Test database connection first
        # if not self.test_database_connection():
        #     self.show_message("Database Error", "Failed to connect to database", True)
        #     return

        # Ensure database tables exist
        # if not self.ensure_database_tables():
        #     self.show_message("Database Error", "Failed to setup database tables", True)
        #     return

        # Load ID to name mapping
        self.load_id_to_name_map()

        if not os.path.exists(self.ENCODINGS_FILE):
            self.show_message(
                "Error", "No trained data found! Please run train_model() first.", True
            )
            return

        # Load stored face encodings
        try:
            print(f"Loading face encodings from {self.ENCODINGS_FILE}")
            with open(self.ENCODINGS_FILE, "rb") as f:
                data = pickle.load(f)
                known_encodings = data["encodings"]
                known_names = data["names"]

            print(f"Loaded {len(known_names)} face encodings")
            print(f"Names in encodings file: {known_names}")

            # Create a direct mapping for known IDs
            for name in known_names:
                if name not in self.id_to_name_map:
                    # Try to find this person in the database
                    employee_id = self.get_employee_id_by_name(name)
                    if employee_id:
                        self.id_to_name_map[name] = employee_id
                        print(f"Added mapping: {name} -> {employee_id}")

        except Exception as e:
            self.show_message("Error", f"Failed to load encodings: {str(e)}", True)
            return

        camera_index = self.get_camera_index()
        # Prefer DirectShow on Windows for better camera compatibility
        is_windows = os.name == "nt"
        cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW) if is_windows else cv2.VideoCapture(camera_index)
        # Try to set common properties
        cap.set(cv2.CAP_PROP_CONVERT_RGB, 1)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)

        if not cap.isOpened():
            self.show_message(
                "Camera Error", f"Failed to open camera at index {camera_index}", True
            )
            return

        print(f"Camera opened successfully at index {camera_index}")

        while True:
            ret, frame = cap.read()
            if not ret or frame is None or frame.size == 0:
                continue

            # Normalize to 8-bit, 3-channel RGB and make contiguous for dlib
            try:
                if frame.ndim == 2:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
                elif frame.shape[2] == 4:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
                else:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            except Exception:
                rgb_frame = frame[:, :, :3] if frame.ndim == 3 else cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)

            if rgb_frame.dtype != np.uint8:
                rgb_frame = cv2.convertScaleAbs(rgb_frame)

            rgb_frame = np.ascontiguousarray(rgb_frame)

            # Detect faces - use HOG model for better performance, CNN for better accuracy
            face_locations = face_recognition.face_locations(rgb_frame, model="hog")

            if face_locations:
                print(f"Detected {len(face_locations)} faces in frame")

            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            for (top, right, bottom, left), face_encoding in zip(
                face_locations, face_encodings
            ):
                # Lower the tolerance for stricter matching (0.6 is default, lower is stricter)
                tolerance = 0.4
                matches = face_recognition.compare_faces(
                    known_encodings, face_encoding, tolerance=tolerance
                )

                if True in matches:
                    print(f"Face match found with tolerance {tolerance}")

                name = "Unknown"
                employee_id = None

                if True in matches:
                    match_idx = matches.index(True)
                    name = known_names[match_idx]
                    print(f"Matched with name: {name}")

                    # First check if we have a direct mapping for this name
                    if name in self.id_to_name_map:
                        employee_id = self.id_to_name_map[name]
                        print(f"Found employee ID from map: {employee_id}")
                    else:
                        # Get employee ID from database using the name
                        employee_id = self.get_employee_id_by_name(name)

                        # If found, add to our mapping for future use
                        if employee_id:
                            self.id_to_name_map[name] = employee_id

                    # Record attendance if known person
                    if employee_id:
                        # Check if we should use the name from the database instead of encoding file
                        employee_info = self.get_employee_by_id(employee_id)
                        if employee_info and "name" in employee_info:
                            db_name = employee_info["name"]
                            print(
                                f"Using database name: {db_name} instead of encoding name: {name}"
                            )
                            name = db_name

                        success, message = self.record_attendance(employee_id, name)
                        # Display temporary message on the frame
                        frame = self.display_attendance_message(frame, message)
                    else:
                        print(f"No employee ID found for name: {name}")
                        frame = self.display_attendance_message(
                            frame, f"No employee ID found for {name}", (0, 0, 255)
                        )

                # Display name and ID if available
                display_text = name
                if name != "Unknown" and employee_id:
                    display_text = f"{name} (ID: {employee_id})"

                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(
                    frame,
                    display_text,
                    (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2,
                )

            cv2.imshow("Face Recognition Attendance", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()


# Example usage:
if __name__ == "__main__":
    # Initialize the face recognition system
    face_recognition_system = FaceRecognitionAttendance()
    face_recognition_system.recognize_faces()
    # delete_data = FaceEncodingManager()
    # delete_data.delete_person_encoding("11")
