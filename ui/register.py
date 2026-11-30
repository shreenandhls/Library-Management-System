import tkinter as tk
from tkinter import messagebox

from authentication.auth_service import register_librarian
from ui.styles import *


def open_register(root):

    window = tk.Toplevel(root)
    window.title("Librarian Registration")
    window.geometry("450x500")
    window.configure(bg=BG_COLOR)

    tk.Label(
        window,
        text="Librarian Registration",
        font=("Arial", 20, "bold"),
        bg=BG_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=25)

    fields = {}

    for field in ["Name", "Email", "Password"]:
        tk.Label(
            window,
            text=field,
            bg=BG_COLOR
        ).pack()

        entry = tk.Entry(
            window,
            width=35,
            show="*" if field == "Password" else ""
        )
        entry.pack(pady=8)

        fields[field] = entry

    def register():

        name = fields["Name"].get().strip()
        email = fields["Email"].get().strip()
        password = fields["Password"].get()

        if not name or not email or not password:
            messagebox.showerror(
                "Error",
                "All fields are required."
            )
            return

        if len(password) < 8:
            messagebox.showerror(
                "Error",
                "Password must contain at least 8 characters."
            )
            return

        success, message = register_librarian(
            name,
            email,
            password
        )

        if success:
            messagebox.showinfo("Success", message)
            window.destroy()
        else:
            messagebox.showerror("Error", message)

    tk.Button(
        window,
        text="Register",
        command=register,
        bg=PRIMARY_COLOR,
        fg=WHITE,
        width=25
    ).pack(pady=25)