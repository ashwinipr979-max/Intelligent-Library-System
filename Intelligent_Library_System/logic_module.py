

print("================================")
print("       MATHEMATICAL LOGIC")
print("================================")

# Logical Propositions
print("\nE = Student is Eligible")
print("A = Book is Available")
print("I = Book can be Issued")

# Truth Table
print("\nTRUTH TABLE")
print("-----------------------------")
print("E       A       E AND A")

values = [True, False]

for E in values:
    for A in values:
        I = E and A
        print(E, " ", A, " ", I)

# Student Eligibility
print("\nBOOK ISSUE DECISION")

borrowed = int(input("Enter number of books borrowed: "))
available = int(input("Enter available copies: "))

E = borrowed < 2
A = available > 0

I = E and A

print("\nStudent Eligible:", E)
print("Book Available:", A)
print("Book Issue Allowed:", I)

if I:
    print("Book can be issued!")
else:
    print("Book cannot be issued!")

print("\nLogic Module Completed!")