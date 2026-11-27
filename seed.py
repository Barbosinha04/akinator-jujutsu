"""Cria o banco akinator.db a partir dos CSVs (+ enriquece com dados da API, se houver).

Fonte da verdade: data/perguntas.csv e data/personagens.csv.
O banco é sempre recriado do zero, então pode rodar quantas vezes quiser.
"""
import csv
import json
import re
from pathlib import Path

from db import DB_PATH, criar_tabelas, get_conn

DATA = Path(__file__).parent / "data"


def ler_csv(nome_arquivo: str) -> list[dict]:
    with open(DATA / nome_arquivo, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def tokens_do_nome(nome: str) -> set[str]:
    """'Itadori, Yuuji' e 'Yuji Itadori' viram o mesmo conjunto: {'itadori', 'yuji'}."""
    nome = re.sub(r"[^a-z ]", "", nome.lower().replace(",", " "))
    # a API usa romanização longa (Yuuji, Gojou, Touji); o CSV usa a curta (Yuji, Gojo, Toji)
    nome = nome.replace("uu", "u").replace("ou", "o").replace("oo", "o")
    return set(nome.split())


def carregar_jikan() -> list[dict]:
    caminho = DATA / "jikan_characters.json"
    if not caminho.exists():
        return []
    return json.loads(caminho.read_text(encoding="utf-8"))


def achar_na_api(nome: str, api: list[dict]) -> dict | None:
    """Acha o personagem da API cujo nome contém todas as palavras do nome do CSV."""
    meus = tokens_do_nome(nome)
    candidatos = [p for p in api if meus <= tokens_do_nome(p.get("nome") or p.get("name", ""))]
    if not candidatos:
        return None
    # se mais de um servir, fica com o de nome mais "enxuto"
    return min(candidatos, key=lambda p: len(tokens_do_nome(p.get("nome") or p.get("name", ""))))


def main() -> None:
    perguntas = ler_csv("perguntas.csv")
    personagens = ler_csv("personagens.csv")
    api = carregar_jikan()

    # validação: as colunas do personagens.csv precisam bater com as perguntas
    chaves = [p["chave"] for p in perguntas]
    colunas = [c for c in personagens[0].keys() if c != "nome"]
    assert set(chaves) == set(colunas), (
        f"Perguntas e colunas não batem. Só em perguntas.csv: {set(chaves) - set(colunas)}; "
        f"só em personagens.csv: {set(colunas) - set(chaves)}"
    )

    DB_PATH.unlink(missing_ok=True)  # recria do zero
    conn = get_conn()
    criar_tabelas(conn)

    with conn:  # uma transação: ou grava tudo, ou nada
        id_pergunta = {}
        for p in perguntas:
            cur = conn.execute(
                "INSERT INTO perguntas (chave, texto) VALUES (?, ?)", (p["chave"], p["texto"])
            )
            id_pergunta[p["chave"]] = cur.lastrowid

        sem_api = []
        for linha in personagens:
            nome = linha["nome"]
            dados_api = achar_na_api(nome, api) if api else None
            if api and not dados_api:
                sem_api.append(nome)
            cur = conn.execute(
                "INSERT INTO personagens (nome, mal_id, imagem_url) VALUES (?, ?, ?)",
                (
                    nome,
                    dados_api.get("mal_id") if dados_api else None,
                    (dados_api.get("imagem_url") or dados_api.get("image_url") or dados_api.get("imagem")) if dados_api else None,
                ),
            )
            personagem_id = cur.lastrowid
            for chave in chaves:
                valor = float(linha[chave])
                assert 0 <= valor <= 1, f"Valor inválido em {nome}/{chave}: {valor}"
                conn.execute(
                    "INSERT INTO respostas (personagem_id, pergunta_id, valor) VALUES (?, ?, ?)",
                    (personagem_id, id_pergunta[chave], valor),
                )

    # --- relatório ---
    n_pers = conn.execute("SELECT COUNT(*) FROM personagens").fetchone()[0]
    n_perg = conn.execute("SELECT COUNT(*) FROM perguntas").fetchone()[0]
    n_resp = conn.execute("SELECT COUNT(*) FROM respostas").fetchone()[0]
    print(f"Banco criado: {n_pers} personagens, {n_perg} perguntas, {n_resp} respostas")

    if not api:
        print("Sem data/jikan_characters.json: imagens/mal_id ficaram vazios (rode fetch_characters.py).")
    elif sem_api:
        print(f"Não achei na API: {', '.join(sem_api)}")

    # personagens com respostas idênticas nunca poderiam ser diferenciados pelo jogo
    assinaturas: dict[tuple, list[str]] = {}
    for linha in personagens:
        assinatura = tuple(float(linha[c]) for c in chaves)
        assinaturas.setdefault(assinatura, []).append(linha["nome"])
    for grupo in assinaturas.values():
        if len(grupo) > 1:
            print(f"ATENÇÃO: indistinguíveis pelas perguntas atuais: {', '.join(grupo)}")


if __name__ == "__main__":
    main()