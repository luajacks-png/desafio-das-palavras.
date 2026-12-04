
import os
import re
import json
import random
import unicodedata
import urllib.request
from flask import Flask, request

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
WEBHOOK_SECRET = os.environ.get(
    "WEBHOOK_SECRET", "desafio-das-palavras-webhook"
)
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")

API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/"


TEMAS = [
    {
        "nome": "Músicas do Justin Bieber",
        "dica": "Músicas do Justin Bieber",
        "respostas": [
            "Sorry", "Baby", "Love Yourself", "Ghost",
            "Peaches", "Yummy", "What Do You Mean",
            "Never Say Never", "Company", "Intentions",
        ],
    },
    {
        "nome": "Músicas do Zayn Malik",
        "dica": "Músicas do Zayn Malik",
        "respostas": [
            "Pillowtalk", "Dusk Till Dawn",
            "I Dont Wanna Live Forever", "Let Me",
            "Sour Diesel", "Better", "Vibez", "Like I Would",
        ],
    },
    {
        "nome": "Músicas da Lady Gaga",
        "dica": "Músicas da Lady Gaga",
        "respostas": [
            "Poker Face", "Bad Romance", "Just Dance",
            "Alejandro", "Paparazzi", "Telephone",
            "Born This Way", "Shallow", "Judas",
        ],
    },
    {
        "nome": "Músicas da Lana Del Rey",
        "dica": "Músicas da Lana Del Rey",
        "respostas": [
            "Summertime Sadness", "Young and Beautiful",
            "Born to Die", "Video Games", "Blue Jeans",
            "West Coast", "Love", "Brooklyn Baby",
        ],
    },
    {
        "nome": "Séries da Netflix",
        "dica": "Séries da Netflix",
        "respostas": [
            "Stranger Things", "Dark", "Round 6",
            "La Casa de Papel", "Bridgerton", "You",
            "Wandinha", "Elite", "The Witcher", "Lupin",
        ],
    },
    {
        "nome": "Séries famosas de 2016",
        "dica": "Séries famosas de 2016",
        "respostas": [
            "Stranger Things", "Westworld", "The Crown",
            "This Is Us", "Lucifer", "The Good Place",
            "Atlanta", "Billions",
        ],
    },
    {
        "nome": "Filmes famosos",
        "dica": "Filmes famosos",
        "respostas": [
            "Titanic", "Avatar", "Interestelar", "Coringa",
            "A Origem", "Harry Potter", "Vingadores",
            "Barbie", "Frozen", "Crepúsculo",
        ],
    },
    {
        "nome": "Animais",
        "dica": "Animais conhecidos",
        "respostas": [
            "Girafa", "Elefante", "Canguru", "Pinguim",
            "Golfinho", "Tartaruga", "Leopardo", "Flamingo",
        ],
    },
    {
        "nome": "Comidas",
        "dica": "Comidas populares",
        "respostas": [
            "Lasanha", "Strogonoff", "Escondidinho",
            "Panqueca", "Feijoada", "Brigadeiro",
            "Coxinha", "Churrasco",
        ],
    },
    {
        "nome": "Profissões",
        "dica": "Profissões conhecidas",
        "respostas": [
            "Arquiteto", "Veterinário", "Enfermeiro",
            "Bombeiro", "Jornalista", "Advogado",
            "Dentista", "Fotógrafo",
        ],
    },
    {
        "nome": "Objetos",
        "dica": "Objetos do dia a dia",
        "respostas": [
            "Abajur", "Liquidificador", "Guarda-chuva",
            "Fone de ouvido", "Ventilador", "Carregador",
            "Espelho", "Controle remoto",
        ],
    },

    # PERSONAGENS: CADA SÉRIE TEM SEU PRÓPRIO TEMA

    {
        "nome": "Personagens de Grey's Anatomy",
        "dica": "Personagens de Grey's Anatomy",
        "respostas": [
            "Meredith Grey", "Derek Shepherd", "Cristina Yang",
            "Alex Karev", "Miranda Bailey", "Mark Sloan",
            "Lexie Grey", "Addison Montgomery", "Jackson Avery",
            "Callie Torres",
        ],
    },
    {
        "nome": "Personagens de Diário de um Vampiro",
        "dica": "Personagens de Diário de um Vampiro",
        "respostas": [
            "Elena Gilbert", "Damon Salvatore", "Stefan Salvatore",
            "Bonnie Bennett", "Caroline Forbes", "Klaus Mikaelson",
            "Katherine Pierce", "Jeremy Gilbert", "Elijah Mikaelson",
            "Tyler Lockwood",
        ],
    },
    {
        "nome": "Personagens de Lucifer",
        "dica": "Personagens da série Lucifer",
        "respostas": [
            "Lucifer Morningstar", "Chloe Decker", "Mazikeen",
            "Amenadiel", "Dan Espinoza", "Ella Lopez",
            "Linda Martin", "Charlotte Richards", "Eve",
        ],
    },
    {
        "nome": "Personagens de Friends",
        "dica": "Personagens da série Friends",
        "respostas": [
            "Rachel Green", "Monica Geller", "Phoebe Buffay",
            "Ross Geller", "Chandler Bing", "Joey Tribbiani",
        ],
    },
    {
        "nome": "Personagens de Gossip Girl",
        "dica": "Personagens de Gossip Girl",
        "respostas": [
            "Serena van der Woodsen", "Blair Waldorf",
            "Chuck Bass", "Nate Archibald", "Dan Humphrey",
            "Jenny Humphrey", "Georgina Sparks",
            "Lily van der Woodsen",
        ],
    },
    {
        "nome": "Personagens de Pretty Little Liars",
        "dica": "Personagens de Pretty Little Liars",
        "respostas": [
            "Aria Montgomery", "Spencer Hastings", "Hanna Marin",
            "Emily Fields", "Alison DiLaurentis",
            "Mona Vanderwaal", "Ezra Fitz", "Toby Cavanaugh",
        ],
    },
    {
        "nome": "Personagens de Supernatural",
        "dica": "Personagens de Supernatural",
        "respostas": [
            "Dean Winchester", "Sam Winchester", "Castiel",
            "Crowley", "Bobby Singer", "Rowena MacLeod",
            "Jack Kline", "Lucifer",
        ],
    },
    {
        "nome": "Personagens de The Walking Dead",
        "dica": "Personagens de The Walking Dead",
        "respostas": [
            "Rick Grimes", "Daryl Dixon", "Michonne",
            "Carol Peletier", "Glenn Rhee", "Maggie Greene",
            "Negan", "Carl Grimes", "Judith Grimes",
        ],
    },
    {
        "nome": "Personagens de La Casa de Papel",
        "dica": "Personagens de La Casa de Papel",
        "respostas": [
            "Tóquio", "Professor", "Berlim", "Nairóbi",
            "Rio", "Denver", "Helsinque", "Estocolmo",
            "Moscou", "Palermo",
        ],
    },
    {
        "nome": "Personagens de Stranger Things",
        "dica": "Personagens de Stranger Things",
        "respostas": [
            "Eleven", "Mike Wheeler", "Dustin Henderson",
            "Lucas Sinclair", "Max Mayfield", "Will Byers",
            "Steve Harrington", "Nancy Wheeler", "Eddie Munson",
        ],
    },
    {
        "nome": "Personagens de Bridgerton",
        "dica": "Personagens de Bridgerton",
        "respostas": [
            "Daphne Bridgerton", "Anthony Bridgerton",
            "Kate Sharma", "Benedict Bridgerton",
            "Colin Bridgerton", "Penelope Featherington",
            "Eloise Bridgerton", "Rainha Charlotte",
        ],
    },
    {
        "nome": "Personagens de Prison Break",
        "dica": "Personagens de Prison Break",
        "respostas": [
            "Michael Scofield", "Lincoln Burrows",
            "Sara Tancredi", "Fernando Sucre",
            "Theodore Bagwell", "Alexander Mahone",
            "Brad Bellick", "Veronica Donovan",
        ],
    },
    {
        "nome": "Personagens de Teen Wolf",
        "dica": "Personagens de Teen Wolf",
        "respostas": [
            "Scott McCall", "Stiles Stilinski",
            "Derek Hale", "Lydia Martin", "Allison Argent",
            "Malia Tate", "Liam Dunbar", "Theo Raeken",
        ],
    },
    {
        "nome": "Personagens de The Originals",
        "dica": "Personagens de The Originals",
        "respostas": [
            "Klaus Mikaelson", "Elijah Mikaelson",
            "Rebekah Mikaelson", "Hayley Marshall",
            "Marcel Gerard", "Davina Claire",
            "Kol Mikaelson", "Freya Mikaelson",
        ],
    },
    {
        "nome": "Personagens de The 100",
        "dica": "Personagens de The 100",
        "respostas": [
            "Clarke Griffin", "Bellamy Blake",
            "Octavia Blake", "Raven Reyes",
            "John Murphy", "Lexa", "Lincoln",
            "Jasper Jordan", "Monty Green",
        ],
    },
    {
        "nome": "Personagens de How I Met Your Mother",
        "dica": "Personagens de How I Met Your Mother",
        "respostas": [
            "Ted Mosby", "Robin Scherbatsky",
            "Barney Stinson", "Lily Aldrin",
            "Marshall Eriksen", "Tracy McConnell",
        ],
    },
    {
        "nome": "Personagens de The Big Bang Theory",
        "dica": "Personagens de The Big Bang Theory",
        "respostas": [
            "Sheldon Cooper", "Leonard Hofstadter",
            "Penny", "Howard Wolowitz", "Raj Koothrappali",
            "Amy Farrah Fowler", "Bernadette Rostenkowski",
        ],
    },

    # TEMAS NOVOS

    {
        "nome": "Memes famosos",
        "dica": "Memes que ficaram famosos na internet",
        "respostas": [
            "Nazaré confusa", "Chloe confusa", "Gretchen",
            "É verdade esse bilete", "Que deselegante",
            "Stonks", "Trollface", "Doge",
        ],
    },
    {
        "nome": "Celebridades brasileiras",
        "dica": "Famosos brasileiros",
        "respostas": [
            "Anitta", "Neymar", "Bruna Marquezine",
            "Virginia Fonseca", "Xuxa", "Ivete Sangalo",
            "Tatá Werneck", "Whindersson Nunes",
            "Maisa", "Sabrina Sato",
        ],
    },
    {
        "nome": "Músicas dos anos 2000",
        "dica": "Músicas famosas dos anos 2000",
        "respostas": [
            "Toxic", "Umbrella", "Hips Dont Lie",
            "Crazy in Love", "Yeah", "Complicated",
            "In the End", "Fergalicious",
            "I Gotta Feeling", "Poker Face",
        ],
    },
    {
        "nome": "Músicas dos anos 2010",
        "dica": "Músicas famosas dos anos 2010",
        "respostas": [
            "Sorry", "Shape of You", "Hello", "Roar",
            "Shake It Off", "Uptown Funk", "Despacito",
            "Someone Like You", "Counting Stars", "Royals",
        ],
    },
    {
        "nome": "Personagens da Disney",
        "dica": "Personagens famosos da Disney",
        "respostas": [
            "Mickey", "Minnie", "Elsa", "Anna", "Simba",
            "Ariel", "Cinderela", "Mulan", "Rapunzel",
            "Stitch", "Aladdin", "Branca de Neve",
        ],
    },
    {
        "nome": "Filmes de terror famosos",
        "dica": "Filmes de terror conhecidos",
        "respostas": [
            "Invocação do Mal", "It", "Pânico", "A Freira",
            "O Exorcista", "A Órfã", "Jogos Mortais",
            "Atividade Paranormal", "Halloween", "Annabelle",
        ],
    },
    {
        "nome": "Marcas famosas",
        "dica": "Marcas conhecidas",
        "respostas": [
            "Nike", "Adidas", "Apple", "Samsung",
            "Coca-Cola", "McDonalds", "Disney",
            "Netflix", "Natura", "Lego", "Gucci", "Amazon",
        ],
    },
    {
        "nome": "Aplicativos de celular",
        "dica": "Aplicativos populares",
        "respostas": [
            "WhatsApp", "Instagram", "TikTok", "Facebook",
            "YouTube", "Spotify", "Pinterest", "Uber",
            "iFood", "Telegram", "Netflix", "Snapchat",
        ],
    },
    {
        "nome": "Novelas brasileiras",
        "dica": "Novelas brasileiras famosas",
        "respostas": [
            "Avenida Brasil", "O Clone", "Chocolate com Pimenta",
            "Senhora do Destino", "Alma Gêmea",
            "Caminho das Índias", "Cheias de Charme",
            "Carrossel", "Rebelde", "Verdades Secretas",
        ],
    },
    {
        "nome": "Filmes famosos dos anos 90",
        "dica": "Filmes famosos dos anos 90",
        "respostas": [
            "Titanic", "Jurassic Park", "Matilda",
            "O Rei Leão", "Esqueceram de Mim",
            "Uma Linda Mulher", "Toy Story", "Ghost",
            "Jumanji", "MIB",
        ],
    },
    {
        "nome": "Novelas dos anos 2000",
        "dica": "Novelas famosas dos anos 2000",
        "respostas": [
            "O Clone", "Chocolate com Pimenta",
            "Senhora do Destino", "Alma Gêmea",
            "Belíssima", "Páginas da Vida",
            "Caminho das Índias", "Caras e Bocas",
        ],
    },
]


# Dados temporários: são perdidos se o serviço reiniciar.
partidas = {}
pontuacoes = {}
ultimo_tema = {}


def normalizar(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"[^a-z0-9]", "", texto)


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


# NOVO FORMATO: UMA BARRINHA SEPARADA PARA CADA LETRA.
# ENTRE UMA PALAVRA E OUTRA, HÁ UM ESPAÇO MAIOR.

def formatar_mascara(resposta, letras_reveladas=None):
    if letras_reveladas is None:
        letras_reveladas = set()

    resultado = []
    anterior_era_letra = False

    for i, caractere in enumerate(resposta):
        if caractere.isalnum():
            if anterior_era_letra:
                resultado.append(" ")

            if i in letras_reveladas:
                resultado.append(caractere)
            else:
                resultado.append("_")

            anterior_era_letra = True

        else:
            if caractere.isspace():
                resultado.append("   ")
            else:
                resultado.append(caractere)

            anterior_era_letra = False

    return "".join(resultado)


def mascara_inicial(resposta):
    return formatar_mascara(resposta)


def revelar_letra(resposta, letras_reveladas):
    posicoes = [
        i for i, caractere in enumerate(resposta)
        if caractere.isalnum()
    ]

    escondidas = [
        i for i in posicoes
        if i not in letras_reveladas
    ]

    tamanho = len(posicoes)
    quantidade = 1 if tamanho <= 4 else 2

    # Nunca revelar a palavra inteira.
    quantidade = min(
        quantidade,
        max(0, len(escondidas) - 1)
    )

    if quantidade > 0:
        escolhidas = random.sample(escondidas, quantidade)
        letras_reveladas.update(escolhidas)

    return formatar_mascara(resposta, letras_reveladas)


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
        "💡 Use /dica para revelar letras de todas as respostas.\n"
        "⏭️ Use /pular 1 para pular um número.\n"
        "⏭️ Use /pulartema para trocar o tema inteiro.\n"
        "🏆 Use /ranking para ver a pontuação."
    )

    enviar(chat_id, mensagem)


def escolher_tema(chat_id):
    temas_disponiveis = [
        tema for tema in TEMAS
        if tema["nome"] != ultimo_tema.get(chat_id)
    ]

    if not temas_disponiveis:
        temas_disponiveis = TEMAS

    tema = random.choice(temas_disponiveis)
    ultimo_tema[chat_id] = tema["nome"]
    return tema


def iniciar_partida(chat_id):
    tema = escolher_tema(chat_id)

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
            "mascara": mascara_inicial(resposta),
            "letras": set(),
            "resolvido": False,
        })

    partidas[chat_id] = {
        "tema": tema,
        "itens": itens,
        "acertos": 0,
        "total": quantidade,
        "dicas_usadas": 0,
        "finalizada": False,
    }

    mostrar_partida(chat_id)


def nome_jogador(usuario):
    if not usuario:
        return "Jogador"

    nome = usuario.get("first_name", "Jogador")

    if usuario.get("last_name"):
        nome += " " + usuario["last_name"]

    return nome


def resposta_correta(texto, resposta, tema):
    digitada = normalizar(texto)
    oficial = normalizar(resposta)

    if digitada == oficial:
        return True

    if tema["nome"].startswith("Personagens de "):
        primeiro_nome = normalizar(resposta.split()[0])

        if digitada == primeiro_nome:
            return True

    return False


def finalizar_partida(chat_id):
    partida = partidas.get(chat_id)

    if not partida or partida["finalizada"]:
        return

    partida["finalizada"] = True

    enviar(
        chat_id,
        "🏆 FIM DA RODADA!\n"
        "Todos os desafios desta rodada foram encerrados!\n\n"
        f"Tema: {partida['tema']['nome']}"
    )

    mostrar_ranking(chat_id)

    enviar(chat_id, "🎲 Preparando o próximo tema...")
    iniciar_partida(chat_id)


def pular_tema(chat_id):
    partida = partidas.get(chat_id)

    if not partida or partida["finalizada"]:
        enviar(chat_id, "Não há tema ativo para pular.")
        return

    nome_tema = partida["tema"]["nome"]
    partida["finalizada"] = True

    enviar(
        chat_id,
        "⏭️ TEMA PULADO!\n\n"
        f"O tema {nome_tema} foi encerrado.\n"
        "Nenhum ponto foi acrescentado por este tema."
    )

    mostrar_ranking(chat_id)

    enviar(chat_id, "🎲 Sorteando um novo tema...")
    iniciar_partida(chat_id)


def pontuar(chat_id, usuario, numero_item):
    partida = partidas[chat_id]

    if partida["finalizada"]:
        return

    item = partida["itens"][numero_item]

    if item["resolvido"]:
        return

    tabela_pontos = [20, 15, 10, 5]
    dicas_usadas = partida["dicas_usadas"]
    pontos = tabela_pontos[dicas_usadas]

    jogador_id = str(usuario.get("id", "desconhecido"))
    jogador_nome = nome_jogador(usuario)

    if chat_id not in pontuacoes:
        pontuacoes[chat_id] = {}

    if jogador_id not in pontuacoes[chat_id]:
        pontuacoes[chat_id][jogador_id] = {
            "nome": jogador_nome,
            "pontos": 0,
        }

    jogador = pontuacoes[chat_id][jogador_id]
    jogador["nome"] = jogador_nome
    jogador["pontos"] += pontos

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
        finalizar_partida(chat_id)


def verificar_resposta(chat_id, usuario, texto):
    partida = partidas.get(chat_id)

    if not partida or partida["finalizada"]:
        return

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

        if resposta_correta(
            resposta, item["resposta"], partida["tema"]
        ):
            pontuar(chat_id, usuario, indice)

        return

    possiveis = []

    for indice, item in enumerate(partida["itens"]):
        if item["resolvido"]:
            continue

        if resposta_correta(
            texto, item["resposta"], partida["tema"]
        ):
            possiveis.append(indice)

    if len(possiveis) == 1:
        pontuar(chat_id, usuario, possiveis[0])


def pedir_dica(chat_id):
    partida = partidas.get(chat_id)

    if not partida or partida["finalizada"]:
        enviar(chat_id, "Não há rodada ativa.")
        return

    if partida["dicas_usadas"] >= 3:
        enviar(
            chat_id,
            "🚫 As 3 dicas desta rodada já foram utilizadas!"
        )
        return

    partida["dicas_usadas"] += 1
    numero_dica = partida["dicas_usadas"]

    mensagem = (
        f"🔎 DICA {numero_dica} DE 3\n\n"
        "Letras reveladas das respostas ainda não descobertas:\n\n"
    )

    for numero, item in enumerate(partida["itens"], start=1):
        if item["resolvido"]:
            continue

        item["mascara"] = revelar_letra(
            item["resposta"],
            item["letras"]
        )

        mensagem += f"{numero}. {item['mascara']}\n"

    tabela_pontos = [20, 15, 10, 5]
    mensagem += (
        f"\n💰 Acertando agora: "
        f"{tabela_pontos[numero_dica]} pontos por resposta."
    )

    enviar(chat_id, mensagem)


def pular_item(chat_id, texto):
    partida = partidas.get(chat_id)

    if not partida or partida["finalizada"]:
        enviar(chat_id, "Não há rodada ativa.")
        return

    partes = texto.split()

    if len(partes) < 2 or not partes[1].isdigit():
        enviar(chat_id, "Use assim: /pular 1")
        return

    numero = int(partes[1])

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
        finalizar_partida(chat_id)


def mostrar_ranking(chat_id):
    jogadores = pontuacoes.get(chat_id, {})

    if not jogadores:
        enviar(chat_id, "🏆 Ainda não há pontuações!")
        return

    ordenados = sorted(
        jogadores.values(),
        key=lambda jogador: jogador["pontos"],
        reverse=True
    )

    mensagem = "🏆 RANKING ATUALIZADO\n\n"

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
            "Digite /jogar para começar.\n\n"
            "/dica — revelar letras de todas as respostas\n"
            "/pular 1 — pular uma resposta\n"
            "/pulartema — pular o tema inteiro\n"
            "/ranking — ver a pontuação\n"
            "/temas — ver os temas disponíveis"
        )

    elif comando == "/jogar":
        if chat_id in partidas and not partidas[chat_id]["finalizada"]:
            enviar(
                chat_id,
                "Já existe uma rodada em andamento! "
                "Terminem ou pulem o tema para começar outra."
            )
        else:
            iniciar_partida(chat_id)

    elif comando == "/dica":
        pedir_dica(chat_id)

    elif comando == "/pular":
        pular_item(chat_id, texto)

    elif comando == "/pulartema":
        pular_tema(chat_id)

    elif comando == "/ranking":
        mostrar_ranking(chat_id)

    elif comando == "/temas":
        lista = "\n".join(
            f"• {tema['nome']}" for tema in TEMAS
        )
        enviar(
            chat_id,
            "📚 TEMAS DISPONÍVEIS:\n\n" + lista
        )

    elif not texto.startswith("/"):
        verificar_resposta(chat_id, usuario, texto)


@app.route("/", methods=["GET"])
def inicio():
    return "Desafio das Palavras está funcionando!"


@app.route("/webhook", methods=["POST"])
def webhook():
    if (
        request.headers.get(
            "X-Telegram-Bot-Api-Secret-Token"
        ) != WEBHOOK_SECRET
    ):
        return "Não autorizado", 403

    dados = request.get_json(silent=True) or {}
    mensagem = dados.get("message")

    if mensagem:
        try:
            processar_mensagem(mensagem)
        except Exception as erro:
            print("Erro ao processar mensagem:", erro)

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


configurar_webhook()
