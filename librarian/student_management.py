"""Student management extension point."""

from database.connection import get_connection


def get_all_students():

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, name, email, phone, created_at
            FROM students
            ORDER BY id DESC
            """
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def search_students(keyword):

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, name, email, phone, created_at
            FROM students
            WHERE name LIKE ?
               OR email LIKE ?
               OR phone LIKE ?
            ORDER BY id DESC
            """,
            (
                f"%{keyword}%",
                f"%{keyword}%",
                f"%{keyword}%"
            )
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def update_student(student_id, name, email, phone):

    if not name.strip() or not email.strip():
        raise ValueError("Name and email are required.")

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE students
            SET name = ?,
                email = ?,
                phone = ?
            WHERE id = ?
            """,
            (
                name.strip(),
                email.strip().lower(),
                phone.strip(),
                student_id
            )
        )

        if cursor.rowcount == 0:
            raise ValueError("Student not found.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_student(student_id):

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT COUNT(*)
            FROM borrow_records
            WHERE student_id = ?
            """,
            (student_id,)
        )

        history_count = cursor.fetchone()[0]

        if history_count > 0:
            raise ValueError(
                "Cannot delete this student because "
                "borrowing history exists."
            )

        cursor = connection.execute(
            """
            DELETE FROM students
            WHERE id = ?
            """,
            (student_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError("Student not found.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
