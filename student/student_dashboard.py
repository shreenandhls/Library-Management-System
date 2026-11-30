"""Student dashboard extension point."""
import tkinter as tk
from tkinter import ttk

from database.connection import get_connection
from student.student_fines import show_student_fines

def open_student_dashboard(root, student):
    dashboard = tk.Toplevel(root)
    dashboard.title("Student Dashboard")
    dashboard.geometry("1000x650")
    dashboard.configure(bg="#f4f6f9")

    tk.Label(
        dashboard,
        text=f"Welcome, {student['name']}",
        font=("Arial", 20, "bold"),
        bg="#f4f6f9",
        fg="#263238"
    ).pack(pady=20)

    content = tk.Frame(dashboard, bg="#f4f6f9")
    content.pack(fill="both", expand=True, padx=25, pady=10)

    def clear_content():
        for widget in content.winfo_children():
            widget.destroy()

    def show_available_books():
        clear_content()

        tk.Label(
            content,
            text="Available Books",
            font=("Arial", 16, "bold"),
            bg="#f4f6f9"
        ).pack(pady=10)

        columns = ("ID", "Title", "Author", "Category", "Available")
        table = ttk.Treeview(
            content,
            columns=columns,
            show="headings"
        )

        for column in columns:
            table.heading(column, text=column)
            table.column(column, width=150)

        table.pack(fill="both", expand=True)

        connection = get_connection()

        try:
            books = connection.execute(
                """
                SELECT id, title, author, category, available_copies
                FROM books
                WHERE available_copies > 0
                ORDER BY title
                """
            ).fetchall()

            for book in books:
                table.insert(
                    "",
                    "end",
                    values=(
                        book["id"],
                        book["title"],
                        book["author"],
                        book["category"],
                        book["available_copies"]
                    )
                )
        finally:
            connection.close()

    def show_my_books():
        clear_content()

        tk.Label(
            content,
            text="My Borrowed Books",
            font=("Arial", 16, "bold"),
            bg="#f4f6f9"
        ).pack(pady=10)

        ttk.Button(
            menu,
            text="My Fines",
            command=lambda: show_student_fines(content, student)
        ).pack(side="left", padx=10, pady=10)

        columns = ("Book", "Issue Date", "Due Date", "Status")
        table = ttk.Treeview(
            content,
            columns=columns,
            show="headings"
        )

        for column in columns:
            table.heading(column, text=column)
            table.column(column, width=180)

        table.pack(fill="both", expand=True)

        connection = get_connection()

        try:
            records = connection.execute(
                """
                SELECT books.title,
                       borrow_records.issue_date,
                       borrow_records.due_date,
                       borrow_records.status
                FROM borrow_records
                JOIN books
                    ON books.id = borrow_records.book_id
                WHERE borrow_records.student_id = ?
                ORDER BY borrow_records.id DESC
                """,
                (student["id"],)
            ).fetchall()

            for record in records:
                table.insert(
                    "",
                    "end",
                    values=(
                        record["title"],
                        record["issue_date"],
                        record["due_date"],
                        record["status"]
                    )
                )
        finally:
            connection.close()

    menu = tk.Frame(dashboard, bg="#263238")
    menu.pack(fill="x", padx=25)

    ttk.Button(
        menu,
        text="Available Books",
        command=show_available_books
    ).pack(side="left", padx=10, pady=10)

    ttk.Button(
        menu,
        text="My Borrowed Books",
        command=show_my_books
    ).pack(side="left", padx=10, pady=10)

    show_available_books()