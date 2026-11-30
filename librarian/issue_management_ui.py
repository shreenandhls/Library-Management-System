
import tkinter as tk
from tkinter import ttk, messagebox

from database.connection import get_connection

from librarian.issue_management import (
    issue_book,
    get_active_issues,
    return_book
)


BG = "#F3F4F6"
WHITE = "#FFFFFF"
BLUE = "#2563EB"


def show_issue_management(content):

    for widget in content.winfo_children():
        widget.destroy()

    # Heading
    tk.Label(
        content,
        text="Issue & Return Management",
        font=("Arial", 23, "bold"),
        bg=BG
    ).pack(anchor="w", padx=25, pady=(20, 5))

    tk.Label(
        content,
        text="Issue books to students and process returns.",
        bg=BG,
        fg="#64748B"
    ).pack(anchor="w", padx=25)

    # Issue form
    form = tk.LabelFrame(
        content,
        text="Issue New Book",
        bg=WHITE,
        padx=15,
        pady=15
    )

    form.pack(fill="x", padx=25, pady=15)

    tk.Label(
        form,
        text="Select Student:",
        bg=WHITE
    ).grid(row=0, column=0, padx=10, pady=10)

    student_box = ttk.Combobox(
        form,
        width=28,
        state="readonly"
    )

    student_box.grid(
        row=0,
        column=1,
        padx=10
    )

    tk.Label(
        form,
        text="Select Book:",
        bg=WHITE
    ).grid(row=0, column=2, padx=10, pady=10)

    book_box = ttk.Combobox(
        form,
        width=32,
        state="readonly"
    )

    book_box.grid(
        row=0,
        column=3,
        padx=10
    )

    # Load students and available books
    def load_options():

        connection = get_connection()

        try:
            students = connection.execute(
                """
                SELECT id, name, email
                FROM students
                ORDER BY name
                """
            ).fetchall()

            books = connection.execute(
                """
                SELECT id, title, author, available_copies
                FROM books
                WHERE available_copies > 0
                ORDER BY title
                """
            ).fetchall()

        finally:
            connection.close()

        student_box["values"] = [
            f"{row['id']} - {row['name']} ({row['email']})"
            for row in students
        ]

        book_box["values"] = [
            f"{row['id']} - {row['title']} "
            f"({row['available_copies']} available)"
            for row in books
        ]

        if students:
            student_box.current(0)

        if books:
            book_box.current(0)

    # Issue button
    def issue():

        student_value = student_box.get()
        book_value = book_box.get()

        if not student_value or not book_value:
            messagebox.showwarning(
                "Warning",
                "Select both a student and a book."
            )
            return

        try:

            student_id = int(
                student_value.split(" - ")[0]
            )

            book_id = int(
                book_value.split(" - ")[0]
            )

            success, message = issue_book(
                student_id,
                book_id
            )

            if success:

                messagebox.showinfo(
                    "Success",
                    message
                )

                load_options()
                load_active_issues()

        except Exception as error:

            messagebox.showerror(
                "Issue Failed",
                str(error)
            )

            load_options()

    tk.Button(
        form,
        text="Issue Book",
        command=issue,
        bg=BLUE,
        fg=WHITE,
        width=18
    ).grid(
        row=0,
        column=4,
        padx=15
    )

    # Active issues heading
    tk.Label(
        content,
        text="Currently Issued Books",
        font=("Arial", 16, "bold"),
        bg=BG
    ).pack(anchor="w", padx=25, pady=10)

    # Table
    table_frame = tk.Frame(content)

    table_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=5
    )

    columns = (
        "Borrow ID",
        "Student ID",
        "Student",
        "Book ID",
        "Book",
        "Issue Date",
        "Due Date"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=12
    )

    for col in columns:

        tree.heading(
            col,
            text=col
        )

        tree.column(
            col,
            width=110,
            anchor="center"
        )

    tree.column("Student", width=140)
    tree.column("Book", width=160)

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(
        yscrollcommand=scrollbar.set
    )

    tree.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    # Load active borrowing records
    def load_active_issues():

        for item in tree.get_children():
            tree.delete(item)

        records = get_active_issues()

        for record in records:

            tree.insert(
                "",
                "end",
                values=(
                    record["borrow_id"],
                    record["student_id"],
                    record["student_name"],
                    record["book_id"],
                    record["book_title"],
                    record["issue_date"],
                    record["due_date"]
                )
            )

    # Return selected book
    def process_return():

        selected = tree.selection()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "Select an issued book first."
            )

            return

        values = tree.item(
            selected[0],
            "values"
        )

        borrow_id = int(values[0])

        confirm = messagebox.askyesno(
            "Confirm Return",
            f"Return '{values[4]}' borrowed by "
            f"{values[2]}?"
        )

        if not confirm:
            return

        try:

            success, overdue_days, fine_amount = return_book(
                borrow_id
            )

            if success:

                if fine_amount > 0:

                    messagebox.showinfo(
                        "Book Returned",
                        f"Book returned successfully.\n"
                        f"Overdue days: {overdue_days}\n"
                        f"Fine amount: ₹{fine_amount:.2f}"
                    )

                else:

                    messagebox.showinfo(
                        "Book Returned",
                        "Book returned successfully.\n"
                        "No fine applicable."
                    )

                load_active_issues()
                load_options()

        except Exception as error:

            messagebox.showerror(
                "Return Failed",
                str(error)
            )

    # Buttons
    buttons = tk.Frame(
        content,
        bg=BG
    )

    buttons.pack(
        fill="x",
        padx=25,
        pady=12
    )

    tk.Button(
        buttons,
        text="Return Selected Book",
        command=process_return,
        bg="#16A34A",
        fg=WHITE,
        width=22
    ).pack(side="left", padx=5)

    tk.Button(
        buttons,
        text="Refresh",
        command=lambda: (
            load_options(),
            load_active_issues()
        ),
        width=15
    ).pack(side="left", padx=5)

    load_options()
    load_active_issues()
