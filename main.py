
import os
import re
import json
import random
import unicodedata
import urllib.request
import urllib.error
from flask import Flask, request

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
WEBHOOK_SECRET = os.environ.get(
    "WEBHOOK_SECRET", "desafio-das-palavras-webhook"
)
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")

API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/"

# Cada tema tem uma dica geral e uma lista de respostas.
TEMAS = [
    {
        "nome": "Músicas do Justin Bieber",
        "dica": "Músicas do Justin Bieber",
        "respostas": [
            "Sorry",
            "Baby",
            "Love Yourself",
            "Ghost",
            "Peaches",
            "Yummy",
            "What Do You Mean",
            "Never Say Never",
            "Company",
            "Intentions",
        ],
    },
    {
        "nome": "Músicas do Zayn Malik",
        "dica": "Músicas do Zayn Malik",
        "respostas": [
            "Pillowtalk",
            "Dusk Till Dawn",
            "I Dont Wanna Live Forever",
            "Let Me",
            "Sour Diesel",
            "Better",
            "Vibez",
            "Like I Would",
        ],
    },
    {
        "nome": "Músicas da Lady Gaga",
        "dica": "Músicas da Lady Gaga",
        "respostas": [
            "Poker Face",
            "Bad Romance",
            "Just Dance",
            "Alejandro",
            "Paparazzi",
            "Telephone",
            "Born This Way",
            "Shallow",
            "Judas",
        ],
    },
    {
        "nome": "Músicas da Lana Del Rey",
        "dica": "Músicas da Lana Del Rey",
        "respostas": [
            "Summertime Sadness",
            "Young and Beautiful",
            "Born to Die",
            "Video Games",
            "Blue Jeans",
            "West Coast",
            "Love",
            "Brooklyn Baby",
        ],
    },
    {
        "nome": "Séries da Netflix",
        "dica": "Séries da Netflix",
        "respostas": [
            "Stranger Things",
            "Dark",
            "Round 6",
            "La Casa de Papel",
            "Bridgerton",
            "You",
            "Wandinha",
            "Elite",
            "The Witcher",
            "Lupin",
        ],
    },
    {
        "nome": "Séries famosas de 2016",
        "dica": "Séries famosas de 2016",
        "respostas": [
            "Stranger Things",
            "Westworld",
            "The Crown",
            "This Is Us",
            "Lucifer",
            "The Good Place",
            "Atlanta",
            "Billions",
        ],
    },
    {
        "nome": "Filmes famosos",
        "dica": "Filmes famosos",
        "respostas": [
            "Titanic",
            "Avatar",
            "Interestelar",
            "Coringa",
            "A Origem",
            "Harry Potter",
            "Vingadores",
            "Barbie",
            "Frozen",
            "Crepúsculo",
        ],
    },
    {
        "nome": "Animais",
        "dica": "Animais conhecidos",
        "respostas": [
            "Girafa",
            "Elefante",
            "Canguru",
            "Pinguim",
            "Golfinho",
            "Tartaruga",
            "Leopardo",
            "Flamingo",
        ],
    },
    {
        "nome": "Comidas",
        "dica": "Comidas populares",
        "respostas": [
            "Lasanha",
            "Strogonoff",
            "Escondidinho",
            "Panqueca",
            "Feijoada",
            "Brigadeiro",
            "Coxinha",
            "Churrasco",
        ],
    },
    {
        "nome": "Profissões",
        "dica": "Profissões conhecidas",
        "respostas": [
            "Arquiteto",
            "Veterinário",
            "Enfermeiro",
            "Bombeiro",
            "Jornalista",
            "Advogado",
            "Dentista",
            "Fotógrafo",
        ],
    },
    {
        "nome": "Objetos",
        "dica": "Objetos do dia a dia",
        "respostas": [
            "Abajur",
            "Liquidificador",
            "Guarda-chuva",
            "Fone de ouvido",
            "Ventilador",
            "Carregador",
            "Espelho",
            "Controle remoto",
        ],
    },
]

# Dados temporários das partidas.
# Serão reiniciados se o serviço reiniciar.
partidas = {}
pontuacoes = {}


def normalizar(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        c for c in texto if unicodedata.category(c) != "Mn"
    )
    texto = re.sub(r"[^a-z0-9]", "", texto)
    return texto


def telegram(metodo, dados):
    if not BOT_TOKEN:
        return {}

    url = API_URL + metodo
    payload = json.dumps(dados).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resposta:
            return json.loads(resposta.read().decode("utf-8"))
    except Exception as erro:
        print("Erro Telegram:", erro)
        return {}


def enviar(chat_id, mensagem):
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": mensagem,
    })


def revelar_letra(resposta, letras_reveladas):
    letras = [
        i for i, caractere in enumerate(resposta)
        if caractere.isalnum()
    ]

    escondidas = [
        i for i in letras if i not in letras_reveladas
    ]

    if escondidas:
        quantidade = min(2, len(escondidas))
        escolhidas = random.sample(escondidas, quantidade)
        letras_reveladas.update(escolhidas)

    resultado = ""

    for i, caractere in enumerate(resposta):
        if not caractere.isalnum():
            resultado += caractere
        elif i in letras_reveladas:
            resultado += caractere
        else:
            resultado += "_"

    return resultado


def mostrar_partida(chat_id):
    partida = partidas[chat_id]

    mensagem = (
        f"🎯 TEMA: {partida['tema']['nome']}\n"
        f"Dica: {partida['tema']['dica']}\n\n"
        "Descubram as respostas!\n\n"
    )

    for numero, item in enumerate(partida["itens"], start=1):
        mensagem += f"{numero}. {item['mascara']}\n"

    mensagem += (
        "\nResponda com o número e a resposta.\n"
        "Exemplo: 1. Sorry\n\n"
        "Peça letras com /dica 1"
    )

    enviar(chat_id, mensagem)


def iniciar_partida(chat_id):
    tema = random.choice(TEMAS)

    quantidade = random.randint(
        3, min(7, len(tema["respostas"]))
    )

    respostas = random.sample(
        tema["respostas"], quantidade
    )

    itens = []

    for resposta in respostas:
        itens.append({
            "resposta": resposta,
            "mascara": "".join(
                "_" if c.isalnum() else c
                for c in resposta
            ),
            "letras": set(),
            "dicas": 0,
            "resolvido": False,
        })

    partidas[chat_id] = {
        "tema": tema,
        "itens": itens,
        "acertos": 0,
        "total": quantidade,
    }

    mostrar_partida(chat_id)


def nome_jogador(usuario):
    if not usuario:
        return "Jogador"

    nome = usuario.get("first_name", "Jogador")

    if usuario.get("last_name"):
        nome += " " + usuario["last_name"]

    return nome


def pontuar(chat_id, usuario, numero_item):
    partida = partidas[chat_id]
    item = partida["itens"][numero_item]

    jogador_id = str(usuario["id"])
    jogador_nome = nome_jogador(usuario)

    pontos = max(1, 5 - item["dicas"])

    if chat_id not in pontuacoes:
        pontuacoes[chat_id] = {}

    if jogador_id not in pontuacoes[chat_id]:
        pontuacoes[chat_id][jogador_id] = {
            "nome": jogador_nome,
            "pontos": 0,
        }

    pontuacoes[chat_id][jogador_id]["nome"] = jogador_nome
    pontuacoes[chat_id][jogador_id]["pontos"] += pontos

    item["resolvido"] = True
    partida["acertos"] += 1

    enviar(
        chat_id,
        f"🎉 {jogador_nome} acertou o número "
        f"{numero_item + 1}!\n"
        f"Resposta: {item['resposta']}\n"
        f"+{pontos} pontos!"
    )

    if partida["acertos"] == partida["total"]:
        enviar(
            chat_id,
            "🏆 FIM DA RODADA!\n"
            "Todas as respostas foram descobertas!\n\n"
            "Digite /jogar para uma nova rodada."
        )


def verificar_resposta(chat_id, usuario, texto):
    if chat_id not in partidas:
        return

    partida = partidas[chat_id]

    # Resposta numerada: 1. Sorry
    correspondencia = re.match(
        r"^\s*(\d+)\s*[.)\-:]\s*(.+?)\s*$",
        texto
    )

    if correspondencia:
        numero = int(correspondencia.group(1))
        resposta = correspondencia.group(2)

        if numero < 1 or numero > len(partida["itens"]):
            return

        indice = numero - 1
        item = partida["itens"][indice]

        if item["resolvido"]:
            return

        if normalizar(resposta) == normalizar(item["resposta"]):
            pontuar(chat_id, usuario, indice)

        return

    # Também aceita resposta sem número se houver
    # apenas uma resposta possível correspondente.
    resposta_normalizada = normalizar(texto)

    for indice, item in enumerate(partida["itens"]):
        if item["resolvido"]:
            continue

        if resposta_normalizada == normalizar(item["resposta"]):
            pontuar(chat_id, usuario, indice)
            return


def pedir_dica(chat_id, texto):
    if chat_id not in partidas:
        enviar(chat_id, "Não há rodada ativa. Digite /jogar.")
        return

    partes = texto.split()

    if len(partes) < 2 or not partes[1].isdigit():
        enviar(chat_id, "Use assim: /dica 1")
        return

    numero = int(partes[1])
    partida = partidas[chat_id]

    if numero < 1 or numero > len(partida["itens"]):
        enviar(chat_id, "Esse número não existe nesta rodada.")
        return

    item = partida["itens"][numero - 1]

    if item["resolvido"]:
        enviar(chat_id, "Esse desafio já foi resolvido!")
        return

    item["dicas"] += 1

    item["mascara"] = revelar_letra(
        item["resposta"],
        item["letras"]
    )

    enviar(
        chat_id,
        f"🔎 Dica do número {numero}:\n"
        f"{item['mascara']}"
    )


def pular_item(chat_id, texto):
    if chat_id not in partidas:
        enviar(chat_id, "Não há rodada ativa. Digite /jogar.")
        return

    partes = texto.split()

    if len(partes) < 2 or not partes[1].isdigit():
        enviar(chat_id, "Use assim: /pular 1")
        return

    numero = int(partes[1])
    partida = partidas[chat_id]

    if numero < 1 or numero > len(partida["itens"]):
        enviar(chat_id, "Esse número não existe nesta rodada.")
        return

    item = partida["itens"][numero - 1]

    if item["resolvido"]:
        enviar(chat_id, "Esse desafio já foi resolvido!")
        return

    item["resolvido"] = True
    partida["acertos"] += 1

    enviar(
        chat_id,
        f"⏭️ Número {numero} pulado.\n"
        f"A resposta era: {item['resposta']}"
    )

    if partida["acertos"] == partida["total"]:
        enviar(
            chat_id,
            "🏆 FIM DA RODADA!\n"
            "Digite /jogar para jogar novamente."
        )


def mostrar_ranking(chat_id):
    jogadores = pontuacoes.get(chat_id, {})

    if not jogadores:
        enviar(chat_id, "Ainda não há pontuações!")
        return

    ordenados = sorted(
        jogadores.values(),
        key=lambda jogador: jogador["pontos"],
        reverse=True
    )

    mensagem = "🏆 RANKING\n\n"

    for posicao, jogador in enumerate(ordenados, start=1):
        mensagem += (
            f"{posicao}º {jogador['nome']} — "
            f"{jogador['pontos']} pontos\n"
        )

    enviar(chat_id, mensagem)


def processar_mensagem(mensagem):
    chat_id = mensagem["chat"]["id"]
    texto = mensagem.get("text", "").strip()
    usuario = mensagem.get("from", {})

    if not texto:
        return

    comando = texto.split()[0].split("@")[0].lower()

    if comando == "/start":
        enviar(
            chat_id,
            "🎮 Olá! Eu sou o Desafio das Palavras!\n\n"
            "Digite /jogar para começar.\n"
            "/dica 1 — revelar letras\n"
            "/pular 1 — revelar a resposta\n"
            "/ranking — ver a pontuação\n"
            "/temas — ver os temas disponíveis"
        )

    elif comando == "/jogar":
        iniciar_partida(chat_id)

    elif comando == "/dica":
        pedir_dica(chat_id, texto)

    elif comando == "/pular":
        pular_item(chat_id, texto)

    elif comando == "/ranking":
        mostrar_ranking(chat_id)

    elif comando == "/temas":
        lista = "\n".join(
            f"• {tema['nome']}" for tema in TEMAS
        )
        enviar(chat_id, "📚 Temas disponíveis:\n\n" + lista)

    elif not texto.startswith("/"):
        verificar_resposta(chat_id, usuario, texto)


@app.route("/", methods=["GET"])
def inicio():
    return "Desafio das Palavras está funcionando!"


@app.route("/webhook", methods=["POST"])
def webhook():
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
        return "Não autorizado", 403

    dados = request.get_json(silent=True) or {}

    mensagem = dados.get("message")

    if mensagem:
        processar_mensagem(mensagem)

    return "OK", 200


def configurar_webhook():
    if not BOT_TOKEN or not RENDER_URL:
        print("Configure BOT_TOKEN e RENDER_EXTERNAL_URL.")
        return

    url = RENDER_URL.rstrip("/") + "/webhook"

    telegram("setWebhook", {
        "url": url,
        "secret_token": WEBHOOK_SECRET,
        "allowed_updates": ["message"],
    })


# Configura o webhook quando o Render iniciar o aplicativo.
configurar_webhook()
