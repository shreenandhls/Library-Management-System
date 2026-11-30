"""Librarian dashboard extension point."""
from student.student_registration_ui import open_student_registration
from librarian.student_management_ui import (
    show_student_management
)
from fines.fine_management_ui import show_fine_management

from librarian.book_management_ui import (
    show_book_management
)

from librarian.issue_management_ui import (
    show_issue_management
)
import tkinter as tk
from tkinter import ttk, messagebox

from database.connection import get_connection


BG = "#F3F4F6"
SIDEBAR = "#172554"
PRIMARY = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#1F2937"


def get_dashboard_stats():

    connection = get_connection()

    try:
        books = connection.execute(
            "SELECT COUNT(*) FROM books"
        ).fetchone()[0]

        available = connection.execute(
            "SELECT COALESCE(SUM(available_copies), 0) FROM books"
        ).fetchone()[0]

        students = connection.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        issued = connection.execute(
            """
            SELECT COUNT(*) FROM borrow_records
            WHERE status = 'issued'
            """
        ).fetchone()[0]

        return books, available, students, issued

    finally:
        connection.close()


def open_librarian_dashboard(root, user):

    dashboard = tk.Toplevel(root)
    dashboard.title("Librarian Dashboard")
    dashboard.geometry("1100x700")
    dashboard.configure(bg=BG)

    dashboard.protocol(
        "WM_DELETE_WINDOW",
        lambda: logout()
    )

    # Sidebar
    sidebar = tk.Frame(
        dashboard,
        bg=SIDEBAR,
        width=230
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar,
        text="LIBRARY SYSTEM",
        font=("Arial", 17, "bold"),
        bg=SIDEBAR,
        fg=WHITE
    ).pack(pady=30)

    tk.Label(
        sidebar,
        text=f"Welcome, {user['name']}",
        bg=SIDEBAR,
        fg=WHITE,
        font=("Arial", 11)
    ).pack(pady=10)

    # Main content
    content = tk.Frame(
        dashboard,
        bg=BG
    )
    content.pack(
        side="right",
        fill="both",
        expand=True
    )

    def show_page(title, description):

        for widget in content.winfo_children():
            widget.destroy()

        tk.Label(
            content,
            text=title,
            font=("Arial", 23, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w", padx=35, pady=(35, 10))

        tk.Label(
            content,
            text=description,
            font=("Arial", 12),
            bg=BG,
            fg="#64748B"
        ).pack(anchor="w", padx=35)

    def show_dashboard():

        for widget in content.winfo_children():
            widget.destroy()

        tk.Label(
            content,
            text="Dashboard Overview",
            font=("Arial", 24, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w", padx=30, pady=30)

        stats = get_dashboard_stats()

        labels = [
            "Total Books",
            "Available Copies",
            "Registered Students",
            "Currently Issued"
        ]

        for i, (label, value) in enumerate(
            zip(labels, stats)
        ):

            card = tk.Frame(
                content,
                bg=WHITE,
                width=180,
                height=130,
                highlightbackground="#E5E7EB",
                highlightthickness=1
            )

            card.place(
                x=30 + (i % 2) * 230,
                y=110 + (i // 2) * 170
            )

            card.pack_propagate(False)

            tk.Label(
                card,
                text=label,
                bg=WHITE,
                fg="#64748B",
                font=("Arial", 11)
            ).pack(pady=(25, 10))

            tk.Label(
                card,
                text=str(value),
                bg=WHITE,
                fg=PRIMARY,
                font=("Arial", 25, "bold")
            ).pack()

    def logout():

        if messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        ):
            dashboard.destroy()
            root.deiconify()

    menu_items = [
    ("Dashboard", show_dashboard),

    ("Book Management",
     lambda: show_book_management(content)),

    ("Student Management",
     lambda: show_student_management(content)),

    ("Issue Books",
     lambda: show_issue_management(content)),

     ("Register Student", lambda: open_student_registration(root)),

     ("Fine Management", lambda: show_fine_management(content)),
]
    

    for title, command in menu_items:

        tk.Button(
            sidebar,
            text=title,
            command=command,
            bg=SIDEBAR,
            fg=WHITE,
            activebackground=PRIMARY,
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            padx=25,
            font=("Arial", 11),
            cursor="hand2"
        ).pack(fill="x", pady=5, ipady=10)

    tk.Button(
        sidebar,
        text="Logout",
        command=logout,
        bg="#991B1B",
        fg=WHITE,
        relief="flat",
        cursor="hand2"
    ).pack(side="bottom", fill="x", padx=15, pady=20)

    show_dashboard()
