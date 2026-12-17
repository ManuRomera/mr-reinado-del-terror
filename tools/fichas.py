#!/usr/bin/env python3
"""Fichas del Apéndice A como en el libro: nombre como título, línea en cursiva, características en tabla limpia,
rótulos rojos Combate/Habilidades, un ataque por línea y los apartados (Idiomas, Armadura…) con su etiqueta en negrita.
El OCR deja el nombre como párrafo y mezcla Combate/Habilidades en un solo párrafo: aquí se rehace a partir de los bloques.
Uso: fichas(bloques) → bloques (los del Apéndice A pasan a tipo "html"). `python3 tools/fichas.py` hace la autocomprobación."""
import html
import re

PAGINAS = (94, 100)
ETIQUETAS = ["Ataques por asalto", "Enfermedad", "Morder y retener (mnbr)", "Sujetar y morder (mnbr)", "Regeneración", "Cambio de forma",
             "Aversión a la luz del sol", "Aversión al ajo", "Conexión con el Simulacro", "Mordisco", "Garra", "Mirada", "Invisibilidad",
             "Invulnerabilidad", "Vinculación", "Puntos débiles", "Idiomas", "Armadura", "Hechizos", "Pérdida de Cordura", "Equipo", "Ritual de sacrificio",
             "PV", "Bonificación al daño media", "Corpulencia media", "Puntos de magia", "Movimiento"]
RX_ETIQ = re.compile(r"(?<![\w-])(" + "|".join(re.escape(e) for e in sorted(ETIQUETAS, key=len, reverse=True)) + r")(?::|(?= Este hechizo))\s*", re.I)
PALABRA = r"[\wáéíóúñÁÉÍÓÚÑ()/\-]+"
RX_ATAQUE = re.compile(r"(?:(?<=^)|(?<=\s))(?=(?:§\d+§|[A-ZÁÉÍÓÚ]" + PALABRA + r"\**(?: " + PALABRA + r"\**){0,3})(?: × 2)? (?:\d+%|N/A\b|Especial\b))")
RX_NOTA = re.compile(r"(?:(?<=^)|(?<=\s))(?=[*#]{1,2} (?=\S))")
CLAVES = ["FUE", "CON", "TAM", "DES", "INT", "APA", "POD", "EDU", "COR", "PV", "BD", "Corp.", "Mov", "PM"]
FILAS = (CLAVES[:5], CLAVES[5:10], CLAVES[10:])
RX_LINK = re.compile(r"@coc7\.\w+\[[^\]]*\]\{[^}]*\}")
TXT = lambda h: re.sub(r"<[^>]+>", "", h).strip()


def tabla(h):
    """Tabla de características rehecha en tres filas fijas (el OCR pega a veces dos casillas: «TAM 80 DES 40»)."""
    t = TXT(re.sub(r"</td>", " ", h)).replace("АРА", "APA")
    claves = "|".join(re.escape(c) for c in CLAVES)
    vals = {m.group(1): m.group(2).strip() for m in re.finditer(rf"(?<!\w)({claves})(?!\w):?\s*(.*?)(?=\s+(?:{claves})(?!\w)|$)", t)}
    if len(vals) < 12: return None
    celda = lambda c: f"<td><strong>{c}{':' if c in ('BD', 'Corp.', 'Mov', 'PM') else ''}</strong> {html.escape(vals.get(c, '—'))}</td>"
    return '<table class="mrt-caracteristicas">' + "".join("<tr>" + "".join(celda(c) for c in fila) + "</tr>" for fila in FILAS) + "</table>"


def _trozos(texto, *rxs):
    """Parte `texto` en cada inicio que encuentre alguna de las expresiones (sin perder nada)."""
    cortes = sorted({0} | {m.start() for rx in rxs for m in rx.finditer(texto)})
    return [texto[a:b].strip() for a, b in zip(cortes, cortes[1:] + [len(texto)]) if texto[a:b].strip()]


def _parrafo(s, ataques):
    m = RX_ETIQ.match(s)
    if m:
        etiqueta = next(e for e in ETIQUETAS if e.lower() == m.group(1).lower())
        return f'<p class="mrt-apartado"><strong>{etiqueta}:</strong> {s[m.end():]}</p>'
    if s[:1] in "*#": return f'<p class="mrt-nota-ficha"><em>{s}</em></p>'
    if ataques:
        m = re.match(r"(.+?)((?: × 2)? (?:\d+%|N/A\b|Especial\b).*)$", s)
        if m and not m.group(1).startswith("§"): return f'<p class="mrt-ataque"><em>{m.group(1)}</em>{m.group(2)}</p>'
        if m: return f'<p class="mrt-ataque">{s}</p>'
    return f"<p>{s}</p>"


def cuerpo(texto):
    """Texto tras la tabla → HTML: notas y descripción, Combate y Habilidades con sus apartados."""
    links = RX_LINK.findall(texto)
    for i, l in enumerate(links): texto = texto.replace(l, f"§{i}§", 1)
    partes = re.split(r"\b(Combate|Habilidades)\b(?= [A-ZÁÉÍÓÚ§])", texto)
    out = []
    for s in _trozos(partes[0], RX_NOTA, RX_ETIQ): out.append(_parrafo(s, False))
    for rotulo, sec in zip(partes[1::2], partes[2::2]):
        out.append(f'<p class="mrt-rotulo"><strong><em>{rotulo}</em></strong></p>')
        rxs = (RX_ETIQ, RX_NOTA, RX_ATAQUE) if rotulo == "Combate" else (RX_ETIQ, RX_NOTA)
        for s in _trozos(sec, *rxs): out.append(_parrafo(s, rotulo == "Combate"))
    h = "\n".join(out)
    for i, l in enumerate(links): h = h.replace(f"§{i}§", l)
    return h


def _es_nombre(bs, i):
    b = bs[i]; t = TXT(b["html"])
    if b["tipo"] != "p" or len(t) > 80 or "," not in t or ":" in t: return False
    sig = [x["tipo"] for x in bs[i + 1:i + 3]]
    return sig[:1] == ["tabla"] or (sig == ["p", "tabla"] and len(TXT(bs[i + 1]["html"])) < 60) or t.startswith("Protovampiros,")


def fichas(bs):
    idx = [i for i, b in enumerate(bs) if PAGINAS[0] <= b["pag"] <= PAGINAS[1]]
    if not idx: return bs
    a, z = idx[0], idx[-1] + 1
    seg, out, i = bs[a:z], [], 0
    while i < len(seg):
        if not _es_nombre(seg, i):
            out.append(seg[i]); i += 1; continue   # títulos de parte y lo que no es ficha
        nombre = TXT(seg[i]["html"]); i += 1
        if seg[i]["tipo"] == "p" and seg[i + 1]["tipo"] == "tabla" and len(TXT(seg[i]["html"])) < 60 and nombre.rstrip(",.").count(",") == 0:
            nombre += " " + TXT(seg[i]["html"]); i += 1
        nombre = re.sub(r",[.,]+", ",", nombre)
        n, _, sub = nombre.partition(",")
        h = [f'<h3 class="mrt-ficha">{html.escape(n.strip())}</h3>', f'<p class="mrt-sub"><em>{html.escape(sub.strip())}</em></p>']
        textos, hay_tabla = [], False
        while i < len(seg) and not _es_nombre(seg, i) and seg[i]["tipo"] != "h2":
            b = seg[i]; i += 1; t = TXT(b["html"])
            if b["tipo"] == "tabla":
                if textos: h.append(cuerpo(" ".join(textos))); textos = []
                h.append(tabla(b["html"]) or b["html"]); hay_tabla = True; continue
            if not hay_tabla and b["tipo"] == "p" and len(t) < 20:
                h.append(f'<p class="mrt-apartado"><strong>{b["html"]}</strong></p>'); continue  # «Protovampiros» sobre la tabla
            if not hay_tabla and b["tipo"] == "p":
                h.append(f"<p>{b['html']}</p>"); continue   # descripción antes de la tabla (protovampiros)
            textos.append(b["html"])
        if textos: h.append(cuerpo(" ".join(textos)))
        out.append({"pag": seg[0]["pag"], "libro": seg[0].get("libro"), "tipo": "html", "html": "\n".join(h)})
    return bs[:a] + out + bs[z:]


if __name__ == "__main__":
    assert tabla("<table><tr><td>FUE 50</td><td>CON 45</td><td>TAM 80 DES 40</td><td>INT 90</td></tr><tr><td>APA 50</td><td>POD 85</td><td>EDU 80</td>"
                 "<td>COR 57</td><td>PV 12</td></tr><tr><td>BD: +1D4</td><td>Corp.:-1 Mov: 9</td><td>PM: 17</td></tr></table>").count("</strong> —") == 0
    c = cuerpo("* 1 disparo cada 4 asaltos. Combate Pelea 70% (35/14), daño 1D3+ 1D4 Pistola de chispa* 80% (40/16), daño 1D6+1 "
               "Esquivar 30% (15/6) * 1 disparo cada 4 asaltos. Habilidades Crédito 60%, Derecho 30%. idiomas: Francés 70%. Armadura: Ninguna.")
    assert c.count('class="mrt-ataque"') == 3 and "<em>Pistola de chispa*</em> 80%" in c and "<strong>Idiomas:</strong> Francés 70%." in c, c
    g = cuerpo("Combate Ataques por asalto: 3 (garra o mordisco) Enfermedad: Se infectan. Pelea 40% (20/8) Mirada Especial (tirada de "
               "@coc7.check[subtype:charac,name:pow,difficulty:1]{POD} enfrentada), ver nota @coc7.check[subtype:skill,name:i.skill.dodge]{Esquivar} 70% (35/14)")
    assert g.count('class="mrt-apartado"') == 2 and g.count('class="mrt-ataque"') == 3 and "{POD} enfrentada" in g, g
    print("fichas: ok")
