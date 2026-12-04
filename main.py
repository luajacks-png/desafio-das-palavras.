import os, re, json, random, unicodedata, urllib.request
from flask import Flask, request

app = Flask(__name__)
BOT_TOKEN = os.environ.get("BOT_TOKEN")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "desafio-das-palavras-webhook")
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/"

# ------------------------------------------------------------------
# TEMAS DO DESAFIO DAS PALAVRAS (mantidos da versão enviada)
# ------------------------------------------------------------------
TEMAS = [
{"nome":"Músicas do Justin Bieber","dica":"Músicas do Justin Bieber","respostas":["Sorry","Baby","Love Yourself","Ghost","Peaches","Yummy","What Do You Mean","Never Say Never","Company","Intentions"]},
{"nome":"Músicas do Zayn Malik","dica":"Músicas do Zayn Malik","respostas":["Pillowtalk","Dusk Till Dawn","I Dont Wanna Live Forever","Let Me","Sour Diesel","Better","Vibez","Like I Would"]},
{"nome":"Músicas da Lady Gaga","dica":"Músicas da Lady Gaga","respostas":["Poker Face","Bad Romance","Just Dance","Alejandro","Paparazzi","Telephone","Born This Way","Shallow","Judas"]},
{"nome":"Músicas da Lana Del Rey","dica":"Músicas da Lana Del Rey","respostas":["Summertime Sadness","Young and Beautiful","Born to Die","Video Games","Blue Jeans","West Coast","Love","Brooklyn Baby"]},
{"nome":"Séries da Netflix","dica":"Séries da Netflix","respostas":["Stranger Things","Dark","Round 6","La Casa de Papel","Bridgerton","You","Wandinha","Elite","The Witcher","Lupin"]},
{"nome":"Séries famosas de 2016","dica":"Séries famosas de 2016","respostas":["Stranger Things","Westworld","The Crown","This Is Us","Lucifer","The Good Place","Atlanta","Billions"]},
{"nome":"Filmes famosos","dica":"Filmes famosos","respostas":["Titanic","Avatar","Interestelar","Coringa","A Origem","Harry Potter","Vingadores","Barbie","Frozen","Crepúsculo"]},
{"nome":"Animais","dica":"Animais conhecidos","respostas":["Girafa","Elefante","Canguru","Pinguim","Golfinho","Tartaruga","Leopardo","Flamingo"]},
{"nome":"Comidas","dica":"Comidas populares","respostas":["Lasanha","Strogonoff","Escondidinho","Panqueca","Feijoada","Brigadeiro","Coxinha","Churrasco"]},
{"nome":"Profissões","dica":"Profissões conhecidas","respostas":["Arquiteto","Veterinário","Enfermeiro","Bombeiro","Jornalista","Advogado","Dentista","Fotógrafo"]},
{"nome":"Objetos","dica":"Objetos do dia a dia","respostas":["Abajur","Liquidificador","Guarda-chuva","Fone de ouvido","Ventilador","Carregador","Espelho","Controle remoto"]},
{"nome":"Personagens de Grey's Anatomy","dica":"Personagens de Grey's Anatomy","respostas":["Meredith Grey","Derek Shepherd","Cristina Yang","Alex Karev","Miranda Bailey","Mark Sloan","Lexie Grey","Addison Montgomery","Jackson Avery","Callie Torres"]},
{"nome":"Personagens de Diário de um Vampiro","dica":"Personagens de Diário de um Vampiro","respostas":["Elena Gilbert","Damon Salvatore","Stefan Salvatore","Bonnie Bennett","Caroline Forbes","Klaus Mikaelson","Katherine Pierce","Jeremy Gilbert","Elijah Mikaelson","Tyler Lockwood"]},
{"nome":"Personagens de Lucifer","dica":"Personagens da série Lucifer","respostas":["Lucifer Morningstar","Chloe Decker","Mazikeen","Amenadiel","Dan Espinoza","Ella Lopez","Linda Martin","Charlotte Richards","Eve"]},
{"nome":"Personagens de Friends","dica":"Personagens da série Friends","respostas":["Rachel Green","Monica Geller","Phoebe Buffay","Ross Geller","Chandler Bing","Joey Tribbiani"]},
{"nome":"Personagens de Gossip Girl","dica":"Personagens de Gossip Girl","respostas":["Serena van der Woodsen","Blair Waldorf","Chuck Bass","Nate Archibald","Dan Humphrey","Jenny Humphrey","Georgina Sparks","Lily van der Woodsen"]},
{"nome":"Personagens de Pretty Little Liars","dica":"Personagens de Pretty Little Liars","respostas":["Aria Montgomery","Spencer Hastings","Hanna Marin","Emily Fields","Alison DiLaurentis","Mona Vanderwaal","Ezra Fitz","Toby Cavanaugh"]},
{"nome":"Personagens de Supernatural","dica":"Personagens de Supernatural","respostas":["Dean Winchester","Sam Winchester","Castiel","Crowley","Bobby Singer","Rowena MacLeod","Jack Kline","Lucifer"]},
{"nome":"Personagens de The Walking Dead","dica":"Personagens de The Walking Dead","respostas":["Rick Grimes","Daryl Dixon","Michonne","Carol Peletier","Glenn Rhee","Maggie Greene","Negan","Carl Grimes","Judith Grimes"]},
{"nome":"Personagens de La Casa de Papel","dica":"Personagens de La Casa de Papel","respostas":["Tóquio","Professor","Berlim","Nairóbi","Rio","Denver","Helsinque","Estocolmo","Moscou","Palermo"]},
{"nome":"Personagens de Stranger Things","dica":"Personagens de Stranger Things","respostas":["Eleven","Mike Wheeler","Dustin Henderson","Lucas Sinclair","Max Mayfield","Will Byers","Steve Harrington","Nancy Wheeler","Eddie Munson"]},
{"nome":"Personagens de Bridgerton","dica":"Personagens de Bridgerton","respostas":["Daphne Bridgerton","Anthony Bridgerton","Kate Sharma","Benedict Bridgerton","Colin Bridgerton","Penelope Featherington","Eloise Bridgerton","Rainha Charlotte"]},
{"nome":"Personagens de Prison Break","dica":"Personagens de Prison Break","respostas":["Michael Scofield","Lincoln Burrows","Sara Tancredi","Fernando Sucre","Theodore Bagwell","Alexander Mahone","Brad Bellick","Veronica Donovan"]},
{"nome":"Personagens de Teen Wolf","dica":"Personagens de Teen Wolf","respostas":["Scott McCall","Stiles Stilinski","Derek Hale","Lydia Martin","Allison Argent","Malia Tate","Liam Dunbar","Theo Raeken"]},
{"nome":"Personagens de The Originals","dica":"Personagens de The Originals","respostas":["Klaus Mikaelson","Elijah Mikaelson","Rebekah Mikaelson","Hayley Marshall","Marcel Gerard","Davina Claire","Kol Mikaelson","Freya Mikaelson"]},
{"nome":"Personagens de The 100","dica":"Personagens de The 100","respostas":["Clarke Griffin","Bellamy Blake","Octavia Blake","Raven Reyes","John Murphy","Lexa","Lincoln","Jasper Jordan","Monty Green"]},
{"nome":"Personagens de How I Met Your Mother","dica":"Personagens de How I Met Your Mother","respostas":["Ted Mosby","Robin Scherbatsky","Barney Stinson","Lily Aldrin","Marshall Eriksen","Tracy McConnell"]},
{"nome":"Personagens de The Big Bang Theory","dica":"Personagens de The Big Bang Theory","respostas":["Sheldon Cooper","Leonard Hofstadter","Penny","Howard Wolowitz","Raj Koothrappali","Amy Farrah Fowler","Bernadette Rostenkowski"]},
{"nome":"Memes famosos","dica":"Memes que ficaram famosos na internet","respostas":["Nazaré confusa","Chloe confusa","Gretchen","É verdade esse bilete","Que deselegante","Stonks","Trollface","Doge"]},
{"nome":"Celebridades brasileiras","dica":"Famosos brasileiros","respostas":["Anitta","Neymar","Bruna Marquezine","Virginia Fonseca","Xuxa","Ivete Sangalo","Tatá Werneck","Whindersson Nunes","Maisa","Sabrina Sato"]},
{"nome":"Músicas dos anos 2000","dica":"Músicas famosas dos anos 2000","respostas":["Toxic","Umbrella","Hips Dont Lie","Crazy in Love","Yeah","Complicated","In the End","Fergalicious","I Gotta Feeling","Poker Face"]},
{"nome":"Músicas dos anos 2010","dica":"Músicas famosas dos anos 2010","respostas":["Sorry","Shape of You","Hello","Roar","Shake It Off","Uptown Funk","Despacito","Someone Like You","Counting Stars","Royals"]},
{"nome":"Personagens da Disney","dica":"Personagens famosos da Disney","respostas":["Mickey","Minnie","Elsa","Anna","Simba","Ariel","Cinderela","Mulan","Rapunzel","Stitch","Aladdin","Branca de Neve"]},
{"nome":"Filmes de terror famosos","dica":"Filmes de terror conhecidos","respostas":["Invocação do Mal","It","Pânico","A Freira","O Exorcista","A Órfã","Jogos Mortais","Atividade Paranormal","Halloween","Annabelle"]},
{"nome":"Marcas famosas","dica":"Marcas conhecidas","respostas":["Nike","Adidas","Apple","Samsung","Coca-Cola","McDonalds","Disney","Netflix","Natura","Lego","Gucci","Amazon"]},
{"nome":"Aplicativos de celular","dica":"Aplicativos populares","respostas":["WhatsApp","Instagram","TikTok","Facebook","YouTube","Spotify","Pinterest","Uber","iFood","Telegram","Netflix","Snapchat"]},
{"nome":"Novelas brasileiras","dica":"Novelas brasileiras famosas","respostas":["Avenida Brasil","O Clone","Chocolate com Pimenta","Senhora do Destino","Alma Gêmea","Caminho das Índias","Cheias de Charme","Carrossel","Rebelde","Verdades Secretas"]},
{"nome":"Filmes famosos dos anos 90","dica":"Filmes famosos dos anos 90","respostas":["Titanic","Jurassic Park","Matilda","O Rei Leão","Esqueceram de Mim","Uma Linda Mulher","Toy Story","Ghost","Jumanji","MIB"]},
{"nome":"Novelas dos anos 2000","dica":"Novelas famosas dos anos 2000","respostas":["O Clone","Chocolate com Pimenta","Senhora do Destino","Alma Gêmea","Belíssima","Páginas da Vida","Caminho das Índias","Caras e Bocas"]},
{"nome":"Cantores internacionais","dica":"Cantores internacionais famosos","respostas":["Justin Bieber","Harry Styles","The Weeknd","Bruno Mars","Ed Sheeran","Shawn Mendes","Zayn Malik","Charlie Puth","Drake","Post Malone"]},
{"nome":"Cantores brasileiros","dica":"Cantores brasileiros famosos","respostas":["Luan Santana","Jão","Gusttavo Lima","Thiaguinho","Seu Jorge","Michel Teló","Lulu Santos","Djavan","Wesley Safadão","Mumuzinho"]},
{"nome":"Cantoras internacionais","dica":"Cantoras internacionais famosas","respostas":["Taylor Swift","Ariana Grande","Lady Gaga","Rihanna","Beyoncé","Lana Del Rey","Dua Lipa","Billie Eilish","Adele","Sabrina Carpenter"]},
{"nome":"Cantoras brasileiras","dica":"Cantoras brasileiras famosas","respostas":["Anitta","Ivete Sangalo","Marília Mendonça","Ludmilla","IZA","Sandy","Luísa Sonza","Pabllo Vittar","Claudia Leitte","Gloria Groove"]},
{"nome":"Bandas famosas","dica":"Bandas famosas nacionais e internacionais","respostas":["Coldplay","Imagine Dragons","One Direction","Maroon 5","Queen","Nirvana","Paramore","BTS","RBD","Skank"]},
{"nome":"Atores internacionais","dica":"Atores internacionais conhecidos","respostas":["Leonardo DiCaprio","Brad Pitt","Johnny Depp","Tom Cruise","Ryan Gosling","Robert Downey Jr","Chris Evans","Adam Sandler","Joaquin Phoenix","Timothée Chalamet"]},
{"nome":"Atores brasileiros","dica":"Atores brasileiros conhecidos","respostas":["Wagner Moura","Cauã Reymond","Rodrigo Santoro","Selton Mello","Chay Suede","Lázaro Ramos","Fábio Assunção","Rômulo Estrela","Reynaldo Gianecchini","Murilo Benício"]},
{"nome":"Atrizes internacionais","dica":"Atrizes internacionais conhecidas","respostas":["Angelina Jolie","Jennifer Aniston","Anne Hathaway","Emma Watson","Margot Robbie","Zendaya","Scarlett Johansson","Meryl Streep","Natalie Portman","Sydney Sweeney"]},
{"nome":"Atrizes brasileiras","dica":"Atrizes brasileiras conhecidas","respostas":["Fernanda Montenegro","Marina Ruy Barbosa","Bruna Marquezine","Taís Araújo","Débora Falabella","Adriana Esteves","Grazi Massafera","Camila Pitanga","Isis Valverde","Alice Wegmann"]},
{"nome":"Jogadores de futebol brasileiros","dica":"Jogadores de futebol brasileiros","respostas":["Neymar","Vinícius Júnior","Ronaldo Fenômeno","Ronaldinho Gaúcho","Rivaldo","Kaká","Richarlison","Endrick","Rodrygo","Casemiro"]},
{"nome":"Jogadores de futebol internacionais","dica":"Jogadores de futebol internacionais","respostas":["Lionel Messi","Cristiano Ronaldo","Kylian Mbappé","Erling Haaland","Mohamed Salah","Luka Modrić","Kevin De Bruyne","Harry Kane","Jude Bellingham","Zlatan Ibrahimović"]},
{"nome":"Jogadoras de futebol","dica":"Jogadoras de futebol famosas","respostas":["Marta","Formiga","Debinha","Cristiane","Alexia Putellas","Aitana Bonmatí","Megan Rapinoe","Sam Kerr","Mia Hamm","Lauren James"]},
{"nome":"Times de futebol brasileiros","dica":"Times de futebol do Brasil","respostas":["Corinthians","Palmeiras","São Paulo","Santos","Flamengo","Vasco","Fluminense","Botafogo","Grêmio","Internacional"]},
{"nome":"Times de futebol internacionais","dica":"Times de futebol de outros países","respostas":["Real Madrid","Barcelona","Manchester City","Manchester United","Liverpool","Chelsea","Arsenal","Bayern de Munique","PSG","Juventus"]},
]

# Estado em memória (reiniciar o Render apaga partidas e ranking).
partidas, pontuacoes, ultimo_tema = {}, {}, {}
privados = {}       # user_id -> private chat_id após /start
isso_partidas = {}
emoji_partidas = {}
bullshit_partidas = {}
uno_partidas = {}
vd_partidas = {}  # participantes e rodada de Verdade ou Desafio por grupo

# ------------------------------------------------------------------
# TELEGRAM / UTILITÁRIOS
# ------------------------------------------------------------------
def normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto).lower().strip())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", texto)

def telegram(metodo, dados):
    if not BOT_TOKEN: return {}
    req = urllib.request.Request(API_URL + metodo, data=json.dumps(dados).encode(), headers={"Content-Type":"application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return json.loads(r.read().decode())
    except Exception as e:
        print("Erro Telegram", metodo, e)
        return {}

def enviar(chat_id, mensagem, teclado=None):
    dados = {"chat_id":chat_id, "text":mensagem}
    if teclado: dados["reply_markup"] = {"inline_keyboard":teclado}
    return telegram("sendMessage", dados)

def editar_callback(callback_id, texto):
    telegram("answerCallbackQuery", {"callback_query_id":callback_id, "text":texto, "show_alert":False})

def nome_jogador(usuario):
    if not usuario: return "Jogador"
    return (usuario.get("first_name") or "Jogador") + ((" " + usuario["last_name"]) if usuario.get("last_name") else "")

def dar_pontos(chat_id, usuario, pontos):
    uid = str(usuario.get("id", "0")); nome = nome_jogador(usuario)
    pontuacoes.setdefault(str(chat_id), {})
    jogador = pontuacoes[str(chat_id)].setdefault(uid, {"nome":nome,"pontos":0})
    jogador["nome"] = nome; jogador["pontos"] += pontos

def mostrar_ranking(chat_id):
    jogadores = pontuacoes.get(str(chat_id), {})
    if not jogadores: return enviar(chat_id, "🏆 Ainda não há pontuações!")
    ordenados = sorted(jogadores.values(), key=lambda x:x["pontos"], reverse=True)
    msg = "🏆 RANKING GERAL — TODOS OS JOGOS\n\n"
    for i,j in enumerate(ordenados,1): msg += f"{i}º {j['nome']} — {j['pontos']} pontos\n"
    enviar(chat_id,msg)

def botao(texto, dado): return {"text":texto,"callback_data":dado}

# ------------------------------------------------------------------
# DESAFIO DAS PALAVRAS
# ------------------------------------------------------------------
def formatar_mascara(resposta, reveladas=None):
    reveladas = reveladas or set(); out=[]; anterior=False
    for i,c in enumerate(resposta):
        if c.isalnum():
            if anterior: out.append(" ")
            out.append(c if i in reveladas else "_"); anterior=True
        else:
            out.append("   " if c.isspace() else c); anterior=False
    return "".join(out)

def revelar_letra(resposta, letras):
    pos=[i for i,c in enumerate(resposta) if c.isalnum()]; escondidas=[i for i in pos if i not in letras]
    qtd=1 if len(pos)<=4 else 2; qtd=min(qtd,max(0,len(escondidas)-1))
    if qtd: letras.update(random.sample(escondidas,qtd))
    return formatar_mascara(resposta,letras)

def categoria_tema(nome):
    n=nome.lower()
    if n.startswith(("músicas", "cantores", "cantoras", "bandas")): return "musica"
    if n.startswith("personagens de") or n.startswith("personagens da"): return "personagens_series"
    if n.startswith("séries"): return "series"
    if n.startswith("filmes"): return "filmes"
    if n.startswith(("atores", "atrizes")): return "atores"
    if "futebol" in n or n.startswith("times de futebol"): return "futebol"
    if n.startswith("novelas"): return "novelas"
    return n.split()[0]

def escolher_tema(chat_id):
    anterior=ultimo_tema.get(str(chat_id))
    categoria_anterior=categoria_tema(anterior) if anterior else None
    op=[t for t in TEMAS if categoria_tema(t["nome"]) != categoria_anterior]
    if not op: op=[t for t in TEMAS if t["nome"] != anterior]
    if not op: op=TEMAS
    t=random.choice(op); ultimo_tema[str(chat_id)]=t["nome"]; return t

def mostrar_partida(chat_id):
    p=partidas[chat_id]
    msg=f"🎯 TEMA: {p['tema']['nome']}\nDica: {p['tema']['dica']}\n\nDescubram as respostas!\n\n"
    for n,it in enumerate(p["itens"],1): msg+=f"{n}. {it['mascara']}\n"
    msg+="\nResponda com número e resposta. Exemplo: 1. Sorry\n💡 /dica — revela letras de todas\n⏭️ /pular 1 — pula uma resposta\n⏭️ /pulartema — troca o tema\n🏆 /ranking — pontuação geral"
    enviar(chat_id,msg)

def iniciar_partida(chat_id):
    tema=escolher_tema(chat_id); qtd=random.randint(3,min(7,len(tema["respostas"])))
    itens=[{"resposta":r,"mascara":formatar_mascara(r),"letras":set(),"resolvido":False} for r in random.sample(tema["respostas"],qtd)]
    partidas[chat_id]={"tema":tema,"itens":itens,"acertos":0,"total":qtd,"dicas_usadas":0,"finalizada":False}
    mostrar_partida(chat_id)

def finalizar_partida(chat_id):
    p=partidas.get(chat_id)
    if not p or p["finalizada"]: return
    p["finalizada"]=True
    enviar(chat_id,f"🏆 FIM DA RODADA!\nTema: {p['tema']['nome']}\nTodos os desafios foram encerrados!")
    mostrar_ranking(chat_id); enviar(chat_id,"🎲 Preparando o próximo tema..."); iniciar_partida(chat_id)

def resposta_correta(texto,resposta,tema):
    if normalizar(texto)==normalizar(resposta): return True
    return tema["nome"].startswith("Personagens de ") and normalizar(texto)==normalizar(resposta.split()[0])

def verificar_resposta(chat_id,usuario,texto):
    p=partidas.get(chat_id)
    if not p or p["finalizada"]: return
    m=re.match(r"^\s*(\d+)\s*[.)\-:]\s*(.+?)\s*$",texto)
    if m:
        idx=int(m.group(1))-1
        if idx<0 or idx>=len(p["itens"]): return
        candidatos=[idx]
        resposta=m.group(2)
    else:
        resposta=texto; candidatos=[i for i,x in enumerate(p["itens"]) if not x["resolvido"] and resposta_correta(texto,x["resposta"],p["tema"])]
        if len(candidatos)!=1: return
    idx=candidatos[0]; it=p["itens"][idx]
    if it["resolvido"] or not resposta_correta(resposta,it["resposta"],p["tema"]): return
    pontos=[20,15,10,5][p["dicas_usadas"]]
    dar_pontos(chat_id,usuario,pontos); it["resolvido"]=True; p["acertos"]+=1
    enviar(chat_id,f"🎉 {nome_jogador(usuario)} acertou o número {idx+1}!\nResposta: {it['resposta']}\n+{pontos} pontos!")
    if p["acertos"]==p["total"]: finalizar_partida(chat_id)

def pedir_dica(chat_id):
    p=partidas.get(chat_id)
    if not p or p["finalizada"]: return enviar(chat_id,"Não há rodada ativa.")
    if p["dicas_usadas"]>=3: return enviar(chat_id,"🚫 As 3 dicas já foram utilizadas!")
    p["dicas_usadas"]+=1; msg=f"🔎 DICA {p['dicas_usadas']} DE 3\n\n"
    for n,it in enumerate(p["itens"],1):
        if not it["resolvido"]:
            it["mascara"]=revelar_letra(it["resposta"],it["letras"]); msg+=f"{n}. {it['mascara']}\n"
    msg+=f"\n💰 Cada acerto vale {[20,15,10,5][p['dicas_usadas']]} pontos."
    enviar(chat_id,msg)

def pular_item(chat_id,texto):
    p=partidas.get(chat_id)
    if not p or p["finalizada"]: return enviar(chat_id,"Não há rodada ativa.")
    partes=texto.split()
    if len(partes)<2 or not partes[1].isdigit(): return enviar(chat_id,"Use assim: /pular 1")
    n=int(partes[1])-1
    if n<0 or n>=len(p["itens"]): return enviar(chat_id,"Esse número não existe.")
    it=p["itens"][n]
    if it["resolvido"]: return enviar(chat_id,"Esse desafio já foi encerrado!")
    it["resolvido"]=True; p["acertos"]+=1; enviar(chat_id,f"⏭️ Número {n+1} pulado.\nResposta: {it['resposta']}")
    if p["acertos"]==p["total"]: finalizar_partida(chat_id)

def pular_tema(chat_id):
    p=partidas.get(chat_id)
    if not p or p["finalizada"]: return enviar(chat_id,"Não há tema ativo para pular.")
    p["finalizada"]=True; enviar(chat_id,f"⏭️ Tema {p['tema']['nome']} pulado. Nenhum ponto por esta rodada.")
    mostrar_ranking(chat_id); iniciar_partida(chat_id)

# ------------------------------------------------------------------
# ISSO OU AQUILO
# ------------------------------------------------------------------
PERGUNTAS_IA=[("Morar na praia","Morar na montanha"),("Nunca mais usar TikTok","Nunca mais assistir Netflix"),("Viajar para o passado","Viajar para o futuro"),("Ter muito dinheiro","Ter muito tempo livre"),("Só poder comer doce","Só poder comer salgado"),("Morar numa cidade grande","Morar no interior"),("Ler pensamentos","Ficar invisível"),("Ver todos os shows de graça","Viajar de graça para sempre"),("Ter verão o ano inteiro","Ter inverno o ano inteiro"),("Viver sem música","Viver sem filmes e séries")]
def iniciar_ia(chat_id):
    if str(chat_id) in isso_partidas and not isso_partidas[str(chat_id)]["fechada"]: return enviar(chat_id,"Já existe uma votação aberta! Use /resultado para revelar o resultado.")
    a,b=random.choice(PERGUNTAS_IA); certa=random.choice([1,2])
    isso_partidas[str(chat_id)]={"a":a,"b":b,"certa":certa,"votos":{},"fechada":False}
    enviar(chat_id,f"🤔 ISSO OU AQUILO?\n\n1️⃣ {a}\n2️⃣ {b}\n\nVote respondendo apenas 1 ou 2. Cada pessoa vota uma vez!\nO resultado só será revelado com /resultado.")
def resultado_ia(chat_id):
    p=isso_partidas.get(str(chat_id))
    if not p or p["fechada"]: return enviar(chat_id,"Não há votação aberta.")
    p["fechada"]=True; certa=p["certa"]; texto=p["a"] if certa==1 else p["b"]
    vencedores=[]
    for uid,v in p["votos"].items():
        if v["opcao"]==certa:
            dar_pontos(chat_id,{"id":uid,"first_name":v["nome"]},10); vencedores.append(v["nome"])
    msg=f"🎯 A opção sorteada foi: {certa}️⃣ {texto}\n\n"
    msg+=("🏆 Acertaram e ganharam 10 pontos: "+", ".join(vencedores) if vencedores else "Ninguém escolheu a opção sorteada. Ninguém pontuou.")
    enviar(chat_id,msg); mostrar_ranking(chat_id)

def votar_ia(chat_id,usuario,opcao):
    p=isso_partidas.get(str(chat_id))
    if not p or p["fechada"]: return False
    uid=str(usuario.get("id"));
    if uid in p["votos"]: enviar(chat_id,"Você já votou nesta rodada!"); return True
    p["votos"][uid]={"opcao":opcao,"nome":nome_jogador(usuario)}; enviar(chat_id,f"🗳️ Voto registrado para {opcao}!"); return True

# ------------------------------------------------------------------
# ACERTE PELO EMOJI
# ------------------------------------------------------------------
EMOJIS=[("🧛‍♂️ 🩸 🌙","Diário de um Vampiro"),("🚢 🧊 💔","Titanic"),("🧙‍♂️ ⚡ 🏰","Harry Potter"),("👑 💎 🐝","Bridgerton"),("🦑 🎮 🔴","Round 6"),("🕷️ 🧑‍🎓 🕸️","Homem-Aranha"),("🧊 👸 ❄️ ⛄","Frozen"),("💰 🏦 🎭","La Casa de Papel"),("🦇 🌃 🦸‍♂️","Batman"),("🧟‍♂️ 🚶‍♂️ 🌎","The Walking Dead"),("👽 🚲 🌌","Stranger Things"),("🐠 🔍 🌊","Procurando Nemo"),("🦁 👑 🌅","O Rei Leão"),("🎤 💃 🏆","Hannah Montana"),("🧞‍♂️ 🪔 🕌","Aladdin"),("🧑‍⚕️ 🏥 ❤️","Grey's Anatomy"),("🧛‍♂️ 🐺 🌕","The Vampire Diaries"),("🧸 🤠 🚀","Toy Story")]
def iniciar_emoji(chat_id):
    p=emoji_partidas.get(str(chat_id))
    if p and not p["resolvido"]: return enviar(chat_id,"Ainda existe um emoji sem resposta! Tentem descobrir primeiro.")
    pergunta=random.choice(EMOJIS); emoji_partidas[str(chat_id)]={"emoji":pergunta[0],"resposta":pergunta[1],"resolvido":False}
    enviar(chat_id,f"🎭 ACERTE PELO EMOJI!\n\n{pergunta[0]}\n\nQuem descobrir primeiro ganha 10 pontos!\nRespondam no grupo. Use /emoji para iniciar outro desafio.")

def verificar_emoji(chat_id,usuario,texto):
    p=emoji_partidas.get(str(chat_id))
    if not p or p["resolvido"] or texto.startswith("/"): return
    if normalizar(texto)==normalizar(p["resposta"]):
        p["resolvido"]=True; dar_pontos(chat_id,usuario,10)
        enviar(chat_id,f"🎉 {nome_jogador(usuario)} acertou!\nResposta: {p['resposta']}\n+10 pontos!")

# ------------------------------------------------------------------
# BULLSHIT - cartas privadas, anúncio e desafio no grupo
# ------------------------------------------------------------------
VALORES=["Ás","2","3","4","5","6","7","8","9","10","Valete","Dama","Rei"]
NAIPES=["♠️","♥️","♦️","♣️"]
def carta_nome(c): return f"{c[0]} {c[1]}"
def enviar_mao_bullshit(g,uid):
    p=bullshit_partidas.get(str(g)); jogador=next((x for x in p["jogadores"] if x["id"]==str(uid)),None) if p else None
    if not jogador: return
    chat=privados.get(str(uid))
    if not chat: return
    msg="🃏 SUA MÃO NO BULLSHIT\n\n"+"\n".join(f"{i+1}. {carta_nome(c)}" for i,c in enumerate(jogador["mao"]))
    msg+="\n\nToque nas cartas que quer selecionar e depois em Confirmar jogada."
    teclado=[[botao(f"{i+1}. {carta_nome(c)}",f"bs_sel:{g}:{i}")] for i,c in enumerate(jogador["mao"])]
    teclado.append([botao("✅ Confirmar jogada",f"bs_ok:{g}")])
    enviar(chat,msg,teclado)

def criar_bullshit(chat_id,usuario):
    g=str(chat_id)
    if g in bullshit_partidas and not bullshit_partidas[g]["fim"]: return enviar(chat_id,"Já existe uma sala de Bullshit neste grupo.")
    bullshit_partidas[g]={"jogadores":[],"iniciado":False,"fim":False,"vez":0,"alvo":0,"monte":[],"descarte":[],"jogada":None,"selecionadas":{}}
    entrar_bullshit(chat_id,usuario)
    enviar(chat_id,"🃏 SALA DE BULLSHIT ABERTA!\nEntrem pelo botão abaixo ou usem /entrarbullshit. Quando todos estiverem prontos, use /comecarbullshit.",[[botao("🙋 Participar",f"bs_join:{g}")]])

def entrar_bullshit(chat_id,usuario):
    g=str(chat_id); p=bullshit_partidas.get(g)
    if not p or p["iniciado"]: return enviar(chat_id,"Não há sala aberta para entrar.")
    uid=str(usuario.get("id"))
    if any(x["id"]==uid for x in p["jogadores"]): return enviar(chat_id,"Você já está na partida!")
    if uid not in privados:
        enviar(chat_id,f"{nome_jogador(usuario)}, abra @DesafioDasPalavrasBot no privado e aperte Iniciar (/start). Depois volte e entre novamente."); return
    p["jogadores"].append({"id":uid,"nome":nome_jogador(usuario),"mao":[]})
    enviar(chat_id,f"✅ {nome_jogador(usuario)} entrou no Bullshit! ({len(p['jogadores'])} jogadores)")

def comecar_bullshit(chat_id):
    g=str(chat_id); p=bullshit_partidas.get(g)
    if not p or p["iniciado"]: return enviar(chat_id,"Abra uma sala primeiro com /iniciarbullshit.")
    if len(p["jogadores"])<2: return enviar(chat_id,"São necessários pelo menos 2 jogadores.")
    if len(p["jogadores"])>10: return enviar(chat_id,"O limite é 10 jogadores.")
    deck=[(v,n) for v in VALORES for n in NAIPES]; random.shuffle(deck)
    for i,c in enumerate(deck): p["jogadores"][i%len(p["jogadores"])]["mao"].append(c)
    p["iniciado"]=True; p["vez"]=0; p["alvo"]=0
    enviar(chat_id,"🃏 BULLSHIT COMEÇOU!\nCada pessoa recebeu suas cartas no privado. A sequência começa com Ás, depois 2, 3... até Rei e volta ao Ás. No seu turno, selecione cartas no privado e confirme. O bot anuncia a quantidade e o valor declarado. Quem desconfiar toca em Desafiar jogada antes da próxima jogada.")
    enviar_turno_bs(g)
    for j in p["jogadores"]: enviar_mao_bullshit(g,j["id"])

def enviar_turno_bs(g):
    p=bullshit_partidas[g]
    if p["fim"]: return
    j=p["jogadores"][p["vez"]]
    enviar(int(g),f"🎯 Vez de {j['nome']}!\nO valor da rodada é {VALORES[p['alvo']]}. Selecione suas cartas no privado e confirme.")

def confirmar_bs(g,uid):
    p=bullshit_partidas.get(g)
    if not p or not p["iniciado"] or p["fim"]: return "Partida não está ativa."
    j=p["jogadores"][p["vez"]]
    if j["id"]!=str(uid): return "Ainda não é sua vez."
    inds=sorted(set(p["selecionadas"].get(str(uid),[])),reverse=True)
    if not inds: return "Selecione pelo menos uma carta primeiro."
    if len(inds)>4 or any(i<0 or i>=len(j["mao"]) for i in inds): return "Seleção inválida."
    jogadas=[j["mao"].pop(i) for i in inds]; jogadas.reverse()
    p["jogada"]={"uid":str(uid),"nome":j["nome"],"cartas":jogadas,"declarado":p["alvo"]}
    p["selecionadas"][str(uid)]=[]
    teclado=[[botao("🚨 Desafiar jogada",f"bs_challenge:{g}")],[botao("➡️ Continuar (ninguém duvidou)",f"bs_next:{g}")]]
    enviar(int(g),f"🃏 {j['nome']} colocou {len(jogadas)} carta(s) e declarou {VALORES[p['alvo']]}!\nAlguém desconfia?",teclado)
    return "Jogada anunciada no grupo!"

def avancar_bs(g):
    p=bullshit_partidas[g]; p["vez"]=(p["vez"]+1)%len(p["jogadores"]); p["alvo"]=(p["alvo"]+1)%13
    enviar_turno_bs(g); enviar_mao_bullshit(g,p["jogadores"][p["vez"]]["id"])

def continuar_bs(chat_id):
    g=str(chat_id); p=bullshit_partidas.get(g)
    if not p or not p.get("jogada"):
        return enviar(chat_id,"Não há jogada aguardando continuação.")
    jog=p["jogada"]
    p["descarte"].extend(jog["cartas"])
    jogador=next(x for x in p["jogadores"] if x["id"]==jog["uid"])
    p["jogada"]=None
    if not jogador["mao"]:
        p["fim"]=True
        dar_pontos(chat_id,{"id":jogador["id"],"first_name":jogador["nome"]},10)
        enviar(chat_id,f"🏆 {jogador['nome']} venceu o Bullshit! +10 pontos!")
        mostrar_ranking(chat_id)
        return
    avancar_bs(g)

def desafiar_bs(chat_id,usuario):
    g=str(chat_id); p=bullshit_partidas.get(g)
    if not p or not p["jogada"]: return enviar(chat_id,"Não há jogada para desafiar.")
    jog=p["jogada"]; eh_verdade=all(c[0]==VALORES[jog["declarado"]] for c in jog["cartas"])
    alvo=next(x for x in p["jogadores"] if x["id"]==jog["uid"])
    desafiante=str(usuario.get("id"))
    if not any(x["id"]==desafiante for x in p["jogadores"]):
        return enviar(chat_id,"Só quem está participando da partida pode desafiar!")
    if desafiante==jog["uid"]: return enviar(chat_id,"Você não pode desafiar sua própria jogada!")
    if eh_verdade:
        desafiante_j=next((x for x in p["jogadores"] if x["id"]==desafiante),None)
        if desafiante_j: desafiante_j["mao"].extend(jog["cartas"]+p["descarte"])
        texto=f"✅ {jog['nome']} estava falando a verdade! {nome_jogador(usuario)} pegou o monte."
    else:
        alvo["mao"].extend(jog["cartas"]+p["descarte"])
        texto=f"❌ {jog['nome']} estava blefando! {jog['nome']} pega o monte."
    cartas="\n".join(carta_nome(c) for c in jog["cartas"])
    enviar(chat_id,f"🔍 DESAFIO REVELADO!\nCartas jogadas:\n{cartas}\n\n{texto}")
    p["descarte"]=[]; p["jogada"]=None
    if not alvo["mao"] and eh_verdade:
        p["fim"]=True; dar_pontos(chat_id,{"id":alvo["id"],"first_name":alvo["nome"]},10); enviar(chat_id,f"🏆 {alvo['nome']} venceu o Bullshit! +10 pontos!"); mostrar_ranking(chat_id); return
    p["vez"]=(p["jogadores"].index(alvo)+1)%len(p["jogadores"])
    p["alvo"]=(p["alvo"]+1)%13
    enviar_turno_bs(g); enviar_mao_bullshit(g,p["jogadores"][p["vez"]]["id"])

# ------------------------------------------------------------------
# UNO - cartas no privado e controles por botões
# ------------------------------------------------------------------
CORES=["Vermelho","Amarelo","Verde","Azul"]
EMOJI_COR={"Vermelho":"🔴","Amarelo":"🟡","Verde":"🟢","Azul":"🔵"}
def deck_uno():
    d=[]
    for cor in CORES:
        d.append((cor,"0"))
        for v in ["1","2","3","4","5","6","7","8","9","Pular","Inverter","+2"]: d.extend([(cor,v),(cor,v)])
    for v in ["Coringa","+4"]: d.extend([("Preto",v)]*4)
    random.shuffle(d); return d

def criar_uno(chat_id,usuario):
    g=str(chat_id)
    if g in uno_partidas and not uno_partidas[g]["fim"]: return enviar(chat_id,"Já existe uma sala de UNO neste grupo.")
    uno_partidas[g]={"jogadores":[],"iniciado":False,"fim":False,"vez":0,"sentido":1,"monte":deck_uno(),"descarte":[],"cor":None,"comprou":False,"uno":{}}
    entrar_uno(chat_id,usuario)
    enviar(chat_id,"🎴 SALA DE UNO ABERTA!\nEntrem pelo botão ou usem /entraruno. Quando estiverem prontos, /comecaruno.",[[botao("🙋 Participar",f"uno_join:{g}")]])

def entrar_uno(chat_id,usuario):
    g=str(chat_id); p=uno_partidas.get(g)
    if not p or p["iniciado"]: return enviar(chat_id,"Não há sala aberta para entrar.")
    uid=str(usuario.get("id"))
    if any(x["id"]==uid for x in p["jogadores"]): return enviar(chat_id,"Você já está na partida!")
    if len(p["jogadores"])>=10: return enviar(chat_id,"UNO aceita no máximo 10 jogadores.")
    if uid not in privados: return enviar(chat_id,f"{nome_jogador(usuario)}, abra @DesafioDasPalavrasBot no privado e aperte Iniciar (/start). Depois entre novamente.")
    p["jogadores"].append({"id":uid,"nome":nome_jogador(usuario),"mao":[]}); enviar(chat_id,f"✅ {nome_jogador(usuario)} entrou no UNO! ({len(p['jogadores'])} jogadores)")

def comecar_uno(chat_id):
    g=str(chat_id); p=uno_partidas.get(g)
    if not p or p["iniciado"]: return enviar(chat_id,"Abra uma sala com /uno primeiro.")
    if len(p["jogadores"])<2: return enviar(chat_id,"São necessários pelo menos 2 jogadores.")
    for _ in range(7):
        for j in p["jogadores"]: j["mao"].append(p["monte"].pop())
    while True:
        c=p["monte"].pop()
        if c[0]!="Preto": p["descarte"].append(c); p["cor"]=c[0]; break
        p["monte"].insert(0,c)
    p["iniciado"]=True
    enviar(chat_id,f"🎴 UNO COMEÇOU! Cada jogador recebeu 7 cartas no privado. Cor inicial: {EMOJI_COR[p['cor']]} {p['cor']}. Use os botões no privado para jogar. Regra simplificada: +4 pode ser usado a qualquer momento.")
    anunciar_turno_uno(g)
    for j in p["jogadores"]: enviar_mao_uno(g,j["id"])

def carta_uno_txt(c): return f"{EMOJI_COR.get(c[0],'🌈')} {c[1]}" if c[0]!="Preto" else f"🌈 {c[1]}"
def enviar_mao_uno(g,uid):
    p=uno_partidas.get(str(g)); j=next((x for x in p["jogadores"] if x["id"]==str(uid)),None) if p else None
    if not j or str(uid) not in privados: return
    msg=f"🎴 SUA MÃO NO UNO\nCor atual: {EMOJI_COR[p['cor']]} {p['cor']}\n\n"+"\n".join(f"{i+1}. {carta_uno_txt(c)}" for i,c in enumerate(j["mao"]))
    teclado=[[botao(f"{i+1}. {carta_uno_txt(c)}",f"uno_card:{g}:{i}")] for i,c in enumerate(j["mao"])]
    teclado.append([botao("🃏 Comprar carta",f"uno_draw:{g}")])
    enviar(privados[str(uid)],msg,teclado)

def carta_valida(p,c):
    topo=p["descarte"][-1]
    return c[0]=="Preto" or c[0]==p["cor"] or c[1]==topo[1]

def anunciar_turno_uno(g):
    p=uno_partidas[g]; j=p["jogadores"][p["vez"]]
    enviar(int(g),f"🎯 Vez de {j['nome']}!\nCarta na mesa: {carta_uno_txt(p['descarte'][-1])}\nCor atual: {EMOJI_COR[p['cor']]} {p['cor']}. Confira suas cartas no privado.")

def avancar_uno(g,passos=1):
    p=uno_partidas[g]; p["vez"]=(p["vez"]+p["sentido"]*passos)%len(p["jogadores"]); p["comprou"]=False; anunciar_turno_uno(g); enviar_mao_uno(g,p["jogadores"][p["vez"]]["id"])

def jogar_carta_uno(g,uid,idx):
    p=uno_partidas.get(g)
    if not p or not p["iniciado"] or p["fim"]: return "UNO não está ativo."
    j=p["jogadores"][p["vez"]]
    if j["id"]!=str(uid): return "Ainda não é sua vez."
    if idx<0 or idx>=len(j["mao"]): return "Essa carta não existe na sua mão."
    c=j["mao"][idx]
    if not carta_valida(p,c): return "Essa carta não combina com a cor ou o símbolo atual."
    j["mao"].pop(idx); p["descarte"].append(c)
    if c[0]!="Preto": p["cor"]=c[0]
    if len(j["mao"])==1:
        p["uno"][j["id"]]=False
        enviar(int(g),f"⚠️ {j['nome']} ficou com UMA carta! Não esqueça de apertar GRITAR UNO no privado ou alguém pode acusar!")
    else: p["uno"][j["id"]]=True
    if not j["mao"]:
        p["fim"]=True; dar_pontos(g,{"id":j["id"],"first_name":j["nome"]},10); enviar(int(g),f"🏆 {j['nome']} venceu o UNO! +10 pontos!"); mostrar_ranking(int(g)); return "Você venceu!"
    efeito=c[1]
    if efeito in ["Coringa","+4"]:
        teclado=[[botao(cor,f"uno_color:{g}:{cor}")] for cor in CORES]
        enviar(privados[str(uid)],"Escolha a cor que ficará valendo:",teclado)
        p["pendente"]={"efeito":efeito,"uid":str(uid)}
        return "Escolha a cor no botão enviado no privado."
    if efeito=="Inverter":
        p["sentido"]*=-1
        avancar_uno(g,2 if len(p["jogadores"])==2 else 1)
    elif efeito=="Pular": avancar_uno(g,2 if len(p["jogadores"])==2 else 1)
    elif efeito=="+2":
        prox=(p["vez"]+p["sentido"])%len(p["jogadores"]); p["jogadores"][prox]["mao"].extend([p["monte"].pop() for _ in range(min(2,len(p["monte"])))])
        enviar(int(g),f"➕ {p['jogadores'][prox]['nome']} compra 2 cartas e perde a vez."); avancar_uno(g,2)
    else: avancar_uno(g)
    return "Carta jogada!"

def comprar_uno(g,uid):
    p=uno_partidas.get(g)
    if not p or not p["iniciado"] or p["fim"]: return "UNO não está ativo."
    j=p["jogadores"][p["vez"]]
    if j["id"]!=str(uid): return "Ainda não é sua vez."
    if p["comprou"]: return "Você já comprou nesta vez. Use Passar se não puder jogar."
    if not p["monte"]: return "O monte acabou."
    j["mao"].append(p["monte"].pop()); p["comprou"]=True; enviar_mao_uno(g,uid)
    return "Carta comprada. Se ela não servir, use /passar no privado."

def escolher_cor_uno(g,uid,cor):
    p=uno_partidas.get(g); pend=p.get("pendente") if p else None
    if not pend or pend["uid"]!=str(uid): return "Não há escolha de cor pendente."
    p["cor"]=cor; efeito=pend["efeito"]; p["pendente"]=None
    enviar(int(g),f"🌈 {cor} agora é a cor! {nome_jogador({'first_name':next(x['nome'] for x in p['jogadores'] if x['id']==str(uid))})} escolheu.")
    if efeito=="+4":
        prox=(p["vez"]+p["sentido"])%len(p["jogadores"]); p["jogadores"][prox]["mao"].extend([p["monte"].pop() for _ in range(min(4,len(p["monte"])))])
        enviar(int(g),f"➕ {p['jogadores'][prox]['nome']} compra 4 cartas e perde a vez."); avancar_uno(g,2)
    else: avancar_uno(g)
    return "Cor escolhida!"

# ------------------------------------------------------------------
# VERDADE OU DESAFIO
# ------------------------------------------------------------------
VERDADES = [
    "Qual foi a maior vergonha que você já passou?",
    "Qual mania sua quase ninguém conhece?",
    "Qual foi a maior mentira boba que você já contou?",
    "Qual música você ama, mas tem vergonha de admitir?",
    "Qual foi a coisa mais impulsiva que você já fez?",
    "Quem do grupo você escolheria para uma viagem de última hora?",
    "Quem do grupo você acha que sobreviveria melhor em uma ilha deserta?",
    "Quem do grupo você beijaria? Só responda se estiver confortável.",
    "Já teve algum crush em alguém daqui? Se quiser, conte quem.",
    "Quem do grupo você acha mais estiloso(a)?",
    "Qual foi o encontro mais estranho que você já teve?",
    "Já stalkeou alguém por muito tempo?",
    "Qual foi a desculpa mais esfarrapada que você já usou para sair de um rolê?",
    "Qual personagem fictício seria seu par perfeito?",
    "Qual é uma opinião sua que sempre gera discussão?",
    "Se pudesse trocar de vida com alguém por um dia, quem seria?",
    "Qual foi a última coisa que te fez rir até chorar?",
    "Qual talento inútil você gostaria de ter?",
    "Qual foi a maior gafe que você já cometeu em público?",
    "Se tivesse que apagar um aplicativo do celular para sempre, qual seria?",
    "Qual foi a coisa mais infantil que você fez recentemente?",
    "Quem do grupo seria o pior companheiro de reality show? Por quê?",
    "Qual segredo inofensivo você nunca contou ao grupo?",
    "Qual foi a maior loucura que já fez por amizade?",
    "Se sua vida fosse uma novela, qual seria o título?",
]
DESAFIOS = [
    "Faça uma declaração dramática de amor para um objeto que estiver perto de você.",
    "Mande no grupo uma cantada tão ruim que dê a volta e fique boa.",
    "Fale como apresentador(a) de reality show até sua próxima mensagem.",
    "Escreva uma frase normal como se estivesse tendo um surto de novela mexicana.",
    "Mande três emojis que resumam sua personalidade e deixe o grupo adivinhar.",
    "Imite por texto uma pessoa muito famosa e deixe o grupo tentar descobrir.",
    "Conte uma história inventada de 3 linhas em que você é um(a) vilão(ã).",
    "Escolha alguém do grupo e faça um elogio sincero.",
    "Troque sua foto de perfil por um meme por 10 minutos (se quiser).",
    "Mande um áudio de até 10 segundos cantando o refrão de uma música (se puder).",
    "Escreva uma mensagem como se estivesse terminando um namoro com sua comida favorita.",
    "Faça uma propaganda exagerada de um objeto que está ao seu alcance.",
    "Use apenas emojis para contar como foi seu dia; o grupo tenta decifrar.",
    "Escreva uma cantada usando o nome de alguém do grupo, sem marcar se a pessoa não quiser.",
    "Finja que está concorrendo à presidência do grupo e faça seu discurso.",
    "Mande uma frase motivacional como se fosse um coach muito dramático.",
    "Descreva seu último lanche como se fosse uma crítica gastronômica chique.",
    "Faça uma cena de ciúmes de novela, totalmente fictícia, em uma única mensagem.",
    "__SORTEAR_ALVO__duelo de trava-línguas; os dois podem passar.",
    "Peça para outro participante escolher um emoji e invente uma história com ele.",
    "Faça uma rima improvisada com o nome de outro participante.",
    "Mande uma mensagem de bom dia como se fosse um(a) rei/rainha medieval.",
    "Escreva uma mini declaração de amor para o Icarus como se fosse protagonista de novela.",
]
DESAFIO_RARO = "Posta na nota do Instagram: ‘Eu amo o Icarus ❤️’. Depois volte aqui e confirme se cumpriu! O bot não consegue publicar por você."

def vd_entrar(chat_id, usuario):
    g=str(chat_id); p=vd_partidas.setdefault(g,{"jogadores":[],"rodada":None})
    uid=str(usuario.get("id"))
    if any(j["id"]==uid for j in p["jogadores"]): return enviar(chat_id,"Você já está na lista do Verdade ou Desafio!")
    p["jogadores"].append({"id":uid,"nome":nome_jogador(usuario),"username":usuario.get("username")})
    enviar(chat_id,f"🙋 {nome_jogador(usuario)} entrou no Verdade ou Desafio! ({len(p['jogadores'])} participantes)")

def vd_sair(chat_id, usuario):
    g=str(chat_id); p=vd_partidas.get(g); uid=str(usuario.get("id"))
    if not p or not any(j["id"]==uid for j in p["jogadores"]): return enviar(chat_id,"Você não está na lista do Verdade ou Desafio.")
    p["jogadores"]=[j for j in p["jogadores"] if j["id"]!=uid]
    enviar(chat_id,"Você saiu da lista do Verdade ou Desafio.")

def vd_iniciar(chat_id):
    g=str(chat_id); p=vd_partidas.get(g)
    if not p or len(p["jogadores"])<2: return enviar(chat_id,"Entrem primeiro com /entrar. São necessários pelo menos 2 participantes.")
    if p.get("rodada"): return enviar(chat_id,"Já existe uma rodada em andamento. A pessoa sorteada precisa escolher ou passar.")
    escolhido=random.choice(p["jogadores"])
    p["rodada"]={"uid":escolhido["id"],"nome":escolhido["nome"],"fase":"escolha"}
    enviar(chat_id,f"🎲 VERDADE OU DESAFIO!\n\nA pessoa sorteada foi: {escolhido['nome']}!\nEscolha uma opção:",[[botao("💬 Verdade",f"vd:v:{g}"),botao("🔥 Desafio",f"vd:d:{g}")]])

def vd_escolher(chat_id, uid, tipo):
    g=str(chat_id); p=vd_partidas.get(g); rodada=p.get("rodada") if p else None
    if not rodada: return "Não há rodada ativa. Use /vd."
    if rodada["uid"]!=str(uid): return "Só a pessoa sorteada pode escolher."
    if rodada["fase"]!="escolha": return "Você já escolheu nesta rodada."
    rodada["fase"]=tipo
    if tipo=="v":
        pergunta=random.choice(VERDADES); rodada["tipo"]="verdade"; rodada["texto"]=pergunta
        enviar(chat_id,f"💬 VERDADE para {rodada['nome']}:\n\n{pergunta}\n\nResponda no grupo e confirme ou passe.",[[botao("✅ Respondi",f"vd:ok:{g}"),botao("⏭️ Passar",f"vd:pass:{g}")]])
    else:
        desafio=DESAFIO_RARO if random.random()<0.035 else random.choice(DESAFIOS)
        if desafio.startswith("__SORTEAR_ALVO__"):
            outros=[j for j in p["jogadores"] if j["id"]!=str(uid)]
            if outros:
                alvo=random.choice(outros)
                mencao="@"+alvo["username"] if alvo.get("username") else alvo["nome"]
                desafio=f"{mencao}, você foi escolhido(a)! Faça um duelo de trava-línguas com {rodada['nome']}; os dois podem passar."
            else:
                desafio="Faça um trava-línguas três vezes seguidas sem errar (ou passe)."
        rodada["tipo"]="desafio"; rodada["texto"]=desafio
        enviar(chat_id,f"🔥 DESAFIO para {rodada['nome']}:\n\n{desafio}\n\nVocê pode cumprir ou passar.",[[botao("✅ Cumpri",f"vd:ok:{g}"),botao("⏭️ Passar",f"vd:pass:{g}")]])
    return "Escolha registrada!"

def vd_finalizar(chat_id, uid, cumpriu):
    g=str(chat_id); p=vd_partidas.get(g); r=p.get("rodada") if p else None
    if not r: return "Não há rodada ativa."
    if r["uid"]!=str(uid): return "Só a pessoa sorteada pode confirmar ou passar."
    nome=r["nome"]; p["rodada"]=None
    enviar(chat_id,(f"✅ {nome} confirmou que cumpriu/respondeu!" if cumpriu else f"⏭️ {nome} preferiu passar. Tudo certo!")+"\n\nUse /vd para sortear a próxima pessoa.")
    return "Rodada encerrada!"

# ------------------------------------------------------------------
# AJUDA E PROCESSAMENTO DE MENSAGENS
# ------------------------------------------------------------------
AJUDA=("🎮 MANUAL DOS JOGOS\n\n"
"💬 VERDADE OU DESAFIO\nNo grupo: /entrar para participar, /sair para sair e /vd para sortear alguém. A pessoa sorteada escolhe Verdade ou Desafio pelos botões e pode passar. Para entrar no sorteio, cada participante precisa se cadastrar.\n\n"
"🔤 DESAFIO DAS PALAVRAS\nNo grupo: /jogar inicia um tema aleatório. Respondam como 1. Sorry. /dica revela letras de todas as respostas (até 3 dicas); /pular 1 pula uma resposta; /pulartema troca o tema; /temas lista os temas. Pontos por acerto: 20, 15, 10 ou 5 conforme as dicas usadas.\n\n"
"🤔 ISSO OU AQUILO\nNo grupo: /issoouaquilo. Cada pessoa vota mandando 1 ou 2. O bot sorteia secretamente a opção vencedora. /resultado encerra a votação e revela quem ganhou 10 pontos. Cada pessoa só vota uma vez.\n\n"
"🎭 ACERTE PELO EMOJI\nNo grupo: /emoji. Descubram o filme/série representado pelos emojis. A primeira pessoa que acertar ganha 10 pontos. Depois use /emoji para outro desafio.\n\n"
"🃏 BULLSHIT (blefe)\n1) Cada jogador abre @DesafioDasPalavrasBot no privado e aperta Iniciar (/start) uma vez. 2) No grupo, /iniciarbullshit abre a sala; os outros entram com /entrarbullshit ou botão Participar. 3) /comecarbullshit distribui cartas no privado. 4) Na sua vez, abra a mensagem privada, toque nas cartas que quer jogar e depois em Confirmar jogada. O bot anuncia no grupo quantas cartas você declarou do valor da rodada. 5) Quem desconfiar toca em Desafiar jogada no grupo. O bot revela as cartas: se houve blefe, quem blefou pega o monte; se era verdade, quem desafiou pega o monte. Vence quem ficar sem cartas numa jogada não contestada. Partida para 2 a 10 pessoas.\n\n"
"🎴 UNO\n1) Todos abrem o privado do bot e apertam Iniciar (/start) uma vez. 2) No grupo: /uno abre sala; /entraruno ou botão Participar entra; /comecaruno inicia com 2 a 10 pessoas. 3) As 7 cartas chegam no privado. Na sua vez, toque numa carta válida (mesma cor ou símbolo; coringa vale sempre). Se não tiver, toque Comprar carta; se não puder jogar a carta comprada, use /passar no privado. Coringa e +4 pedem escolha de cor no botão. Pular, Inverter, +2 e +4 aplicam seus efeitos. Ao ficar com uma carta, use /gritaruno no privado; outro jogador pode usar /acusaruno no grupo antes da próxima jogada para aplicar penalidade de 2 cartas. Primeiro a acabar as cartas vence. Regra simplificada: +4 pode ser usado a qualquer momento.\n\n"
"🏆 /ranking mostra a pontuação compartilhada de todos os jogos.\n/ajuda mostra este manual. Os dados e o ranking ficam temporariamente na memória do serviço e podem ser apagados quando o Render reiniciar.")

def processar_mensagem(m):
    chat=m.get("chat",{}); cid=chat.get("id"); tipo=chat.get("type"); user=m.get("from",{}); uid=str(user.get("id")); texto=(m.get("text") or "").strip()
    if not texto: return
    cmd=texto.split()[0].split("@")[0].lower()
    if tipo=="private":
        if cmd=="/start":
            privados[uid]=cid; enviar(cid,"❤️ Prontinho! Seu privado está liberado. Quando você entrar em uma partida de cartas no grupo, suas cartas chegarão aqui.\n\nComandos: /mao (Bullshit), /ajuda.");
            # Se entrou numa sala antes de iniciar o privado, registra automaticamente.
            return
        if cmd in ("/ajuda", "/regras", "/regrasbullshit", "/regrasuno", "/regrasisso", "/regrasemoji"): return enviar(cid,AJUDA)
        if cmd=="/mao":
            for g,p in bullshit_partidas.items():
                if p["iniciado"] and any(x["id"]==uid for x in p["jogadores"]): return enviar_mao_bullshit(g,uid)
            for g,p in uno_partidas.items():
                if p["iniciado"] and any(x["id"]==uid for x in p["jogadores"]): return enviar_mao_uno(g,uid)
            return enviar(cid,"Você não está em uma partida de cartas ativa.")
        if cmd=="/passar":
            for g,p in uno_partidas.items():
                if p["iniciado"] and not p["fim"] and p["jogadores"][p["vez"]]["id"]==uid:
                    if not p["comprou"]: return enviar(cid,"Compre uma carta antes de passar.")
                    avancar_uno(g); return enviar(cid,"Vez passada!")
            return enviar(cid,"Não é sua vez no UNO.")
        if cmd=="/gritaruno":
            for g,p in uno_partidas.items():
                j=next((x for x in p["jogadores"] if x["id"]==uid),None) if p.get("iniciado") else None
                if j and len(j["mao"])==1: p["uno"][uid]=True; return enviar(cid,"📣 UNO registrado! Você está protegido.")
            return enviar(cid,"Você precisa estar com exatamente uma carta para gritar UNO.")
        if cmd=="/jogar":
            # No privado, /jogar só seleciona cartas para Bullshit, nunca inicia palavras.
            return enviar(cid,"No Bullshit, use os botões das cartas que recebeu e depois Confirmar jogada.\nNo Desafio das Palavras, /jogar é usado no grupo.")
        return
    # Grupo
    if cmd=="/start": return enviar(cid,"Olá! Use /ajuda para ver todos os jogos.")
    if cmd in ("/ajuda", "/regras", "/regrasbullshit", "/regrasuno", "/regrasisso", "/regrasemoji"): return enviar(cid,AJUDA)
    if cmd=="/jogar":
        if cid in partidas and not partidas[cid]["finalizada"]: enviar(cid,"Já existe uma rodada em andamento! Termine ou use /pulartema.")
        else: iniciar_partida(cid)
    elif cmd=="/dica": pedir_dica(cid)
    elif cmd=="/pular": pular_item(cid,texto)
    elif cmd=="/pulartema": pular_tema(cid)
    elif cmd=="/ranking": mostrar_ranking(cid)
    elif cmd=="/temas": enviar(cid,"📚 TEMAS DISPONÍVEIS:\n\n"+"\n".join("• "+t["nome"] for t in TEMAS))
    elif cmd=="/issoouaquilo": iniciar_ia(cid)
    elif cmd=="/resultado": resultado_ia(cid)
    elif cmd=="/emoji": iniciar_emoji(cid)
    elif cmd=="/iniciarbullshit": criar_bullshit(cid,user)
    elif cmd=="/entrarbullshit": entrar_bullshit(cid,user)
    elif cmd=="/comecarbullshit": comecar_bullshit(cid)
    elif cmd in ("/duvidar","/mentira"): desafiar_bs(cid,user)
    elif cmd=="/entrar": vd_entrar(cid,user)
    elif cmd=="/sair": vd_sair(cid,user)
    elif cmd=="/vd": vd_iniciar(cid)
    elif cmd=="/uno": criar_uno(cid,user)
    elif cmd=="/entraruno": entrar_uno(cid,user)
    elif cmd=="/comecaruno": comecar_uno(cid)
    elif cmd=="/acusaruno":
        uid_alvo=next((uid for uid,ch in []),None)
        # Acusação exige alguém que esteja com uma carta e não tenha gritado UNO.
        p=uno_partidas.get(str(cid));
        if not p or not p["iniciado"]: enviar(cid,"Não há UNO ativo.")
        else:
            alvo=next((j for j in p["jogadores"] if len(j["mao"])==1 and not p["uno"].get(j["id"],False)),None)
            if alvo:
                alvo["mao"].extend([p["monte"].pop() for _ in range(min(2,len(p["monte"])))])
                p["uno"][alvo["id"]]=True; enviar(cid,f"🚨 {alvo['nome']} não gritou UNO e comprou 2 cartas de penalidade!"); enviar_mao_uno(str(cid),alvo["id"])
            else: enviar(cid,"Ninguém pode ser acusado de UNO neste momento.")
    elif not texto.startswith("/"):
        if texto in ("1", "2") and votar_ia(cid,user,int(texto)):
            return
        verificar_resposta(cid,user,texto)
        verificar_emoji(cid,user,texto)

# ------------------------------------------------------------------
# CALLBACKS DOS BOTÕES
# ------------------------------------------------------------------
def processar_callback(c):
    data=c.get("data",""); user=c.get("from",{}); uid=str(user.get("id")); msg=c.get("message",{}); chat_id=msg.get("chat",{}).get("id"); cbid=c.get("id")
    try:
        partes=data.split(":"); acao=partes[0]
        if acao=="vd":
            if partes[1] in ("v","d"):
                editar_callback(cbid,vd_escolher(chat_id,uid,partes[1]))
            elif partes[1] in ("ok","pass"):
                editar_callback(cbid,vd_finalizar(chat_id,uid,partes[1]=="ok"))
        elif acao=="bs_join":
            entrar_bullshit(chat_id,user); editar_callback(cbid,"Pedido processado!")
        elif acao=="uno_join":
            entrar_uno(chat_id,user); editar_callback(cbid,"Pedido processado!")
        elif acao=="bs_sel":
            g=partes[1]; idx=int(partes[2]); p=bullshit_partidas.get(g)
            j=next((x for x in p["jogadores"] if x["id"]==uid),None) if p else None
            if not j: return editar_callback(cbid,"Você não está nesta partida.")
            selecionados=p["selecionadas"].setdefault(uid,[])
            if idx in selecionados: selecionados.remove(idx)
            else: selecionados.append(idx)
            editar_callback(cbid,"Seleção atualizada. Confirme quando terminar.")
        elif acao=="bs_ok":
            editar_callback(cbid,confirmar_bs(partes[1],uid))
        elif acao=="bs_challenge":
            desafiar_bs(chat_id,user); editar_callback(cbid,"Desafio realizado!")
        elif acao=="bs_next":
            continuar_bs(chat_id); editar_callback(cbid,"Próxima jogada!")
        elif acao=="uno_card":
            editar_callback(cbid,jogar_carta_uno(partes[1],uid,int(partes[2])))
        elif acao=="uno_draw":
            editar_callback(cbid,comprar_uno(partes[1],uid))
        elif acao=="uno_color":
            editar_callback(cbid,escolher_cor_uno(partes[1],uid,partes[2]))
        else: editar_callback(cbid,"Botão não reconhecido.")
    except Exception as e:
        print("Erro callback:",e); editar_callback(cbid,"Ops! Não consegui processar. Tente novamente.")

@app.route("/",methods=["GET"])
def inicio(): return "Bot de jogos está funcionando!"

@app.route("/webhook",methods=["POST"])
def webhook():
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token")!=WEBHOOK_SECRET: return "Não autorizado",403
    dados=request.get_json(silent=True) or {}
    try:
        if dados.get("message"): processar_mensagem(dados["message"])
        elif dados.get("callback_query"): processar_callback(dados["callback_query"])
    except Exception as e: print("Erro ao processar atualização:",e)
    return "OK",200

def configurar_webhook():
    if not BOT_TOKEN or not RENDER_URL:
        print("Configure BOT_TOKEN e RENDER_EXTERNAL_URL."); return
    telegram("setWebhook",{"url":RENDER_URL.rstrip("/")+"/webhook","secret_token":WEBHOOK_SECRET,"allowed_updates":["message","callback_query"]})

configurar_webhook()
