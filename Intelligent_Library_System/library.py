# INTELLIGENT LIBRARY MANAGEMENT SYSTEM
# Discrete Structures for Computing PBL

students = {
    101: {"name": "Rahul", "borrowed": []},
    102: {"name": "Priya", "borrowed": []},
    103: {"name": "Arun", "borrowed": []},
    104: {"name": "Sneha", "borrowed": []}
}

books = {
    "B01": {"name": "Python", "available": 3},
    "B02": {"name": "Java", "available": 2},
    "B03": {"name": "Mathematics", "available": 4},
    "B04": {"name": "Computer Networks", "available": 2}
}

reservations = []

MAX_BOOKS = 2


def display_students():
    print("\n--- STUDENT DETAILS ---")
    for sid, details in students.items():
        print(sid, details["name"],
              "Borrowed:", len(details["borrowed"]))


def display_books():
    print("\n--- BOOK DETAILS ---")
    for bid, details in books.items():
        print(bid, details["name"],
              "Available:", details["available"])


def issue_book():
    sid = int(input("Enter Student ID: "))
    bid = input("Enter Book ID: ").upper()

    # Logic-based eligibility
    if sid not in students:
        print("Student not found!")
        return

    if bid not in books:
        print("Book not found!")
        return

    eligible = len(students[sid]["borrowed"]) < MAX_BOOKS
    available = books[bid]["available"] > 0

    if eligible and available:
        students[sid]["borrowed"].append(bid)
        books[bid]["available"] -= 1
        print("Book issued successfully!")
    else:
        print("Book issue not allowed.")

        if not eligible:
            print("Student has reached borrowing limit.")

        if not available:
            print("Book is unavailable.")


def return_book():
    sid = int(input("Enter Student ID: "))
    bid = input("Enter Book ID: ").upper()

    if sid in students and bid in students[sid]["borrowed"]:
        students[sid]["borrowed"].remove(bid)
        books[bid]["available"] += 1
        print("Book returned successfully!")
    else:
        print("Invalid student ID or book record.")


def reserve_book():
    sid = int(input("Enter Student ID: "))
    bid = input("Enter Book ID: ").upper()

    if sid not in students or bid not in books:
        print("Invalid student ID or book ID.")
        return

    if books[bid]["available"] == 0:
        reservations.append((sid, bid))
        print("Book reserved successfully!")
    else:
        print("Book is available. You can issue it.")


def main():
    while True:
        print("\n================================")
        print(" INTELLIGENT LIBRARY SYSTEM")
        print("================================")
        print("1. View Students")
        print("2. View Books")
        print("3. Issue Book")
        print("4. Return Book")
        print("5. Reserve Book")
        print("6. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            display_students()
        elif choice == "2":
            display_books()
        elif choice == "3":
            issue_book()
        elif choice == "4":
            return_book()
        elif choice == "5":
            reserve_book()
        elif choice == "6":
            print("Thank you for using Library System!")
            break
        else:
            print("Invalid choice! Try again.")


main()