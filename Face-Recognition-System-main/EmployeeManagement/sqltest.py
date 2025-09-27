import mysql.connector
from datetime import datetime  # Correct date handling

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="jarnee",
        database="face_recognition_system",
    )
    cursor = connection.cursor()

    query = """
                INSERT INTO employees ( 
                    employee_id, name, email, phone, aadhaar, 
                    age, dob, gender, photo_availability, 
                    department, address
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """

    # Correct Date Conversion (DD-MM-YYYY → YYYY-MM-DD)
    dob_str = "16-05-2003"
    dob = datetime.strptime(dob_str, "%d-%m-%Y").date()

    # Parameters for the query
    values = (
        43,
        "Neeraj",
        "Neerajs",
        "",
        "",
        "21",
        dob,  # Correct Date Format
        "Male",
        "Avl",
        "CSE",
        "Ujjain",
    )

    cursor.execute(query, values)
    connection.commit()
    print("Successfully added")

except Exception as e:
    print(f"An error occurred: {e}")

finally:
    if "connection" in locals() and connection.is_connected():
        cursor.close()
        connection.close()
