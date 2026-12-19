#!/usr/bin/env python3
"""Variantes de ánimo de las figuras para MR- Dirección (0.16+): la MISMA figura con otro ánimo.
gen  → Codex edita el original (art_src/raw/figura-<clave>.png, adjunto como referencia) y deja art_src/raw/animo-<clave>-<ánimo>.png
post → la cuadra con su figura: mismo factor de escala que la base (los originales salen al mismo tamaño en el lienzo), pies en la
       misma línea y piernas en el mismo eje; marca en el pie → assets/actores/animos/<clave>-<ánimo>.webp
hoja → hoja de control: base y variantes a la escala final, sobre verde.
foundry.py lee VARIANTES y pone la bandera mr-direccion.moods = {ánimo: ruta} en cada actor.
Uso: python3 tools/animos.py gen|post|hoja [--only clave,clave] [--jobs 3]"""
import argparse, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
RAW = R / "art_src" / "raw"
sys.path.insert(0, str(R / "tools")); sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
from arte import FIGURAS, ESTILO, sin_fondo, recorta_alfa, guarda  # noqa: E402

# Ánimos de MR- Dirección: asustado, combate, investigacion, herido, alegre. «Combate» = en guardia, preparado; nunca atacando ni
# disparando, y sin humo, fogonazos ni partículas (salen mal en los vídeos de ida y vuelta). Solo los que pide el personaje en la aventura.
TODOS = {"asustado": "terrified: recoiling and hunched, one hand raised before the face, eyes wide open with horror",
         "combate": "on guard and ready for a fight, feet apart, weapon held ready but not used, alert, grim and determined",
         "investigacion": "absorbed in examining a clue: bent slightly forward studying a paper or object held in the hands, frowning in concentration",
         "herido": "wounded: limping, one hand pressed to a bleeding side, torn and bloodied clothes, face twisted in pain, still standing",
         "alegre": "relieved and joyful: a broad smile, one arm raised in triumph"}
PJ = {k: dict(TODOS) for k in ("renault", "beaumains", "dupois", "pressi", "babin", "hugel")}
VARIANTES = {**PJ,
    "malon": {"combate": "sabre drawn and flintlock pistol held ready, on guard, commanding", "herido": "a prisoner in 1794: bruised face, torn uniform, hands bound in front, still proud"},
    "rigault": {"investigacion": "examining a skull in his hands with clinical curiosity", "asustado": "terrified, stepping back, clutching his medical bag to his chest"},
    "rigault-1794": {"alegre": "a mad triumphant smile, arms spread wide as if conducting a choir of the dead", "investigacion": "reading an ancient grimoire held open in his hands, fervent"},
    "zann": {"asustado": "maddened with terror, clutching his violin to his chest, staring at something unseen above", "herido": "exhausted and bleeding from the fingers, violin bow broken, haggard"},
    "celine": {"asustado": "frightened, shielding herself with an arm", "combate": "a knife held low and ready, fierce and protective"},
    "hieronymus": {"asustado": "a frightened child hugging his wooden toy horse, tearful", "alegre": "a happy child laughing, holding up his wooden toy horse"},
    "fenalik": {"combate": "baring long vampire fangs, clawed hands outstretched to seize his prey, eyes glowing red", "herido": "wounded vampire, a wooden stake in his chest, snarling, dark blood"},
    "heron": {"combate": "on guard with a flintlock pistol held ready, cold and paranoid", "investigacion": "reading a denunciation letter with narrowed suspicious eyes"},
    "robespierre": {"alegre": "a thin satisfied smile, one hand raised as if addressing a cheering crowd"},
    "melodie": {"asustado": "terrified, hands at her throat, pale as death"},
    "benoit": {"asustado": "terrified, stepping back with both hands raised"},
    "soldado": {"combate": "musket with bayonet levelled forward, ready to charge"},
    "revolucionario": {"combate": "brandishing his pike forward, shouting"},
    "policia-secreta": {"combate": "on guard, cudgel held ready, menacing"},
    "guillaume": {"combate": "crouched to pounce, claws spread and jaws open, snarling"},
    "protovampiro": {"combate": "crouched and ready to pounce, clawed hands raised, open fanged maw"},
}


# Ajuste a ojo cuando Codex dibujó la variante a otra escala en el lienzo (revisar con «hoja»).
ESCALA = {("guillaume", "combate"): 0.85}


def ruta(clave, animo):
    return f"actores/animos/{clave}-{animo}.webp"


def uno(clave, animos, modelo):
    ref = RAW / f"figura-{clave}.png"
    pendientes = {m: d for m, d in animos.items() if not (RAW / f"animo-{clave}-{m}.png").exists()}
    if not pendientes: return f"--  {clave}"
    t0 = time.time(); r = None
    for _ in range(2):
        lista = "\n".join(f"- art_src/raw/animo-{clave}-{m}.png: {d}." for m, d in pendientes.items())
        prompt = (f"La imagen adjunta es la figura de un personaje: {FIGURAS[clave]}\nUsa tu herramienta de generación/edición de imágenes, tomando la "
                  f"imagen adjunta como referencia, para crear {len(pendientes)} variante(s) de ESTE MISMO PERSONAJE: misma cara, mismo pelo, misma "
                  f"ropa, colores y objetos, mismo estilo pictórico, misma luz, MISMO TAMAÑO Y ENCUADRE en el lienzo (la cabeza a la misma altura y los "
                  f"pies en la misma línea si está de pie). Solo cambia la postura y la expresión. Vertical 1024x1536, cuerpo entero de la cabeza a los "
                  f"pies, fondo totalmente transparente (canal alfa real), sin suelo ni sombra, sin texto. {ESTILO}\n"
                  f"Copia cada PNG que tu herramienta devuelva EN ESTA SESIÓN (su ruta exacta, nunca el más reciente de la carpeta) a:\n{lista}\n"
                  f"No hagas nada más ni toques otros archivos.")
        r = subprocess.run(["codex", "exec", "-m", modelo, "-c", 'model_reasoning_effort="low"', "--skip-git-repo-check", "-s", "workspace-write",
                            "-i", str(ref), "--", prompt], cwd=R, capture_output=True, text=True, timeout=1800, stdin=subprocess.DEVNULL)
        pendientes = {m: d for m, d in pendientes.items() if not (RAW / f"animo-{clave}-{m}.png").exists()}
        if not pendientes: return f"OK  {clave} {time.time() - t0:.0f}s"
    return f"ERR {clave} faltan {list(pendientes)} {(r.stdout + r.stderr)[-200:]}".replace("\n", " ")


def eje_piernas(fig):
    """x del centro de masa del tercio bajo (piernas): así una mano o un arma extendidas no desplazan la figura."""
    baja = fig.getchannel("A").crop((0, int(fig.height * .7), fig.width, fig.height))
    col = [sum(baja.crop((i, 0, i + 1, baja.height)).getdata()) for i in range(baja.width)]
    return sum(i * v for i, v in enumerate(col)) / max(1, sum(col))


def cuadra(clave, im, lado=1024, visible=0.96, pie=0.02, ajuste=1.0):
    """Coloca la variante como arte.figura() colocó la base: misma escala de píxel, mismos pies, mismo eje de piernas."""
    import marca
    base = recorta_alfa(sin_fondo(Image.open(RAW / f"figura-{clave}.png").convert("RGBA")))
    s = round(lado * visible) / base.height
    if base.width * s > lado: s = lado / base.width
    cx_base = (lado - base.width * s) / 2 + eje_piernas(base) * s
    fig = recorta_alfa(sin_fondo(im.convert("RGBA")))
    fig = fig.resize((round(fig.width * s * ajuste), round(fig.height * s * ajuste)), Image.LANCZOS)
    out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    out.alpha_composite(fig, (round(cx_base - eje_piernas(fig)), round(lado * (1 - pie)) - fig.height))
    return marca.pie(out)


def post(a):
    for clave, animos in VARIANTES.items():
        if a.only and clave not in a.only: continue
        for m in animos:
            p = RAW / f"animo-{clave}-{m}.png"
            if p.exists(): guarda(cuadra(clave, Image.open(p), ajuste=ESCALA.get((clave, m), 1.0)), ruta(clave, m), 88); print("hecho", clave, m)


def hoja(a, W=200):
    filas = [k for k in VARIANTES if not a.only or k in a.only]
    out = Image.new("RGB", (W * 6, W * len(filas)), (70, 110, 70))
    for y, k in enumerate(filas):
        for x, src in enumerate([f"actores/figuras/{k}.webp"] + [ruta(k, m) for m in VARIANTES[k]]):
            p = R / "assets" / src
            if p.exists(): im = Image.open(p).convert("RGBA").resize((W, W)); out.paste(im, (x * W, y * W), im)
    out.save(a.salida, quality=82); print(a.salida)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("accion", choices=["gen", "post", "hoja"]); ap.add_argument("--only", type=lambda s: s.split(","))
    ap.add_argument("--jobs", type=int, default=3); ap.add_argument("--modelo", default="gpt-6.1-sol"); ap.add_argument("--salida", default="/tmp/animos.jpg")
    a = ap.parse_args()
    if a.accion == "gen":
        todo = [(k, v) for k, v in VARIANTES.items() if not a.only or k in a.only]
        with ThreadPoolExecutor(a.jobs) as ex:
            for res in ex.map(lambda t: uno(*t, a.modelo), todo): print(res, flush=True)
    elif a.accion == "post": post(a)
    else: hoja(a)
