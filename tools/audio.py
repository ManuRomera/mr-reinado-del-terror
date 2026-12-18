#!/usr/bin/env python3
"""Banda sonora de MR- El Reinado del Terror: Mozart en grabaciones libres de Wikimedia Commons (Musopen y otras; dominio
público, CC0, CC BY-SA y EFF Open Audio License) para las escenas de época, música de terror de la Biblioteca Sonora MR
(Scott Buckley y Kevin MacLeod, CC BY 4.0) para el miedo y los Mitos, ver content/creditos-audio.json y NOTICE.md, y
efectos CC0 de Freesound.
Obras completas (nunca bucles cortos): los números breves del Réquiem se encadenan en suites; se quita la cola, se cierra el
bucle con fundido circular y se normaliza a -26 LUFS. Las de más de 10 min se acortan (Foundry solo carga en búfer ≤10 min).
Fuentes en «Trabajo REINADO/audio-fuentes» (mozart/*, mozart/fuentes.json, freesound/*).
Uso: python3 tools/audio.py [clave ...]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parent.parent
SRC = Path("/Volumes/Datos_Dock/FoundryVTT/Trabajo REINADO/audio-fuentes")
OUT = R / "assets" / "audio"
SR = 48000
CINTA = "highpass=f=35,lowpass=f=16000,acompressor=threshold=-22dB:ratio=1.8:attack=20:release=300"
MAX = 570  # s

S40 = "Wolfgang_Amadeus_Mozart_-_Symphony_40_g-moll_-_"
K421 = "Mozart_-_String_Quartet_No._15_in_D_minor_K421_-_"
REQ = lambda *n: [f"PMLP02751-S002-{i:02d}-Mozart_Requiem_Mass.ogg" for i in n]
BIB = Path("/Volumes/Datos_Dock/Trigkey NAS/Compartido/Biblioteca_Sonora_MR")
B = lambda ruta: [f"bib:{ruta}"]   # pista de la Biblioteca Sonora MR (ya es bucle; solo se iguala el volumen)
# clave -> (archivos que se encadenan, título, [segundos inicio, fin] del tramo que lleva la emoción o None)
# Época (Mozart) donde la escena es histórica o social; música de terror donde la escena es miedo, misterio o los Mitos.
MUSICA = {
    "tema-reinado": ([S40 + "1._Molto_allegro.ogg"], "Sinfonía n.º 40 en sol menor, K. 550: I. Molto allegro", None),
    "paris-1789": ([K421 + "I._Allegro_moderato_Musopen_String_Quartet_.flac"], "Cuarteto de cuerda n.º 15 en re menor, K. 421: I. Allegro moderato", None),
    "versalles": ([S40 + "3._Menuetto_Allegretto-Trio.ogg"], "Sinfonía n.º 40, K. 550: III. Menuetto. Allegretto – Trio", None),
    "jardines": ([K421 + "II._Andante_Musopen_String_Quartet_.flac"], "Cuarteto K. 421: II. Andante", None),
    "fenalik": (["Wolfgang_Amadeus_Mozart_-_Don_Giovanni_-_Overtüre.ogg"], "Don Giovanni, K. 527: obertura", None),
    "zann": (["Mozart_String_Quartet_No._15_In_C_Major_Les_Dissonances_K465_I._Adagio-Allegro.ogg"], "Cuarteto «Disonancias», K. 465: I. Adagio (introducción)", (0, 99.5)),
    "carreta": (REQ(1), "Réquiem en re menor, K. 626: Introitus y Kyrie", None),
    "guillotina": (REQ(2, 4, 6), "Réquiem, K. 626: Dies irae, Rex tremendae, Confutatis", None),
    "prision": (REQ(7), "Réquiem, K. 626: Lacrimosa", None),
    "epilogo": (REQ(12, 13), "Réquiem, K. 626: Agnus Dei, Lux aeterna", None),
    "cementerio": (B("Musica/terror-gotico/misterio/ossuary-1-a-beginning.ogg"), "Ossuary 1 - A Beginning", None),
    "catacumbas": (B("Musica/terror-gotico/miedo/katabasis-i.ogg"), "Katabasis I", None),
    "osario-1794": (B("Musica/terror-gotico/misterio/penumbra.ogg"), "Penumbra", None),
    "gules": (B("Musica/actual/miedo/gathering-darkness.ogg"), "Gathering Darkness", None),
    "poissy": (B("Musica/terror-gotico/investigacion/ossuary-6-air.ogg"), "Ossuary 6 - Air", None),
    "mansion": (B("Musica/terror-gotico/tension/this-house.ogg"), "This House", None),
    "danza-muerte": (B("Musica/terror-gotico/batalla/classic-horror-3.ogg"), "Classic Horror 3", None),
    "sotano": (B("Musica/terror-gotico/miedo/halls-of-the-undead.ogg"), "Halls of the Undead", None),
    "bosque": (B("Musica/terror-gotico/tension/katabasis-ii.ogg"), "Katabasis II", None),
    "taberna": (B("Musica/medieval/humor/folk-round.ogg"), "Folk Round", None),
    "el-comite": (B("Musica/actual/tension/darkest-child.ogg"), "Darkest Child", None),
    "feydeau": (B("Musica/medieval/anoranza/sad-trio.ogg"), "Sad Trio", None),
    "azathoth": (B("Musica/terror-gotico/miedo/eyes-in-the-void.ogg"), "Eyes in the Void", None),
    # motivos (MR- Dirección)
    "motivo-investigacion": (B("Musica/terror-gotico/investigacion/unraveling.ogg"), "Unraveling", None),
    "motivo-persecucion": ([S40 + "4._Allegro_assai.ogg"], "Sinfonía n.º 40, K. 550: IV. Allegro assai", None),
}
# Ambientes en bucle (Freesound CC0): clave -> archivo
AMBIENTES = {"gentio-motin": "gentio-motin.mp3", "fuego": "fuego.mp3", "goteo": "goteo.mp3", "viento": "viento.mp3",
             "taberna": "taberna.mp3", "campanas": "campanas.mp3", "carruaje": "carruaje.mp3", "lluvia": "lluvia.ogg",
             "tormenta": "tormenta.ogg"}
# Efectos sueltos: clave -> archivo
EFECTOS = {"guillotina": "guillotina.mp3", "tambores": "tambores.mp3", "mosquete": "mosquete.mp3", "espadas": "espadas.mp3",
           "aullido": "aullido.mp3", "grunido": "grunido.mp3", "puerta": "puerta.mp3", "cadenas": "cadenas.mp3", "ratas": "ratas.mp3",
           "vitores": "vitores.mp3", "pasos": "pasos.mp3", "caballos": "caballos.mp3", "violin": "violin.mp3", "latido": "latido.mp3",
           "golpes-puerta": "golpes-puerta.ogg", "cristal": "cristal.ogg"}


def lee(ruta):
    cmd = ["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def sin_cola(x, umbral=-50):
    e = np.abs(x).max(axis=1); s = np.where(e > 10 ** (umbral / 20))[0]
    return x[s[0]: s[-1] + 1] if len(s) else x


def corte(x, n, ini_max=25, fin_desde=None):
    """Punto de cierre c y arranque s0 con envolventes parecidas (para que el fundido circular no descuadre el pulso)."""
    from numpy.lib.stride_tricks import sliding_window_view as ventanas
    h = SR // 100; mono = x.mean(axis=1); L = len(mono) // h * h
    env = np.sqrt(np.add.reduceat(mono[:L] ** 2, np.arange(0, L, h)) / h)
    m = 2 * n // h
    norm = lambda W: (W - W.mean(axis=-1, keepdims=True)) / (W.std(axis=-1, keepdims=True) + 1e-9)
    c0 = fin_desde if fin_desde is not None else max(m + ini_max * 100, len(env) - 4500)
    W = norm(ventanas(env[c0:c0 + 6000], m)); S = norm(ventanas(env[: ini_max * 100 + m], m)[::10])
    Rm = S @ W.T / m; Rm[0] += 0.05
    a, b = np.unravel_index(np.argmax(Rm), Rm.shape)
    return a * 10 * h, (c0 + b) * h, float(Rm[a, b])


def bucle(x, xf):
    n = int(xf * SR); t = np.linspace(0, np.pi / 2, n)[:, None]
    return np.concatenate([x[-n:] * np.cos(t) + x[:n] * np.sin(t), x[n:-n]])


def escribe(x, destino, lufs, br, filtro=CINTA):
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", f"{filtro},loudnorm=I={lufs}:TP=-2:LRA=11", "-ar", "48000", "-c:a", "libopus", "-b:a", br, str(destino)],
                   input=x.astype(np.float32).tobytes(), check=True)
    print("hecho", destino.relative_to(R), f"{len(x) / SR:.0f} s")


def musica(clave):
    fuentes, _t, tramo = MUSICA[clave]
    if fuentes[0].startswith("bib:"):                 # ya es un bucle cerrado: solo volumen y formato del módulo
        return escribe(lee(BIB / fuentes[0][4:]), OUT / "musica" / f"{clave}.ogg", -26, "112k", "anull")
    x = np.concatenate([sin_cola(lee(SRC / "mozart" / f)) for f in fuentes])
    if tramo:                                         # tramo corto: entero, cerrado con un fundido circular
        return escribe(bucle(x[int(tramo[0] * SR): int(tramo[1] * SR)], 3.0), OUT / "musica" / f"{clave}.ogg", -26, "112k")
    x = x[: len(x) - int(4 * SR)]                     # fuera el final con ritardando
    n = int(3 * SR)
    fin = int((MAX - 45) * 100) if len(x) / SR > MAX else None   # cerrar antes de los 10 min
    s0, c, r = corte(x, n, fin_desde=fin)
    t = np.linspace(0, np.pi / 2, n)[:, None]
    y = np.concatenate([x[c:c + n] * np.cos(t) + x[s0:s0 + n] * np.sin(t), x[s0 + n:c]])
    print(f"  {clave}: {s0 / SR:.1f}–{c / SR:.1f} s de {len(x) / SR:.0f} s (parecido {r:.2f})")
    escribe(y, OUT / "musica" / f"{clave}.ogg", -26, "112k")


def ambiente(clave):
    x = sin_cola(lee(SRC / "freesound" / AMBIENTES[clave]))
    x = x[: int(min(len(x) / SR, 240) * SR)]
    escribe(bucle(x, 4.0), OUT / "ambientes" / f"{clave}.ogg", -30, "80k", "highpass=f=30")


def efecto(clave):
    x = sin_cola(lee(SRC / "freesound" / EFECTOS[clave]), -55)
    x = x[: int(min(len(x) / SR, 20) * SR)].copy()
    n = int(0.15 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]
    escribe(x, OUT / "efectos" / f"{clave}.ogg", -18, "80k", "highpass=f=30")


def creditos():
    """Créditos de la banda sonora para NOTICE y el diario."""
    fs = {}
    for ln in (SRC / "freesound" / "lista.txt").read_text().splitlines():
        p = ln.split(" ", 3)
        if len(p) >= 3: fs[p[0]] = (p[1].split("_")[0], p[2].replace("%20", " "), p[3] if len(p) > 3 else "")
    fu = {x["archivo"]: x for x in json.load(open(SRC / "mozart" / "fuentes.json"))}
    bib = {p["ruta"]: p for p in json.load(open(BIB / "catalogo.json"))["pistas"]}
    fuente = lambda f: ({"url": bib[f[4:]]["origen"], "licencia": bib[f[4:]]["licencia"], "interpretes": bib[f[4:]]["autor"]} if f.startswith("bib:")
                        else {"url": fu[f]["url"], "licencia": fu[f]["licencia"], "interpretes": fu[f]["artista"]})
    out = {"musica": [{"clave": k, "titulo": v[1], "fuentes": [fuente(f) for f in v[0]]} for k, v in MUSICA.items()], "freesound": []}
    for k, f in {**AMBIENTES, **EFECTOS}.items():
        base = Path(f).stem
        if base in fs: out["freesound"].append({"clave": k, "id": fs[base][0], "autor": fs[base][1], "titulo": fs[base][2]})
    (R / "content").mkdir(exist_ok=True)
    json.dump(out, open(R / "content" / "creditos-audio.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    claves = sys.argv[1:] or (list(MUSICA) + [f"amb:{k}" for k in AMBIENTES] + [f"sfx:{k}" for k in EFECTOS])
    for k in claves:
        if k.startswith("amb:"): ambiente(k[4:])
        elif k.startswith("sfx:"): efecto(k[4:])
        else: musica(k)
    creditos()
