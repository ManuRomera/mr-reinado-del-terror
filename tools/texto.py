#!/usr/bin/env python3
"""Lee «El Reinado del Terror» (escaneo) y deja el texto del Guardián en content/libro.json: bloques {pag, tipo, html}
con tipo h1/h2/h3/p/li/nota/lectura/caja. El PDF es un escaneo: el texto sale del OCR de Vision (macOS) a 300 ppp,
que deja «Trabajo REINADO/ocr/pNNN.json» (ver tools/ocr.sh); los títulos se reconocen por color (rojo) y espaciado,
y las cajas por el fondo. Las tiradas del texto salen como enlaces de CoC7 (@coc7.check / @coc7.sanloss).
Uso: python3 tools/texto.py"""
import html, json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image

R = Path(__file__).resolve().parent.parent
T = Path("/Volumes/Datos_Dock/FoundryVTT/Trabajo REINADO")
PDF = Path("/Volumes/Datos_Dock/Rol/02 Aventuras y campañas/Colección de aventuras/La Llamada de Cthulhu 7.ª edición (CoC7)/"
           "14 La llamada de Cthulhu - El reinado del terror - 2021.pdf")
LIB = 4  # página del PDF = página del libro + 4

# páginas con texto corrido (las demás son arte, mapas, ayudas o fichas, que van aparte)
TEXTO = [p for p in range(11, 118) if p not in (14, 16, 24, 26, 30, 35, 37, 41, 44, 48, 53, 56, 57, 58, 59, 62, 64, 91, 92, 93)]
# zonas de imagen (mapas, ayudas, ilustraciones con letras) dentro de páginas de texto: x0, y0, x1, y1 normalizados
FUERA = {13: [(0, 0.43, 1, 1)], 21: [(0, 0.5, 1, 1)], 32: [(0, 0.08, 0.5, 0.92)], 51: [(0.52, 0.1, 1, 0.6)],
         76: [(0, 0.1, 1, 0.56)], 86: [(0, 0.1, 1, 0.58)], 110: [(0.2, 0.56, 0.7, 0.85)]}

# Español (como en el libro) -> CoC ID del sistema CoC7.
HAB = {
    "Antropología": "i.skill.anthropology", "Arqueología": "i.skill.archaeology", "Buscar libros": "i.skill.library-use",
    "Cerrajería": "i.skill.locksmith", "Charlatanería": "i.skill.fast-talk", "Contabilidad": "i.skill.accounting",
    "Crédito": "i.skill.credit-rating", "Derecho": "i.skill.law", "Descubrir": "i.skill.spot-hidden", "Disfrazarse": "i.skill.disguise",
    "Encanto": "i.skill.charm", "Equitación": "i.skill.ride", "Escuchar": "i.skill.listen", "Esquivar": "i.skill.dodge",
    "Historia": "i.skill.history", "Intimidar": "i.skill.intimidate", "Juego de manos": "i.skill.sleight-of-hand", "Lanzar": "i.skill.throw",
    "Medicina": "i.skill.medicine", "Mecánica": "i.skill.mechanical-repair", "Mitos de Cthulhu": "i.skill.cthulhu-mythos",
    "Nadar": "i.skill.swim", "Naturaleza": "i.skill.natural-world", "Ocultismo": "i.skill.occult", "Orientarse": "i.skill.navigate",
    "Persuasión": "i.skill.persuade", "Persuadir": "i.skill.persuade", "Primeros auxilios": "i.skill.first-aid",
    "Psicología": "i.skill.psychology", "Psicoanálisis": "i.skill.psychoanalysis", "Saltar": "i.skill.jump",
    "Seguir rastros": "i.skill.track", "Sigilo": "i.skill.stealth", "Tasación": "i.skill.appraise", "Trepar": "i.skill.climb",
    "Combatir (Pelea)": "i.skill.fighting-brawl", "Supervivencia": "i.skill.survival-any", "Conducir carruajes": "i.skill.drive-carriage",
    "Armas de fuego (Mosquete)": "i.skill.firearms-rifle-shotgun",
}
CAR = {"Inteligencia": "int", "Idea": "int", "Fuerza": "str", "Destreza": "dex", "Constitución": "con", "Poder": "pow",
       "Educación": "edu", "Apariencia": "app", "Tamaño": "siz", "CON": "con", "FUE": "str", "DES": "dex", "INT": "int", "POD": "pow",
       "EDU": "edu", "APA": "app"}
DIF = {"normal": 1, "difícil": 2, "dificil": 2, "extrema": 3, "extremo": 3, "crítico": 4, "crítica": 4}
HAB_L = {k.lower(): (k, v) for k, v in HAB.items()}
NOMBRES = sorted(set(list(HAB) + list(CAR) + ["Cordura", "Suerte"]), key=len, reverse=True)
RX_HAB = re.compile(r"(?<![\wÁÉÍÓÚáéíóúñ@:])(" + "|".join(re.escape(n) for n in NOMBRES) + r")(?![\wáéíóúñ])", re.I)
DADO = r"\d*D\d+(?:\s?[+-]\s?\d*D?\d+)?|\d+"
RX_SAN = re.compile(rf"(?:tirada de Cordura[^.;()<]{{0,40}}?|Cordura[^.;()<]{{0,25}}?|pérdida de )\(?({DADO})\s?/\s?({DADO})\)?", re.I)

# errores fijos del OCR
FIX = {"Dietrich Lann": "Dietrich Zann", "Malón": "Malon", "fcaro": "Ícaro", "ningiin": "ningún", " cpie ": " que ", "Fenallk": "Fenalik"}


def enlaces(h):
    """Tiradas del texto -> enlaces CoC7 (mismo criterio que en La reputación del señor Castiñeira)."""
    h = RX_SAN.sub(lambda m: m.group(0) + f" @coc7.sanloss[sanMin:{m.group(1).replace(' ', '')},sanMax:{m.group(2).replace(' ', '')}]"
                   f"{{Cordura {m.group(1).replace(' ', '')}/{m.group(2).replace(' ', '')}}}", h)
    plano = h

    def hab(nombre, ini):
        if nombre[0].islower() or (nombre.upper() in ("CON", "FUE", "DES", "INT", "POD", "EDU", "APA") and nombre != nombre.upper()): return nombre
        antes = re.sub(r"<[^>]+>|@coc7\.[a-z]+\[[^\]]*\]\{[^}]*\}", "", plano[max(0, ini - 80):ini]).lower()
        if not re.search(r"(tirada|éxito|tiran|tirar|tire|tiren|dado de|supera|enfrentad)[^.;]*$", antes): return nombre
        dif, pos = 1, -1
        for k, v in DIF.items():
            for mm in re.finditer(rf"\b{k}\b", antes):
                if mm.start() > pos and not re.search(r"[.;]", antes[mm.end():]): dif, pos = v, mm.start()
        if nombre.lower() == "cordura": return f"@coc7.check[subtype:attrib,name:san]{{{nombre}}}"
        if nombre.lower() == "suerte": return f"@coc7.check[subtype:attrib,name:lck]{{{nombre}}}"
        etiqueta = nombre + {1: "", 2: " (Difícil)", 3: " (Extrema)", 4: " (Crítica)"}[dif]
        car = next((v for k, v in CAR.items() if k.lower() == nombre.lower()), None)
        if car: return f"@coc7.check[subtype:charac,name:{car},difficulty:{dif}]{{{etiqueta}}}"
        return f"@coc7.check[subtype:skill,name:{HAB_L[nombre.lower()][1]},difficulty:{dif}]{{{etiqueta}}}"

    out, pos = [], 0
    for m in re.finditer(r"<[^>]+>|@coc7\.[a-z]+\[[^\]]*\]\{[^}]*\}", plano):
        out.append(RX_HAB.sub(lambda x, p=pos: hab(x.group(1), p + x.start()), plano[pos:m.start()]))
        out.append(m.group(0)); pos = m.end()
    out.append(RX_HAB.sub(lambda x, p=pos: hab(x.group(1), p + x.start()), plano[pos:]))
    return "".join(out)


# ---------------------------------------------------------------- maquetación
class Pagina:
    def __init__(self, n):
        self.n = n
        im = Image.open(T / "pag300" / f"p{n:03d}.png").convert("RGB")
        self.W, self.H = im.size
        self.a = np.asarray(im.resize((self.W // 2, self.H // 2))).astype(np.int16)
        self.h2, self.w2 = self.a.shape[:2]
        luz = self.a.mean(2)
        self.papel = np.median(self.a[luz > np.percentile(luz, 60)].reshape(-1, 3), 0)

    def region(self, l):
        y0, y1 = int(l["y"] * self.h2), int((l["y"] + l["h"]) * self.h2) + 1
        x0, x1 = int(l["x"] * self.w2), int((l["x"] + l["w"]) * self.w2) + 1
        return self.a[y0:y1, x0:x1].reshape(-1, 3)

    def color(self, l):
        """(tinta, fondo): media de los píxeles más oscuros y de los más claros de la línea."""
        r = self.region(l)
        if len(r) < 20: return None, None
        luz = r.mean(1)
        return r[luz <= np.percentile(luz, 12)].mean(0), r[luz >= np.percentile(luz, 75)].mean(0)


def rojo(c):
    return c is not None and c[0] > 95 and c[0] > c[1] * 1.55 and c[0] > c[2] * 1.4


def lineas(n):
    pg = Pagina(n)
    L = json.load(open(T / "ocr" / f"p{n:03d}.json"))
    out = []
    for l in L:
        t = l["t"].strip()
        if not t or l["y"] < 0.065 or l["y"] > 0.925: continue           # cabecera corrida y número de página
        if l["c"] < 0.3 and len(t) < 4: continue
        cx, cy = l["x"] + l["w"] / 2, l["y"] + l["h"] / 2
        if any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, y0, x1, y1 in FUERA.get(n, [])): continue
        if l["h"] > l["w"] * 1.5 or re.fullmatch(r"(CAP[IÍ]TULO|AP[EÉ]NDICE|INTERLUDIO)", t): continue   # pies girados y rótulos de capítulo
        tinta, fondo = pg.color(l)
        if tinta is None: continue
        luz_t, luz_f = tinta.mean(), fondo.mean()
        out.append(dict(l, t=t, rojo=rojo(tinta), oscuro=bool(luz_f < 110), caja=bool(abs(fondo - pg.papel).max() > 22)))
    return out, pg


def columnas(ls):
    """Orden de lectura: franjas separadas por líneas a todo lo ancho; en cada franja, columna izquierda y luego derecha."""
    # columnas = grupos de comienzos de línea de las líneas largas
    xs = sorted(l["x"] for l in ls if len(l["t"]) > 30 and l["w"] < 0.6)
    cols = []
    for x in xs:
        if cols and x - cols[-1][-1] < 0.08: cols[-1].append(x)
        else: cols.append([x])
    cols = [min(c) for c in cols if len(c) >= 3] or [0.0]
    cols = [c for i, c in enumerate(cols) if i == 0 or c - cols[i - 1] > 0.18]   # sangrías de citas, no columnas
    for l in ls:
        if l["w"] > 0.62 or (len(cols) > 1 and l["x"] < cols[1] - 0.02 and l["x"] + l["w"] > cols[1] + 0.05): l["col"] = -1
        else: l["col"] = max([i for i, c in enumerate(cols) if c <= l["x"] + 0.03] or [0])
    ancho = sorted([l for l in ls if l["col"] == -1], key=lambda l: l["y"])
    cortes = [0] + [l["y"] for l in ancho] + [2]
    orden = []
    for a, b in zip(cortes, cortes[1:]):
        fr = [l for l in ls if l["col"] != -1 and a <= l["y"] < b]
        for c in range(len(cols)): orden += sorted([l for l in fr if l["col"] == c], key=lambda l: l["y"])
        orden += [l for l in ancho if l["y"] == b]
    return filas(orden)


def filas(ls):
    """Une los trozos de una misma línea (Vision a veces parte una línea en dos) y marca las filas de tabla (trozos separados)."""
    if not ls: return ls
    alto = sorted(l["h"] for l in ls)[len(ls) // 2]
    out = []
    for l in ls:
        g = out[-1] if out else None
        if g and g[0]["col"] == l["col"] and abs(g[0]["y"] - l["y"]) < alto * 0.5: g.append(l)
        else: out.append([l])
    res = []
    for g in out:
        g.sort(key=lambda l: l["x"])
        if len(g) == 1: res.append(g[0]); continue
        huecos = [b["x"] - (a["x"] + a["w"]) for a, b in zip(g, g[1:])]
        l = dict(g[0], x=g[0]["x"], w=g[-1]["x"] + g[-1]["w"] - g[0]["x"], h=max(x["h"] for x in g))
        if max(huecos) > 0.025: l["celdas"] = [x["t"] for x in g]; l["t"] = " | ".join(l["celdas"])
        else: l["t"] = " ".join(x["t"] for x in g)
        l["rojo"] = any(x["rojo"] for x in g); res.append(l)
    return res


def une(prev, t):
    if prev.endswith("-") and t[:1].islower(): return prev[:-1] + t
    return prev + " " + t


VIÑETA = r"^[•◆@®⑨©○◎●]\s*"


def parrafos(n):
    ls, pg = lineas(n)
    ls = columnas(ls)
    if not ls: return []
    hs = sorted(l["h"] for l in ls)
    alto = hs[len(hs) // 2]                                            # altura de línea normal
    paso = sorted(b["y"] - a["y"] for a, b in zip(ls, ls[1:]) if a["col"] == b["col"] and 0 < b["y"] - a["y"] < alto * 3)
    paso = paso[len(paso) // 2] if paso else alto * 1.2
    bloques, cur = [], None
    for i, l in enumerate(ls):
        prev = ls[i - 1] if i else None
        gap = (l["y"] - prev["y"]) if prev and prev["col"] == l["col"] else 9
        izq = prev is not None and abs(l["x"] - prev["x"]) > 0.035 and prev["col"] == l["col"]
        grande = l["h"] > alto * 1.45
        corto = len(l["t"]) < 60 and not re.search(r"[.,;:-]$", l["t"]) and re.match(r"[A-ZÁÉÍÓÚÑ¿¡\d~]", l["t"]) is not None
        sig = ls[i + 1] if i + 1 < len(ls) else None
        aislado = gap > paso * 1.9 and sig is not None and sig["col"] == l["col"] and sig["y"] - l["y"] < paso * 2.2 \
            and not sig["t"][:1].islower() and len(l["t"]) < 48
        cabeza = (l["rojo"] or grande or aislado) and corto and not l["oscuro"] and not re.match(VIÑETA, l["t"]) \
            and not l["t"].startswith("Nota ") and "celdas" not in l
        if "celdas" in l:
            if cur and cur["tipo"] == "tabla" and gap < paso * 1.6: cur["filas"].append(l["celdas"])
            else: cur = {"pag": n, "tipo": "tabla", "filas": [l["celdas"]], "t": "", "cabeza": False}; bloques.append(cur)
            continue
        if cabeza:
            tipo = "h2" if (l["rojo"] and l["h"] > alto * 1.3) or l["h"] > alto * 1.9 else "h3"
            if cur and cur["tipo"] == tipo and cur["cabeza"] and gap < paso * 1.8:
                cur["t"] = une(cur["t"], l["t"]); continue
            cur = {"pag": n, "tipo": tipo, "t": l["t"], "cabeza": True}; bloques.append(cur); continue
        nuevo = cur is None or cur["cabeza"] or cur["tipo"] == "tabla" or gap > paso * 1.3 or gap < 0 or izq or re.match(VIÑETA, l["t"]) \
            or cur.get("oscuro") != l["oscuro"]
        if nuevo:
            cur = {"pag": n, "tipo": "p", "t": l["t"], "cabeza": False, "oscuro": l["oscuro"], "caja": l["caja"]}; bloques.append(cur)
        else:
            cur["t"] = une(cur["t"], l["t"])
    for b in bloques:
        t = b["t"]
        for k, v in FIX.items(): t = t.replace(k, v)
        t = re.sub(r"\b[Il]D(\d)", r"1D\1", t)
        if re.match(VIÑETA, t): b["tipo"] = "li"; t = re.sub(VIÑETA, "", t)
        elif b["tipo"] == "p" and b.get("oscuro"): b["tipo"] = "lectura"
        elif b["tipo"] == "p" and re.match(r"Nota (importante )?para el Guardi[aá]n", t): b["tipo"] = "nota"
        elif b["tipo"] == "p" and b.get("caja"): b["tipo"] = "caja"
        b["t"] = t
    return bloques


def main():
    out = []
    for n in TEXTO:
        for b in parrafos(n):
            if b["tipo"] == "tabla":
                if len(b["filas"]) == 1: b = dict(b, tipo="p", t=" · ".join(b["filas"][0]))
                else:
                    filas = "".join("<tr>" + "".join(f"<td>{enlaces(html.escape(c, quote=False))}</td>" for c in f) + "</tr>" for f in b["filas"])
                    out.append({"pag": n, "libro": n - LIB, "tipo": "tabla", "html": f"<table>{filas}</table>"}); continue
            t = html.escape(b["t"], quote=False)
            if b["tipo"] in ("p", "li", "nota", "lectura", "caja"):
                t = re.sub(r"^(Nota (?:importante )?para el Guardián:)", r"<b>\1</b>", t)
                t = enlaces(t)
            out.append({"pag": b["pag"], "libro": b["pag"] - LIB, "tipo": b["tipo"], "html": t})
    # párrafos partidos por salto de columna o de página
    fus = []
    for x in out:
        if fus and x["tipo"] == fus[-1]["tipo"] and x["tipo"] in ("p", "caja", "nota", "lectura") \
                and not re.search(r"[.:?!»)…]\s*$", fus[-1]["html"]) and x["html"][:1].islower():
            fus[-1]["html"] = une(fus[-1]["html"], x["html"])
        else:
            fus.append(x)
    (R / "content").mkdir(exist_ok=True)
    json.dump(fus, open(R / "content" / "libro.json", "w"), ensure_ascii=False, indent=0)
    print(f"content/libro.json: {len(fus)} bloques, {sum(x['html'].count('@coc7.') for x in fus)} enlaces de tirada")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for b in parrafos(int(sys.argv[1])): print(f"[{b['tipo']}] {b['t'][:160] or b.get('filas')}")
    else:
        main()
