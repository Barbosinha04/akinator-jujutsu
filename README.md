# Akinator de Jujutsu Kaisen

Jogo no estilo Akinator que tenta adivinhar o personagem de **Jujutsu Kaisen** em que você está pensando, fazendo perguntas de sim ou não.

> 🚧 Em desenvolvimento. A camada de dados está pronta e o motor do jogo está sendo construído passo a passo.

## Tecnologias
- Python
- SQLite (`sqlite3`, da biblioteca padrão)
- API GraphQL da [AniList](https://anilist.co), para nomes e imagens dos personagens
- `requests`

## Como funciona
```
fetch_characters.py ──► data/jikan_characters.json ─┐
                                                    ├──► seed.py ──► akinator.db ──► jogo.py
data/perguntas.csv + data/personagens.csv ──────────┘
```

| Arquivo | O que faz |
|---|---|
| `data/perguntas.csv` | As perguntas do jogo |
| `data/personagens.csv` | A resposta de cada personagem a cada pergunta (1 = sim, 0 = não, 0.5 = depende) |
| `fetch_characters.py` | Baixa nomes e imagens dos personagens da API da AniList |
| `db.py` | Conexão e schema do banco SQLite |
| `seed.py` | Valida os CSVs e cria o banco do zero |
| `jogo.py` | Carrega os dados do banco (base do motor do jogo) |

### Banco de dados
- **personagens**: nome, id e imagem
- **perguntas**: chave curta (ex: `usa_fogo`) e texto
- **respostas**: liga personagem e pergunta (relação muitos para muitos)

## Como rodar
```bash
pip install -r requirements.txt
python fetch_characters.py   # opcional: baixa as imagens
python seed.py               # cria o akinator.db
python jogo.py
```

## Próximos passos
- [ ] Fazer perguntas ao jogador e filtrar os personagens
- [ ] Escolher a melhor pergunta a cada rodada
- [ ] Chutar o personagem quando tiver confiança suficiente
