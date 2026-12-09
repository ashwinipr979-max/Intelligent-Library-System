

print("===================================")
print("     RELATIONS AND FUNCTIONS")
print("===================================")

# 1. Cartesian Product
students = ["Rahul", "Priya", "Arun"]
books = ["Python", "Java"]

print("\n1. CARTESIAN PRODUCT")
for student in students:
    for book in books:
        print("(", student, ",", book, ")")

# 2. Relation
print("\n2. RELATION")
relation = [("Rahul", "Python"), ("Priya", "Java")]
print("Student-Book Relation:", relation)

# 3. One-to-One Function
print("\n3. ONE-TO-ONE FUNCTION")
roll_numbers = {101: "Rahul", 102: "Priya", 103: "Arun"}
print(roll_numbers)

# 4. Onto Function
print("\n4. ONTO FUNCTION")
print("Every book category has a student assigned.")

# 5. Pigeonhole Principle
print("\n5. PIGEONHOLE PRINCIPLE")
students_count = 5
books_count = 4
if students_count > books_count:
    print("At least two students must share a book category.")

# 6. Directed Graph
print("\n6. DIRECTED GRAPH")
graph = {
    "Rahul": ["Python"],
    "Priya": ["Java"],
    "Arun": ["Python"]
}

for student, assigned_books in graph.items():
    for book in assigned_books:
        print(student, "---->", book)

print("\nRelations and Functions Module Completed!")