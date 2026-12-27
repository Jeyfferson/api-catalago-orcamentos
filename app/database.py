import sqlite3
from pathlib import Path
from app.config import DB_PATH


def get_connection() -> sqlite3.Connection:
    caminho = Path(DB_PATH)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(caminho)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS servicos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria TEXT NOT NULL,
                preco_base REAL NOT NULL CHECK (preco_base >= 0),
                ativo INTEGER NOT NULL DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orcamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                servico_id INTEGER NOT NULL,
                cliente_nome TEXT NOT NULL,
                cliente_contato TEXT NOT NULL,
                quantidade INTEGER NOT NULL CHECK (quantidade > 0),
                observacoes TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pendente',
                criado_em TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (servico_id) REFERENCES servicos (id)
            )
        """)
        conn.commit()