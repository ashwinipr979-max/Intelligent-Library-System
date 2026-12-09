

import math

print("===================================")
print("  COUNTING AND COMBINATORICS")
print("===================================")

# 1. Addition Rule
print("\n1. ADDITION RULE")
python_books = 5
java_books = 3
total = python_books + java_books
print("Total books:", total)

# 2. Multiplication Rule
print("\n2. MULTIPLICATION RULE")
students = 4
books = 3
ways = students * books
print("Possible student-book combinations:", ways)

# 3. Permutation
print("\n3. PERMUTATION")
n = 5
r = 2
permutation = math.factorial(n) // math.factorial(n-r)
print("5P2 =", permutation)

# 4. Combination
print("\n4. COMBINATION")
combination = math.comb(5, 2)
print("5C2 =", combination)

# 5. Binomial Theorem
print("\n5. BINOMIAL THEOREM")
print("(x + y)^2 = x^2 + 2xy + y^2")

# 6. Combinations with Repetition
print("\n6. COMBINATIONS WITH REPETITION")
n = 3
r = 2
ways = math.comb(n+r-1, r)
print("Ways to select 2 books from 3 types:", ways)

print("\nCounting Module Completed!")