import mysql.connector
from mysql.connector import Error


from config import load_db_config

def create_database_and_tables():
    try:
        # Connect to MySQL server (without selecting DB yet)
        base_cfg = load_db_config()
        connection = mysql.connector.connect(
            host=base_cfg.get("host", "localhost"),
            user=base_cfg.get("user", "root"),
            password=base_cfg.get("password", "root"),
        )
        cursor = connection.cursor()

        # Create database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS face_recognition_system")
        cursor.execute("USE face_recognition_system")

        # Create admin table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS admin (
                id INT NOT NULL AUTO_INCREMENT,
                username VARCHAR(50) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                PRIMARY KEY (id),
                UNIQUE KEY (username)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
        """
        )

        # Create employees table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INT NOT NULL AUTO_INCREMENT,
                employee_id VARCHAR(500) NOT NULL,
                name VARCHAR(1000) NOT NULL,
                email VARCHAR(1000) DEFAULT NULL,
                phone VARCHAR(2000) DEFAULT NULL,
                aadhaar VARCHAR(2000) DEFAULT NULL,
                age VARCHAR(100) DEFAULT NULL,
                dob VARCHAR(300) DEFAULT NULL,
                gender VARCHAR(200) DEFAULT NULL,
                photo_availability VARCHAR(2000) DEFAULT NULL,
                department VARCHAR(1000) DEFAULT NULL,
                address TEXT,
                created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY (employee_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
        """
        )

        # Create employee_attendance table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employee_attendance (
                id INT NOT NULL AUTO_INCREMENT,
                employee_id VARCHAR(500) NOT NULL,
                name VARCHAR(1000) NOT NULL,
                arrival_time TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
                data_contained TEXT,
                PRIMARY KEY (id),
                KEY (employee_id),
                CONSTRAINT employee_attendance_ibfk_1 FOREIGN KEY (employee_id)
                REFERENCES employees (employee_id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
        """
        )

        # Create employee_images table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employee_images (
                image_id INT NOT NULL AUTO_INCREMENT,
                employee_id VARCHAR(50) NOT NULL,
                image_data LONGBLOB NOT NULL,
                upload_time TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (image_id),
                KEY (employee_id),
                CONSTRAINT employee_images_ibfk_1 FOREIGN KEY (employee_id)
                REFERENCES employees (employee_id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
        """
        )

        print("Database and tables created successfully!")

    except Error as e:
        print(f"Error: {e}")

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection closed.")


if __name__ == "__main__":
    create_database_and_tables()
