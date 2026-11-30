from database.connection import get_connection
from authentication.password_utils import (
    hash_password,
    verify_password
)


def register_librarian(name, email, password):

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO librarians
            (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (
                name,
                email.lower().strip(),
                hash_password(password)
            )
        )

        connection.commit()

        return True, "Librarian registered."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def register_student(name, email, phone, password):

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO students
            (name, email, phone, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                email.lower().strip(),
                phone,
                hash_password(password)
            )
        )

        connection.commit()

        return True, "Student registered."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def login(email, password, role):

    if role not in ("librarian", "student"):
        return None

    connection = get_connection()

    try:
        cursor = connection.execute(
            f"""
            SELECT * FROM {role}s
            WHERE email = ?
            """,
            (email.lower().strip(),)
        )

        user = cursor.fetchone()

        if user and verify_password(
            password,
            user["password_hash"]
        ):
            return dict(user)

        return None

    finally:
        connection.close()