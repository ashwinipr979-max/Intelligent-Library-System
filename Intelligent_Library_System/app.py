from flask import Flask, render_template, request, redirect, url_for, session
from database import get_database
from recommendation import recommend_books
from logic_eligibility import check_eligibility
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3

app = Flask(__name__)
app.secret_key = 'library_admin_secret_key_2026'


# --------------------------------
# ADMIN ACCOUNT INITIALIZATION
# --------------------------------

def initialize_admin():
    conn = get_database()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)

        admin = conn.execute(
            "SELECT id FROM admin_users LIMIT 1"
        ).fetchone()

        if admin is None:
            conn.execute("""
                INSERT INTO admin_users (username, password_hash)
                VALUES (?, ?)
            """, (
                'admin',
                generate_password_hash('Admin@123')
            ))

        conn.commit()

    finally:
        conn.close()


initialize_admin()


# --------------------------------
# ADMIN LOGIN PROTECTION
# --------------------------------

def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if 'admin_username' not in session:
            return redirect(url_for('login'))
        return function(*args, **kwargs)

    return wrapper


# --------------------------------
# ADMIN LOGIN
# --------------------------------

@app.route('/login', methods=['GET', 'POST'])
def login():

    if 'admin_username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':

        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        conn = get_database()

        try:
            admin = conn.execute("""
                SELECT * FROM admin_users
                WHERE username = ?
            """, (username,)).fetchone()

        finally:
            conn.close()

        if admin and check_password_hash(
            admin['password_hash'], password
        ):
            session.clear()
            session['admin_username'] = username
            return redirect(url_for('dashboard'))

        return render_template(
            'login.html',
            error='Invalid username or password.'
        )

    return render_template('login.html')


# --------------------------------
# ADMIN LOGOUT
# --------------------------------

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# --------------------------------
# HOME PAGE
# --------------------------------

@app.route('/')
def home():
    return redirect(url_for('login'))


# --------------------------------
# DASHBOARD
# --------------------------------

@app.route('/dashboard')
@admin_required
def dashboard():

    conn = get_database()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COALESCE(SUM(available), 0) FROM books")
    available_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM borrowing_history
        WHERE return_status = 'Borrowed'
    """)
    borrowed_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(fine_amount), 0)
        FROM borrowing_history
        WHERE return_status = 'Returned'
    """)
    total_fines = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM borrowing_history
        WHERE return_status = 'Borrowed'
        AND date(due_date) < date('now')
    """)
    overdue_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM borrowing_history
        WHERE return_status = 'Returned'
    """)
    returned_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(
            CAST(julianday(date('now')) -
            julianday(date(due_date)) AS INTEGER) * 5
        ), 0)
        FROM borrowing_history
        WHERE return_status = 'Borrowed'
        AND date(due_date) < date('now')
    """)
    pending_fines = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM borrowing_history
        WHERE return_status = 'Borrowed'
        AND date(due_date) <= date('now', '+3 days')
    """)
    notification_count = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total_books=total_books,
        total_students=total_students,
        available_books=available_books,
        borrowed_books=borrowed_books,
        total_fines=total_fines,
        overdue_books=overdue_books,
        returned_books=returned_books,
        pending_fines=pending_fines,
        notification_count=notification_count
    )


# --------------------------------
# BOOK MANAGEMENT
# --------------------------------

@app.route('/books')
@admin_required
def books():

    conn = get_database()
    search_query = request.args.get('search', '')

    book_list = conn.execute("""
        SELECT * FROM books WHERE title LIKE ?
    """, ('%' + search_query + '%',)).fetchall()

    conn.close()

    return render_template(
        'books.html',
        books=book_list,
        search_query=search_query
    )


# --------------------------------
# STUDENT MANAGEMENT
# --------------------------------

@app.route('/students')
@admin_required
def students():

    conn = get_database()
    search_query = request.args.get('search', '').strip()

    student_list = conn.execute("""
        SELECT * FROM students
        WHERE CAST(student_id AS TEXT) LIKE ?
        OR name LIKE ?
        ORDER BY student_id
    """, (
        '%' + search_query + '%',
        '%' + search_query + '%'
    )).fetchall()

    conn.close()

    return render_template(
        'students.html',
        students=student_list,
        search_query=search_query
    )


# --------------------------------
# ADD STUDENT
# --------------------------------

@app.route('/add_student', methods=['GET', 'POST'])
@admin_required
def add_student():

    if request.method == 'POST':

        student_id = request.form.get('student_id', '').strip()
        name = request.form.get('name', '').strip()

        if not student_id or not name:
            return "Please fill in all fields."

        conn = None

        try:
            student_id = int(student_id)

            if student_id <= 0:
                return "Student ID must be positive."

            conn = get_database()

            conn.execute("""
                INSERT INTO students (student_id, name)
                VALUES (?, ?)
            """, (student_id, name))

            conn.commit()
            return redirect(url_for('students'))

        except ValueError:
            return "Student ID must be a number."

        except sqlite3.IntegrityError:
            return "This Student ID already exists."

        finally:
            if conn:
                conn.close()

    return render_template('add_student.html')


# --------------------------------
# DELETE STUDENT
# --------------------------------

@app.route('/delete_student/<int:student_id>', methods=['POST'])
@admin_required
def delete_student(student_id):

    conn = get_database()

    try:
        active_records = conn.execute("""
            SELECT COUNT(*) FROM borrowing_history
            WHERE student_id = ? AND return_status = 'Borrowed'
        """, (student_id,)).fetchone()[0]

        if active_records > 0:
            return "Cannot delete student with unreturned books."

        conn.execute(
            "DELETE FROM students WHERE student_id = ?",
            (student_id,)
        )

        conn.commit()
        return redirect(url_for('students'))

    finally:
        conn.close()


# --------------------------------
# BOOK RECOMMENDATIONS
# --------------------------------

@app.route('/recommend', methods=['GET', 'POST'])
@app.route('/Book Recommendation', methods=['GET', 'POST'])
@admin_required
def recommend():

    recommendations = []

    if request.method == 'POST':
        category = request.form.get('category', '')
        recommendations = recommend_books(category)

    return render_template(
        'recommend.html',
        recommendations=recommendations
    )


# --------------------------------
# BORROW BOOK
# --------------------------------

@app.route('/borrow/<book_id>', methods=['GET', 'POST'])
@admin_required
def borrow_book(book_id):

    conn = get_database()

    if request.method == 'POST':

        student_id = request.form.get('student_id', '').strip()

        if not student_id:
            conn.close()
            return "Please enter Student ID."

        eligible, message = check_eligibility(student_id, book_id)

        if not eligible:
            conn.close()
            return message

        cursor = conn.execute("""
            UPDATE books
            SET available = available - 1
            WHERE book_id = ? AND available > 0
        """, (book_id,))

        if cursor.rowcount == 0:
            conn.close()
            return "Book is not available or does not exist."

        conn.execute("""
            INSERT INTO borrowing_history
            (student_id, book_id, due_date, fine_amount, return_status)
            VALUES (?, ?, date('now', '+14 days'), 0, 'Borrowed')
        """, (student_id, book_id))

        conn.commit()
        conn.close()

        return redirect(url_for('history'))

    book = conn.execute(
        "SELECT * FROM books WHERE book_id = ?",
        (book_id,)
    ).fetchone()

    conn.close()

    if book is None:
        return "Book not found."

    return render_template('borrow.html', book_id=book_id)


# --------------------------------
# RETURN BOOK
# --------------------------------

@app.route('/return/<int:record_id>', methods=['POST'])
@admin_required
def return_book(record_id):

    conn = get_database()

    try:
        record = conn.execute("""
            SELECT book_id, due_date
            FROM borrowing_history
            WHERE id = ? AND return_status = 'Borrowed'
        """, (record_id,)).fetchone()

        if record is None:
            return "Record not found or book already returned."

        late_days = conn.execute("""
            SELECT CASE
                WHEN date('now') > date(?)
                THEN CAST(
                    julianday(date('now')) - julianday(date(?))
                    AS INTEGER
                )
                ELSE 0
            END
        """, (
            record['due_date'],
            record['due_date']
        )).fetchone()[0]

        fine = late_days * 5

        cursor = conn.execute("""
            UPDATE borrowing_history
            SET return_status = 'Returned',
                return_date = CURRENT_TIMESTAMP,
                fine_amount = ?
            WHERE id = ? AND return_status = 'Borrowed'
        """, (fine, record_id))

        if cursor.rowcount == 0:
            conn.rollback()
            return "Book has already been returned."

        cursor = conn.execute("""
            UPDATE books
            SET available = available + 1
            WHERE book_id = ?
        """, (record['book_id'],))

        if cursor.rowcount == 0:
            conn.rollback()
            return "Book record not found."

        conn.commit()
        return redirect(url_for('history'))

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# --------------------------------
# BORROWING HISTORY
# --------------------------------

@app.route('/history')
@admin_required
def history():

    conn = get_database()

    records = conn.execute("""
        SELECT
            borrowing_history.id,
            borrowing_history.student_id,
            students.name AS student_name,
            borrowing_history.book_id,
            books.title AS book_title,
            borrowing_history.borrow_date,
            borrowing_history.due_date,
            borrowing_history.return_date,
            borrowing_history.fine_amount,
            borrowing_history.return_status
        FROM borrowing_history
        LEFT JOIN students
            ON borrowing_history.student_id = students.student_id
        LEFT JOIN books
            ON borrowing_history.book_id = books.book_id
        ORDER BY borrowing_history.id DESC
    """).fetchall()

    conn.close()

    return render_template('history.html', history=records)


# --------------------------------
# OVERDUE BOOKS
# --------------------------------

@app.route('/overdue')
@admin_required
def overdue():

    conn = get_database()

    overdue_books = conn.execute("""
        SELECT
            borrowing_history.student_id,
            students.name AS student_name,
            borrowing_history.book_id,
            books.title AS book_title,
            borrowing_history.borrow_date,
            borrowing_history.due_date,
            CAST(
                julianday(date('now')) -
                julianday(date(borrowing_history.due_date))
                AS INTEGER
            ) AS late_days,
            CAST(
                julianday(date('now')) -
                julianday(date(borrowing_history.due_date))
                AS INTEGER
            ) * 5 AS pending_fine
        FROM borrowing_history
        LEFT JOIN students
            ON borrowing_history.student_id = students.student_id
        LEFT JOIN books
            ON borrowing_history.book_id = books.book_id
        WHERE borrowing_history.return_status = 'Borrowed'
        AND date(borrowing_history.due_date) < date('now')
        ORDER BY borrowing_history.due_date
    """).fetchall()

    conn.close()

    return render_template(
        'overdue.html',
        overdue_books=overdue_books
    )


# --------------------------------
# NOTIFICATIONS
# --------------------------------

@app.route('/notifications')
@admin_required
def notifications():

    conn = get_database()

    notification_list = conn.execute("""
        SELECT
            borrowing_history.id,
            students.name AS student_name,
            books.title AS book_title,
            borrowing_history.due_date,
            CASE
                WHEN date(borrowing_history.due_date) < date('now')
                THEN 'Overdue'
                ELSE 'Due Soon'
            END AS type,
            CASE
                WHEN date(borrowing_history.due_date) < date('now')
                THEN 'This book is overdue. Please return it as soon as possible.'
                ELSE 'This book is approaching its due date. Please return it on time.'
            END AS message
        FROM borrowing_history
        LEFT JOIN students
            ON borrowing_history.student_id = students.student_id
        LEFT JOIN books
            ON borrowing_history.book_id = books.book_id
        WHERE borrowing_history.return_status = 'Borrowed'
        AND date(borrowing_history.due_date) <= date('now', '+3 days')
        ORDER BY borrowing_history.due_date ASC
    """).fetchall()

    conn.close()

    return render_template(
        'notifications.html',
        notifications=notification_list
    )


# --------------------------------
# FINE MANAGEMENT
# --------------------------------

@app.route('/fines')
@admin_required
def fines():

    conn = get_database()

    fines_list = conn.execute("""
        SELECT
            bh.id,
            bh.student_id,
            s.name AS student_name,
            bh.book_id,
            b.title AS book_title,
            bh.due_date,
            bh.return_date,
            bh.return_status,
            CASE
                WHEN bh.return_status = 'Returned'
                THEN COALESCE(bh.fine_amount, 0)
                WHEN bh.return_status = 'Borrowed'
                     AND date('now') > date(bh.due_date)
                THEN CAST(
                    julianday(date('now')) -
                    julianday(date(bh.due_date))
                    AS INTEGER
                ) * 5
                ELSE 0
            END AS fine
        FROM borrowing_history bh
        LEFT JOIN students s ON bh.student_id = s.student_id
        LEFT JOIN books b ON bh.book_id = b.book_id
        ORDER BY bh.id DESC
    """).fetchall()

    total_fines = sum(row['fine'] for row in fines_list)

    conn.close()

    return render_template(
        'fines.html',
        fines=fines_list,
        total_fines=total_fines
    )


# --------------------------------
# ADD BOOK
# --------------------------------

@app.route('/add_book', methods=['GET', 'POST'])
@admin_required
def add_book():

    if request.method == 'POST':

        book_id = request.form.get('book_id', '').strip()
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        category = request.form.get('category', '').strip()
        available = request.form.get('available', '').strip()

        if not all([book_id, title, author, category, available]):
            return "Please fill in all fields."

        conn = None

        try:
            available = int(available)

            if available < 0:
                return "Available copies cannot be negative."

            conn = get_database()

            conn.execute("""
                INSERT INTO books
                (book_id, title, author, category, available)
                VALUES (?, ?, ?, ?, ?)
            """, (
                book_id,
                title,
                author,
                category,
                available
            ))

            conn.commit()
            return redirect(url_for('books'))

        except ValueError:
            return "Please enter a valid number of copies."

        except sqlite3.IntegrityError:
            return "This Book ID already exists."

        finally:
            if conn:
                conn.close()

    return render_template('add_book.html')


# --------------------------------
# DELETE BOOK
# --------------------------------

@app.route('/delete_book/<book_id>', methods=['POST'])
@admin_required
def delete_book(book_id):

    conn = get_database()

    try:
        active_borrowings = conn.execute("""
            SELECT COUNT(*) FROM borrowing_history
            WHERE book_id = ? AND return_status = 'Borrowed'
        """, (book_id,)).fetchone()[0]

        if active_borrowings > 0:
            return "Cannot delete this book because it is currently borrowed."

        cursor = conn.execute(
            "DELETE FROM books WHERE book_id = ?",
            (book_id,)
        )

        if cursor.rowcount == 0:
            return "Book not found."

        conn.commit()
        return redirect(url_for('books'))

    finally:
        conn.close()


# --------------------------------
# PAY FINE PAGE
# --------------------------------

# --------------------------------
# PAY FINE PAGE
# --------------------------------

@app.route('/pay_fine/<int:record_id>')
@admin_required
def pay_fine(record_id):

    conn = get_database()

    try:
        record = conn.execute("""
            SELECT
                bh.id,
                bh.student_id,
                s.name AS student_name,
                bh.book_id,
                b.title AS book_title,
                bh.fine_amount,
                bh.return_status
            FROM borrowing_history bh
            LEFT JOIN students s ON bh.student_id = s.student_id
            LEFT JOIN books b ON bh.book_id = b.book_id
            WHERE bh.id = ?
        """, (record_id,)).fetchone()

    finally:
        conn.close()

    if record is None:
        return "Borrowing record not found."

    if record['return_status'] != 'Returned' or record['fine_amount'] <= 0:
        return "There is no payable fine for this record."

    return render_template('pay_fine.html', record=record)


# --------------------------------
# SUBMIT DEMO PAYMENT
# --------------------------------

@app.route('/submit_payment/<int:record_id>', methods=['POST'])
@admin_required
def submit_payment(record_id):

    reference = request.form.get('reference', '').strip()

    if not reference:
        return "Please enter a payment reference."

    conn = get_database()

    try:
        record = conn.execute("""
            SELECT id, fine_amount, return_status
            FROM borrowing_history
            WHERE id = ?
        """, (record_id,)).fetchone()

        if record is None:
            return "Borrowing record not found."

        if record['return_status'] != 'Returned' or record['fine_amount'] <= 0:
            return "There is no payable fine for this record."

        conn.execute("""
            INSERT INTO payment_history
            (record_id, amount, payment_reference, payment_status)
            VALUES (?, ?, ?, 'Pending')
        """, (
            record_id,
            record['fine_amount'],
            reference
        ))

        conn.commit()

        return redirect(url_for('payment_history'))

    except sqlite3.IntegrityError:
        conn.rollback()
        return "Payment could not be recorded."

    finally:
        conn.close()


# --------------------------------
# PAYMENT HISTORY
# --------------------------------

@app.route('/payment_history')
@admin_required
def payment_history():

    conn = get_database()

    try:
        payments = conn.execute("""
            SELECT *
            FROM payment_history
            ORDER BY id DESC
        """).fetchall()

    finally:
        conn.close()

    return render_template(
        'payment_history.html',
        payments=payments
    )


# --------------------------------
# RUN APPLICATION
# --------------------------------

if __name__ == '__main__':
    app.run(debug=True)