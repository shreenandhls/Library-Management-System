
import tkinter as tk
from tkinter import messagebox

from authentication.auth_service import login
from ui.register import open_register
from ui.styles import *

from student.student_dashboard import open_student_dashboard

from librarian.librarian_dashboard import (
    open_librarian_dashboard
)


def create_login_window():

    root = tk.Tk()

    root.title("Library Management System")
    root.geometry("500x450")
    root.configure(bg=BG_COLOR)

    tk.Label(
        root,
        text="LIBRARY MANAGEMENT",
        font=("Arial", 22, "bold"),
        bg=BG_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=30)

    tk.Label(
        root,
        text="Email",
        bg=BG_COLOR
    ).pack()

    email_entry = tk.Entry(
        root,
        width=35
    )
    email_entry.pack(pady=10)

    tk.Label(
        root,
        text="Password",
        bg=BG_COLOR
    ).pack()

    password_entry = tk.Entry(
        root,
        width=35,
        show="*"
    )
    password_entry.pack(pady=10)

    tk.Label(
        root,
        text="Login as",
        bg=BG_COLOR
    ).pack(pady=5)

    role = tk.StringVar(value="librarian")

    tk.OptionMenu(
        root,
        role,
        "librarian",
        "student"
    ).pack()

    # Authentication function
    def authenticate():

        email = email_entry.get().strip()
        password = password_entry.get()

        if not email or not password:
            messagebox.showerror(
                "Error",
                "Please enter email and password."
            )
            return

        user = login(
            email,
            password,
            role.get()
        )

        if user:

            if role.get() == "librarian":

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome {user['name']}!"
                )

                root.withdraw()

                open_librarian_dashboard(
                    root,
                    user
                )

            else:

                messagebox.showinfo(
                "Login Successful",
                f"Welcome {user['name']}!"
            )

            root.withdraw()

            open_student_dashboard(
            root,
            user
            )
        else:

            messagebox.showerror(
                "Login Failed",
                "Invalid email or password."
            )

    # Login button
    tk.Button(
        root,
        text="Login",
        command=authenticate,
        bg=PRIMARY_COLOR,
        fg=WHITE,
        width=25
    ).pack(pady=20)

    # Registration button
    tk.Button(
        root,
        text="Register as Librarian",
        command=lambda: open_register(root),
        bg=SECONDARY_COLOR,
        fg=WHITE
    ).pack()

    root.mainloop()
