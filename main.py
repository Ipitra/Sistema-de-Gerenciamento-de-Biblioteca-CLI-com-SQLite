"""
main.py

Ponto de entrada principal do sistema de gerenciamento de biblioteca.
Exibe um menu no console, captura a escolha do usuário e chama as
funções apropriadas do módulo database.py.

Antes de rodar este arquivo pela primeira vez, execute:
    python init_db.py
para criar o arquivo library.db e suas tabelas.

Depois, basta rodar:
    python main.py
"""

import database as db


MENU = """
=== Library Menu ===
1. Add Book
2. List All Books
3. Update Book
4. Delete Book
5. Add Reader
6. List All Readers
7. Update Reader
8. Delete Reader
9. Borrow Book
10. Return Book
11. List All Loans
12. Report: Books Borrowed by Reader
13. Report: Overdue Loans
0. Exit
"""


def read_int(prompt: str) -> int | None:
    """Lê um inteiro do usuário; retorna None se a entrada for inválida."""
    value = input(prompt).strip()
    try:
        return int(value)
    except ValueError:
        print(f"Error: '{value}' is not a valid number.")
        return None


# ---------------------------------------------------------------------------
# Ações do menu - Livros
# ---------------------------------------------------------------------------

def action_add_book() -> None:
    title = input("Enter title: ").strip()
    author = input("Enter author: ").strip()

    if not title or not author:
        print("Error: title and author cannot be empty.")
        return

    book_id = db.add_book(title, author)
    print(f"Success: Book '{title}' was added (id={book_id}).")


def action_list_books() -> None:
    books = db.get_all_books()
    if not books:
        print("No books registered yet.")
        return

    print("\n--- Books ---")
    for b in books:
        status = "ON LOAN" if db.is_book_on_loan(b["id"]) else "available"
        print(f"[{b['id']}] {b['title']} — {b['author']} ({status})")


def action_update_book() -> None:
    book_id = read_int("Enter book id to update: ")
    if book_id is None:
        return

    if db.get_book_by_id(book_id) is None:
        print(f"Error: no book found with id {book_id}.")
        return

    title = input("New title (leave blank to keep unchanged): ").strip()
    author = input("New author (leave blank to keep unchanged): ").strip()

    success = db.update_book(book_id, title or None, author or None)
    if success:
        print(f"Success: Book {book_id} was updated.")
    else:
        print(f"Error: could not update book {book_id}.")


def action_delete_book() -> None:
    book_id = read_int("Enter book id to delete: ")
    if book_id is None:
        return

    success, message = db.delete_book(book_id)
    print(("Success: " if success else "") + message)


# ---------------------------------------------------------------------------
# Ações do menu - Leitores
# ---------------------------------------------------------------------------

def action_add_reader() -> None:
    name = input("Enter reader name: ").strip()
    email = input("Enter reader email (optional): ").strip()

    if not name:
        print("Error: name cannot be empty.")
        return

    reader_id = db.add_reader(name, email)
    print(f"Success: Reader '{name}' was added (id={reader_id}).")


def action_list_readers() -> None:
    readers = db.get_all_readers()
    if not readers:
        print("No readers registered yet.")
        return

    print("\n--- Readers ---")
    for r in readers:
        email = f" <{r['email']}>" if r["email"] else ""
        print(f"[{r['id']}] {r['name']}{email}")


def action_update_reader() -> None:
    reader_id = read_int("Enter reader id to update: ")
    if reader_id is None:
        return

    if db.get_reader_by_id(reader_id) is None:
        print(f"Error: no reader found with id {reader_id}.")
        return

    name = input("New name (leave blank to keep unchanged): ").strip()
    email = input("New email (leave blank to keep unchanged): ").strip()

    success = db.update_reader(reader_id, name or None, email or None)
    if success:
        print(f"Success: Reader {reader_id} was updated.")
    else:
        print(f"Error: could not update reader {reader_id}.")


def action_delete_reader() -> None:
    reader_id = read_int("Enter reader id to delete: ")
    if reader_id is None:
        return

    success, message = db.delete_reader(reader_id)
    print(("Success: " if success else "") + message)


# ---------------------------------------------------------------------------
# Ações do menu - Empréstimos
# ---------------------------------------------------------------------------

def action_borrow_book() -> None:
    book_id = read_int("Enter book id: ")
    if book_id is None:
        return
    reader_id = read_int("Enter reader id: ")
    if reader_id is None:
        return

    success, message = db.borrow_book(book_id, reader_id)
    print(("Success: " if success else "") + message)


def action_return_book() -> None:
    book_id = read_int("Enter book id to return: ")
    if book_id is None:
        return

    success, message = db.return_book(book_id)
    print(("Success: " if success else "") + message)


def action_list_loans() -> None:
    loans = db.get_all_loans()
    if not loans:
        print("No loans registered yet.")
        return

    print("\n--- Loans ---")
    for loan in loans:
        status = loan["return_date"] if loan["return_date"] else "NOT RETURNED"
        print(
            f"[loan {loan['loan_id']}] '{loan['book_title']}' -> "
            f"{loan['reader_name']} | borrowed: {loan['loan_date']} | "
            f"returned: {status}"
        )


# ---------------------------------------------------------------------------
# Ações do menu - Relatórios
# ---------------------------------------------------------------------------

def action_report_books_by_reader() -> None:
    reader_id = read_int("Enter reader id: ")
    if reader_id is None:
        return

    reader = db.get_reader_by_id(reader_id)
    if reader is None:
        print(f"Error: no reader found with id {reader_id}.")
        return

    books = db.get_books_borrowed_by_reader(reader_id)
    if not books:
        print(f"{reader['name']} currently has no books borrowed.")
        return

    print(f"\n--- Books currently borrowed by {reader['name']} ---")
    for b in books:
        print(f"[{b['book_id']}] {b['book_title']} — {b['book_author']} (since {b['loan_date']})")


def action_report_overdue() -> None:
    overdue = db.get_overdue_loans()
    if not overdue:
        print("No overdue loans. Everything is on time.")
        return

    print(f"\n--- Overdue Loans (more than {db.OVERDUE_DAYS} days) ---")
    for loan in overdue:
        print(
            f"[loan {loan['loan_id']}] '{loan['book_title']}' borrowed by "
            f"{loan['reader_name']} (id={loan['reader_id']}) since {loan['loan_date']}"
        )


# ---------------------------------------------------------------------------
# Loop principal
# ---------------------------------------------------------------------------

ACTIONS = {
    "1": action_add_book,
    "2": action_list_books,
    "3": action_update_book,
    "4": action_delete_book,
    "5": action_add_reader,
    "6": action_list_readers,
    "7": action_update_reader,
    "8": action_delete_reader,
    "9": action_borrow_book,
    "10": action_return_book,
    "11": action_list_loans,
    "12": action_report_books_by_reader,
    "13": action_report_overdue,
}


def main() -> None:
    print("Welcome to the Library Management System.")

    while True:
        print(MENU)
        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        action = ACTIONS.get(choice)
        if action is None:
            print("Invalid option. Please choose a number from the menu.")
            continue

        try:
            action()
        except Exception as exc:  # protege o loop contra erros inesperados
            print(f"Unexpected error: {exc}")


if __name__ == "__main__":
    main()
