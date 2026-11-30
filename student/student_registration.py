"""Student registration extension point."""
from database.connection import get_connection
from authentication.password_utils import hash_password


def register_student(name, email, phone, password):
    if not name.strip() or not email.strip() or not password:
        return False, "Name, email, and password are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO students (name, email, phone, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), email.strip().lower(), phone.strip(),
             hash_password(password))
        )

        connection.commit()
        return True, "Student registered successfully."

    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            return False, "This email is already registered."

        return False, f"Registration failed: {error}"

    finally:
        connection.close()