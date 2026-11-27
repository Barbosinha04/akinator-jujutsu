# Akinator de Jujutsu Kaisen

Jogo no estilo Akinator que tenta adivinhar o personagem de **Jujutsu Kaisen** em que você está pensando, fazendo perguntas de sim ou não.

## Como jogar
```
python seed.py
python jogo.py
```
Pense em um personagem e responda: `s` (sim), `n` (não), `ps` (provavelmente sim), `pn` (provavelmente não) ou `ns` (não sei).

## O algoritmo
1. Todo personagem começa com a mesma probabilidade.
2. A cada rodada, o jogo escolhe a pergunta cuja chance de "sim" está mais perto de 50%, ou seja, a que divide melhor os candidatos.
3. Cada resposta multiplica a chance de cada personagem por `1 - |resposta - valor do personagem|`. Quem combina mantém a chance e quem não combina perde. Um piso mínimo evita que um erro do jogador elimine o personagem certo.
4. Quando um personagem passa de 85% de chance, o jogo chuta. Se errar, descarta esse personagem e continua.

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
| `jogo.py` | O jogo: faz as perguntas, calcula as probabilidades e chuta o personagem |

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
- [ ] Aprender personagens novos quando o jogo errar
- [ ] Mostrar a foto do personagem no chute
- [ ] Interface web
