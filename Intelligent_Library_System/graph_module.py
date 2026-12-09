

print("===================================")
print("          GRAPH THEORY")
print("===================================")

# 1. Create a Library Graph
graph = {
    "Python": ["Java", "C"],
    "Java": ["Python", "Mathematics"],
    "C": ["Python"],
    "Mathematics": ["Java"]
}

# 2. Display Graph
print("\n1. LIBRARY BOOK GRAPH")

for book, connections in graph.items():
    print(book, "---->", connections)

# 3. Degree of Each Vertex
print("\n2. DEGREE OF VERTICES")

for book, connections in graph.items():
    print(book, "Degree:", len(connections))

# 4. Find a Path
print("\n3. PATH BETWEEN BOOKS")

start = "Python"
end = "Mathematics"

visited = set()

def find_path(current, target, path):
    if current == target:
        return path

    visited.add(current)

    for neighbour in graph[current]:
        if neighbour not in visited:
            result = find_path(neighbour, target, path + [neighbour])
            if result:
                return result

    return None

path = find_path(start, end, [start])

if path:
    print("Path:", " -> ".join(path))
else:
    print("No path found")

# 5. Connected Graph
print("\n4. CONNECTIVITY")

# Check connectivity
def check_connectivity(start):
    seen = set()
    stack = [start]

    while stack:
        node = stack.pop()

        if node not in seen:
            seen.add(node)
            stack.extend(graph[node])

    return len(seen) == len(graph)

if check_connectivity("Python"):
    print("All books are connected.")
else:
    print("Some books are not connected.")

print("\nGraph Theory Module Completed!")