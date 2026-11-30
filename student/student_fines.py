import tkinter as tk
from tkinter import ttk

from database.connection import get_connection


def show_student_fines(content, student):
    for widget in content.winfo_children():
        widget.destroy()

    tk.Label(
        content,
        text="My Fine History",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    columns = (
        "Fine ID",
        "Book",
        "Amount",
        "Payment Status"
    )

    table = ttk.Treeview(
        content,
        columns=columns,
        show="headings"
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=160)

    table.pack(fill="both", expand=True, padx=15, pady=15)

    connection = get_connection()

    try:
        fines = connection.execute(
            """
            SELECT
                fines.id,
                books.title,
                fines.amount,
                fines.payment_status
            FROM fines
            JOIN borrow_records
                ON borrow_records.id = fines.borrow_id
            JOIN books
                ON books.id = borrow_records.book_id
            WHERE borrow_records.student_id = ?
            ORDER BY fines.id DESC
            """,
            (student["id"],)
        ).fetchall()

        for fine in fines:
            table.insert(
                "",
                "end",
                values=(
                    fine["id"],
                    fine["title"],
                    fine["amount"],
                    fine["payment_status"]
                )
            )

    finally:
        connection.close()