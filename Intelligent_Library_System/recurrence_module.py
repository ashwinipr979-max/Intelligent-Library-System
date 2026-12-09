

print("===================================")
print("       RECURRENCE RELATIONS")
print("===================================")

# 1. First Order Recurrence Relation
print("\n1. FIRST ORDER RECURRENCE")

books = 10
for week in range(1, 6):
    books = books + 2
    print("Week", week, ":", books, "books")

# 2. Second Order Recurrence Relation
print("\n2. SECOND ORDER RECURRENCE")

demand = [2, 3]

for week in range(2, 6):
    next_demand = demand[-1] + demand[-2]
    demand.append(next_demand)

for week, value in enumerate(demand, start=1):
    print("Week", week, ":", value)

# 3. Library Demand Prediction
print("\n3. LIBRARY BOOK DEMAND PREDICTION")

current_demand = 5

for month in range(1, 6):
    current_demand = current_demand + 3
    print("Month", month, ":", current_demand)

print("\nRecurrence Relations Module Completed!")