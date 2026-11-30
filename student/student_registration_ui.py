import tkinter as tk
from tkinter import ttk, messagebox

from student.student_registration import register_student


def open_student_registration(root):
    window = tk.Toplevel(root)
    window.title("Student Registration")
    window.geometry("450x500")
    window.resizable(False, False)

    window.configure(bg="#f4f6f9")

    tk.Label(
        window,
        text="Student Registration",
        font=("Arial", 20, "bold"),
        bg="#f4f6f9",
        fg="#263238"
    ).pack(pady=25)

    form = tk.Frame(window, bg="#f4f6f9")
    form.pack(padx=40, fill="x")

    fields = [
        ("Full Name", False),
        ("Email", False),
        ("Phone Number", False),
        ("Password", True)
    ]

    entries = {}

    for label, is_password in fields:
        tk.Label(
            form,
            text=label,
            font=("Arial", 11),
            bg="#f4f6f9"
        ).pack(anchor="w", pady=(10, 4))

        entry = ttk.Entry(
            form,
            width=40,
            show="*" if is_password else ""
        )
        entry.pack(fill="x", ipady=6)

        entries[label] = entry

    def submit_registration():
        name = entries["Full Name"].get()
        email = entries["Email"].get()
        phone = entries["Phone Number"].get()
        password = entries["Password"].get()

        success, message = register_student(
            name, email, phone, password
        )

        if success:
            messagebox.showinfo("Success", message, parent=window)

            for entry in entries.values():
                entry.delete(0, tk.END)

        else:
            messagebox.showerror("Registration Error", message, parent=window)

    ttk.Button(
        window,
        text="Register Student",
        command=submit_registration
    ).pack(pady=30, ipadx=20, ipady=5)