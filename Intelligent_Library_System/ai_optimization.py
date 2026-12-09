

print("======================================")
print("       AI AND OPTIMIZATION")
print("======================================")

# 1. Cost Function
print("\n1. COST FUNCTION")

def cost(x, y):
    return (x - 5)**2 + (y - 3)**2

x = 2
y = 1

print("Initial Cost:", cost(x, y))

# 2. Partial Derivatives
print("\n2. PARTIAL DERIVATIVES")

dx = 2 * (x - 5)
dy = 2 * (y - 3)

print("Partial derivative with respect to x:", dx)
print("Partial derivative with respect to y:", dy)

# 3. Gradient
print("\n3. GRADIENT")
print("Gradient:", (dx, dy))

# 4. Hessian Matrix
print("\n4. HESSIAN MATRIX")

print("[ 2  0 ]")
print("[ 0  2 ]")

# 5. Convexity
print("\n5. CONVEXITY")
print("The cost function is convex.")

# 6. Lagrange Multipliers
print("\n6. LAGRANGE MULTIPLIERS")

print("Constraint: x + y = 8")
print("Optimal x = 5")
print("Optimal y = 3")
print("Lagrange multiplier = 0")

# 7. Gradient Descent
print("\n7. GRADIENT DESCENT")

learning_rates = [0.1, 0.5, 0.9]

for rate in learning_rates:
    x = 0
    y = 0

    for i in range(20):
        gx = 2 * (x - 5)
        gy = 2 * (y - 3)

        x = x - rate * gx
        y = y - rate * gy

    print("\nLearning Rate:", rate)
    print("Optimized x:", round(x, 3))
    print("Optimized y:", round(y, 3))
    print("Final Cost:", round(cost(x, y), 5))

print("\nAI and Optimization Module Completed!")