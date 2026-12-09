import sqlite3

DATABASE_NAME = "library.db"


def get_database():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = get_database()
    cursor = conn.cursor()

    # Students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)

    # Books table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            book_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            available INTEGER DEFAULT 1,
            author TEXT,
            category TEXT
        )
    """)

    # Borrowing history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS borrowing_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            book_id TEXT,
            borrow_date TEXT DEFAULT CURRENT_TIMESTAMP,
            return_status TEXT DEFAULT 'Borrowed',
            due_date TEXT,
            return_date TEXT,
            fine_amount REAL DEFAULT 0,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (book_id) REFERENCES books(book_id)
        )
    """)

    # UPI demo fine payment table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fine_payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id INTEGER NOT NULL,
            student_id INTEGER,
            amount REAL NOT NULL,
            payment_method TEXT DEFAULT 'UPI',
            transaction_reference TEXT NOT NULL,
            payment_status TEXT DEFAULT 'Pending',
            payment_date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (record_id) REFERENCES borrowing_history(id),
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        )
    """)

    # Add missing columns to older databases
    cursor.execute("PRAGMA table_info(books)")
    book_columns = [row["name"] for row in cursor.fetchall()]

    if "author" not in book_columns:
        cursor.execute("ALTER TABLE books ADD COLUMN author TEXT")

    if "category" not in book_columns:
        cursor.execute("ALTER TABLE books ADD COLUMN category TEXT")

    cursor.execute("PRAGMA table_info(borrowing_history)")
    history_columns = [row["name"] for row in cursor.fetchall()]

    if "due_date" not in history_columns:
        cursor.execute("ALTER TABLE borrowing_history ADD COLUMN due_date TEXT")

    if "return_date" not in history_columns:
        cursor.execute("ALTER TABLE borrowing_history ADD COLUMN return_date TEXT")

    if "fine_amount" not in history_columns:
        cursor.execute(
            "ALTER TABLE borrowing_history ADD COLUMN fine_amount REAL DEFAULT 0"
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_database()
    print("Library database created successfully!")