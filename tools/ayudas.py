#!/usr/bin/env python3
"""Recorta del escaneo (Trabajo REINADO/pag300, 300 ppp) las ayudas de juego del Apéndice E y los planos del libro:
assets/ayudas/ayuda-NN.webp y assets/mapas/<clave>.webp, con la marca MR en la esquina.
Rectángulos normalizados (x0, y0, x1, y1) sobre la página. Uso: python3 tools/ayudas.py"""
import sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools")); sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
from texto import T  # noqa: E402

# n: (título, página del PDF, rectángulo, giro en grados)
AYUDAS = {
    1: ("Informe del capitán Louis Malon", 118, (0.05, 0.445, 0.925, 0.885), 0),
    2: ("Diario anónimo de un soldado", 119, (0.05, 0.10, 0.97, 0.88), 0),
    3: ("¿Qué es el tercer estado? (panfleto)", 120, (0.215, 0.105, 0.785, 0.475), -90),
    4: ("¿Qué es el tercer estado? (cartel pintado)", 120, (0.215, 0.53, 0.785, 0.90), -90),
    5: ("El vacío supremo", 121, (0.08, 0.10, 0.94, 0.88), 0),
    6: ("Mapa de París, 1789 (jugadores)", 122, (0.09, 0.10, 0.92, 0.905), 0),
    7: ("Mapa de París, 1794 (jugadores)", 123, (0.09, 0.10, 0.96, 0.905), 0),
    8: ("Declaración de los Derechos del Hombre y del Ciudadano", 57, (0.0, 0.0, 1.0, 1.0), 0),
}
# planos del libro (para el Guardián): clave: (título, página o páginas, rectángulo)
MAPAS = {
    "paris-1789": ("Mapa para el Guardián: París, 1789", 26, (0.07, 0.068, 0.93, 0.905)),
    "paris-1794": ("Mapa para el Guardián: París, 1794", 64, (0.07, 0.068, 0.93, 0.905)),
    "catacumbas": ("Catacumbas de París", 30, (0.08, 0.072, 0.92, 0.88)),
    "imprenta": ("La imprenta de Raymond", 32, (0.06, 0.48, 0.48, 0.86)),
    "versalles": ("Versalles", 35, (0.07, 0.065, 0.94, 0.90)),
    "alrededores": ("Los alrededores de París", 48, (0.06, 0.07, 0.94, 0.90)),
    "mansion": ("Mansión y terrenos del conde Fenalik", 41, (0.10, 0.075, 0.93, 0.90)),
    "sotano": ("Sótano de Fenalik", 51, (0.53, 0.10, 0.92, 0.53)),
    "rigault": ("Las habitaciones de Rigault", 76, (0.05, 0.072, 0.96, 0.56)),
    "atico-zann": ("El ático de Zann", 86, (0.05, 0.072, 0.96, 0.56)),
    "ciudad": ("La ciudad de París, 1789-1794", (58, 59), (0.0, 0.0, 1.0, 1.0)),
}


def recorte(pag, rect):
    if isinstance(pag, tuple):          # doble página: se unen lado a lado
        ims = [recorte(p, rect) for p in pag]
        h = min(i.height for i in ims)
        ims = [i.resize((round(i.width * h / i.height), h)) for i in ims]
        out = Image.new("RGB", (sum(i.width for i in ims), h))
        x = 0
        for i in ims: out.paste(i, (x, 0)); x += i.width
        return out
    im = Image.open(T / "pag300" / f"p{pag:03d}.png").convert("RGB")
    x0, y0, x1, y1 = rect
    return im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))


def main():
    import marca
    for carpeta in ("ayudas", "mapas"): (R / "assets" / carpeta).mkdir(parents=True, exist_ok=True)
    for n, (_, pag, rect, giro) in AYUDAS.items():
        im = recorte(pag, rect).rotate(giro, expand=True) if giro else recorte(pag, rect)
        im.thumbnail((2000, 2000))
        marca.esquina(im).save(R / "assets" / "ayudas" / f"ayuda-{n:02d}.webp", "WEBP", quality=88, method=6)
        print("ayuda", n, im.size)
    for k, (_, pag, rect) in MAPAS.items():
        im = recorte(pag, rect)
        im.thumbnail((4000, 4000))
        marca.esquina(im).save(R / "assets" / "mapas" / f"{k}.webp", "WEBP", quality=86, method=6)
        im.resize((400, round(400 * im.height / im.width))).save(R / "assets" / "mapas" / f"{k}-mini.webp", "WEBP", quality=80)
        print("mapa", k, im.size)


if __name__ == "__main__":
    main()
