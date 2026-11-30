"""Fine calculation extension point."""
from datetime import date
from database.connection import get_connection
from config import FINE_PER_DAY


def calculate_fine(due_date, return_date=None):

    due = date.fromisoformat(due_date)

    returned = (
        date.fromisoformat(return_date)
        if return_date
        else date.today()
    )

    overdue_days = max(
        0,
        (returned - due).days
    )

    return overdue_days * FINE_PER_DAY


def create_fine(borrow_id, amount):

    if amount <= 0:
        return

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO fines
            (borrow_id, amount, payment_status)
            VALUES (?, ?, 'unpaid')

            ON CONFLICT(borrow_id)
            DO UPDATE SET
                amount = excluded.amount
            """,
            (borrow_id, amount)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()