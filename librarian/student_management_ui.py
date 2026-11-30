
import tkinter as tk
from tkinter import ttk, messagebox

from librarian.student_management import (
    get_all_students,
    search_students,
    update_student,
    delete_student
)


BG = "#F3F4F6"
BLUE = "#2563EB"
WHITE = "#FFFFFF"


def show_student_management(content):

    for widget in content.winfo_children():
        widget.destroy()

    # Heading
    tk.Label(
        content,
        text="Student Management",
        font=("Arial", 23, "bold"),
        bg=BG
    ).pack(anchor="w", padx=25, pady=(20, 5))

    tk.Label(
        content,
        text="View, search, update and manage students.",
        bg=BG,
        fg="#64748B"
    ).pack(anchor="w", padx=25)

    # Student form
    form = tk.LabelFrame(
        content,
        text="Student Details",
        bg=WHITE,
        padx=15,
        pady=15
    )

    form.pack(fill="x", padx=25, pady=15)

    fields = {}

    for i, name in enumerate(
        ["Name", "Email", "Phone"]
    ):

        tk.Label(
            form,
            text=name,
            bg=WHITE
        ).grid(
            row=0,
            column=i * 2,
            padx=5,
            pady=8
        )

        entry = tk.Entry(
            form,
            width=25
        )

        entry.grid(
            row=0,
            column=i * 2 + 1,
            padx=5,
            pady=8
        )

        fields[name] = entry

    selected_id = [None]

    # Search section
    search_frame = tk.Frame(
        content,
        bg=BG
    )

    search_frame.pack(
        fill="x",
        padx=25,
        pady=5
    )

    tk.Label(
        search_frame,
        text="Search Student:",
        bg=BG
    ).pack(side="left")

    search_entry = tk.Entry(
        search_frame,
        width=35
    )

    search_entry.pack(
        side="left",
        padx=10
    )

    # Student table
    table_frame = tk.Frame(content)

    table_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=10
    )

    columns = (
        "ID",
        "Name",
        "Email",
        "Phone",
        "Registered"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    for col in columns:

        tree.heading(col, text=col)

        tree.column(
            col,
            width=130,
            anchor="center"
        )

    tree.column("Name", width=150)
    tree.column("Email", width=200)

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

    # Load students
    def load_students(data=None):

        for item in tree.get_children():
            tree.delete(item)

        students = (
            data if data is not None
            else get_all_students()
        )

        for student in students:

            tree.insert(
                "",
                "end",
                values=(
                    student["id"],
                    student["name"],
                    student["email"],
                    student["phone"] or "",
                    student["created_at"] or ""
                )
            )

    # Clear form
    def clear_form():

        for entry in fields.values():
            entry.delete(0, tk.END)

        selected_id[0] = None

        for item in tree.selection():
            tree.selection_remove(item)

    # Select student
    def select_student(event):

        selected = tree.selection()

        if not selected:
            return

        values = tree.item(
            selected[0],
            "values"
        )

        selected_id[0] = int(values[0])

        data = [
            values[1],
            values[2],
            values[3]
        ]

        for name, value in zip(
            ["Name", "Email", "Phone"],
            data
        ):

            fields[name].delete(0, tk.END)
            fields[name].insert(0, value)

    tree.bind(
        "<<TreeviewSelect>>",
        select_student
    )

    # Update student
    def update():

        if selected_id[0] is None:

            messagebox.showwarning(
                "Warning",
                "Select a student first."
            )

            return

        try:

            update_student(
                selected_id[0],
                fields["Name"].get(),
                fields["Email"].get(),
                fields["Phone"].get()
            )

            messagebox.showinfo(
                "Success",
                "Student updated successfully!"
            )

            clear_form()
            load_students()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

    # Delete student
    def delete():

        if selected_id[0] is None:

            messagebox.showwarning(
                "Warning",
                "Select a student first."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this student?"
        )

        if not confirm:
            return

        try:

            delete_student(selected_id[0])

            messagebox.showinfo(
                "Success",
                "Student deleted successfully!"
            )

            clear_form()
            load_students()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

    # Search
    def search():

        keyword = search_entry.get().strip()

        load_students(
            search_students(keyword)
        )

    def reset_search():

        search_entry.delete(0, tk.END)
        load_students()

    search_entry.bind(
        "<Return>",
        lambda event: search()
    )

    tk.Button(
        search_frame,
        text="Search",
        command=search,
        bg=BLUE,
        fg=WHITE
    ).pack(side="left", padx=5)

    tk.Button(
        search_frame,
        text="Show All",
        command=reset_search
    ).pack(side="left", padx=5)

    # Action buttons
    buttons = tk.Frame(
        content,
        bg=BG
    )

    buttons.pack(
        fill="x",
        padx=25,
        pady=10
    )

    tk.Button(
        buttons,
        text="Update Student",
        command=update,
        bg=BLUE,
        fg=WHITE,
        width=18
    ).pack(side="left", padx=5)

    tk.Button(
        buttons,
        text="Delete Student",
        command=delete,
        bg="#DC2626",
        fg=WHITE,
        width=18
    ).pack(side="left", padx=5)

    tk.Button(
        buttons,
        text="Clear",
        command=clear_form,
        width=12
    ).pack(side="left", padx=5)

    load_students()
