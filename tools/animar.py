"""Variantes de ánimo animadas con vídeo generado (Google Flow / Veo, «Animar imagen»).
1) python3 tools/animar.py ref renault asustado    -> art_src/flow/ref-renault-asustado.png: la figura sobre verde liso, 9:16, para subirla a Flow
2) en Flow: Animar imagen + esa referencia + el movimiento (cámara fija, fondo verde, pies quietos); descargar a 720p
3) python3 tools/animar.py webm renault asustado ~/Downloads/xxx.mp4
   -> quita el verde, lo cuadra con la variante fija (misma escala, pies y centro), marca en el pie, bucle de ida y vuelta
   -> assets/actores/animos/renault-asustado.webm (VP9 con alfa); el mp4 se guarda en art_src/flow/
   Vibes se mueve demasiado deprisa: añadir la velocidad al final (0.51 es la buena) y se ralentiza con fotogramas interpolados.
foundry.py usa la .webm cuando existe y la .webp si no."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools")); sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
from animos import ruta  # noqa: E402
FLOW = R / "art_src" / "flow"
VERDE = (0, 177, 64)


def ref(clave, animo):
    f = Image.open(R / "art_src" / "raw" / f"animo-{clave}-{animo}.png").convert("RGBA"); f = f.crop(f.getbbox())
    f = f.resize((round(f.width * 1650 / f.height), 1650), Image.LANCZOS)
    if f.width > 1040: f = f.resize((1040, round(f.height * 1040 / f.width)), Image.LANCZOS)
    c = Image.new("RGBA", (1080, 1920), VERDE + (255,)); c.alpha_composite(f, ((1080 - f.width) // 2, 1920 - 130 - f.height))
    FLOW.mkdir(parents=True, exist_ok=True); out = FLOW / f"ref-{clave}-{animo}.png"; c.convert("RGB").save(out); return out


def key(a):
    a = a.astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    al = np.clip(1 - (g - np.maximum(r, b) - 25) / 50, 0, 1)
    a[..., 1] = np.minimum(g, np.maximum(r, b) + 8)  # sin reflejo verde en los bordes
    return Image.fromarray(np.dstack([a, al[..., None] * 255]).clip(0, 255).astype(np.uint8))


def caja(im): return im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()


def webm(clave, animo, mp4, vel=1.0):
    import marca
    vf = ["-vf", f"setpts=PTS/{vel},minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1"] if vel != 1 else []
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), *vf, f"{d}/%03d.png"], check=True)
        fs = [key(np.asarray(Image.open(p).convert("RGB"))) for p in sorted(Path(d).glob("*.png"))]
    base = Image.open(R / "assets" / ruta(clave, animo)); bb, fb = caja(base), caja(fs[0])
    s = (bb[3] - bb[1]) / (fb[3] - fb[1]); dx, dy = round((bb[0] + bb[2]) / 2 - (fb[0] + fb[2]) / 2 * s), round(bb[3] - fb[3] * s)
    def cuadra(f):
        f = f.resize((round(f.width * s), round(f.height * s)), Image.LANCZOS); o = Image.new("RGBA", base.size); o.paste(f, (dx, dy), f); return o
    out = [cuadra(f) for f in fs]; pt = marca.punto_pie(out[0]); out = [marca.discreta(f, *pt, 0.09) for f in out]
    seq = out + out[-2:0:-1]  # ida y vuelta: Flow no acaba en la postura del principio
    dst = (R / "assets" / ruta(clave, animo)).with_suffix(".webm")
    with tempfile.TemporaryDirectory() as d:
        for i, f in enumerate(seq): f.save(f"{d}/{i:03d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{d}/%03d.png", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                        "-crf", "30", "-b:v", "0", "-row-mt", "1", "-an", str(dst)], check=True)
    FLOW.mkdir(parents=True, exist_ok=True)
    if mp4.resolve() != (FLOW / f"{clave}-{animo}.mp4").resolve(): shutil.copy(mp4, FLOW / f"{clave}-{animo}.mp4")
    return dst


if __name__ == "__main__":
    orden, clave, animo, *resto = sys.argv[1:]
    print(ref(clave, animo) if orden == "ref" else webm(clave, animo, Path(resto[0]).expanduser(), float(resto[1]) if len(resto) > 1 else 1.0))
