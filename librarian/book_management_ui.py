
import tkinter as tk
from tkinter import ttk, messagebox

from librarian.book_management import (
    add_book,
    get_all_books,
    search_books,
    update_book,
    delete_book
)


BG = "#F3F4F6"
BLUE = "#2563EB"
WHITE = "#FFFFFF"


def show_book_management(content):

    for widget in content.winfo_children():
        widget.destroy()

    # Heading
    tk.Label(
        content,
        text="Book Management",
        font=("Arial", 23, "bold"),
        bg=BG
    ).pack(anchor="w", padx=25, pady=(20, 5))

    tk.Label(
        content,
        text="Add, search, update and delete library books.",
        font=("Arial", 10),
        bg=BG,
        fg="#64748B"
    ).pack(anchor="w", padx=25)

    # Form
    form = tk.LabelFrame(
        content,
        text="Book Details",
        bg=WHITE,
        padx=10,
        pady=10
    )
    form.pack(fill="x", padx=25, pady=15)

    fields = {}

    field_names = [
        "Title",
        "Author",
        "ISBN",
        "Category",
        "Copies"
    ]

    for i, name in enumerate(field_names):

        row = i // 3
        col = (i % 3) * 2

        tk.Label(
            form,
            text=name,
            bg=WHITE
        ).grid(row=row, column=col, padx=5, pady=8)

        entry = tk.Entry(form, width=22)

        entry.grid(
            row=row,
            column=col + 1,
            padx=5,
            pady=8
        )

        fields[name] = entry

    fields["Copies"].insert(0, "1")

    selected_id = [None]

    # Search
    search_frame = tk.Frame(content, bg=BG)
    search_frame.pack(fill="x", padx=25, pady=5)

    tk.Label(
        search_frame,
        text="Search:",
        bg=BG
    ).pack(side="left")

    search_entry = tk.Entry(search_frame, width=35)
    search_entry.pack(side="left", padx=10)

    # Table
    table_frame = tk.Frame(content)
    table_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=10
    )

    columns = (
        "ID",
        "Title",
        "Author",
        "ISBN",
        "Category",
        "Total",
        "Available"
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
            width=100,
            anchor="center"
        )

    tree.column("Title", width=150)
    tree.column("Author", width=130)

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Load books
    def load_books(data=None):

        for item in tree.get_children():
            tree.delete(item)

        books = data if data is not None else get_all_books()

        for book in books:

            tree.insert(
                "",
                "end",
                values=(
                    book["id"],
                    book["title"],
                    book["author"],
                    book["isbn"] or "",
                    book["category"] or "",
                    book["total_copies"],
                    book["available_copies"]
                )
            )

    # Clear form
    def clear_form():

        for entry in fields.values():
            entry.delete(0, tk.END)

        fields["Copies"].insert(0, "1")

        selected_id[0] = None

        for item in tree.selection():
            tree.selection_remove(item)

    # Select book
    def select_book(event):

        selected = tree.selection()

        if not selected:
            return

        values = tree.item(selected[0], "values")

        selected_id[0] = int(values[0])

        data = [
            values[1],
            values[2],
            values[3],
            values[4],
            values[5]
        ]

        for name, value in zip(field_names, data):

            fields[name].delete(0, tk.END)
            fields[name].insert(0, value)

    tree.bind("<<TreeviewSelect>>", select_book)

    # Add book
    def add():

        try:

            add_book(
                fields["Title"].get(),
                fields["Author"].get(),
                fields["ISBN"].get(),
                fields["Category"].get(),
                int(fields["Copies"].get())
            )

            messagebox.showinfo(
                "Success",
                "Book added successfully!"
            )

            clear_form()
            load_books()

        except ValueError as error:

            messagebox.showerror("Error", str(error))

        except Exception as error:

            messagebox.showerror("Error", str(error))

    # Update book
    def update():

        if selected_id[0] is None:

            messagebox.showwarning(
                "Warning",
                "Select a book first."
            )
            return

        try:

            update_book(
                selected_id[0],
                fields["Title"].get(),
                fields["Author"].get(),
                fields["ISBN"].get(),
                fields["Category"].get(),
                int(fields["Copies"].get())
            )

            messagebox.showinfo(
                "Success",
                "Book updated successfully!"
            )

            clear_form()
            load_books()

        except ValueError as error:

            messagebox.showerror("Error", str(error))

        except Exception as error:

            messagebox.showerror("Error", str(error))

    # Delete book
    def delete():

        if selected_id[0] is None:

            messagebox.showwarning(
                "Warning",
                "Select a book first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm",
            "Are you sure you want to delete this book?"
        )

        if not confirm:
            return

        try:

            delete_book(selected_id[0])

            messagebox.showinfo(
                "Success",
                "Book deleted successfully!"
            )

            clear_form()
            load_books()

        except Exception as error:

            messagebox.showerror("Error", str(error))

    # Search
    def search():

        keyword = search_entry.get().strip()

        load_books(search_books(keyword))

    def reset_search():

        search_entry.delete(0, tk.END)
        load_books()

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
    buttons = tk.Frame(content, bg=BG)
    buttons.pack(fill="x", padx=25, pady=10)

    tk.Button(
        buttons,
        text="Add Book",
        command=add,
        bg="#16A34A",
        fg=WHITE,
        width=15
    ).pack(side="left", padx=5)

    tk.Button(
        buttons,
        text="Update Book",
        command=update,
        bg=BLUE,
        fg=WHITE,
        width=15
    ).pack(side="left", padx=5)

    tk.Button(
        buttons,
        text="Delete Book",
        command=delete,
        bg="#DC2626",
        fg=WHITE,
        width=15
    ).pack(side="left", padx=5)

    tk.Button(
        buttons,
        text="Clear",
        command=clear_form,
        width=12
    ).pack(side="left", padx=5)

    load_books()
