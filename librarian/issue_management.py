"""Book issue and return extension point."""

from datetime import date, timedelta

from database.connection import get_connection
from config import (
    BORROW_DURATION_DAYS,
    MAX_BORROW_BOOKS,
    FINE_PER_DAY
)


def issue_book(student_id, book_id):

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Verify student
        student = connection.execute(
            "SELECT id FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        if student is None:
            raise ValueError("Student does not exist.")

        # Verify book availability
        book = connection.execute(
            """
            SELECT id, available_copies
            FROM books
            WHERE id = ?
            """,
            (book_id,)
        ).fetchone()

        if book is None:
            raise ValueError("Book does not exist.")

        if book["available_copies"] <= 0:
            raise ValueError("No copies of this book are available.")

        # Check active borrowing limit
        active_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM borrow_records
            WHERE student_id = ?
              AND status = 'issued'
            """,
            (student_id,)
        ).fetchone()[0]

        if active_count >= MAX_BORROW_BOOKS:
            raise ValueError(
                f"Student has reached the limit of "
                f"{MAX_BORROW_BOOKS} active books."
            )

        # Calculate issue and due dates
        issue_date = date.today()
        due_date = issue_date + timedelta(
            days=BORROW_DURATION_DAYS
        )

        # Create borrowing record
        connection.execute(
            """
            INSERT INTO borrow_records
            (student_id, book_id, issue_date, due_date, status)
            VALUES (?, ?, ?, ?, 'issued')
            """,
            (
                student_id,
                book_id,
                issue_date.isoformat(),
                due_date.isoformat()
            )
        )

        # Reduce available stock
        cursor = connection.execute(
            """
            UPDATE books
            SET available_copies = available_copies - 1
            WHERE id = ?
              AND available_copies > 0
            """,
            (book_id,)
        )

        if cursor.rowcount != 1:
            raise ValueError("Book is no longer available.")

        connection.commit()

        return (
            True,
            f"Book issued successfully. Due date: {due_date}"
        )

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_active_issues():

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                br.id AS borrow_id,
                s.id AS student_id,
                s.name AS student_name,
                b.id AS book_id,
                b.title AS book_title,
                br.issue_date,
                br.due_date

            FROM borrow_records br

            JOIN students s
                ON s.id = br.student_id

            JOIN books b
                ON b.id = br.book_id

            WHERE br.status = 'issued'

            ORDER BY br.due_date ASC
            """
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()


def return_book(borrow_id):

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Find active borrowing record
        record = connection.execute(
            """
            SELECT
                id,
                book_id,
                due_date,
                status
            FROM borrow_records
            WHERE id = ?
            """,
            (borrow_id,)
        ).fetchone()

        if record is None:
            raise ValueError("Borrowing record not found.")

        if record["status"] != "issued":
            raise ValueError("This book has already been returned.")

        today = date.today()

        due_date = date.fromisoformat(
            record["due_date"]
        )

        overdue_days = max(
            0,
            (today - due_date).days
        )

        fine_amount = overdue_days * FINE_PER_DAY

        # Update borrowing record
        connection.execute(
            """
            UPDATE borrow_records
            SET return_date = ?,
                status = 'returned'
            WHERE id = ?
            """,
            (
                today.isoformat(),
                borrow_id
            )
        )

        # Restore available book stock
        connection.execute(
            """
            UPDATE books
            SET available_copies = available_copies + 1
            WHERE id = ?
            """,
            (record["book_id"],)
        )

        # Create fine record if overdue
        if fine_amount > 0:

            connection.execute(
                """
                INSERT INTO fines
                (borrow_id, amount, payment_status)
                VALUES (?, ?, 'unpaid')
                """,
                (borrow_id, fine_amount)
            )

        connection.commit()

        return (
            True,
            overdue_days,
            fine_amount
        )

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
