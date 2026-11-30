import tkinter as tk
from tkinter import ttk, messagebox

from database.connection import get_connection


def show_fine_management(content):
    for widget in content.winfo_children():
        widget.destroy()

    tk.Label(
        content,
        text="Fine Management",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    columns = (
        "Fine ID",
        "Student",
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
        table.column(column, width=140)

    table.pack(fill="both", expand=True, padx=15, pady=15)

    def load_fines():
        table.delete(*table.get_children())

        connection = get_connection()

        try:
            fines = connection.execute(
                """
                SELECT
                    fines.id,
                    students.name,
                    books.title,
                    fines.amount,
                    fines.payment_status
                FROM fines
                JOIN borrow_records
                    ON borrow_records.id = fines.borrow_id
                JOIN students
                    ON students.id = borrow_records.student_id
                JOIN books
                    ON books.id = borrow_records.book_id
                ORDER BY fines.id DESC
                """
            ).fetchall()

            for fine in fines:
                table.insert(
                    "",
                    "end",
                    values=(
                        fine["id"],
                        fine["name"],
                        fine["title"],
                        fine["amount"],
                        fine["payment_status"]
                    )
                )
        finally:
            connection.close()

    def mark_as_paid():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select a fine first."
            )
            return

        fine_id = table.item(selected[0])["values"][0]
        status = table.item(selected[0])["values"][4]

        if status == "Paid":
            messagebox.showinfo(
                "Already Paid",
                "This fine has already been paid."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Payment",
            "Are you sure you want to mark this fine as paid?"
        )

        if not confirm:
            return

        connection = get_connection()

        try:
            connection.execute(
                """
                UPDATE fines
                SET payment_status = 'Paid'
                WHERE id = ?
                """,
                (fine_id,)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Fine marked as paid."
            )

        finally:
            connection.close()

        load_fines()

    ttk.Button(
        content,
        text="Mark Selected Fine as Paid",
        command=mark_as_paid
    ).pack(pady=10)

    ttk.Button(
        content,
        text="Refresh",
        command=load_fines
    ).pack(pady=5)

    load_fines()