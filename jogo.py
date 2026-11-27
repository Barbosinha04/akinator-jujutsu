"""Akinator de Jujutsu Kaisen: pense em um personagem e o jogo tenta adivinhar.

Como funciona:
1. Todo personagem começa com a mesma probabilidade.
2. A cada rodada o jogo escolhe a pergunta que melhor divide os candidatos.
3. Cada resposta aumenta a chance de quem combina e diminui a de quem não combina.
4. Quando um personagem fica bem provável, o jogo chuta.
"""
import sys

from db import get_conn

sys.stdout.reconfigure(encoding="utf-8")  # acentos certos no terminal do Windows

# O que o jogador digita -> valor numérico (mesma escala do banco: 1 = sim, 0 = não)
RESPOSTAS = {
    "s": 1.0,     # sim
    "ps": 0.75,   # provavelmente sim
    "ns": 0.5,    # não sei
    "pn": 0.25,   # provavelmente não
    "n": 0.0,     # não
}

CONFIANCA_PARA_CHUTAR = 0.85  # chuta quando um personagem tem 85% de chance
MAX_PERGUNTAS = 20
PISO = 0.02  # nunca zera ninguém por uma resposta só (o jogador pode errar)


# ---------- dados ----------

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


# ---------- lógica do jogo ----------

def normalizar(prob: dict[str, float]) -> None:
    """Faz as probabilidades somarem 1."""
    total = sum(prob.values())
    if total == 0:
        return
    for nome in prob:
        prob[nome] /= total


def atualizar(prob: dict[str, float], personagens: dict, chave: str, resposta: float) -> None:
    """Quanto mais longe a resposta do jogador estiver do valor do personagem, menor a chance dele."""
    for nome in prob:
        distancia = abs(resposta - personagens[nome][chave])  # 0 = combina, 1 = oposto
        prob[nome] *= max(1 - distancia, PISO)
    normalizar(prob)


def melhor_pergunta(prob: dict[str, float], personagens: dict, chaves_livres: list[str]) -> str | None:
    """Escolhe a pergunta cuja chance de "sim" está mais perto de 50%.

    Uma pergunta que divide os candidatos ao meio elimina metade deles,
    seja a resposta sim ou não.
    """
    melhor, menor_desvio = None, 1.0
    for chave in chaves_livres:
        chance_sim = sum(p * personagens[nome][chave] for nome, p in prob.items())
        desvio = abs(chance_sim - 0.5)
        if desvio < menor_desvio:
            melhor, menor_desvio = chave, desvio
    # se todo mundo que sobrou responde igual, a pergunta não ajuda em nada
    if melhor is None or menor_desvio > 0.49:
        return None
    return melhor


def perguntar(texto: str, opcoes: dict) -> str:
    while True:
        resposta = input(texto).strip().lower()
        if resposta in opcoes:
            return resposta
        print(f"  Responda com: {', '.join(opcoes)}")


def chutar(prob: dict[str, float]) -> bool:
    """Chuta o personagem mais provável. Retorna True se acertou."""
    nome = max(prob, key=prob.get)
    print(f"\nAcho que é... {nome}! ({prob[nome]:.0%} de certeza)")
    acertou = perguntar("Acertei? (s/n): ", {"s": 1, "n": 0}) == "s"
    if not acertou:
        prob[nome] = 0  # descarta esse e continua
        normalizar(prob)
    return acertou


def jogar(perguntas: list, personagens: dict) -> None:
    texto_da = {p["chave"]: p["texto"] for p in perguntas}
    chaves_livres = list(texto_da)
    prob = {nome: 1.0 for nome in personagens}
    normalizar(prob)

    print("\nPense em um personagem de Jujutsu Kaisen...")
    print("Respostas: s = sim, n = não, ps = provavelmente sim, pn = provavelmente não, ns = não sei\n")

    rodada = 0
    while rodada < MAX_PERGUNTAS and any(p > 0 for p in prob.values()):
        if max(prob.values()) >= CONFIANCA_PARA_CHUTAR:
            if chutar(prob):
                print("Ganhei! 😎")
                return
            continue

        chave = melhor_pergunta(prob, personagens, chaves_livres)
        if chave is None:  # acabaram as perguntas úteis: hora de chutar
            if chutar(prob):
                print("Ganhei! 😎")
                return
            continue

        rodada += 1
        resposta = perguntar(f"{rodada}. {texto_da[chave]} ", RESPOSTAS)
        chaves_livres.remove(chave)
        atualizar(prob, personagens, chave, RESPOSTAS[resposta])

    print("\nVocê venceu! Não consegui adivinhar. 🏳️")


def main() -> None:
    conn = get_conn()
    perguntas = carregar_perguntas(conn)
    personagens = carregar_personagens(conn)

    while True:
        jogar(perguntas, personagens)
        if perguntar("\nJogar de novo? (s/n): ", {"s": 1, "n": 0}) == "n":
            print("Até a próxima!")
            break


if __name__ == "__main__":
    main()
