
from database.connection import get_connection


def add_book(title, author, isbn, category, copies):

    title = title.strip()
    author = author.strip()
    isbn = isbn.strip() or None
    category = category.strip()

    if not title or not author:
        raise ValueError("Title and author are required.")

    if copies < 1:
        raise ValueError("Copies must be at least 1.")

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO books
            (title, author, isbn, category,
             total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, author, isbn, category, copies, copies)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_books():

    connection = get_connection()

    try:
        cursor = connection.execute(
            "SELECT * FROM books ORDER BY id DESC"
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def search_books(keyword):

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT * FROM books
            WHERE title LIKE ?
               OR author LIKE ?
               OR isbn LIKE ?
            ORDER BY id DESC
            """,
            (
                f"%{keyword}%",
                f"%{keyword}%",
                f"%{keyword}%"
            )
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def update_book(book_id, title, author, isbn, category, copies):

    if not title.strip() or not author.strip():
        raise ValueError("Title and author are required.")

    if copies < 1:
        raise ValueError("Copies must be at least 1.")

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT total_copies, available_copies
            FROM books
            WHERE id = ?
            """,
            (book_id,)
        )

        book = cursor.fetchone()

        if book is None:
            raise ValueError("Book not found.")

        borrowed = book["total_copies"] - book["available_copies"]

        if copies < borrowed:
            raise ValueError(
                f"Cannot set copies below {borrowed}. "
                "Some copies are currently borrowed."
            )

        cursor = connection.execute(
            """
            UPDATE books
            SET title = ?,
                author = ?,
                isbn = ?,
                category = ?,
                total_copies = ?,
                available_copies = ?
            WHERE id = ?
            """,
            (
                title.strip(),
                author.strip(),
                isbn.strip() or None,
                category.strip(),
                copies,
                copies - borrowed,
                book_id
            )
        )

        if cursor.rowcount == 0:
            raise ValueError("Book not found.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_book(book_id):

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM books
            WHERE id = ?
              AND available_copies = total_copies
              AND NOT EXISTS (
                  SELECT 1
                  FROM borrow_records
                  WHERE borrow_records.book_id = books.id
                  AND borrow_records.status = 'issued'
              )
            """,
            (book_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Book not found or currently borrowed."
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
