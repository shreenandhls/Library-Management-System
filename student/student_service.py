"""Student workflow extension point."""
from database.connection import get_connection


def get_student_books(student_id):

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                books.title,
                books.author,
                borrow_records.issue_date,
                borrow_records.due_date,
                borrow_records.return_date,
                borrow_records.status

            FROM borrow_records

            JOIN books
                ON books.id = borrow_records.book_id

            WHERE borrow_records.student_id = ?

            ORDER BY borrow_records.id DESC
            """,
            (student_id,)
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()


def get_student_fines(student_id):

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                books.title,
                fines.amount,
                fines.payment_status

            FROM fines

            JOIN borrow_records
                ON borrow_records.id = fines.borrow_id

            JOIN books
                ON books.id = borrow_records.book_id

            WHERE borrow_records.student_id = ?
            """,
            (student_id,)
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()