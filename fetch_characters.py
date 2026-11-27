"""Baixa os personagens de Jujutsu Kaisen da AniList GraphQL API
e salva em data/jikan_characters.json.

A API dá: nome, imagem e id. Ela NÃO dá "usa fogo?" ou "é aluno?" -- essas respostas
ficam no data/personagens.csv, que a gente preenche à mão.
"""
import json
import time
from pathlib import Path

import requests

# IDs do anime no MyAnimeList (usados via campo idMal na AniList)
ANIME_IDS = {"Temporada 1": 40748, "Temporada 2": 51009}
SAIDA = Path(__file__).parent / "data" / "jikan_characters.json"
ANILIST_URL = "https://graphql.anilist.co"

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AkinatorApp/1.0",
}


def buscar_personagens(anime_id: int) -> list[dict]:
    query = """
    query ($mal_id: Int) {
      Media(idMal: $mal_id, type: ANIME) {
        characters(sort: [ROLE, FAVOURITES_DESC], perPage: 50) {
          edges {
            role
            node {
              id
              name {
                full
              }
              image {
                large
              }
            }
          }
        }
      }
    }
    """
    resp = requests.post(
        ANILIST_URL,
        json={"query": query, "variables": {"mal_id": int(anime_id)}},
        headers=HEADERS,
        timeout=30,
    )
    resp.raise_for_status()

    media = resp.json().get("data", {}).get("Media")
    if not media:
        return []

    resultado = []
    for edge in media["characters"]["edges"]:
        node = edge["node"]
        img = node["image"]["large"]
        resultado.append({
            "mal_id": node["id"],
            "name": node["name"]["full"],
            "image_url": img,
            "imagem": img,
            "role": edge["role"].capitalize(),
        })
    return resultado


def main() -> None:
    por_id: dict[int, dict] = {}
    for rotulo, anime_id in ANIME_IDS.items():
        print(f"Buscando {rotulo} (anime {anime_id})...")
        for p in buscar_personagens(anime_id):
            por_id[p["mal_id"]] = p
        time.sleep(1)

    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(
        json.dumps(list(por_id.values()), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"{len(por_id)} personagens salvos em {SAIDA}")


if __name__ == "__main__":
    main()