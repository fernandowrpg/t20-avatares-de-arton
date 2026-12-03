# Extrai as fichas dos 20 avatares do PDF de Deuses de Arton e gera os documentos de ator (src/avatares/*.json).
# Uso: python tools/extrair.py "C:/caminho/T20-Deuses-de-Arton-v1-1.pdf"
# Retratos: coloque assets/retratos/<chave>.webp (ex.: tanna-toh.webp) e rode de novo; a ficha e o token passam a usá-lo.
# Os ataques, o ND e os nomes das habilidades ficam na tabela AVATARES abaixo (o PDF tem duas colunas e não
# dá para confiar na ordem do texto para isso). O resto (defesas, PV, perícias, texto das habilidades) vem do PDF.
import hashlib
import html
import json
import os
import re
import sys
import unicodedata

import pymupdf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, "src", "avatares")
RETRATOS = os.path.join(RAIZ, "assets", "retratos")
MODULO = "t20-avatares-de-arton"

# (nome, ataque, dano, tipo de dano, crítico, dano extra "2d12 luz" ou "")
AVATARES = {
    "aharadak": dict(deus="Aharadak", pagina=153, nd="S", cor="#b3123a", habilidades=[
        "Carapaça Suprema", "Domínio sobre o Tempo", "Insanidade da Tormenta", "Invocar Lefeu",
        "Poder sobre a Realidade", "Percepção Perfeita", "Presentes Rubros", "Telepatia", "Terror Absoluto"],
        cac=[("Sete garras", 67, "4d10+31", "corte", "19", "")]),
    "allihanna": dict(deus="Allihanna", pagina=157, nd="20", cor="#4f8a3a", habilidades=[
        "Arsenal Natural", "Centelha Divina", "Deusa dos Animais", "Forma Natural", "Voz da Natureza"],
        cac=[("Arsenal natural: Cauda", 54, "8d12+29", "impacto", "x2", ""),
             ("Arsenal natural: Chifres", 54, "10d10+24", "perfuracao", "x2", ""),
             ("Arsenal natural: Garra", 54, "6d12+31", "corte", "19", ""),
             ("Arsenal natural: Mordida", 54, "8d12+28", "perfuracao", "x3", ""),
             ("Arsenal natural: Tentáculo", 54, "6d10+39", "impacto", "x2", "")]),
    "arsenal": dict(deus="Arsenal", pagina=161, nd="18", cor="#8c8f96", habilidades=[
        "Acessar Arsenal", "Algibeira Infinita", "Centelha Divina", "Extinção", "Plano de Contigência", "Varrer"],
        cac=[("Martelo dos Trovões", 49, "8d8+36", "impacto", "19/x3", "8d6 eletricidade"),
             ("Holy Avenger x2", 49, "6d12+36", "corte", "18", "")]),
    "azgher": dict(deus="Azgher", pagina=165, nd="S", cor="#e0a526", habilidades=[
        "Aquele-que-Tudo-Vê", "Centelha Divina", "Escaramuça Vigilante", "Presença Calorosa", "Tempestade Solar",
        "Todo Ouro Pertence a Azgher"],
        cac=[("Labareda x2", 58, "3d6+38", "corte", "15/x3", "6d6 fogo"),
             ("Raio de Sol x2", 58, "4d8+38", "perfuracao", "x2", "2d12 luz")],
        ad=[("Mensageiro do Deserto x2", 58, "4d12+45", "perfuracao", "x2", "6d6 fogo")]),
    "hyninn": dict(deus="Hyninn", pagina=169, nd="19", cor="#3f9e8f", habilidades=[
        "Ataque Furtivo", "Centelha Divina", "Ferramentas Ladinas", "Forma de Macaco", "Ladrão Divino",
        "No Bolso Dói Mais", "Roubar Essência", "Roubo Descarado", "O Deus Certo Para o Trabalho"],
        cac=[("Falso Amigo x2", 50, "1d4+30", "perfuracao", "19", "")],
        ad=[("Falso Amigo (arremesso)", 50, "1d4+30", "perfuracao", "19", "")]),
    "kallyadranoch": dict(deus="Kallyadranoch", pagina=173, nd="20", cor="#c0262d", habilidades=[
        "Ajoelhem-se Perante Mim", "Aura Aterradora", "Cálice", "Centelha Divina", "Majestade Altiva",
        "Metamorfose Dracônica", "Servos de Kallyadranoch", "Sopro Supremo", "Tomar Poder"],
        cac=[("Mordida", 52, "5d12+50", "perfuracao", "17/x3", ""),
             ("Duas garras", 50, "4d10+35", "corte", "19", "")]),
    "khalmyr": dict(deus="Khalmyr", pagina=177, nd="S", cor="#3b6fc4", habilidades=[
        "Centelha Divina", "Cura Pelas Mãos", "“Eu Tenho o Tabuleiro.”", "Julgamento dos Culpados",
        "Julgamento dos Inocentes", "Pilar da Criação", "Rhumnam", "Ver Além da Mentira"],
        cac=[("Rhumnam x4", 58, "6d6+40", "corte", "18", "6d8 luz")],
        ad=[("Rhumnam (arremesso)", 58, "6d6+40", "corte", "x4", "6d8 luz")]),
    "lena": dict(deus="Lena", pagina=181, nd="20", cor="#e9e4c9", habilidades=[
        "Abençoar a Chegada", "Aura de Vida", "Centelha Divina", "Transferir Vitalidade"], cac=[]),
    "lin-wu": dict(deus="Lin-Wu", pagina=185, nd="19", cor="#c33b2e", habilidades=[
        "Centelha Divina", "Dragão Divino", "Explosão de Relâmpagos", "Kiai Celestial", "Mil Cortes",
        "Punir a Desonra"],
        cac=[("Kaminari x2", 54, "36+36", "corte", "17/x3", "30 eletricidade"),
             ("Duas garras", 52, "24+16", "corte", "18", "")]),
    "marah": dict(deus="Marah", pagina=189, nd="19", cor="#e58fb5", habilidades=[
        "Bênção da Calmaria", "Coração Gentil", "Centelha Divina", "Faça Amor, Não Faça Guerra",
        "Incitar Paixão", "Música da Calmaria"], cac=[]),
    "megalokk": dict(deus="Megalokk", pagina=193, nd="20", cor="#7a4a26", habilidades=[
        "Agarrar Aprimorado", "Engolir", "Incontível", "Presas Monstruosas", "Presença Selvagem",
        "Rasgar Montanhas", "Titânico", "Veneno"],
        cac=[("Mordida x4", 54, "4d20+20", "perfuracao", "17/x3", ""),
             ("Duas garras", 54, "2d20+20", "corte", "19/x3", "")]),
    "nimb": dict(deus="Nimb", pagina=197, nd="S+", cor="#9b4fd1", habilidades=[
        "Aura Caótica Derradeira", "Centelha Divina", "“Eu Movo as Peças!”", "Mimsicais Dados Frumiosos",
        "óDiO aO PRevIsíVEl", "Ou Não", "Sorrelfliflo Galunflante", "Sorte e Azar"], cac=[],
        ajustes={"percepcao": 21, "sab": 10}),
    "oceano": dict(deus="Oceano", pagina=201, nd="S", cor="#1f7fa8", nome="Avatar do Oceano", habilidades=[
        "Caçador Submarino", "Centelha Divina", "Dominar as Tempestades", "Forma Animal", "Golpe Tempestuoso",
        "Mar em Fúria", "Onda Colossal", "Voz dass Marés"],
        cac=[("Dente do Leviatã x4", 58, "4d8+50", "perfuracao", "x2", "4d12 frio")],
        ad=[("Jato d’água x6", 58, "2d12+35", "impacto", "x2", "2d12 frio")]),
    "sszzaas": dict(deus="Sszzaas", pagina=205, nd="19", cor="#3d8b3d", habilidades=[
        "Ataque Furtivo", "Centelha Divina", "Falso Amigo", "Manto do Traidor", "Reviravolta",
        "Senhor da Intriga", "Trocar de Pele", "Veneno"],
        cac=[("Inoculadora", 52, "1d4+31", "perfuracao", "15/x4", "")]),
    "tanna-toh": dict(deus="Tanna-Toh", pagina=209, nd="20", cor="#3a6ea5", habilidades=[
        "Centelha Divina", "Compartilhar Conhecimento", "Golpe Semântico", "Mestra da Verdade",
        "Plantar Curiosidade", "Poder das Histórias"],
        cac=[("Cajado do poder", 54, "1d6+20", "impacto", "x2", "")]),
    "tenebra": dict(deus="Tenebra", pagina=213, nd="S", cor="#4b2a6b", habilidades=[
        "Centelha Divina", "Deusa das Trevas", "Dominação Sombria", "Drenar Sangue", "Filhos da Trevas",
        "Hordas dos Mortos", "Manto da Noite", "Olhos Sombrios", "Presença Majestosa"],
        cac=[("Mordida", 55, "3d8+35", "perfuracao", "x4", "2d12 trevas"),
             ("Garra x4", 52, "3d10+30", "corte", "18", "2d12 trevas")]),
    "thwor": dict(deus="Thwor", pagina=217, nd="18", cor="#8a2b1a", habilidades=[
        "Centelha Divina", "Discurso Impactante", "Encarnação do Mundo Como Deve Ser", "O Ayrrak",
        "Ordens de Ataque", "Presença Motivadora"],
        cac=[("Machado de guerra x3", 49, "4d10+20", "corte", "15/x3", "")]),
    "thyatis": dict(deus="Thyatis", pagina=221, nd="19", cor="#e8641c", habilidades=[
        "Armas Abençoadas", "Canto da Fênix", "Centelha Divina", "Destino Reescrito", "Fogo Purificador",
        "Não Há Morte", "Telepatia Inata", "Visão Flamejante"],
        cac=[("Mordida", 52, "5d10+30", "perfuracao", "x2", "20d6+30 fogo"),
             ("Duas garras", 52, "5d8+30", "corte", "x2", "")]),
    "valkaria": dict(deus="Valkaria", pagina=225, nd="S+", cor="#c9a227", habilidades=[
        "Alcançar o Infinito", "Aventureira Mística", "Centelha Divina", "Livre Como a Ambição", "Passo Divino",
        "Mudança Encarnada"],
        cac=[("Exploradora x4", 65, "8d8+35", "corte", "16", "6d8 luz")]),
    "wynna": dict(deus="Wynna", pagina=229, nd="S", cor="#6c5ce7", habilidades=[
        "Carícia Mágica", "Centelha Divina", "Conjuração Tríplice", "Metamagia Suprema", "Sem Atalhos",
        "Visão da Magia", "Vivificar Magia"],
        cac=[("Belo Presente", 54, "1d4+11", "perfuracao", "19", "")]),
}

TAM = {"minúsculo": "min", "pequeno": "peq", "médio": "med", "grande": "gra", "enorme": "eno", "colossal": "col"}
TIPO = {"monstro": "mon", "humanoide": "hum", "morto-vivo": "mor", "construto": "con", "espírito": "esp",
        "espirito": "esp", "animal": "ani"}
DANOS = ["acido", "corte", "eletricidade", "essencia", "fogo", "frio", "impacto", "luz", "psiquico",
         "perfuracao", "trevas"]
PERICIAS = {"acrobacia": "acro", "adestramento": "ades", "atletismo": "atle", "atuação": "atua",
            "cavalgar": "cava", "conhecimento": "conh", "cura": "cura", "diplomacia": "dipl",
            "enganação": "enga", "furtividade": "furt", "guerra": "guer", "intimidação": "inti",
            "intuição": "intu", "investigação": "inve", "jogatina": "joga", "ladinagem": "ladi",
            "luta": "luta", "misticismo": "mist", "nobreza": "nobr", "pilotagem": "pilo",
            "pontaria": "pont", "religião": "reli", "sobrevivência": "sobr", "ofício": "ofi0"}
PER_ATR = {"acro": "des", "ades": "car", "atle": "for", "atua": "car", "cava": "des", "conh": "int",
           "cura": "sab", "dipl": "car", "enga": "car", "fort": "con", "furt": "des", "guer": "int",
           "inic": "des", "inti": "car", "intu": "sab", "inve": "int", "joga": "car", "ladi": "des",
           "luta": "for", "mist": "int", "nobr": "int", "ofi0": "int", "perc": "sab", "pilo": "des",
           "pont": "des", "refl": "des", "reli": "sab", "sobr": "sab", "vont": "sab"}
EXECUCAO = {"padrão": "action", "movimento": "move", "reação": "reaction", "livre": "free", "completa": "full"}


def norm(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()


def gid(*partes):
    h = hashlib.sha256((MODULO + ":" + ":".join(partes)).encode()).hexdigest()
    alfa = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    n = int(h, 16)
    return "".join(alfa[(n >> (6 * i)) % 62] for i in range(16))


def num(v, padrao=0):
    m = re.search(r"-?\d[\d.]*", str(v))
    return int(m.group().replace(".", "")) if m else padrao


def limpar(texto):
    """Junta as linhas do PDF num parágrafo: tira hifenização, marcas de página e o ícone 'e' no fim."""
    linhas = []
    for l in texto.split("\n"):
        l = l.rstrip()
        if re.fullmatch(r"\s*ND\s+\S+\s*", l) or not l.strip():
            continue
        linhas.append(l)
    t = ""
    for l in linhas:
        if t.endswith("-") and not t.endswith(" -") and re.match(r"[a-zà-ú]", l.strip()):
            t = t[:-1] + l.strip()
        else:
            t = (t + " " + l.strip()) if t else l.strip()
    t = re.sub(r"\s+e$", "", t.strip())
    t = re.sub(r"\s+e\s+(?=•|\d\))", " ", t)
    return re.sub(r"\s{2,}", " ", t).replace("\t", " ").strip()


def paragrafos(texto):
    """Quebra listas (•, 1), 2)...) em parágrafos/itens HTML."""
    partes = re.split(r"\s*(?=•\s|\b[1-7]\)\s)", texto)
    cab, itens = partes[0], [p.lstrip("• ").strip() for p in partes[1:] if p.strip()]
    out = f"<p>{html.escape(cab)}</p>"
    if itens:
        out += "<ul>" + "".join(f"<li>{html.escape(i)}</li>" for i in itens) + "</ul>"
    return out


def bloco_do_pdf(doc, pagina):
    """Texto da ficha a partir do título 'Avatar d? ...' até a próxima página (as fichas ocupam 1-2 páginas)."""
    txt = doc[pagina - 1].get_text()
    m = re.search(r"^Avatar d[aeo] .+?\t", txt, re.M)
    if not m:
        raise SystemExit(f"Título do avatar não encontrado na página {pagina}")
    bloco = txt[m.start():]
    if "Tesouro" not in bloco:
        bloco += "\n" + doc[pagina].get_text()
    # marca d'água pessoal do PDF (nome e e-mail do comprador) não entra no módulo
    return "\n".join(l for l in bloco.split("\n") if "@" not in l)


def campo(bloco, rotulo, ate):
    m = re.search(rotulo + r"(.*?)(?=" + ate + ")", bloco, re.S)
    return limpar(m.group(1)) if m else ""


def separar_habilidades(corpo, nomes):
    """Corta o texto das habilidades nos nomes dados, procurando cada nome no início de uma linha, em ordem."""
    linhas = corpo.split("\n")
    inicios = []
    pos = 0
    for nome in nomes:
        alvo = norm(nome)
        achou = None
        for i in range(pos, len(linhas)):
            if norm(linhas[i].strip()).startswith(alvo):
                achou = i
                break
        if achou is None:
            raise SystemExit(f"Habilidade não encontrada: {nome}")
        inicios.append(achou)
        pos = achou + 1
    res = []
    for k, nome in enumerate(nomes):
        fim = inicios[k + 1] if k + 1 < len(nomes) else len(linhas)
        texto = limpar("\n".join(linhas[inicios[k]:fim]))
        texto = texto[len(nome):].strip() if norm(texto).startswith(norm(nome)) else texto
        texto = texto.lstrip(". ")
        exe = re.match(r"\(([^)]+)\)\s*", texto)
        tipo = exe.group(1) if exe else ""
        if exe:
            texto = texto[exe.end():]
        res.append({"nome": nome.strip("“”"), "tipo": tipo, "descricao": texto})
    return res


def ler_tesouro(bloco):
    """Texto depois de 'Tesouro' até o ponto final fora de parênteses."""
    m = re.search(r"Tesouro\.?\s+", bloco)
    if not m:
        return ""
    nivel, fim = 0, len(bloco)
    for i in range(m.end(), len(bloco)):
        c = bloco[i]
        nivel += (c == "(") - (c == ")")
        if c == "." and nivel == 0:
            fim = i + 1
            break
    return limpar(bloco[m.end():fim])


def resist_vazia():
    return {"value": 0, "base": 0, "bonus": [], "imunidade": False, "vulnerabilidade": False, "excecao": 0,
            "danoPorDado": False}


def pericia(chave, total=0, atr=0, metade=0, treinado=False, rotulo=""):
    return {"value": 0, "atributo": PER_ATR.get(chave, "int"), "outros": int(total) - atr - metade if total else 0,
            "treinado": False, "st": False, "pda": False, "size": False, "condi": 0, "bonus": [],
            "custom": bool(rotulo), "label": rotulo}


def critico(c):
    cm, cx = 20, 2
    if "/" in c:
        a, b = c.split("/")
        cm, cx = num(a), num(b)
    elif c.startswith("x"):
        cx = num(c)
    else:
        cm = num(c)
    return cm, cx


def arma(chave, a, distancia, i):
    nome, atk, dano, tipo, crit, extra = a
    cm, cx = critico(crit)
    partes = [[dano, tipo, ""]]
    if extra:
        m = re.match(r"(\S+)\s+(\S+)", extra)
        partes.append([m.group(1), next((d for d in DANOS if d in norm(m.group(2))), ""), ""])
    desc = f"<p>{html.escape(nome)}: ataque +{atk}, dano {html.escape(dano)} ({tipo})" + \
           (f" mais {html.escape(extra)}" if extra else "") + f", crítico {html.escape(crit)}.</p>"
    return {
        "_id": gid(chave, "arma", str(i)), "name": nome, "type": "arma",
        "img": "icons/skills/ranged/arrow-flying-white-blue.webp" if distancia else
        "icons/skills/melee/strike-sword-steel-yellow.webp",
        "system": {
            "description": {"value": desc, "unidentified": ""}, "source": "Deuses de Arton", "equipado": 1,
            "equipado2": {"slot": 0, "type": "hand"}, "carregado": True, "peso": 0, "espacos": 0, "qtd": 1,
            "preco": 0, "pv": {"value": 0, "max": 0}, "rd": 0,
            "rolls": [
                {"name": "Ataque", "key": "ataque0", "type": "ataque",
                 "parts": [["1d20", "", ""], [str(atk), "", ""]], "versatil": "", "adaptavel": ""},
                {"name": "Dano", "key": "dano1", "type": "dano", "parts": partes, "versatil": "", "adaptavel": ""}],
            "criticoM": cm, "criticoX": cx, "alcance": "", "tipoUso": "sim",
            "propriedades": {k: False for k in ["ada", "agi", "alo", "arr", "dst", "dms", "dup", "lev", "mun", "ver",
                                                "des", "hib"]},
            "origin": "", "tags": [], "chatFlavor": "",
            "ativacao": {"custo": None, "condicao": "", "execucao": "", "qtd": "", "special": ""},
            "consume": {"amount": None, "mpMultiplier": False, "type": "", "target": ""}, "chatGif": "",
            "proficiencia": "natural", "proposito": "distancia" if distancia else "corpo-a-corpo",
            "empunhadura": "leve", "size": "normal", "ataques": 0, "rolltags": [], "automationtags": [],
            "enableAutoUpgrades": True},
        "effects": [], "flags": {MODULO: {"avatar": chave}}, "sort": 100000 + i}


def poder(chave, h, i):
    execucao = next((v for k, v in EXECUCAO.items() if norm(k) in norm(h["tipo"])), "")
    desc = (f"<p><em>{html.escape(h['tipo'])}</em></p>" if h["tipo"] else "") + paragrafos(h["descricao"])
    return {
        "_id": gid(chave, "poder", h["nome"]), "name": h["nome"], "type": "poder",
        "img": "icons/magic/symbols/runes-star-orange.webp",
        "system": {"description": {"value": desc, "unidentified": ""}, "source": "Deuses de Arton",
                   "ativacao": {"execucao": execucao, "custo": 0, "qtd": "", "condicao": "", "special": ""},
                   "duracao": {"value": 0, "units": "inst", "special": ""}, "range": {"value": None, "units": ""},
                   "efeito": "", "alcance": "none", "area": "",
                   "resistencia": {"pericia": "", "atributo": "", "bonus": 0, "txt": ""}, "rolls": [],
                   "tipo": "racial", "subtipo": "", "origin": "", "tags": [], "chatFlavor": "", "chatGif": "",
                   "rolltags": [], "automationtags": []},
        "effects": [], "flags": {MODULO: {"avatar": chave}}, "sort": 200000 + i}


def metros(txt, chave):
    m = re.search(chave + r"\D{0,12}?(\d+(?:,\d)?)\s*m", txt, re.I)
    return float(m.group(1).replace(",", ".")) if m else 0


def ator(chave, spec, bloco):
    nome = spec.get("nome", f"Avatar de {spec['deus']}")
    linhas = bloco.split("\n")
    tipo_tam = linhas[1].strip()
    ajustes = spec.get("ajustes", {})

    m = re.search(r"For (\S+), Des (\S+), Con (\S+), Int (\S+), Sab (\S+), Car (\S+)", bloco)
    at = dict(zip(["for", "des", "con", "int", "sab", "car"], (num(x) for x in m.groups())))
    at.update({k: v for k, v in ajustes.items() if k in at})

    ini = num(campo(bloco, r"Iniciativa ", r","))
    sentidos_txt = campo(bloco, r"Iniciativa [^,]+,\s*", r"\nDefesa")
    perc = ajustes.get("percepcao") or num(re.search(r"Percepção ([^,\n]+)", sentidos_txt).group(1))
    sentidos_extra = ", ".join(s.strip() for s in sentidos_txt.split(",")[1:])
    defesa_txt = campo(bloco, r"\nDefesa ", r"\nPontos de Vida")
    defesa = num(defesa_txt)
    fort, refl, vont = (num(re.search(r + r" ([+-]?\d+)", defesa_txt).group(1)) for r in ("Fort", "Ref", "Von"))
    especiais = ", ".join(defesa_txt.split(",")[4:]).strip()
    pv = num(campo(bloco, r"Pontos de Vida ", r"\n"))
    desl = campo(bloco, r"Deslocamento ", r"\n(?:Corpo|À Dist|ND|[A-ZÁÉ][a-zà-ú]+ [A-Za-zà-ú]|“)")
    corpo = bloco.split("\n")
    # habilidades: do fim dos ataques até a linha de atributos
    i_ini = next(i for i, l in enumerate(corpo) if l.startswith("Deslocamento"))
    i_fim = next(i for i, l in enumerate(corpo) if re.match(r"For \S+, Des \S+, Con ", l))
    habil = separar_habilidades("\n".join(corpo[i_ini + 1:i_fim]), spec["habilidades"])
    pericias_txt = campo(bloco, r"\nPerícias ", r"\n(?:Equipamento|Tesouro)")
    equip = campo(bloco, r"\nEquipamento ", r"\. ?\n?\s*Tesouro|Tesouro")
    tesouro = ler_tesouro(bloco)
    # quadros de artefato depois do Tesouro
    m_tes = re.search(r"\nTesouro", bloco)
    resto = bloco[m_tes.end():] if m_tes else ""
    resto = resto.split("\n", 1)[1] if "\n" in resto else ""
    artefatos = limpar(resto) if "Artefato" in resto or "Outras Armas" in resto else ""

    metade = 10  # ND 20: metade do nível para perícias
    per = {k: pericia(k) for k in PER_ATR}
    per["inic"] = pericia("inic", ini, at["des"], metade)
    per["perc"] = pericia("perc", perc, at["sab"], metade)
    per["fort"] = pericia("fort", fort, at["con"], metade)
    per["refl"] = pericia("refl", refl, at["des"], metade)
    per["vont"] = pericia("vont", vont, at["sab"], metade)
    if spec["cac"]:
        per["luta"] = pericia("luta", spec["cac"][0][1], at["for"], metade)
    if spec.get("ad"):
        per["pont"] = pericia("pont", spec["ad"][0][1], at["des"], metade)
    for p in re.split(r",\s*(?![^()]*\))", pericias_txt):
        mm = re.match(r"(.+?)\s*\+\s*(\d+)", p.strip())
        if not mm:
            continue
        nome_p = mm.group(1).strip()
        k = PERICIAS.get(nome_p.lower().split(" (")[0])
        if not k:
            continue
        rotulo = nome_p if k == "ofi0" else ""
        # perícia treinada: o sistema soma +6 de treino no nível 20
        per[k] = pericia(k, int(mm.group(2)) - 6, at[PER_ATR[k]], metade, rotulo=rotulo)
        per[k]["treinado"] = True

    res = {k: resist_vazia() for k in ["perda", *DANOS, "dano"]}
    rd = re.search(r"(?:redução de dano|resistência a dano) (\d+)", defesa_txt)
    if rd:
        res["dano"]["value"] = int(rd.group(1))
    imun = re.search(r"imunidade a ([^,]+(?:,[^,]+?)*?)(?:, (?:maior|redução|resistência|não pode)|$)", defesa_txt)
    if imun:
        for d in DANOS:
            if d in norm(imun.group(1)):
                res[d]["imunidade"] = True

    sent_norm = norm(sentidos_extra)
    sentidos = [k for k, t in [("escuro", "escuro"), ("penumbra", "penumbra"), ("cegas", "cegas"), ("faro", "faro")]
                if t in sent_norm]
    tam = next((v for k, v in TAM.items() if k in tipo_tam.lower()), "med")
    tipo = next((v for k, v in TIPO.items() if tipo_tam.lower().startswith(k)), "esp")
    walk = num(desl) if re.match(r"\s*\d", desl) else 0
    cd = num(re.search(r"CD (\d+)", "\n".join(h["descricao"] for h in habil)).group(1)) if \
        re.search(r"CD (\d+)", "\n".join(h["descricao"] for h in habil)) else 50

    itens = [arma(chave, a, False, i) for i, a in enumerate(spec["cac"])] + \
            [arma(chave, a, True, 50 + i) for i, a in enumerate(spec.get("ad", []))] + \
            [poder(chave, h, i) for i, h in enumerate(habil)]
    aid = gid(chave)
    for it in itens:
        it["_key"] = f"!actors.items!{aid}.{it['_id']}"

    fmt = lambda xs: "; ".join(f"{a[0]} +{a[1]} ({a[2]}{' mais ' + a[5] if a[5] else ''}, {a[4]})" for a in xs)
    bio = [f"<p><strong>ND {spec['nd']}</strong> — {html.escape(tipo_tam)}. <em>Deuses de Arton, p. {spec['pagina']}.</em></p>",
           f"<p><strong>Sentidos:</strong> {html.escape(sentidos_extra or '—')}. "
           f"<strong>Deslocamento:</strong> {html.escape(desl)}.</p>",
           f"<p><strong>Defesas especiais:</strong> {html.escape(especiais)}</p>",
           f"<p><strong>Perícias:</strong> {html.escape(pericias_txt)}</p>"]
    if equip:
        bio.append(f"<p><strong>Equipamento:</strong> {html.escape(equip)}</p>")
    if artefatos:
        bio.append(f"<h3>Artefatos</h3><p>{html.escape(artefatos)}</p>")
    img = f"modules/{MODULO}/assets/retratos/{chave}.webp" if os.path.exists(
        os.path.join(RETRATOS, f"{chave}.webp")) else "icons/svg/mystery-man.svg"
    tamanho_token = {"min": 0.5, "peq": 1, "med": 1, "gra": 2, "eno": 3, "col": 4}[tam]

    return {
        "_id": aid, "name": nome, "type": "npc", "img": img, "folder": None,
        "system": {
            "atributos": {k: {"value": 0, "bonus": 0, "base": v, "racial": 0} for k, v in at.items()},
            "attributes": {
                "cd": cd,
                "pv": {"value": pv, "min": -pv // 2, "max": pv, "temp": 0},
                "pm": {"value": 0, "min": 0, "max": 0, "temp": 0},
                "movement": {"burrow": {"base": metros(desl, "escava"), "bonus": []},
                             "climb": {"base": metros(desl, "escala"), "bonus": []},
                             "fly": {"base": metros(desl, "voo"), "bonus": []},
                             "swim": {"base": metros(desl, "nata"), "bonus": []},
                             "walk": {"base": walk, "bonus": []}, "unit": "m", "hover": False, "tags": []},
                "defesa": {"base": defesa - at["des"], "value": 0, "outros": 0, "atributo": "des", "pda": 0,
                           "bonus": [], "condi": 0},
                "sentidos": {"value": sentidos, "custom": ""},
                "conjuracao": "sab", "nivel": {"value": 20, "xp": {"value": 0, "pct": 0, "proximo": 0}},
                "nd": spec["nd"] if spec["nd"] in ("18", "19") else "20",
                "carga": {"value": 0, "base": 10, "bonus": [], "max": 0, "pct": 0, "encumbered": False,
                          "atributo": "for", "limit": 0}, "treino": 0},
            "detalhes": {"biography": {"value": "".join(bio), "public": ""}, "raca": "", "tipo": tipo,
                         "divindade": spec["deus"], "equipamento": equip, "resistencias": especiais,
                         "tesouro": tesouro, "role": "solo", "origem": "", "ataquescac": fmt(spec["cac"]),
                         "movimento": desl, "ataquesad": fmt(spec.get("ad", []))},
            "tracos": {"tamanho": tam, "resistencias": res, "ic": {"value": [], "custom": ""},
                       "idiomas": {"value": ["comum"]}, "profArmaduras": {"value": []}, "profArmas": {"value": []}},
            "dinheiro": {"tl": 0, "to": 0, "tp": 0, "tc": 0},
            "pericias": per,
        },
        "items": itens, "effects": [],
        "flags": {"tormenta20": {"version": "1.5.015"},
                  MODULO: {"avatar": chave, "deus": spec["deus"], "nd": spec["nd"], "cor": spec["cor"]}},
        "prototypeToken": {"name": nome, "actorLink": True, "disposition": 1, "displayBars": 20,
                           "displayName": 20, "bar1": {"attribute": "attributes.pv"},
                           "bar2": {"attribute": "attributes.pm"}, "width": tamanho_token, "height": tamanho_token,
                           "texture": {"src": img}},
        "sort": 0,
        "_key": "!actors!" + aid,
    }


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__ or "Informe o caminho do PDF de Deuses de Arton.")
    doc = pymupdf.open(sys.argv[1])
    os.makedirs(SRC, exist_ok=True)
    for f in os.listdir(SRC):
        os.remove(os.path.join(SRC, f))
    resumo = []
    for chave, spec in AVATARES.items():
        a = ator(chave, spec, bloco_do_pdf(doc, spec["pagina"]))
        json.dump(a, open(os.path.join(SRC, f"{chave}.json"), "w", encoding="utf-8", newline="\n"),
                  ensure_ascii=False, indent=1)
        s = a["system"]
        resumo.append(f"{a['name']:<26} ND {spec['nd']:<3} PV {s['attributes']['pv']['max']:>5}  "
                      f"Def {s['attributes']['defesa']['base'] + s['atributos']['des']['base']:>3}  "
                      f"{len(a['items'])} itens")
    print("\n".join(resumo))


if __name__ == "__main__":
    main()
