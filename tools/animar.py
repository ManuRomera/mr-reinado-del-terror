"""Variantes de ánimo animadas: cada webp de assets/actores/animos pasa a WebM (VP9 con alfa) con un bucle corto que
cuenta lo que hace la figura. Es la misma imagen deformada fila a fila desde los pies (que no se mueven, ni la marca):
asustado tiembla, combate cambia el peso de pierna, investigación respira despacio y se inclina, herido jadea y se
vence, alegre rebota.   python3 tools/animar.py [--only renault,malon] [--gif carpeta]"""
import argparse, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from animos import VARIANTES, ruta  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FPS = 24
S = lambda k, t, f=0.0: np.sin(2 * np.pi * (k * t + f))  # noqa: E731  k ciclos enteros por bucle: cierra sin salto

# ánimo -> (fotogramas, f(t) -> (inclinación, respiración, temblor)), todo en fracción de la altura de la figura
MOV = {
    "asustado": (48, lambda t: (0.004 * S(1, t), 0.006 * S(4, t), 0.0035 * (S(9, t) + 0.6 * S(14, t, 0.3)))),
    "combate": (48, lambda t: (0.013 * S(1, t), 0.008 * S(2, t, 0.25), 0.0)),
    "investigacion": (72, lambda t: (0.008 * S(1, t), 0.006 * S(1, t, 0.25), 0.0)),
    "herido": (60, lambda t: (0.010 * S(1, t, 0.1), 0.012 * S(2, t) ** 2 - 0.004, 0.0012 * S(7, t))),
    "alegre": (36, lambda t: (0.010 * S(1, t), 0.014 * (0.5 - 0.5 * np.cos(2 * np.pi * 3 * t)), 0.0)),
}


def fotogramas(im, animo):
    import cv2
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    filas = np.where(a[..., 3].max(axis=1) > 8)[0]
    top, pies = filas[0], filas[-1]
    H = pies - top
    Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    h = np.clip((pies - Y) / H, 0, 1)
    w_incl, w_temb, w_resp = h ** 1.6, np.clip((h - 0.3) / 0.7, 0, 1) ** 1.2, np.clip((h - 0.4) / 0.6, 0, 1)
    pre = a.copy(); pre[..., :3] *= pre[..., 3:] / 255  # alfa premultiplicado: sin halos al interpolar
    n, f = MOV[animo]
    for i in range(n):
        incl, resp, temb = f(i / n)
        mx = X - (incl * w_incl + temb * w_temb) * H
        my = Y + resp * w_resp * H
        o = cv2.remap(pre, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        al = o[..., 3:]
        o[..., :3] = np.where(al > 0, o[..., :3] * 255 / np.maximum(al, 1e-3), 0)
        yield Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def webm(src, dst, animo, gif=None):
    with tempfile.TemporaryDirectory() as d:
        fs = list(fotogramas(Image.open(src), animo))
        for i, fr in enumerate(fs): fr.save(f"{d}/{i:03d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{d}/%03d.png", "-c:v", "libvpx-vp9",
                        "-pix_fmt", "yuva420p", "-crf", "34", "-b:v", "0", "-row-mt", "1", "-an", str(dst)], check=True)
    if gif:  # control: sobre gris, a 256 px
        fondo = lambda fr: Image.alpha_composite(Image.new("RGBA", fr.size, (90, 90, 90, 255)), fr).convert("RGB").resize((256, 256))  # noqa: E731
        g = [fondo(fr) for fr in fs]
        g[0].save(gif, save_all=True, append_images=g[1:], duration=1000 // FPS, loop=0)


def main():
    p = argparse.ArgumentParser(); p.add_argument("--only", default=""); p.add_argument("--gif")
    a = p.parse_args(); only = set(filter(None, a.only.split(",")))
    for clave, animos in VARIANTES.items():
        if only and clave not in only: continue
        for m in animos:
            src = ASSETS / ruta(clave, m)
            if not src.exists(): continue
            dst = src.with_suffix(".webm")
            gif = Path(a.gif) / f"{clave}-{m}.gif" if a.gif else None
            webm(src, dst, m, gif); print("hecho", dst.name, f"{dst.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
