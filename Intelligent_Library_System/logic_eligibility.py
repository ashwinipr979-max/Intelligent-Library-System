from database import get_database


def check_eligibility(student_id, book_id):
    conn = get_database()
    cursor = conn.cursor()

    # Check whether student is registered
    cursor.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )
    student = cursor.fetchone()

    if not student:
        conn.close()
        return False, "Student is not registered."

    # Check whether book exists and is available
    cursor.execute(
        "SELECT * FROM books WHERE book_id = ?",
        (book_id,)
    )
    book = cursor.fetchone()

    if not book:
        conn.close()
        return False, "Book does not exist."

    if book["available"] <= 0:
        conn.close()
        return False, "Book is not available."

    # Check whether student already borrowed this book
    cursor.execute("""
        SELECT * FROM borrowing_history
        WHERE student_id = ?
        AND book_id = ?
        AND return_status = 'Borrowed'
    """, (student_id, book_id))

    active_borrow = cursor.fetchone()

    if active_borrow:
        conn.close()
        return False, "Student has already borrowed this book."

    # Check for pending fines
    cursor.execute("""
        SELECT COALESCE(SUM(b.fine_amount), 0)
        FROM borrowing_history b
        WHERE b.student_id = ?
        AND b.fine_amount > 0
        AND NOT EXISTS (
            SELECT 1 FROM fine_payments p
            WHERE p.record_id = b.id
            AND p.payment_status = 'Paid'
        )
    """, (student_id,))

    pending_fines = cursor.fetchone()[0]

    conn.close()

    if pending_fines > 0:
        return False, "Student has pending fines."

    return True, "Student is eligible to borrow this book."