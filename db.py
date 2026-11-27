"""Conexão e schema do banco SQLite do Akinator de Jujutsu Kaisen."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "akinator.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS personagens (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nome       TEXT NOT NULL UNIQUE,
    mal_id     INTEGER,          -- id do personagem no MyAnimeList (vem da API)
    imagem_url TEXT              -- foto do personagem (vem da API)
);

CREATE TABLE IF NOT EXISTS perguntas (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    chave TEXT NOT NULL UNIQUE,  -- nome curto, ex: usa_fogo
    texto TEXT NOT NULL          -- a pergunta que o jogador vê
);

-- Uma linha por (personagem, pergunta): "o personagem X responderia Y à pergunta Z"
CREATE TABLE IF NOT EXISTS respostas (
    personagem_id INTEGER NOT NULL REFERENCES personagens(id) ON DELETE CASCADE,
    pergunta_id   INTEGER NOT NULL REFERENCES perguntas(id)   ON DELETE CASCADE,
    valor         REAL    NOT NULL CHECK (valor BETWEEN 0 AND 1),  -- 1 = sim, 0 = não, 0.5 = depende
    PRIMARY KEY (personagem_id, pergunta_id)
);
"""


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row            # acessar colunas por nome: linha["nome"]
    conn.execute("PRAGMA foreign_keys = ON")  # SQLite não liga chaves estrangeiras por padrão
    return conn


def criar_tabelas(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
