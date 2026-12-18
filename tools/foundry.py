#!/usr/bin/env python3
"""Construye la aventura de MR- El Reinado del Terror para CoC7 (Foundry v13-v14):
  _data/aventura.json          Adventure (diarios con el libro y tiradas enlazadas, actores, objetos, escenas, listas de audio)
  content/direccion-es.json    paquete de MR- Dirección (música, efectos, figuras y ayudas por escena; motivos; relojes; hitos)
Entradas: content/libro.json (tools/texto.py), tools/datos.py, tools/ayudas.py, assets/ (tools/arte.py, tools/audio.py).
Uso: python3 tools/foundry.py   y después   node scripts/build.mjs"""
import hashlib, html, json, re, shutil, sys
from collections import Counter
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools")); sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
import marca  # noqa: E402
from fichas import fichas  # noqa: E402
from datos import ACTORES, BASE, hab_info, TOMOS, OBJETOS, ITEM_ICONO  # noqa: E402
from ayudas import AYUDAS, MAPAS  # noqa: E402

MOD = "mr-reinado-del-terror"
TITULO = "MR- El Reinado del Terror"
VERSION = json.loads((R / "module.json").read_text())["version"] if (R / "module.json").exists() else "1.0.0"
A = lambda rel: f"modules/{MOD}/assets/{rel}"
CREDITOS = json.load(open(R / "content" / "creditos-audio.json"))
ALF = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def fid(clave):
    n = int(hashlib.sha256(f"{MOD}:{clave}".encode()).hexdigest(), 16); s = ""
    for _ in range(16): n, r = divmod(n, 62); s += ALF[r]
    return s


# ---------------------------------------------------------------- carpetas
P1, INT, P2 = "Primera parte · 1789", "Interludio · La Revolución", "Segunda parte · 1794"
CARPETAS = [("Actor", "Investigadores", "#2c4257"), ("Actor", "París, 1789", "#7a5c1e"), ("Actor", "París, 1794", "#8c1c24"),
            ("Actor", "Criaturas", "#3d1a2a"), ("Actor", "Otros personajes", "#4d4d4d"),
            ("Item", "Tomos y objetos de los Mitos", "#3d1a2a"), ("Item", "Armas", "#2c4257"),
            ("Scene", "Introducción", "#3a3a3a"), ("Scene", P1, "#7a5c1e"), ("Scene", INT, "#2c4257"), ("Scene", P2, "#8c1c24"),
            ("Scene", "Planos del Guardián", "#4d4d4d"), ("JournalEntry", TITULO, "#8c1c24"), ("Playlist", TITULO, "#8c1c24")]
FOLD = {(t, n): fid(f"carpeta:{t}:{n}") for t, n, _ in CARPETAS}


def carpetas():
    return [{"_id": FOLD[(t, n)], "name": n, "type": t, "folder": None, "sorting": "m", "sort": (i + 1) * 1000, "color": c,
             "flags": {MOD: {"carpeta": n}}} for i, (t, n, c) in enumerate(CARPETAS)]


# ---------------------------------------------------------------- limpieza del texto extraído
TXT = lambda h: re.sub(r"<[^>]+>", "", h).strip()
# rótulos de las portadillas que el OCR toma por títulos
FUERA = {"2", "Apéndice A", "Y MONSTRUOS", "APÊNDICE B", "C", "D", "IDEAS PARA", "AVENTURAS", "CRONOLOGÍA Y", "BIBLIOGRAFIA",
         "OCUPACIONES", "PERSONAJES", "SEGUNDA PARTE:", "INFORMACIÓN PARA EL GUARDIÁN:", "1789", "1794", "PRIMERA PARTE:",
         "INTRODUCCIÓN PARA LOS JUGADORES:"}
# arranques de capítulo: la capitular y la primera línea en versalitas que el OCR no lee (transcritos de la página)
ARRANQUES = [
    (r"^Urien que .*?DIVIDIDO\.", "Una época de revueltas, intriga y horror en un país dividido. Mientras los ricos disfrutan de sus paseos al aire libre y los"),
    (r"^L harato: .*?GUARDIÁN, narrativo: El hombre de la carreta\)", "El juego comienza con una detallada narración del Guardián, que traslada a los investigadores "
     "hasta 1794 (ver <b>Prólogo narrativo: El hombre de la carreta</b>)"),
    (r"^I N ESTA SECCIÓN .*? dián puede", "En esta sección se ofrece un resumen de los turbulentos acontecimientos que aún estarían por llegar en 1789. El Guardián puede"),
    (r"^AN PASADO CINCO AÑOS DESDE QUE LOS ACONTECIMIENTOS", "Han pasado cinco años desde que los acontecimientos"),
    (r"^STA SELECCIÓN .*? DEL aquellos", "Esta selección de ocupaciones adaptada a la Francia del siglo XVIII ofrece un mayor abanico de trasfondos para todos aquellos"),
    (r"^Lee Cidini .*?INTRIGAS, de Chulhu", "La Francia revolucionaria es un hervidero de intrigas, escándalo e idealismo; una época tumultuosa en la que los Mitos de Cthulhu"),
]
CAMBIA = {"VERSALLES EN 1789 Se": "Versalles en 1789", "PARÍS DURANTE LOS": "París durante los días del Terror", "SEGUNDA PARTE": "Información para el Guardián",
          "LA COSA DE LA BASTILLA (1789)": "La cosa de la Bastilla (1789)", "ARRESTO, JUICIOY EJECUCIÓN": "Arresto, juicio y ejecución",
          "¿DONDE HABÉIS SERVIDO?": "¿Dónde habéis servido?"}
# títulos menores que merecen página propia en el diario
PAGINA = ("PRÓLOGO DE 1794", "POISSY", "LEY Y ORDEN DURANTE LA REVOLUCIÓN", "PREGUNTAS PERTINENTES", "TRAS LA PISTA DE RIGAULT",
          "EN BUSCA DE DIETRICH ZANN", "LA LOCURA DE DIETRICH ZANN", "LA MÚSICA DEL MÁS ALLÁ", "CONCLUSIÓN", "LOS INVESTIGADORES", "EL EJÉRCITO REAL")


def libro():
    out = []
    for b in json.load(open(R / "content" / "libro.json")):
        t = TXT(b["html"])
        if b["tipo"] in ("h2", "h3", "p") and t in FUERA and len(t) < 32: continue
        if b["tipo"] == "h2" and t == "DÍAS DEL TERROR": continue
        if b["tipo"] == "h2" and t.startswith("La infoben"): b = dict(b, tipo="p", html="Los pobres sufren el aumento del desempleo y la inflación. En la capital, el pan se raciona y la")
        if t in CAMBIA: b = dict(b, html=CAMBIA[t])
        if b["html"].startswith("APENDICE I "): b = dict(b, html=b["html"][11:])   # cabecera de página colada por el OCR
        if t == "PRÓLOGO DE 1794": b = dict(b, html="Introducción para los jugadores: prólogo de 1794")
        for rx, nuevo in ARRANQUES:
            if re.search(rx, b["html"]): b = dict(b, html=re.sub(rx, nuevo, b["html"]))
        if out and b["tipo"] == "p" and out[-1]["tipo"] == "p" and out[-1]["html"].endswith(" y los") and b["html"][:1].islower():
            out[-1] = dict(out[-1], html=out[-1]["html"] + " " + b["html"]); continue
        if b["tipo"] == "h3" and t in PAGINA: b = dict(b, tipo="h2")
        out.append(b)
    out = fichas(out)   # Apéndice A: fichas como en el libro (tools/fichas.py)
    # párrafo partido por un recuadro o una cita intercalada: se une y el recuadro pasa detrás
    i = 0
    while i < len(out):
        if out[i]["tipo"] == "p" and not re.search(r"[.:?!»)…]\s*$", TXT(out[i]["html"])):
            k = i + 1
            while k < len(out) and k - i <= 25 and (out[k]["tipo"] in ("caja", "lectura", "nota", "li", "tabla")
                                                    or out[k]["tipo"] == "p" and len(TXT(out[k]["html"])) < 80): k += 1
            if k > i + 1 and k < len(out) and out[k]["tipo"] == "p" and len(TXT(out[k]["html"])) >= 80 \
                    and (out[k]["html"][:1].islower() or re.search(r"\b(de|del|la|las|el|los|en|y|a|con|que|por|un|una)\s*$", TXT(out[i]["html"]))):
                out[i] = dict(out[i], html=out[i]["html"] + " " + out[k]["html"]); del out[k]; continue
        i += 1
    return out


LIBRO = libro()
# nombres propios: palabras que en el cuerpo del libro van casi siempre en mayúscula a mitad de frase
_cuenta = Counter()
for _b in LIBRO:
    if _b["tipo"] in ("p", "li"):
        for _m in re.finditer(r"(?<=[a-záéíóúñ,;] )([A-Za-zÁÉÍÓÚÑáéíóúñ][\wáéíóúñ'-]+)", TXT(_b["html"])): _cuenta[_m.group(1)] += 1
PROPIOS = {w for w in _cuenta if w[:1].isupper() and _cuenta[w] >= 2 * _cuenta.get(w.lower(), 0) + 1} | {"París", "Versalles", "Revolución", "Terror", "Guardián", "Más", "Allá", "Azathoth", "Rigault", "Zann", "Bastilla", "Fenalik", "Ser", "Supremo"}


def titulo(t):
    """Los títulos van en mayúsculas en el libro: «ESCENA INICIAL: EL CEMENTERIO» -> «Escena inicial: el cementerio»."""
    t = re.sub(r"\s+", " ", TXT(t)).strip()
    if sum(c.isupper() for c in t) < 0.6 * sum(c.isalpha() for c in t): return t
    ws = []
    for i, w in enumerate(t.split()):
        lw = w.lower(); cap = lw[:1].upper() + lw[1:]
        nucleo = re.sub(r"^[¿¡«(]+|[?!»):,.]+$", "", cap)
        ws.append(cap if nucleo in PROPIOS or re.fullmatch(r"[IVXL]+", w) else lw)
    t = " ".join(ws)
    t = re.sub(r"^([¿¡«(]*)(\w)", lambda m: m.group(1) + m.group(2).upper(), t)
    t = re.sub(r"(\. [¿¡«]?)(\w)", lambda m: m.group(1) + m.group(2).upper(), t)
    return t.replace(" xvi", " XVI")


PAG_AYUDA = {n: fid(f"pagina:ayuda:{n}") for n in AYUDAS}
J_AYUDAS = fid("diario:ayudas")
PAG_MAPA = {k: fid(f"pagina:mapa:{k}") for k in MAPAS}
J_MAPAS = fid("diario:mapas")
ACTOR_ID = {a["slug"]: fid(f"actor:{a['slug']}") for a in ACTORES}


def enlaza(h):
    return re.sub(r"(ayudas? de\s*juego\s*)(\d+)(?:\s*y\s*(\d+))?",
                  lambda m: m.group(0) + "".join(f" @UUID[JournalEntry.{J_AYUDAS}.JournalEntryPage.{PAG_AYUDA[int(n)]}]{{Ayuda {n}}}"
                                                 for n in (m.group(2), m.group(3)) if n and int(n) in PAG_AYUDA), h, flags=re.I)


def bloques_html(bs):
    out, caja, lista = [], [], []

    def cierra():
        if lista: out.append("<ul>" + "".join(f"<li>{x}</li>" for x in lista) + "</ul>"); lista.clear()
        if not caja: return
        lectura = "narrativ" in TXT(caja[0]).lower() or "para los jugadores" in TXT(caja[0]).lower()
        tit = ""
        if len(TXT(caja[0])) < 70 and len(caja) > 1: tit = f'<div class="keeper-title"><p>{titulo(caja.pop(0))}</p></div>'
        clase = "keeper-read-aloud" if lectura else "keeper-notes"
        out.append(f'<div class="{clase}">{tit}<div class="keeper-body">' + "".join(f"<p>{x}</p>" for x in caja) + "</div></div>"); caja.clear()
    for b in bs:
        t, h = b["tipo"], enlaza(b["html"])
        if t == "caja": 
            if lista: cierra()
            caja.append(h); continue
        if t == "li" and not caja: lista.append(h); continue
        cierra()
        if t == "h2": out.append(f"<h2>{html.escape(titulo(h))}</h2>")
        elif t == "h3": out.append(f"<h3>{html.escape(titulo(h))}</h3>" if len(h) < 70 else f"<p>{h}</p>")
        elif t == "nota": out.append(f'<div class="keeper-notes"><div class="keeper-body"><p>{h}</p></div></div>')
        elif t == "lectura": out.append(f'<div class="keeper-read-aloud"><div class="keeper-body"><p>{h}</p></div></div>')
        elif t in ("tabla", "html"): out.append(h)
        else: out.append(f"<p>{h}</p>")
    cierra()
    return "\n".join(out)


def rango(p0, p1):
    return [b for b in LIBRO if p0 <= b["pag"] <= p1]


def partir(bs, primero):
    """Lista de [título, bloques], una página por cada h2."""
    pags = [[primero, []]]
    for b in bs:
        if b["tipo"] == "h2":
            if pags[-1][1]: pags.append([titulo(b["html"]), []])
            else: pags[-1][0] = titulo(b["html"])
            continue
        pags[-1][1].append(b)
    return [p for p in pags if p[1]]


def seccion(tipo, empieza):
    """Bloques desde el título (tipo, texto que empieza por) hasta el siguiente del mismo nivel o superior."""
    nivel = {"h2": 2, "h3": 3}
    i = next((k for k, b in enumerate(LIBRO) if b["tipo"] == tipo and TXT(b["html"]).startswith(empieza)), None)
    if i is None: return []
    out = []
    for b in LIBRO[i + 1:]:
        if b["tipo"] in nivel and nivel[b["tipo"]] <= nivel[tipo]: break
        out.append(b)
    return out


# ---------------------------------------------------------------- diarios
PAGINAS = {}  # clave -> uuid de página (para Dirección)
TITULOS = {}  # título de página -> clave


def pagina(jid, clave, nombre, contenido, orden, img=None):
    pid = fid(f"pagina:{clave}")
    PAGINAS[clave] = f"JournalEntry.{jid}.JournalEntryPage.{pid}"; TITULOS.setdefault(nombre, clave)
    base = {"_id": pid, "name": nombre, "title": {"show": True, "level": 1}, "sort": orden * 100, "ownership": {"default": -1}, "flags": {MOD: {"clave": clave}}}
    if img: return {**base, "type": "image", "src": img, "image": {"caption": nombre}}
    return {**base, "type": "text", "text": {"format": 1, "content": contenido}}


def diario(clave, nombre, paginas, orden):
    return {"_id": fid(f"diario:{clave}"), "name": nombre, "pages": paginas, "folder": FOLD[("JournalEntry", TITULO)], "sort": orden * 1000,
            "ownership": {"default": 0}, "flags": {MOD: {"clave": clave}, "CoC7": {"css-adventure-entry": True}}, "categories": []}


def guia():
    musica = "".join(f"<li><i>{m['titulo']}</i> — " + "; ".join(f"{html.escape(f['interpretes'] or 'intérprete sin acreditar')}, {f['licencia']} "
                                                                  f"(<a href=\"{f['url']}\">{'Wikimedia Commons' if 'wikimedia' in f['url'] else 'fuente'}</a>)" for f in m["fuentes"][:1]) + "</li>"
                     for m in CREDITOS["musica"])
    fs = "".join(f"<li>{html.escape(f['titulo'])} — {html.escape(f['autor'])} (freesound.org/s/{f['id']}, CC0)</li>" for f in CREDITOS["freesound"])
    j = fid("diario:guia")
    ps = [
        pagina(j, "guia", "Cómo usar este módulo", f"""
<p class="mrt-lema">París, junio de 1789 y junio de 1794. Un grupo de soldados del rey se cruza con un vampiro, un doctor obsesionado y una música que
no debería sonar nunca… y cinco años después, en plena época del Terror, la ciudad entera está a punto de ser sepultada.</p>
<h2>Qué trae</h2>
<ul><li><b>El libro entero en diarios</b>, parte a parte, con cada tirada del texto convertida en un enlace de CoC7: un clic pide la tirada
(con su dificultad) o la pérdida de Cordura; arrástralo al chat o a una ficha.</li>
<li><b>Los seis investigadores pregenerados</b> con todas sus habilidades, armas, equipo, trasfondo y lo que piensan de sus compañeros,
y <b>los PNJ y monstruos</b> de las dos partes con sus estadísticas. Cada ficha trae retrato y figura de cuerpo entero.</li>
<li><b>Las {len(AYUDAS)} ayudas de juego</b> y <b>los {len(MAPAS)} planos del libro</b> como imágenes listas para mostrar (los planos del Guardián
también como escenas).</li>
<li><b>El vacío supremo</b> y los objetos clave (los polvos de Rigault, el pañuelo bordado, el libro de cuentas, el violín de Zann…).</li>
<li><b>Escenas ilustradas</b> (lugares vacíos, para poner encima las figuras) y una <b>banda sonora de Mozart</b>, contemporáneo de la aventura.</li></ul>
<h2>Con MR- Dirección</h2>
<p>Si tienes activo <b>MR- Dirección</b>, su barra ya viene configurada: cada escena trae su música, sus efectos (tambores, la cuchilla de la
guillotina, el gentío, mosquetes, aullidos, el violín…), sus figuras y sus ayudas de juego, y el botón de lectura abre la parte del libro que toca.
Los <b>motivos</b> cambian la música con fundido cruzado.</p>
<p>Relojes preparados: <b>El Coro de Calaveras</b> (las diez mil almas que Rigault necesita, hasta el Festival del Ser Supremo del 8 de junio),
<b>Bajo sospecha</b> (la Ley de Sospechosos y las denuncias) y <b>El hambre del conde</b> para la primera parte. Los hitos son las pistas principales.</p>
<h2>Consejos</h2>
<ul><li>La aventura es un capítulo secreto de <i>Horror en el Orient Express</i>: el libro explica cómo integrarla en la campaña (y los
investigadores de 1923 pueden vivirla en sueños). Si juegas <b>MR- El Simulacro Desatado</b>, encaja como interludio.</li>
<li>Los investigadores son soldados de la guardia de 1789; en la segunda parte, cinco años después, mira <i>El destino de los investigadores</i>
antes de empezar.</li></ul>""", 1),
        pagina(j, "creditos", "Créditos y licencias", f"""
<p><i>El Reinado del Terror</i> es una aventura de Mark Morrison, con textos adicionales de Penelope Love, James Coquillat y Darren Watson, para
<i>La llamada de Cthulhu</i> 7.ª edición, publicada por Chaosium Inc. y en español por Edge Studio (2021). Call of Cthulhu es una marca registrada
de Chaosium Inc. Este módulo es para quien tenga el libro.</p>
<p>Adaptación a Foundry, escenas, retratos y figuras: Manuel Romera Chinchilla (MR-).</p>
<h2>Música</h2><p>En las escenas de época, Wolfgang Amadeus Mozart (1756-1791), grabaciones libres de Wikimedia Commons (dominio público,
CC0, CC BY-SA 3.0 y EFF Open Audio License); en las de miedo, misterio y Mitos, Scott Buckley y Kevin MacLeod (CC BY 4.0). Las licencias
con atribución obligan a citar la fuente:</p><ul>{musica}</ul>
<h2>Efectos y ambientes</h2><p>Freesound.org, dominio público (CC0):</p><ul>{fs}</ul>""", 2)]
    return diario("guia", "00 · Cómo usar este módulo", ps, 0)


def con_fichas(cuerpo):
    """Enlace a la ficha tras el título de cada PNJ del Dramatis Personae."""
    for a in ACTORES:
        sec = a.get("seccion")
        if not sec: continue
        b = next((b for b in LIBRO if b["tipo"] == sec[0] and TXT(b["html"]).startswith(sec[1])), None)
        if not b: continue
        tt = f"<{sec[0]}>{html.escape(titulo(b['html']))}</{sec[0]}>"
        cuerpo = cuerpo.replace(tt, f"{tt}<p>@UUID[Actor.{ACTOR_ID[a['slug']]}]{{Ficha de {a['nombre']}}}</p>", 1)
    return cuerpo


PARTES = [("intro", "01 · Introducción", 11, 23, "Introducción"), ("parte1", "02 · Primera parte: 1789", 25, 55, "Primera parte: 1789"),
          ("interludio", "03 · Interludio: la Revolución", 60, 62, "La Revolución"), ("parte2", "04 · Segunda parte: 1794", 63, 90, "Introducción"),
          ("apA", "05 · Apéndice A: personajes y monstruos", 94, 100, "Primera parte: 1789"), ("apB", "06 · Apéndice B: cronología y bibliografía", 101, 106, "Cronología"),
          ("apC", "07 · Apéndice C: ocupaciones", 107, 111, "Ocupaciones"), ("apD", "08 · Apéndice D: ideas para aventuras", 112, 117, "Ideas para aventuras")]


def diarios_libro():
    out = []
    for k, (clave, nombre, p0, p1, primero) in enumerate(PARTES):
        j = fid(f"diario:{clave}")
        bs = rango(p0, p1)
        ps = [pagina(j, f"{clave}-{i}", t, con_fichas(bloques_html(bs)), i + 1) for i, (t, bs) in enumerate(partir(bs, primero))]
        out.append(diario(clave, nombre, ps, k + 1))
    # 09 · Los investigadores
    j = fid("diario:investigadores")
    ps = []
    for i, a in enumerate([a for a in ACTORES if a["tipo"] == "character"]):
        cuerpo = f"<p>@UUID[Actor.{ACTOR_ID[a['slug']]}]{{Ficha de {a['nombre']}}}</p>" + bio(a)
        ps.append(pagina(j, f"pj-{a['slug']}", a["nombre"], cuerpo, i + 1))
    out.append(diario("investigadores", "09 · Los investigadores", ps, 9))
    # 10 · Ayudas de juego (imágenes)
    ps = []
    for n, (t, *_r) in AYUDAS.items():
        p = pagina(J_AYUDAS, f"ayuda:{n}", f"Ayuda {n} · {t}", "", n, A(f"ayudas/ayuda-{n:02d}.webp"))
        p["_id"] = PAG_AYUDA[n]; PAGINAS[f"ayuda:{n}"] = f"JournalEntry.{J_AYUDAS}.JournalEntryPage.{PAG_AYUDA[n]}"; ps.append(p)
    out.append(diario("ayudas", "10 · Ayudas de juego", ps, 10))
    # 11 · Planos
    ps = []
    for i, (k, (t, *_r)) in enumerate(MAPAS.items()):
        p = pagina(J_MAPAS, f"mapa:{k}", t, "", i + 1, A(f"mapas/{k}.webp"))
        p["_id"] = PAG_MAPA[k]; PAGINAS[f"mapa:{k}"] = f"JournalEntry.{J_MAPAS}.JournalEntryPage.{PAG_MAPA[k]}"; ps.append(p)
    d = diario("mapas", "11 · Planos del libro", ps, 11); d["ownership"] = {"default": 0}; out.append(d)
    return out


# ---------------------------------------------------------------- objetos CoC7
def skill(owner, nombre, valor, combate=False):
    cid, ico, esp, sub = hab_info(nombre)
    props = {"special": bool(esp), "rarity": False, "push": not combate, "combat": combate, "fighting": nombre.startswith("Combatir"),
             "firearm": nombre.startswith("Armas de fuego"), "onlyone": nombre.startswith("Lengua propia")}
    return {"_id": fid(f"skill:{owner}:{nombre}"), "name": nombre, "type": "skill", "img": ico,
            "system": {"skillName": sub, "specialization": esp or "", "description": {"value": "", "chat": "", "keeper": ""},
                       "base": valor, "value": valor, "bonusDice": 0, "adjustments": {"personal": None, "occupation": None, "archetype": None, "experience": None},
                       "attributes": {}, "properties": props, "flags": {}},
            "effects": [], "folder": None, "sort": 0, "ownership": {"default": 0},
            "flags": {"CoC7": {"cocidFlag": {"id": cid, "lang": "es", "priority": 0}} if cid else {}}}


def arma(owner, a, skill_id):
    nombre, hab, _, dano, alc, usos, mun, bd, ave = a
    distancia = hab.startswith("Armas de fuego")
    return {"_id": fid(f"arma:{owner}:{nombre}"), "name": nombre, "type": "weapon",
            "img": hab_info(hab)[1] or "systems/CoC7/assets/icons/skills/fighting_brawl.svg",
            "system": {"description": {"value": "", "chat": "", "special": "", "keeper": ""}, "wpnType": "",
                       "skill": {"main": {"name": hab, "id": skill_id}, "alternativ": {"name": "", "id": ""}},
                       "range": {"normal": {"value": alc, "units": "m" if distancia else "", "damage": dano}, "long": {"value": 0, "units": "", "damage": ""},
                                 "extreme": {"value": 0, "units": "", "damage": ""}},
                       "usesPerRound": {"normal": usos, "max": usos, "burst": None}, "bullets": mun or None, "ammo": mun or 0,
                       "malfunction": ave, "blastRadius": None, "properties": {"rngd": distancia, "melee": not distancia, "addb": bd, "ahdb": False}, "price": {}},
            "effects": [], "folder": None, "sort": 0, "ownership": {"default": 0}, "flags": {}}


def objeto(clave, nombre, img, desc, carpeta=None):
    return {"_id": fid(f"item:{clave}"), "name": nombre, "type": "item", "img": img,
            "system": {"description": {"value": desc, "chat": "", "keeper": ""}, "quantity": 1, "weight": 0, "attributes": {}, "price": {}},
            "effects": [], "folder": carpeta, "sort": 0, "ownership": {"default": 0}, "flags": {MOD: {"slug": clave}}}


def tomo(t):
    return {"_id": fid(f"tomo:{t['slug']}"), "name": t["nombre"], "type": "book", "img": t["img"],
            "system": {"alternativeNames": [], "author": "", "content": "", "date": "", "description": {"value": t["desc"], "chat": "", "keeper": ""},
                       "difficultyLevel": "regular", "fullStudies": 0, "gains": {"cthulhuMythos": {"initial": t["mitos"][0], "final": t["mitos"][1]}, "occult": 0, "others": []},
                       "initialReading": False, "language": t["idioma"], "mythosRating": t["porcentaje"], "sanityLoss": t["cordura"], "spells": [],
                       "study": {"necessary": t["estudio"][0], "progress": 0, "units": t["estudio"][1]}, "type": {"mythos": True, "occult": False, "other": False}},
            "effects": [], "folder": FOLD[("Item", "Tomos y objetos de los Mitos")], "sort": 0, "ownership": {"default": 0}, "flags": {MOD: {"slug": t["slug"]}}}


def objetos_mundo():
    out = [tomo(t) for t in TOMOS]
    out += [objeto(c, n, i, d, FOLD[("Item", "Tomos y objetos de los Mitos")]) for c, n, i, d in OBJETOS]
    vistas = set()
    for a in ACTORES:
        for w in a.get("armas", []):
            if w[0] in vistas or w[0] in ("Desarmado", "Garra", "Mordisco", "Garras", "Golpear") or "maniobra" in w[0]: continue
            vistas.add(w[0]); x = arma("mundo", w, ""); x["folder"] = FOLD[("Item", "Armas")]; out.append(x)
    return out


# ---------------------------------------------------------------- actores
CAR = [("str", "CHARAC.STR", "CHARAC.Strength"), ("con", "CHARAC.CON", "CHARAC.Constitution"), ("siz", "CHARAC.SIZ", "CHARAC.Size"),
       ("dex", "CHARAC.DEX", "CHARAC.Dexterity"), ("app", "CHARAC.APP", "CHARAC.Appearance"), ("int", "CHARAC.INT", "CHARAC.Intelligence"),
       ("pow", "CHARAC.POW", "CHARAC.Power"), ("edu", "CHARAC.EDU", "CHARAC.Education")]


def bio(a):
    partes = []
    if a.get("lema"): partes.append(f'<p class="mrt-lema">{a["lema"]}</p>')
    if a.get("texto"): partes.append(f"<p>{a['texto']}</p>")
    if a.get("trasfondo"):
        partes.append("<h3>Trasfondo</h3><ul>" + "".join(f"<li><b>{html.escape(k)}:</b> {html.escape(v)}</li>" for k, v in a["trasfondo"]) + "</ul>")
    if a.get("companeros"):
        partes.append("<h3>Tus compañeros</h3><ul>" + "".join(f"<li><b>{html.escape(k)}:</b> {html.escape(v)}</li>" for k, v in a["companeros"]) + "</ul>")
    if a.get("seccion"): partes.append(bloques_html(seccion(*a["seccion"])))
    if a.get("notas"): partes.append(f"<p><b>Reglas especiales:</b> {a['notas']}</p>")
    return "\n".join(partes)


def actor(a, slug=None, nombre=None, figura=None):
    slug = slug or a["slug"]; nombre = nombre or a["nombre"]; figura = figura or a.get("figura") or a["slug"]
    car = a.get("car", dict(str=50, con=50, siz=50, dex=50, app=50, int=50, pow=50, edu=50))
    pj = a["tipo"] == "character"
    hab = dict(BASE) if pj else {}
    if pj:
        hab["Esquivar"] = car["dex"] // 2
        if not any(k.startswith("Lengua propia") for k in a["hab"]): hab["Lengua propia (Francés)"] = car["edu"]
    hab.update(a.get("hab", {}))
    if "Esquivar" not in hab and "dex" in car: hab["Esquivar"] = car["dex"] // 2
    items, ids = [], {}
    for n, v in sorted(hab.items()):
        s = skill(slug, n, v, combate=n.startswith(("Combatir", "Armas de fuego", "Esquivar"))); items.append(s); ids[n] = s["_id"]
    for w in a.get("armas", []):
        if w[1] not in ids:
            s = skill(slug, w[1], hab.get(w[1], 25), True); items.append(s); ids[w[1]] = s["_id"]
        items.append(arma(slug, w, ids[w[1]]))
    for e in a.get("equipo", []):
        items.append(objeto(f"{slug}:{e}", e, ITEM_ICONO.get(e, "icons/containers/bags/case-embossed-leather-tan.webp"), ""))
    pod = car.get("pow", 50)
    cor = pod if pj else a.get("cor", pod)
    pv = a.get("pv", (car.get("con", 50) + car.get("siz", 50)) // 10)
    tipo = a["tipo"]
    infos = {"type": a.get("lema", "")} if tipo == "creature" else {
        "occupation": a.get("ocupacion", ""), "age": str(a.get("edad", "")), "sex": "", "residence": a.get("residencia", "París"),
        "birthplace": "", "archetype": "", "organization": ""}
    san = a.get("san_perdida", ("0", "0"))
    texto = bio(a)
    malos = ("Criaturas",)
    return {
        "_id": fid(f"actor:{slug}"), "name": nombre, "type": tipo, "img": A(f"actores/retratos/{figura}.webp"),
        "system": {
            "characteristics": {k: {"value": car.get(k, 0), "tempValue": None, "short": s, "label": l, "formula": None, "bonusDice": 0} for k, s, l in CAR},
            "attribs": {"hp": {"value": pv, "max": pv, "short": "HP", "label": "Hit points", "auto": False},
                        "mp": {"value": pod // 5, "max": pod // 5, "short": "MP", "label": "Magic points", "auto": False},
                        "lck": {"value": a.get("suerte", 50), "short": "LCK", "label": "Luck", "max": 99, "bonusDice": 0},
                        "san": {"value": cor, "max": 99, "short": "SAN", "label": "Sanity", "auto": False, "dailyLoss": 0, "bonusDice": 0},
                        "mov": {"value": a.get("mov", 8), "max": a.get("mov", 8), "short": "MOV", "label": "Movement rate", "auto": False, "type": "walk"},
                        "db": {"value": a.get("bd", "0"), "short": "DB", "label": "Damage bonus", "auto": False},
                        "build": {"current": a.get("corp", 0), "value": a.get("corp", 0), "short": "BLD", "label": "Build", "auto": False},
                        "armor": {"value": a.get("armadura", 0), "localized": False, "locations": [], "auto": False}},
            "infos": infos,
            "special": {"sanLoss": {"checkPassed": san[0], "checkFailled": san[1]}, "attacksPerRound": 1, "movement": [], "macros": []},
            "biography": {"personalDescription": {"value": texto}},
            "backstory": texto if pj else "",
            "description": {"keeper": f"<p>{a['notas']}</p>" if a.get("notas") else ""},
            "conditions": {}, "flags": {}},
        "prototypeToken": {"name": nombre.split(" (")[0],
                           "displayName": 30, "actorLink": not a.get("generico"),
                           "texture": {"src": A(f"actores/figuras/{figura}.webp"), "scaleX": 1, "scaleY": 1},
                           "width": 1, "height": 1, "disposition": 1 if pj else (-1 if a["carpeta"] in malos else 0), "ring": {"enabled": False}},
        "items": items, "effects": [], "folder": FOLD[("Actor", a["carpeta"])], "sort": 0, "ownership": {"default": 0},
        "flags": {MOD: {"slug": slug, "figura": figura}, **({"mr-direccion": dir_flags(figura)} if dir_flags(figura) else {})}}


# Estatura respecto a una persona para MR- Dirección (0.15+): el niño Hieronymus y el cazador espectral, de dos metros.
ESTATURA = {"hieronymus": 0.55, "cazador": 1.15}


def animos(figura):
    """Variantes de ánimo (tools/animos.py) que ya existen en assets: {ánimo: ruta} para la bandera mr-direccion.moods."""
    out = {}
    for m in VARIANTES.get(figura, {}):
        r = ruta_animo(figura, m)
        v = r[:-5] + ".webm"  # animada (tools/animar.py) si la hay; la webp queda para mundos que ya la usan
        if (R / "assets" / v).exists(): out[m] = A(v)
        elif (R / "assets" / r).exists(): out[m] = A(r)
    return out


def dir_flags(figura):
    f = {}
    if figura in ESTATURA: f["stature"] = ESTATURA[figura]
    if animos(figura): f["moods"] = animos(figura)
    return f


def actores():
    out = []
    for i, a in enumerate(ACTORES):
        d = actor(a); d["sort"] = (i + 1) * 100; out.append(d)
    return out


# ---------------------------------------------------------------- audio
def listas():
    def snd(clave, nombre, ruta, repetir, vol, i):
        return {"_id": fid(f"sonido:{clave}"), "name": nombre, "path": A(ruta), "playing": False, "repeat": repetir, "volume": vol,
                "fade": 1500, "sort": i * 100, "flags": {MOD: {"slug": clave}}}
    titulos = {m["clave"]: m["titulo"] for m in CREDITOS["musica"]}
    musica = [snd(k, ETIQ_MUS.get(k, k) + f" — {t}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, (k, t) in enumerate(titulos.items()) if not k.startswith("motivo-")]
    motivos = [snd(k, "Motivo · " + ETIQ_MUS.get(k, k[7:]) + f" — {t}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, (k, t) in enumerate(titulos.items()) if k.startswith("motivo-")]
    amb = sorted(p.stem for p in (R / "assets/audio/ambientes").glob("*.ogg"))
    efe = sorted(p.stem for p in (R / "assets/audio/efectos").glob("*.ogg"))
    ambientes = [snd(f"amb-{k}", "Ambiente · " + ETIQ.get(k, k), f"audio/ambientes/{k}.ogg", True, 0.35, i) for i, k in enumerate(amb)]
    efectos = [snd(f"sfx-{k}", "Efecto · " + ETIQ.get(k, k), f"audio/efectos/{k}.ogg", False, 0.7, i) for i, k in enumerate(efe)]
    pl = lambda c, n, s, modo, i: {"_id": fid(f"lista:{c}"), "name": n, "mode": modo, "playing": False, "fade": 1500, "sorting": "m",
                                   "folder": FOLD[("Playlist", TITULO)], "sort": i * 100, "sounds": s, "ownership": {"default": 0}, "flags": {MOD: {"slug": c}}}
    return [pl("musica", "Reinado · Música", musica, -1, 1), pl("motivos", "Reinado · Motivos", motivos, -1, 2),
            pl("ambientes", "Reinado · Ambientes", ambientes, -1, 3), pl("efectos", "Reinado · Efectos", efectos, -1, 4)]


# ---------------------------------------------------------------- escenas
# (imagen, nombre, carpeta, música, efectos y ambientes, figuras, ayudas, página de lectura: título o clave)
ESC = [
    ("00-portada", "París, 1789-1794", "Introducción", "tema-reinado", ["amb-campanas"], [], [], "Introducción"),
    ("01-plaza-revolucion", "Prólogo de 1794: la plaza de la Revolución", P1, "guillotina",
     ["amb-gentio-motin", "sfx-tambores", "sfx-guillotina", "sfx-vitores"], ["revolucionario", "pueblo-llano"], [], "Introducción para los jugadores: prólogo de 1794"),
    ("15-cuartel", "El cuartel de la guardia", P1, "paris-1789", ["amb-fuego", "sfx-tambores", "sfx-pasos"], ["malon", "soldado"], [], "Escena inicial: el cementerio"),
    ("02-cementerio", "El cementerio de los Inocentes", P1, "cementerio", ["amb-viento", "sfx-pasos", "sfx-cadenas", "sfx-caballos"],
     ["malon", "rigault", "guillaume"], [], "Escena inicial: el cementerio"),
    ("03-catacumbas", "Las catacumbas", P1, "catacumbas", ["amb-goteo", "sfx-ratas", "sfx-grunido", "sfx-pasos"], ["guillaume", "rigault"], [],
     "¿Qué es el tercer estado?"),
    ("04-calle-panaderia", "Las calles de París: la panadería", P1, "tema-reinado", ["amb-gentio-motin", "sfx-caballos", "sfx-golpes-puerta"],
     ["pueblo-llano", "soldado"], [3, 4], "¿Qué es el tercer estado?"),
    ("05-imprenta", "La imprenta de Raymond", P1, "motivo-investigacion", ["sfx-puerta", "sfx-pasos", "sfx-ratas"], [], [3], "Asesinato en la imprenta"),
    ("06-versalles-galeria", "Versalles: la galería de los Espejos", P1, "versalles", ["sfx-pasos", "sfx-violin"],
     ["luis-xvi", "maria-antonieta", "benoit", "melodie", "aristocrata"], [], "Versalles en 1789"),
    ("07-versalles-jardines", "Versalles: los jardines", P1, "jardines", ["amb-viento", "sfx-caballos"], ["melodie", "aristocrata", "lacayo"], [],
     "Rumores entre la aristocracia"),
    ("08-poissy", "Poissy", P1, "poissy", ["amb-campanas", "sfx-caballos"], ["pueblo-llano"], [], "Poissy"),
    ("09-mansion-exterior", "La mansión del conde Fenalik", P1, "mansion", ["amb-viento", "amb-carruaje", "sfx-aullido", "sfx-puerta"],
     ["lacayo", "fenalik"], [], "La mansión"),
    ("10-comedor-fenalik", "La velada de los horrores: el comedor", P1, "fenalik", ["amb-fuego", "sfx-violin", "sfx-cristal"],
     ["fenalik", "celine", "zann", "lacayo", "aristocrata"], [], "La velada de los horrores"),
    ("11-salon-baile", "La danza de la muerte: el salón de baile", P1, "danza-muerte", ["sfx-violin", "sfx-cristal", "sfx-espadas"],
     ["fenalik", "protovampiro", "aristocrata"], [], "El plan de ataque"),
    ("12-sotano-fenalik", "El sótano de Fenalik", P1, "sotano", ["amb-goteo", "sfx-cadenas", "sfx-latido"], ["fenalik", "protovampiro"], [],
     "El plan de ataque"),
    ("13-bosque-saint-germain", "El bosque de Saint-Germain", P1, "bosque", ["amb-viento", "sfx-aullido", "sfx-caballos", "sfx-mosquete"],
     ["soldado", "fenalik"], [], "El plan de ataque"),
    ("14-bastilla", "La toma de la Bastilla", INT, "motivo-persecucion", ["amb-gentio-motin", "sfx-mosquete", "sfx-tambores", "sfx-vitores"],
     ["pueblo-llano", "soldado", "revolucionario"], [8], "La Revolución"),
    ("16-taberna", "Una taberna de los sansculottes", P2, "taberna", ["amb-taberna", "sfx-vitores", "sfx-golpes-puerta"],
     ["revolucionario", "heron", "policia-secreta"], [7], "París durante los días del Terror"),
    ("20-corredor-craneos", "Las catacumbas en 1794: el corredor de los cráneos", P2, "osario-1794", ["amb-goteo", "sfx-pasos", "sfx-latido"],
     ["rigault-1794", "guillotinado"], [], "Escena inicial: junio de 1794"),
    ("19-banquete-gules", "El banquete de los gules", P2, "gules", ["amb-goteo", "sfx-grunido", "sfx-ratas"],
     ["guillaume", "gul-banquete", "guillotinado"], [], "Entrevista con el gul"),
    ("17-comite", "El Comité de Salvación Pública", P2, "el-comite", ["sfx-pasos", "sfx-puerta"], ["robespierre", "policia-secreta"], [],
     "Ley y orden durante la Revolución"),
    ("23-prision", "La prisión", P2, "prision", ["sfx-cadenas", "sfx-puerta", "sfx-pasos"], ["malon", "benoit", "policia-secreta"], [1, 2],
     "Ley y orden durante la Revolución"),
    ("18-consulta-rigault", "Las habitaciones del ciudadano Rigault", P2, "motivo-investigacion", ["sfx-puerta", "sfx-latido", "sfx-pasos"],
     ["rigault-1794", "criado"], [5], "Tras la pista de Rigault"),
    ("21-atico-zann", "El ático de Zann", P2, "zann", ["sfx-violin", "amb-viento"], ["zann", "celine", "hieronymus"], [], "En busca de Dietrich Zann"),
    ("22-teatro-feydeau", "El teatro Feydeau", P2, "feydeau", ["sfx-violin", "sfx-vitores"], ["zann", "moreau", "bossat"], [],
     "La locura de Dietrich Zann"),
    ("25-carreta", "La carreta de los condenados", P2, "carreta", ["amb-gentio-motin", "amb-carruaje", "sfx-tambores"], ["revolucionario", "zann"], [],
     "La guillotina"),
    ("01-plaza-revolucion", "La guillotina", P2, "guillotina", ["amb-gentio-motin", "sfx-tambores", "sfx-guillotina", "sfx-vitores"],
     ["rigault-1794", "robespierre", "zann"], [], "La guillotina"),
    ("24-trono-azathoth", "El trono de Azathoth", P2, "azathoth", ["sfx-violin", "sfx-latido", "amb-viento"], ["cazador"], [], "La Música del Más Allá"),
    ("00-portada", "Epílogo", P2, "epilogo", ["amb-campanas", "amb-lluvia"], [], [], "Conclusión"),
    # 1.6.0: los demás espacios del libro. Van al final para no mover las claves e00…e27 de los mundos ya creados; ORDEN las coloca.
    ("26-imprenta-exterior", "La calle de la Harpe: la imprenta por fuera", P1, "motivo-investigacion", ["amb-viento", "sfx-caballos", "sfx-pasos"],
     ["bossat", "pueblo-llano"], [], "Asesinato en la imprenta"),
    ("27-mansion-jardin", "La mansión: los terrenos", P1, "mansion", ["amb-viento", "sfx-aullido", "sfx-pasos"], ["lacayo"], [], "La mansión"),
    ("28-mansion-vestibulo", "La mansión: el vestíbulo del Santo Padre Desollado", P1, "mansion", ["amb-fuego", "sfx-puerta", "sfx-latido"],
     ["lacayo", "fenalik"], [], "La mansión"),
    ("29-mansion-salon", "La mansión: el salón", P1, "fenalik", ["amb-fuego", "sfx-cristal", "sfx-violin"], ["aristocrata", "celine", "fenalik"], [],
     "La velada de los horrores"),
    ("30-mansion-dormitorio", "La mansión: los dormitorios de invitados", P1, "mansion", ["sfx-pasos", "sfx-puerta"], ["aristocrata", "lacayo"], [],
     "La mansión"),
    ("31-mansion-pasillo", "La mansión: el pasillo de la víctima", P1, "sotano", ["sfx-latido", "sfx-pasos", "sfx-puerta"], ["lacayo"], [],
     "La velada de los horrores"),
    ("32-juego-de-pelota", "Versalles: el Juramento del Juego de Pelota", INT, "paris-1789", ["amb-gentio-motin", "sfx-vitores", "sfx-puerta"],
     ["revolucionario", "rigault", "soldado"], [], "La Revolución"),
    ("33-rigault-fachada", "La calle Neuve Saint-Augustin: la casa de Rigault", P2, "motivo-investigacion", ["amb-carruaje", "sfx-pasos", "sfx-golpes-puerta"],
     ["criado", "rigault-1794"], [], "Tras la pista de Rigault"),
    ("34-rigault-estudio", "Las habitaciones de Rigault: el estudio", P2, "osario-1794", ["sfx-latido", "sfx-puerta", "sfx-pasos"], ["guillotinado"], [5],
     "Tras la pista de Rigault"),
    ("36-palais-royal", "Las galerías del Palais-Royal", P2, "paris-1789", ["amb-lluvia", "sfx-pasos", "sfx-cristal"], ["pueblo-llano"], [],
     "En busca de Dietrich Zann"),
    ("35-calle-feydeau", "La calle Feydeau", P2, "feydeau", ["amb-viento", "sfx-pasos", "sfx-golpes-puerta"], ["policia-secreta"], [],
     "En busca de Dietrich Zann"),
    ("37-tribunal", "El Tribunal Revolucionario", P2, "el-comite", ["sfx-pasos", "sfx-puerta", "sfx-tambores"], ["robespierre", "policia-secreta"], [],
     "La guillotina"),
]
# Orden de presentación (nombre «NN · …», navegación y barra de Dirección): cada escena nueva detrás de su lugar.
DETRAS = {"26-imprenta-exterior": "04-calle-panaderia", "27-mansion-jardin": "09-mansion-exterior", "28-mansion-vestibulo": "27-mansion-jardin",
          "29-mansion-salon": "10-comedor-fenalik", "30-mansion-dormitorio": "29-mansion-salon", "31-mansion-pasillo": "30-mansion-dormitorio",
          "32-juego-de-pelota": "13-bosque-saint-germain", "33-rigault-fachada": "23-prision", "34-rigault-estudio": "18-consulta-rigault",
          "36-palais-royal": "34-rigault-estudio", "35-calle-feydeau": "36-palais-royal", "37-tribunal": "24-trono-azathoth"}
ORDEN = [i for i, e in enumerate(ESC) if e[0] not in DETRAS]
for _i, _e in enumerate(ESC):
    if _e[0] in DETRAS:
        ORDEN.insert(ORDEN.index(next(j for j, x in enumerate(ESC) if x[0] == DETRAS[_e[0]])) + 1, _i)
POS = {i: n for n, i in enumerate(ORDEN)}


PRIMER = json.load(open(R / "content" / "primer-plano.json")) if (R / "content" / "primer-plano.json").exists() else {}


def primeros_planos(slug, img, w, h):
    """Objetos de primer plano (tools/profundidad.py): una baldosa por objeto, recortada a su silueta, a elevación = altura de su base
    ×100. scripts/primer-plano.mjs da a cada ficha la elevación de sus pies ×100: quien está detrás del objeto queda tapado y quien está
    delante, encima. La marca animada va por encima de todo (1000). Bloqueadas y sin desvanecerse."""
    return [{"_id": fid(f"tile:{slug}:primer-plano:{n}"), "texture": {"src": o["src"], "scaleX": 1, "scaleY": 1, "tint": "#ffffff", "alphaThreshold": 0.75,
                                                                     "fit": "fill", "anchorX": 0.5, "anchorY": 0.5},
             "x": round(o["x"] * w), "y": round(o["y"] * h), "width": round(o["w"] * w), "height": round(o["h"] * h),
             "elevation": round(o["base"] * 100, 2), "sort": 0, "rotation": 0, "alpha": 1, "hidden": False, "locked": True,
             "restrictions": {"light": False, "weather": False}, "occlusion": {"mode": 0, "alpha": 0}, "video": {"loop": False, "autoplay": False, "volume": 0},
             "flags": {MOD: {"primerPlano": o["base"]}}} for n, o in enumerate(PRIMER.get(img, []))]


def escena(i, slug, img, ruta, nombre, carpeta, nav):
    (R / "assets" / "marca").mkdir(exist_ok=True)
    w, h = Image.open(R / "assets" / ruta).size
    mx, my, mw, mh = marca.caja_animada(w, h)
    tile = {"_id": fid(f"tile:{slug}"), "texture": {"src": A("marca/mr-marca.webm"), "scaleX": 1, "scaleY": 1, "tint": "#ffffff", "alphaThreshold": 0,
                                                     "fit": "fill", "anchorX": 0.5, "anchorY": 0.5},
            "x": mx, "y": my, "width": mw, "height": mh, "elevation": 1000, "sort": 0, "rotation": 0, "alpha": 1, "hidden": False, "locked": True,
            "restrictions": {"light": False, "weather": False}, "occlusion": {"mode": 0, "alpha": 0}, "video": {"loop": True, "autoplay": True, "volume": 0}, "flags": {}}
    thumb = ruta.replace("escenas/", "escenas/thumbs/") if ruta.startswith("escenas/") else ruta.replace(".webp", "-mini.webp")
    return {"_id": fid(f"escena:{slug}"), "name": nombre, "navName": nombre.split(" · ")[-1], "active": False, "navigation": nav, "navOrder": i,
            "background": {"src": A(ruta), "anchorX": 0, "anchorY": 0, "offsetX": 0, "offsetY": 0, "scaleX": 1, "scaleY": 1, "tint": "#ffffff"},
            "width": w, "height": h, "padding": 0, "backgroundColor": "#120c0b",
            "grid": {"type": 0, "size": 160, "style": "solidLines", "thickness": 1, "color": "#000000", "alpha": 0, "distance": 1, "units": "m"},
            "tokenVision": False, "fog": {"exploration": False}, "environment": {"darknessLevel": 0}, "initial": None,
            "playlist": None, "playlistSound": None, "walls": [], "lights": [], "tokens": [], "notes": [], "tiles": [tile] + primeros_planos(slug, img, w, h), "drawings": [], "sounds": [],
            "templates": [], "regions": [], "thumb": A(thumb), "folder": FOLD[("Scene", carpeta)], "sort": i * 100,
            "ownership": {"default": 0}, "flags": {MOD: {"slug": slug, "escena": i}}}


def escenas():
    (R / "assets" / "marca").mkdir(exist_ok=True)
    shutil.copy("/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca/mr-marca.webm", R / "assets" / "marca" / "mr-marca.webm")
    out = [escena(POS[i], f"e{i:02d}", img, f"escenas/{img}.webp", f"{POS[i]:02d} · {nombre}", carpeta, POS[i] < 2) for i, (img, nombre, carpeta, *_r) in enumerate(ESC)]
    out += [escena(100 + i, f"plano-{k}", k, f"mapas/{k}.webp", f"Plano · {t}", "Planos del Guardián", False) for i, (k, (t, *_r)) in enumerate(MAPAS.items())]
    return out


# ---------------------------------------------------------------- MR- Dirección
ICONO = {"gentio-motin": "people-group", "fuego": "fire", "goteo": "droplet", "viento": "wind", "taberna": "beer-mug-empty", "campanas": "bell",
         "carruaje": "horse", "lluvia": "cloud-rain", "tormenta": "cloud-bolt", "guillotina": "skull", "tambores": "drum", "mosquete": "gun",
         "espadas": "khanda", "aullido": "moon", "grunido": "paw", "puerta": "door-open", "cadenas": "link", "ratas": "otter", "vitores": "hands-clapping",
         "pasos": "shoe-prints", "caballos": "horse-head", "violin": "music", "latido": "heart-pulse", "golpes-puerta": "door-closed", "cristal": "wine-glass"}
ETIQ = {"gentio-motin": "Gentío amotinado", "fuego": "Fuego en la chimenea", "goteo": "Goteo en la galería", "viento": "Viento", "taberna": "Taberna",
        "campanas": "Campanas", "carruaje": "Carruaje en el empedrado", "lluvia": "Lluvia", "tormenta": "Tormenta", "guillotina": "La cuchilla",
        "tambores": "Redoble de tambor", "mosquete": "Mosquete", "espadas": "Espadas", "aullido": "Aullido", "grunido": "Gruñido", "puerta": "Puerta pesada",
        "cadenas": "Cadenas", "ratas": "Ratas", "vitores": "Vítores", "pasos": "Pasos en la piedra", "caballos": "Caballos", "violin": "Violín",
        "latido": "Latido", "golpes-puerta": "Llaman a la puerta", "cristal": "Cristales rotos"}
ETIQ_MUS = {"tema-reinado": "El Reinado del Terror", "paris-1789": "París, 1789", "versalles": "Versalles", "jardines": "Los jardines",
            "fenalik": "El conde Fenalik", "zann": "Dietrich Zann", "carreta": "La carreta", "guillotina": "La guillotina", "prision": "La prisión",
            "epilogo": "Epílogo", "cementerio": "El cementerio", "catacumbas": "Las catacumbas", "osario-1794": "El osario", "gules": "Los gules",
            "poissy": "Poissy", "mansion": "La mansión", "danza-muerte": "La danza de la muerte", "sotano": "El sótano", "bosque": "El bosque",
            "taberna": "La taberna", "el-comite": "El Comité", "feydeau": "El teatro Feydeau", "azathoth": "La Música del Más Allá",
            "motivo-investigacion": "investigación", "motivo-persecucion": "persecución"}


from perspectiva import PERSPECTIVA  # noqa: E402
from animos import VARIANTES, ruta as ruta_animo  # noqa: E402


def escenario(img):
    if img not in PERSPECTIVA:
        return {"method": "none"}
    eye, k, a = PERSPECTIVA[img]
    return {"method": "manual", "eye": eye, "k": k, "anchors": [list(p) for p in a]}


# Ánimo de escena: al mostrarla, las figuras con esa variante la toman (la toma de la Bastilla, el ataque del salón de baile).
ANIMO_ESCENA = {"14-bastilla": "combate", "11-salon-baile": "combate"}


def direccion():
    ref = lambda k: {"flag": [MOD, "slug", k]}
    cue = lambda k: {"label": ETIQ[k.split("-", 1)[1]], "icon": ICONO[k.split("-", 1)[1]], "sound": ref(k)}
    motivos = [("investigacion", "Investigación", "magnifying-glass", "motivo-investigacion"), ("persecucion", "Persecución", "person-running", "motivo-persecucion"),
               ("terror", "El Terror", "skull", "guillotina"), ("mitos", "Los Mitos", "eye", "azathoth"), ("muerte", "Muerte y duelo", "cross", "prision"),
               ("intriga", "Intriga", "mask", "el-comite")]
    pack = {"schema": 1, "id": MOD, "title": TITULO, "version": VERSION, "author": "Manuel Romera Chinchilla", "license": "Texto y planos © Chaosium / Edge; arte, música y código según NOTICE.md",
            "settings": {"fade": 3.5,
                         "motifs": [{"id": i, "label": l, "icon": c, "music": ref(m)} for i, l, c, m in motivos],
                         "effects": [cue("sfx-guillotina"), cue("sfx-mosquete"), cue("sfx-latido")],
                         "markers": {
                             "clocks": [
                                 {"id": "calaveras", "label": "El Coro de Calaveras", "segments": 10, "public": False, "announce": False,
                                  "phrases": ["Las carretas no dejan de llegar a la plaza.", "Más cabezas que nunca: la Ley de Pradial acelera los juicios.",
                                              "Los perros de París aúllan sin motivo.", "Los guillotinados ya no están quietos en sus fosas.",
                                              "Sueños de un trono en el centro del universo.", "Las calaveras de las catacumbas parecen cantar.",
                                              "Una nota que nadie toca se oye en toda la ciudad.", "El cielo nocturno se abre como un ojo.",
                                              "Festival del Ser Supremo, 8 de junio: Robespierre en el Campo de Marte.",
                                              "Diez mil almas: el Coro canta y el Ojo de Azathoth se abre."]},
                                 {"id": "sospecha", "label": "Bajo sospecha", "segments": 4, "public": True, "announce": True,
                                  "phrases": ["Alguien os ha visto hablar con quien no debíais.", "Un vecino os denuncia ante la sección.",
                                              "Agentes de la policía secreta os siguen.", "Orden de arresto: el Tribunal Revolucionario os espera."]},
                                 {"id": "conde", "label": "El hambre del conde", "segments": 4, "public": False, "announce": False,
                                  "phrases": ["Desaparece otro niño de Poissy.", "Fenalik pone sus ojos en Melodie.", "El conde envía sus invitaciones.",
                                              "La velada: el conde se alimenta."]}],
                             "milestones": [{"id": k, "label": l, "public": True} for k, l in [
                                 ("cementerio", "El incidente del cementerio"), ("panfleto", "¿Qué es el tercer estado?"), ("imprenta", "El asesinato en la imprenta"),
                                 ("informe", "El informe de Malon"), ("panuelo", "El pañuelo bordado «M. A.»"), ("invitacion", "La invitación de Fenalik"),
                                 ("sotano", "El sótano de Fenalik"), ("rigault-1794", "El ciudadano Rigault en las catacumbas"), ("gul", "La entrevista con el gul"),
                                 ("vacio", "El vacío supremo"), ("cuentas", "El libro de cuentas"), ("zann", "Dietrich Zann y la Música del Más Allá"),
                                 ("hoja", "La hoja con el sello de Rigault")]]}},
            "scenes": []}
    nombres = {a["slug"]: a["nombre"] for a in ACTORES}
    for i, (img, nombre, _c, mus, cues, figs, ays, lectura) in enumerate(ESC):
        clave = lectura if lectura in PAGINAS else TITULOS.get(lectura)
        pack["scenes"].append({
            "ref": {"flag": [MOD, "slug", f"e{i:02d}"]}, "order": POS[i], "name": nombre,
            "reading": {"uuid": PAGINAS[clave]} if clave else None,
            "music": ref(mus), "motifs": None, "cues": [cue(c) for c in cues], "ambient": None,
            "figures": [{"ref": {"uuid": f"Actor.{ACTOR_ID[f]}"}, "label": nombres[f].split(" (")[0]} for f in figs],
            "handouts": [{"ref": {"uuid": PAGINAS[f"ayuda:{n}"]}, "label": f"Ayuda {n} · {AYUDAS[n][0]}"} for n in ays],
            "notes": "", "thumb": A(f"escenas/thumbs/{img}.webp"), "stage": escenario(img), "mood": ANIMO_ESCENA.get(img)})
    json.dump(pack, open(R / "content" / "direccion-es.json", "w"), ensure_ascii=False, indent=1)
    return pack


def main():
    acts = actores()
    js = [guia()] + diarios_libro()
    aventura = {"_id": fid("aventura"), "name": TITULO, "img": A("escenas/00-portada.webp"), "sort": 0,
                "caption": "París, 1789 y 1794 · La llamada de Cthulhu 7.ª edición",
                "description": "<p>Horror de los Mitos en la Revolución francesa: un vampiro en Versalles en 1789 y un ritual que amenaza con sepultar "
                               "París durante el Terror de 1794. Seis investigadores pregenerados, PNJ y monstruos, el libro en diarios con las tiradas "
                               f"enlazadas, {len(AYUDAS)} ayudas de juego, {len(ESC)} escenas y {len(MAPAS)} planos, banda sonora de Mozart e integración con MR- Dirección.</p>",
                "actors": acts, "items": objetos_mundo(), "scenes": escenas(), "journal": js, "playlists": listas(), "tables": [], "macros": [],
                "cards": [], "combats": [], "folders": carpetas(), "flags": {MOD: {"version": VERSION}}}
    (R / "_data").mkdir(exist_ok=True)
    json.dump([aventura], open(R / "_data" / "aventura.json", "w"), ensure_ascii=False)
    # para el script: los objetos de primer plano de cada escena (los mundos importados antes de la 1.2.0 los reciben al cargar)
    json.dump({k: dir_flags(k) for k in VARIANTES.keys() | ESTATURA.keys() if dir_flags(k)}, open(R / "content" / "animos.json", "w"), ensure_ascii=False, indent=1)
    json.dump({f"e{i:02d}": PRIMER[e[0]] for i, e in enumerate(ESC) if e[0] in PRIMER}, open(R / "content" / "primer-plano-escenas.json", "w"), indent=1)
    pack = direccion()
    faltan = [e[7] for e in ESC if e[7] not in PAGINAS and e[7] not in TITULOS]
    n = sum(len(d["pages"]) for d in js)
    print(f"aventura: {len(acts)} actores, {len(aventura['items'])} objetos, {len(aventura['scenes'])} escenas, {len(js)} diarios ({n} páginas), "
          f"{sum(len(p['sounds']) for p in aventura['playlists'])} sonidos; Dirección: {len(pack['scenes'])} escenas; lecturas sin página: {faltan}")


if __name__ == "__main__":
    main()
