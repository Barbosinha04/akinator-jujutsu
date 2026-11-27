"""Passo 1 do jogo: ler o banco e mostrar os dados."""
import sys

from db import get_conn

sys.stdout.reconfigure(encoding="utf-8")  # acentos certos no terminal do Windows


def carregar_perguntas(conn) -> list:
    return conn.execute("SELECT id, chave, texto FROM perguntas ORDER BY id").fetchall()


def carregar_personagens(conn) -> dict[str, dict[str, float]]:
    """Retorna {nome: {chave_pergunta: valor}}."""
    linhas = conn.execute("""
        SELECT pe.nome, pg.chave, r.valor
        FROM respostas r
        JOIN personagens pe ON pe.id = r.personagem_id
        JOIN perguntas   pg ON pg.id = r.pergunta_id
    """).fetchall()

    personagens = {}
    for linha in linhas:
        personagens.setdefault(linha["nome"], {})[linha["chave"]] = linha["valor"]
    return personagens


def main() -> None:
    conn = get_conn()
    perguntas = carregar_perguntas(conn)
    personagens = carregar_personagens(conn)

    print(f"{len(perguntas)} perguntas:")
    for p in perguntas:
        print(f"  - {p['chave']}: {p['texto']}")

    print(f"\n{len(personagens)} personagens:")
    for nome, respostas in personagens.items():
        print(f"  - {nome}: {respostas}")


if __name__ == "__main__":
    main()
