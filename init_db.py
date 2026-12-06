"""
init_db.py

Script responsável por criar o arquivo de banco de dados SQLite (library.db)
e configurar o esquema inicial: as tabelas 'book', 'reader' e 'loan'.

Basta executar este script uma vez (ou sempre que quiser recriar o banco
do zero) antes de usar o main.py:

    python init_db.py
"""

import sqlite3

DB_NAME = "library.db"


def create_connection(db_name: str = DB_NAME) -> sqlite3.Connection:
    """Cria e retorna uma conexão com o banco de dados SQLite."""
    conn = sqlite3.connect(db_name)
    # Garante que as chaves estrangeiras sejam de fato validadas pelo SQLite
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    """Cria as tabelas book, reader e loan, caso ainda não existam."""
    cursor = conn.cursor()

    # Tabela de livros
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS book (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL
        );
        """
    )

    # Tabela de leitores
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS reader (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT
        );
        """
    )

    # Tabela de empréstimos (relaciona book e reader)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS loan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            reader_id INTEGER NOT NULL,
            loan_date TEXT NOT NULL,
            return_date TEXT,
            FOREIGN KEY (book_id) REFERENCES book (id),
            FOREIGN KEY (reader_id) REFERENCES reader (id)
        );
        """
    )

    conn.commit()


def main() -> None:
    conn = create_connection()
    try:
        create_tables(conn)
        print(f"Banco de dados '{DB_NAME}' inicializado com sucesso.")
        print("Tabelas criadas: book, reader, loan.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
