#!/usr/bin/env python3
"""Arte propio de MR- El Reinado del Terror.
Escenas vacías 16:9 y figuras de cuerpo entero con alfa (de cada figura salen retrato y ficha redonda).
Genera con Codex CLI (image_gen), reanudable: salta lo que ya está en art_src/raw.
Uso: python3 tools/arte.py gen [--only a,b] [--jobs 2]   |   python3 tools/arte.py post [--only a,b]"""
import argparse, hashlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

R = Path(__file__).resolve().parent.parent
RAW = R / "art_src" / "raw"
sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")

ESTILO = ("Art direction for the whole series: dark historical horror oil painting set in Paris and Versailles during the French Revolution "
          "(June 1789 and June 1794). Candlelit chiaroscuro like Goya's black paintings and Fuseli, visible brushwork and craquelure, "
          "muted earth palette of soot, bone and parchment with blood-red and faded tricolour (blue, white, red) accents, period-accurate "
          "18th-century architecture, costume and objects. Cosmic dread lurking in the shadows. One coherent style across the series. "
          "Do not draw any readable text, letters, numbers, logos or watermarks.")

# Escenas: lugares VACÍOS (sin personas ni siluetas). id -> descripción
ESCENAS = {
    "00-portada": "Paris at dusk in 1789 seen from the towers of Notre-Dame: grey slate roofs, smoke from thousands of chimneys, the Seine, a blood-red sunset, a few crows. Empty foreground balustrade.",
    "01-plaza-revolucion": "The Place de la Révolution in June 1794 under an overcast sky: a tall guillotine on a wooden scaffold, the blade raised and gleaming, a wicker basket, an empty pedestal where a royal statue once stood, tricolour flags. No people.",
    "02-cementerio": "Midnight outside the entrance to the Paris catacombs in 1789: wooden carts covered with black tarpaulins loaded with exhumed bones and skulls, lanterns, censers on the ground, a stone well-house over a spiral stair. Empty.",
    "03-catacumbas": "Inside the Paris catacombs: low limestone galleries with walls of stacked skulls and femurs arranged in macabre patterns, a lantern on the floor, dust in the air, a dark side passage. Empty.",
    "04-calle-panaderia": "A narrow muddy Paris street in 1789 at night: a bakery with its shutters broken and a fire starting inside, scattered bread, cobblestones, overhanging timber houses. Empty.",
    "05-imprenta": "Interior of an 18th-century Paris printing shop at night: four composing tables, two wooden printing presses, piles of paper, ink, a desk with printed sheets, blood on the floor, a broken door. No bodies visible.",
    "06-versalles-galeria": "The Hall of Mirrors at Versailles by candlelight in 1789: chandeliers, gilded statues, long mirrors reflecting candles, a polished parquet floor, a sense of decay. Empty.",
    "07-versalles-jardines": "The gardens of Versailles at twilight: geometric parterres, fountains with gilded statues, the Grand Canal in the distance, gravel paths, fog. Empty.",
    "08-poissy": "The small town of Poissy near Paris in 1789 at dusk: a cobbled square with a tavern, shuttered windows, a church tower, an uneasy melancholy atmosphere. Empty.",
    "09-mansion-exterior": "A sinister baroque mansion behind iron gates and a spiked wall, night: weathered stone statues in the overgrown garden (a winged figure with broken wings, a hooded reaper with a scythe), a stone gazebo, ruined towers, candlelit windows, a white carriage at the porch. No people.",
    "10-comedor-fenalik": "A decadent candlelit dining hall in a vampire count's mansion: a table set for forty guests with silver and damask, a grotesque statue of a flayed pope in the centre, a large portrait of a pale aristocrat on the wall, holes in the wall. Empty.",
    "11-salon-baile": "A ballroom in a sinister mansion at dawn: a small stage with a violin stand, boarded-up windows, wine troughs on the floor, overturned chairs, animal heads on the floor, blood on the walls. Empty.",
    "12-sotano-fenalik": "A vampire's secret cellar of horrors: stone cells with barred doors, corpses chained to the far wall hinted in shadow, coffins used as tables with Arabic scrolls, shelves of leather-bound books, a beautiful iridescent porcelain statue in the centre. No living people.",
    "13-bosque-saint-germain": "A military camp at night in the forest of Saint-Germain-en-Laye, 1789: a small campfire, muskets stacked in a pyramid, tents, tall oaks, mist. Empty.",
    "14-bastilla": "The Bastille fortress on 14 July 1789: smoke rising from its towers, a lowered drawbridge, scattered debris and cannon, a red sky. No people.",
    "15-cuartel": "French royal army barracks in Paris, 1789: rows of narrow beds shared by two soldiers, white uniforms hanging, muskets on racks, a soup pot over a hearth. Empty.",
    "16-taberna": "A crowded-feeling but empty Parisian tavern in 1794: revolutionary posters without legible text, red Phrygian caps on hooks, wine barrels, candles, wooden tables. Empty.",
    "17-comite": "A meeting room of the Committee of Public Safety in the Tuileries, 1794: green-baize table covered in papers and warrants, inkwells, a bust of Liberty, tall windows. Empty.",
    "18-consulta-rigault": "A doctor's consulting room in 1794 Paris: a surgical table, an open coffin, jars with preserved organs, surgical instruments, a black book with brass hinges on a desk, candles. No people, no bodies.",
    "19-banquete-gules": "A ghoul banquet deep under Paris: a vaulted bone chamber with a long table of gnawed bones and skulls, guttering candles, a dark tunnel. No creatures visible.",
    "20-corredor-craneos": "A corridor in the catacombs lined with thousands of skulls, each engraved with a small circular mandala on the forehead, faintly glowing violet. Empty.",
    "21-atico-zann": "A miserable windowless garret in Paris, 1794: a broken violin on the floor, a rickety bed, scraped plaster walls, dust, a child's carved wooden toy. Empty.",
    "22-teatro-feydeau": "The Théâtre Feydeau in Paris in 1794: an empty stage with red curtains, candle footlights, rows of boxes, an abandoned music stand. Empty.",
    "23-prision": "A crowded-looking but empty cell in the Conciergerie prison in 1794: straw on the floor, a barred window, a wooden bench, a rosary left behind. Empty.",
    "24-trono-azathoth": "The throne of Azathoth: a howling cosmic void at the centre of the universe, a seething nuclear chaos of colours and black stars, a crack in the sky above Paris rooftops. No figures.",
    "25-carreta": "A narrow Paris street in June 1794: the tumbrel cart of the condemned, empty, on cobblestones, with houses hung with tricolour flags. No people.",
    # 1.6.0: los demás espacios que describe el libro
    "26-imprenta-exterior": "The Rue de la Harpe in Paris after midnight, 1789: the ground floor of a long dark tenement building, a wooden door kicked in and hanging open on darkness, candles and a lantern left on a stone step, fresh horse dung on the cobbles where a carriage stood, a white lace handkerchief stained with blood lying in the street. Empty.",
    "27-mansion-jardin": "The overgrown grounds of a vampire count's mansion at dusk: a wild rose garden with impossible roses (black, silver, aquamarine, turquoise, grass-green), brambles and thorny shrubs, black gravel paths meeting at an ornamental fountain filled with a pinkish-red liquid, crowned by unsettling weathered stone statues (a winged figure with bat wings instead of feathers, a skeletal reaper in a frock coat and powdered wig holding out a bony hand as if inviting a dance); the crooked mansion looms behind. No people.",
    "28-mansion-vestibulo": "The entrance hall of a crooked baroque mansion lit by tallow candles: gilded furniture, centuries-old paintings and statues, no mirrors anywhere, a grand staircase, and in the centre, presented like a sculpture on a pedestal, a flayed human corpse dressed in papal vestments with the Fisherman's ring. No living people.",
    "29-mansion-salon": "A baroque drawing room in a vampire's mansion: a blood-red carpet, gilded high-backed chairs whose backs lean subtly forward, heavy curtains, candelabra, old masters on the walls, no mirrors, an unsettling crooked perspective. Empty.",
    "30-mansion-dormitorio": "A strange guest bedroom in a vampire count's mansion, decorated as a Venetian chamber: the bed is built into a black lacquered gondola, Venetian lanterns, carnival masks on the walls, damask, a painted lagoon on the wall, candlelight. Empty.",
    "31-mansion-pasillo": "A narrow candlelit service corridor in a baroque mansion: a trail of blood drops on the floor, a red smear and a bloody handprint on the wall, leading to a heavy locked oak door at the end. Empty.",
    "32-juego-de-pelota": "The Jeu de Paume indoor tennis court at Versailles in June 1789: a long bare hall with high windows, black-painted walls, a wooden gallery, a simple table with a quill and papers, a chair on the table as a makeshift tribune. Empty.",
    "33-rigault-fachada": "The façade of a doctor's town house on the Rue Neuve Saint-Augustin, Paris 1794, near the Tuileries: above the door a delicate carved garland of flowers and arabesques framing a black plastered oval where a coat of arms was erased, tricolour cockade on the door, lamplit street at dusk. Empty.",
    "34-rigault-estudio": "A doctor's locked study on the upper floor, Paris 1794: a desk facing a window over the street with an open ledger, a pamphlet nailed to the wall, shelves of Latin medical treatises up to the ceiling, anatomical drawings, a locked cabinet, and a varnished flayed anatomical corpse standing as if lunging at the door. No living people.",
    "35-calle-feydeau": "The Rue Feydeau in the theatre district of Paris, 1794, at night: a dirty dark street between neoclassical buildings, a three-storey crowded tenement with a narrow stair door, a tiny attic window lit high above, revolutionary posters without legible text. Empty.",
    "36-palais-royal": "The arcades of the Palais-Royal galleries in Paris at night, 1794: lantern-lit stone arcades, shuttered shops, gaming houses with red curtains, the haunt of courtesans and the demi-monde, wet flagstones. Empty.",
    "37-tribunal": "The courtroom of the Revolutionary Tribunal in the Palais de Justice, Paris 1794: a high bench for the judges, the public prosecutor's desk, a wooden dock with benches for the accused, a bust of Liberty, tricolour drapes, tall gloomy windows. Empty.",
}

# Figuras (cuerpo entero, fondo transparente). id -> descripción
FIGURAS = {
    "renault": "Sergeant Thierry Renault, 34, broad-shouldered and overweight French royal army sergeant with grey hair and a half-healed bullet wound on his left cheek, white Bourbon infantry uniform, sabre and flintlock pistol.",
    "beaumains": "Michel Beaumains, 29, tall thin French soldier with one eye lost (eye patch), slightly hunched, intelligent look, white infantry uniform, flintlock musket with bayonet.",
    "dupois": "Jean Dupois, 49, gruff Gascon peasant soldier with a pockmarked face, stubborn scowl, white infantry uniform worn and stained, musket and a large butcher's knife, wine flask.",
    "pressi": "Christophe Pressi, 20, handsome dashing young French soldier, romantic and passionate, white infantry uniform, musket with bayonet and a rapier at his hip.",
    "babin": "Étienne Babin, 39, broad robust attractive infantry sapper with a wooden prosthetic left hand, bearskin cap, leather apron, axe and matchlock pistol, jovial smile.",
    "hugel": "Martine Hugel disguised as her husband Joseph, 27, small sturdy dark-haired Breton woman passing as a male army sutler, white uniform, musket, bag of provisions.",
    "soldado": "Generic French royal army infantryman of 1789 in white uniform with blue facings and tricorne hat, Charleville flintlock musket with bayonet.",
    "malon": "Captain Louis Malon, 41, tall career officer of the French royal army, black moustache, steel-blue eyes, officer's uniform, sabre and pistol, martial bearing.",
    "rigault": "Doctor Lucien Rigault in 1789, 47, large heavy physician in a dark coat and powdered wig, medical bag, scalpel, calculating eyes.",
    "rigault-1794": "Citizen Lucien Rigault in 1794, 52, transformed physician-sorcerer, unnaturally strong and upright, black revolutionary coat and tricolour sash, sabre and two pistols, eyes glowing with cosmic madness, faint violet mandala on his hands.",
    "zann": "Dietrich Zann, 29, German dwarf violinist with haunted eyes, ragged 18th-century clothes, holding a violin and bow.",
    "celine": "Céline Bessette, 33, strong brave former court courtesan, faded elegant gown, a knife hidden in her sleeve, determined gaze.",
    "melodie": "Melodie Benoit, young noble beauty of the Versailles court in 1789, pale silk gown, powdered hair, melancholy gaze.",
    "benoit": "Count Benoit, proud aristocrat and courtier of Versailles, embroidered coat, powdered wig, cane, haughty expression.",
    "luis-xvi": "King Louis XVI of France in 1789, heavy-set, unhappy, royal coronation robes with fleur-de-lis.",
    "maria-antonieta": "Queen Marie Antoinette in 1789, extravagant gown and towering powdered hairstyle with feathers.",
    "aristocrata": "Generic French aristocrat courtier of 1789 with powdered wig, embroidered silk coat, rapier and lace cuffs.",
    "pueblo-llano": "Generic poor Parisian commoner of 1789, ragged clothes, wooden clogs, hungry face, carrying tools.",
    "fenalik": "Count Fenalik, ancient vampire aristocrat with an inhumanly pale face, elegant black and crimson 18th-century attire, long fingers with claws, red hypnotic eyes.",
    "lacayo": "Brutish footman thug of a vampire count, livery coat, whip and knife, scarred face.",
    "protovampiro": "Proto-vampire: emaciated undead creature with a stretched muzzle-like face full of sharp teeth, glowing red eyes, tattered 18th-century clothes, crouching to pounce.",
    "guillaume": "The ghoul who was once Guillaume: a dog-like hunched ghoul with rubbery grey skin, hooves-like feet, long claws, wearing a tattered revolutionary tricolour sash, patriotic and cunning.",
    "gul-banquete": "Feasting ghoul of the catacombs: rubbery grey dog-faced humanoid with claws, gnawing a human bone.",
    "guillotinado": "A guillotined victim risen from the dead: headless or with the head stitched back crookedly, blood-soaked 1794 clothes, shambling.",
    "revolucionario": "Generic sans-culotte revolutionary of 1794 in striped trousers, carmagnole jacket and red Phrygian cap with a tricolour cockade, holding a pitchfork.",
    "criado": "Servant of a doctor in 1794 Paris, plain livery, apron, nervous but loyal.",
    "heron": "Louis Julien Simon Héron, 48, paranoid master spy of the revolutionary secret police, long leather coat, two flintlock pistols in his belt, hunting knife, suspicious eyes.",
    "policia-secreta": "Agent of the Committee of Public Safety in 1794, dark coat, tricolour sash, club and pistol, sinister.",
    "robespierre": "Maximilien Robespierre in 1794, slight neat man in a sky-blue coat and powdered wig, green-tinted spectacles, cold expression.",
    "moreau": "Gaston Moreau, maître of a revolutionary tavern, former waiter of a vampire count, neat apron, nervous secretive look.",
    "bossat": "Madame Bossat, landlady of a Paris printing shop, middle-aged in a nightgown and shawl, holding a candle, pale with terror.",
    "hieronymus": "Hieronymus Zann, a cheerful two-year-old child in 1794 Paris, ragged clothes, holding a carved wooden toy.",
    "cazador": "Hunting horror conjured by a sorcerer: two-metre humanoid of black rubbery flesh, big red eyes, shark-like teeth, emaciated with a distended belly, crab-claw hands, floating semi-transparent.",
}

TAM = {"escena": "1536x1024", "figura": "1024x1536"}


def lista():
    return [("escena", k, v) for k, v in ESCENAS.items()] + [("figura", k, v) for k, v in FIGURAS.items()]


def valida(p, size):
    try: w, h = Image.open(p).size
    except Exception: return False
    rw, rh = map(int, size.split("x"))
    return min(w, h) >= 900 and abs(w / h - rw / rh) < 0.15


def uno(tipo, clave, desc, modelo):
    out = f"art_src/raw/{tipo}-{clave}.png"; size = TAM[tipo]
    if tipo == "escena":
        extra = " EMPTY location: absolutely no characters, no people, no bodies, no silhouettes of people."
    else:
        extra = " Full body, standing, whole figure visible from head to feet, isolated on a fully transparent background (real alpha channel), no floor, no shadow plane."
    prompt = (f"Usa tu herramienta de generación de imágenes para crear UNA sola imagen, tamaño {size}. Descripción: {desc} {ESTILO}{extra}\n"
              f"Después copia EL PNG QUE TU HERRAMIENTA ACABA DE DEVOLVER EN ESTA SESIÓN (usa su ruta exacta; nunca busques el archivo más reciente "
              f"de la carpeta, puede ser de otra sesión) a {out}. No generes más de una imagen ni modifiques otros archivos.")
    t0 = time.time(); r = None
    for _ in range(2):
        r = subprocess.run(["codex", "exec", "-m", modelo, "-c", 'model_reasoning_effort="low"', "--skip-git-repo-check", "-s", "workspace-write", prompt],
                           cwd=R, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
        p = R / out
        if p.exists() and not valida(p, size): p.unlink()
        if p.exists(): return f"OK  {tipo}-{clave} {time.time() - t0:.0f}s"
    return f"ERR {tipo}-{clave} {(r.stdout + r.stderr)[-200:]}".replace("\n", " ")


def gen(a):
    RAW.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    todo = [t for t in lista() if (not only or t[1] in only) and not (RAW / f"{t[0]}-{t[1]}.png").exists()]
    print("pendientes:", len(todo), flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        for res in ex.map(lambda t: uno(*t, a.modelo), todo): print(res, flush=True)
    h = {}
    for f in sorted(RAW.iterdir()): h.setdefault(hashlib.md5(f.read_bytes()).hexdigest(), []).append(f.name)
    for fs in h.values():
        if len(fs) > 1: print("DUPLICADOS:", fs)


# ---------- posproceso ----------
def guarda(im, rel, q=86):
    p = R / "assets" / rel; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, "WEBP", quality=q, method=6)


def recorta_alfa(im):
    bb = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    return im.crop(bb) if bb else im


def sin_fondo(im):
    """Si Codex no devolvió alfa real, quita un fondo liso por inundación desde las esquinas."""
    if im.getchannel("A").getextrema()[0] < 250: return im
    rgb = im.convert("RGB"); w, h = rgb.size
    base = Image.new("RGB", (w + 2, h + 2), rgb.getpixel((0, 0))); base.paste(rgb, (1, 1))
    ImageDraw.floodfill(base, (0, 0), (255, 0, 255), thresh=40)
    fondo = Image.eval(ImageChops.difference(base, Image.new("RGB", base.size, (255, 0, 255))).convert("L"), lambda v: 0 if v < 8 else 255)
    im.putalpha(fondo.crop((1, 1, w + 1, h + 1))); return im


def figura(im, lado=1024, visible=0.96, pie=0.02):
    import marca
    alto = round(lado * visible); ancho = round(im.width * alto / im.height)
    if ancho > lado: ancho, alto = lado, round(im.height * lado / im.width)
    im = im.resize((ancho, alto), Image.LANCZOS); out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    out.alpha_composite(im, ((lado - ancho) // 2, round(lado * (1 - pie)) - alto)); return marca.pie(out)


def redondo(cab, lado=400):
    s = min(cab.size); cab = cab.crop(((cab.width - s) // 2, 0, (cab.width + s) // 2, s)).resize((lado, lado), Image.LANCZOS)
    fondo = Image.new("RGBA", (lado, lado), (40, 22, 20, 255)); fondo.alpha_composite(cab)
    m = Image.new("L", (lado, lado), 0); ImageDraw.Draw(m).ellipse((2, 2, lado - 3, lado - 3), fill=255)
    out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0)); out.paste(fondo, (0, 0), m)
    ImageDraw.Draw(out).ellipse((4, 4, lado - 5, lado - 5), outline=(176, 32, 38, 255), width=8); return out


def post(a):
    import marca
    only = set(a.only.split(",")) if a.only else None
    for tipo, clave, _ in lista():
        if only and clave not in only: continue
        raw = RAW / f"{tipo}-{clave}.png"
        if not raw.exists(): continue
        im = Image.open(raw).convert("RGBA")
        if tipo == "escena":
            w, h = im.size; nh = round(w * 9 / 16); y0 = (h - nh) // 2
            im = im.crop((0, y0, w, y0 + nh)).convert("RGB").resize((2560, 1440), Image.LANCZOS)
            guarda(marca.esquina(im), f"escenas/{clave}.webp", 84)
            guarda(im.resize((400, 225), Image.LANCZOS), f"escenas/thumbs/{clave}.webp", 80)
        else:
            fig = recorta_alfa(sin_fondo(im))
            guarda(figura(fig), f"actores/figuras/{clave}.webp", 88)
            cab = fig.crop((0, 0, fig.width, min(fig.height, int(fig.width * 0.95))))
            ret = Image.new("RGBA", (512, 512), (40, 33, 24, 255)); c = cab.copy(); c.thumbnail((512, 512))
            ret.alpha_composite(c, ((512 - c.width) // 2, 0)); guarda(marca.esquina(ret.convert("RGB")), f"actores/retratos/{clave}.webp")
            guarda(marca.discreta(redondo(cab), 329, 329, 17, contraste=.12), f"actores/tokens/{clave}.webp")
        print("hecho", tipo, clave)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("accion", choices=["gen", "post"]); ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--modelo", default="gpt-6.1-sol")
    a = ap.parse_args(); gen(a) if a.accion == "gen" else post(a)
