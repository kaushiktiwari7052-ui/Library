import json
import os
from datetime import datetime, timedelta

DATA_FILE = "library_data.json"
LOAN_PERIOD_DAYS = 14
FINE_PER_DAY = 2  # currency units per day overdue



# Data persistence

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"books": {}, "members": {}, "next_book_id": 1, "next_member_id": 1}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)



# Book operations

def add_book(data):
    title = input("Enter book title: ").strip()
    author = input("Enter author name: ").strip()
    try:
        copies = int(input("Enter number of copies: ").strip())
    except ValueError:
        print("Invalid number. Defaulting to 1 copy.")
        copies = 1

    book_id = str(data["next_book_id"])
    data["books"][book_id] = {
        "title": title,
        "author": author,
        "total_copies": copies,
        "available_copies": copies,
    }
    data["next_book_id"] += 1
    save_data(data)
    print(f"Book added successfully with ID {book_id}.")


def remove_book(data):
    book_id = input("Enter book ID to remove: ").strip()
    if book_id in data["books"]:
        del data["books"][book_id]
        save_data(data)
        print("Book removed successfully.")
    else:
        print("Book ID not found.")


def search_book(data):
    keyword = input("Enter title or author to search: ").strip().lower()
    results = [
        (bid, b) for bid, b in data["books"].items()
        if keyword in b["title"].lower() or keyword in b["author"].lower()
    ]
    if not results:
        print("No matching books found.")
        return
    print(f"\n{'ID':<5}{'Title':<30}{'Author':<20}{'Available':<10}")
    print("-" * 65)
    for bid, b in results:
        print(f"{bid:<5}{b['title']:<30}{b['author']:<20}{b['available_copies']:<10}")


def display_books(data):
    if not data["books"]:
        print("No books in the library.")
        return
    print(f"\n{'ID':<5}{'Title':<30}{'Author':<20}{'Available':<10}{'Total':<6}")
    print("-" * 75)
    for bid, b in data["books"].items():
        print(f"{bid:<5}{b['title']:<30}{b['author']:<20}"
              f"{b['available_copies']:<10}{b['total_copies']:<6}")



# Member operations

def add_member(data):
    name = input("Enter member name: ").strip()
    email = input("Enter member email: ").strip()

    member_id = str(data["next_member_id"])
    data["members"][member_id] = {
        "name": name,
        "email": email,
        "borrowed_books": {},  # book_id -> issue_date (ISO string)
    }
    data["next_member_id"] += 1
    save_data(data)
    print(f"Member registered successfully with ID {member_id}.")


def display_members(data):
    if not data["members"]:
        print("No members registered.")
        return
    print(f"\n{'ID':<5}{'Name':<20}{'Email':<25}{'Books Borrowed':<15}")
    print("-" * 65)
    for mid, m in data["members"].items():
        print(f"{mid:<5}{m['name']:<20}{m['email']:<25}{len(m['borrowed_books']):<15}")



# Issue / return operations

def issue_book(data):
    member_id = input("Enter member ID: ").strip()
    book_id = input("Enter book ID: ").strip()

    if member_id not in data["members"]:
        print("Member not found.")
        return
    if book_id not in data["books"]:
        print("Book not found.")
        return

    book = data["books"][book_id]
    member = data["members"][member_id]

    if book["available_copies"] <= 0:
        print("No copies available for this book right now.")
        return
    if book_id in member["borrowed_books"]:
        print("This member has already borrowed this book.")
        return

    book["available_copies"] -= 1
    member["borrowed_books"][book_id] = datetime.now().isoformat()
    save_data(data)
    due_date = datetime.now() + timedelta(days=LOAN_PERIOD_DAYS)
    print(f"Book issued successfully. Due date: {due_date.strftime('%Y-%m-%d')}")


def return_book(data):
    member_id = input("Enter member ID: ").strip()
    book_id = input("Enter book ID: ").strip()

    if member_id not in data["members"]:
        print("Member not found.")
        return
    member = data["members"][member_id]

    if book_id not in member["borrowed_books"]:
        print("This member has not borrowed this book.")
        return

    issue_date = datetime.fromisoformat(member["borrowed_books"][book_id])
    days_kept = (datetime.now() - issue_date).days
    fine = max(0, days_kept - LOAN_PERIOD_DAYS) * FINE_PER_DAY

    del member["borrowed_books"][book_id]
    data["books"][book_id]["available_copies"] += 1
    save_data(data)

    print("Book returned successfully.")
    if fine > 0:
        print(f"Book was overdue by {days_kept - LOAN_PERIOD_DAYS} day(s). Fine: {fine}")
    else:
        print("Returned on time. No fine.")



# Menu

def print_menu():
    print("\n===== LIBRARY MANAGEMENT SYSTEM =====")
    print("1. Add Book")
    print("2. Remove Book")
    print("3. Search Book")
    print("4. Display All Books")
    print("5. Register Member")
    print("6. Display All Members")
    print("7. Issue Book")
    print("8. Return Book")
    print("9. Exit")


def main():
    data = load_data()

    actions = {
        "1": add_book,
        "2": remove_book,
        "3": search_book,
        "4": display_books,
        "5": add_member,
        "6": display_members,
        "7": issue_book,
        "8": return_book,
    }

    while True:
        print_menu()
        choice = input("Enter your choice (1-9): ").strip()

        if choice == "9":
            print("Exiting Library Management System. Goodbye!")
            break
        elif choice in actions:
            actions[choice](data)
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()