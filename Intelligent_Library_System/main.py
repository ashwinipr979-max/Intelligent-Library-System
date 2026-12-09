

import subprocess
import sys

def main():

    while True:
        print("\n==========================================")
        print("   INTELLIGENT LIBRARY MANAGEMENT SYSTEM")
        print("==========================================")

        print("1. Library Management System")
        print("2. Mathematical Logic")
        print("3. Counting and Combinatorics")
        print("4. Relations and Functions")
        print("5. Recurrence Relations")
        print("6. Graph Theory")
        print("7. AI and Optimization")
        print("8. Exit")

        choice = input("\nEnter your choice: ")

        programs = {
            "1": "library.py",
            "2": "logic_module.py",
            "3": "counting_module.py",
            "4": "relations_module.py",
            "5": "recurrence_module.py",
            "6": "graph_module.py",
            "7": "ai_optimization.py"
        }

        if choice in programs:
            print("\nOpening selected module...\n")
            subprocess.run([sys.executable, programs[choice]])

        elif choice == "8":
            print("\nThank you for using Intelligent Library System!")
            break

        else:
            print("\nInvalid choice! Please try again.")

if __name__ == "__main__":
    main()