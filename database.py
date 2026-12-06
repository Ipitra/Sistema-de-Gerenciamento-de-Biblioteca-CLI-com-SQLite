"""
database.py

Módulo responsável por toda a interação com o banco de dados SQLite
(library.db). Contém as operações CRUD para livros e leitores, a lógica
de empréstimo/devolução de livros e as funções de relatório.

Nenhuma função aqui imprime nada na tela — elas retornam dados (tuplas,
listas de dicionários, ou tuplas de status) para que main.py decida como
apresentar as informações ao usuário.
"""

import sqlite3
from datetime import datetime, timedelta

DB_NAME = "library.db"
OVERDUE_DAYS = 30  # limite, em dias, para considerar um empréstimo atrasado


def get_connection() -> sqlite3.Connection:
    """Abre uma conexão com o banco de dados, com chaves estrangeiras ativas
    e linhas retornadas como sqlite3.Row (permite acesso por nome de coluna)."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------------------------------------------------------------------
# CRUD - Livros (book)
# ---------------------------------------------------------------------------

def add_book(title: str, author: str) -> int:
    """Insere um novo livro e retorna o id gerado."""
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO book (title, author) VALUES (?, ?);",
            (title, author),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_all_books() -> list[dict]:
    """Retorna todos os livros cadastrados."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT id, title, author FROM book ORDER BY id;").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_book_by_id(book_id: int) -> dict | None:
    """Retorna um único livro pelo id, ou None se não existir."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, title, author FROM book WHERE id = ?;", (book_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_book(book_id: int, title: str | None = None, author: str | None = None) -> bool:
    """Atualiza título e/ou autor de um livro existente.
    Retorna True se algum registro foi alterado, False caso contrário."""
    existing = get_book_by_id(book_id)
    if existing is None:
        return False

    new_title = title if title else existing["title"]
    new_author = author if author else existing["author"]

    conn = get_connection()
    try:
        cursor = conn.execute(
            "UPDATE book SET title = ?, author = ? WHERE id = ?;",
            (new_title, new_author, book_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def delete_book(book_id: int) -> tuple[bool, str]:
    """Remove um livro pelo id.

    Retorna (sucesso, mensagem). A exclusão falha se o livro não existir
    ou se houver registros de empréstimo associados a ele.
    """
    conn = get_connection()
    try:
        cursor = conn.execute("DELETE FROM book WHERE id = ?;", (book_id,))
        conn.commit()
        if cursor.rowcount > 0:
            return True, "Book deleted successfully."
        return False, f"Error: no book found with id {book_id}."
    except sqlite3.IntegrityError:
        return False, (
            "Error: this book cannot be deleted because it has loan "
            "records associated with it."
        )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# CRUD - Leitores (reader)
# ---------------------------------------------------------------------------

def add_reader(name: str, email: str = "") -> int:
    """Insere um novo leitor e retorna o id gerado."""
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO reader (name, email) VALUES (?, ?);",
            (name, email),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_all_readers() -> list[dict]:
    """Retorna todos os leitores cadastrados."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT id, name, email FROM reader ORDER BY id;").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_reader_by_id(reader_id: int) -> dict | None:
    """Retorna um único leitor pelo id, ou None se não existir."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, name, email FROM reader WHERE id = ?;", (reader_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_reader(reader_id: int, name: str | None = None, email: str | None = None) -> bool:
    """Atualiza nome e/ou email de um leitor existente."""
    existing = get_reader_by_id(reader_id)
    if existing is None:
        return False

    new_name = name if name else existing["name"]
    new_email = email if email is not None else existing["email"]

    conn = get_connection()
    try:
        cursor = conn.execute(
            "UPDATE reader SET name = ?, email = ? WHERE id = ?;",
            (new_name, new_email, reader_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def delete_reader(reader_id: int) -> tuple[bool, str]:
    """Remove um leitor pelo id.

    Retorna (sucesso, mensagem). A exclusão falha se o leitor não existir
    ou se houver registros de empréstimo associados a ele.
    """
    conn = get_connection()
    try:
        cursor = conn.execute("DELETE FROM reader WHERE id = ?;", (reader_id,))
        conn.commit()
        if cursor.rowcount > 0:
            return True, "Reader deleted successfully."
        return False, f"Error: no reader found with id {reader_id}."
    except sqlite3.IntegrityError:
        return False, (
            "Error: this reader cannot be deleted because they have loan "
            "records associated with them."
        )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Empréstimos (loan)
# ---------------------------------------------------------------------------

def is_book_on_loan(book_id: int) -> bool:
    """Verifica se existe um empréstimo em aberto (return_date IS NULL)
    para o livro informado."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id FROM loan WHERE book_id = ? AND return_date IS NULL;",
            (book_id,),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def borrow_book(book_id: int, reader_id: int) -> tuple[bool, str]:
    """
    Registra o empréstimo de um livro para um leitor.

    Regras:
      - O livro precisa existir.
      - O leitor precisa existir.
      - O livro não pode já estar emprestado (loan em aberto, ou seja,
        return_date IS NULL).

    Retorna uma tupla (sucesso: bool, mensagem: str).
    """
    if get_book_by_id(book_id) is None:
        return False, f"Erro: livro com id {book_id} não encontrado."

    if get_reader_by_id(reader_id) is None:
        return False, f"Erro: leitor com id {reader_id} não encontrado."

    if is_book_on_loan(book_id):
        return False, "Indisponível: este livro já está emprestado no momento."

    loan_date = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO loan (book_id, reader_id, loan_date, return_date)
            VALUES (?, ?, ?, NULL);
            """,
            (book_id, reader_id, loan_date),
        )
        conn.commit()
        return True, "Empréstimo registrado com sucesso."
    finally:
        conn.close()


def return_book(book_id: int) -> tuple[bool, str]:
    """
    Marca como devolvido o empréstimo em aberto de um livro (define
    return_date para a data atual).

    Retorna uma tupla (sucesso: bool, mensagem: str).
    """
    conn = get_connection()
    try:
        loan_row = conn.execute(
            "SELECT id FROM loan WHERE book_id = ? AND return_date IS NULL;",
            (book_id,),
        ).fetchone()

        if loan_row is None:
            return False, "Erro: não há empréstimo em aberto para este livro."

        return_date = datetime.now().strftime("%Y-%m-%d")
        conn.execute(
            "UPDATE loan SET return_date = ? WHERE id = ?;",
            (return_date, loan_row["id"]),
        )
        conn.commit()
        return True, "Livro marcado como devolvido com sucesso."
    finally:
        conn.close()


def get_all_loans() -> list[dict]:
    """Retorna todos os empréstimos, com informações de livro e leitor,
    útil para listagens gerais."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                loan.id AS loan_id,
                book.id AS book_id,
                book.title AS book_title,
                book.author AS book_author,
                reader.id AS reader_id,
                reader.name AS reader_name,
                loan.loan_date AS loan_date,
                loan.return_date AS return_date
            FROM loan
            JOIN book ON loan.book_id = book.id
            JOIN reader ON loan.reader_id = reader.id
            ORDER BY loan.id;
            """
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Relatórios
# ---------------------------------------------------------------------------

def get_books_borrowed_by_reader(reader_id: int) -> list[dict]:
    """
    Retorna todos os livros atualmente emprestados (empréstimo em aberto,
    return_date IS NULL) por um leitor específico.
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                book.id AS book_id,
                book.title AS book_title,
                book.author AS book_author,
                loan.loan_date AS loan_date
            FROM loan
            JOIN book ON loan.book_id = book.id
            WHERE loan.reader_id = ? AND loan.return_date IS NULL
            ORDER BY loan.loan_date;
            """,
            (reader_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_overdue_loans(overdue_days: int = OVERDUE_DAYS) -> list[dict]:
    """
    Retorna todos os empréstimos em atraso: aqueles com return_date IS NULL
    e cuja loan_date seja anterior a (hoje - overdue_days).
    """
    threshold_date = (datetime.now() - timedelta(days=overdue_days)).strftime("%Y-%m-%d")

    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                loan.id AS loan_id,
                book.id AS book_id,
                book.title AS book_title,
                reader.id AS reader_id,
                reader.name AS reader_name,
                loan.loan_date AS loan_date
            FROM loan
            JOIN book ON loan.book_id = book.id
            JOIN reader ON loan.reader_id = reader.id
            WHERE loan.return_date IS NULL AND loan.loan_date < ?
            ORDER BY loan.loan_date;
            """,
            (threshold_date,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
