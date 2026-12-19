import { registrarPrimerPlano, elevacionPies } from "./primer-plano.mjs";
// MR- El Reinado del Terror: importación de la aventura, paquete de MR- Dirección, piel de CoC7 y portada del mundo.
const ID = "mr-reinado-del-terror";
const PACK = `${ID}.aventura`;
const t = (k) => game.i18n.localize(`MRT.${k}`);
const raiz = (x) => x?.[0] ?? x;

/** Variantes de ánimo y estatura para MR- Dirección en mundos importados antes de la 1.3.0: solo a los actores del módulo que aún no
 *  tienen variantes, para no pisar las que haya puesto el máster. */
async function animosActores() {
  let mapa;
  try { mapa = await (await fetch(`modules/${ID}/content/animos.json`)).json(); } catch { return; }
  const cambios = [];
  for (const a of game.actors) {
    const f = mapa[a.flags?.[ID]?.figura], d = a.flags?.["mr-direccion"] ?? {};
    if (!f) continue;
    const c = {};
    if (f.moods && !Object.keys(d.moods ?? {}).length) c["flags.mr-direccion.moods"] = f.moods;
    // la variante que puso el módulo sigue al formato de esta versión (fija .webp o animada .webm); las que cambió el máster no se tocan
    else for (const [m, src] of Object.entries(f.moods ?? {}))
      if (d.moods?.[m] !== src && d.moods?.[m]?.replace(/\.web[mp]$/, "") === src.replace(/\.web[mp]$/, "")) c[`flags.mr-direccion.moods.${m}`] = src;
    if (f.stature && d.stature === undefined) c["flags.mr-direccion.stature"] = f.stature;
    if (Object.keys(c).length) cambios.push({ _id: a.id, ...c });
  }
  if (cambios.length) await Actor.updateDocuments(cambios);
  // tokens ya puestos con una variante que cambió de formato (p. ej. los vídeos de la 1.4.0, retirados)
  const validos = new Set(Object.values(mapa).flatMap((f) => Object.values(f.moods ?? {})));
  const pre = `modules/${ID}/assets/actores/animos/`;
  for (const s of game.scenes) {
    const t = [];
    for (const k of s.tokens) {
      const src = k.texture.src, otro = /\.webm$/.test(src) ? src.replace(/\.webm$/, ".webp") : src?.replace(/\.webp$/, ".webm");
      if (src?.startsWith(pre) && !validos.has(src) && validos.has(otro)) t.push({ _id: k.id, "texture.src": otro });
    }
    if (t.length) await s.updateEmbeddedDocuments("Token", t);
  }
}

/** Primeros planos: una baldosa por objeto delantero (mesas, barras, sillas…) a la altura de su base; las fichas toman la de sus pies
 *  (primer-plano.mjs), así quien está detrás queda tapado y quien está delante, encima. Los mundos importados antes de la 1.3.0 se
 *  ponen al día: fuera la baldosa única de la 1.2.0, la marca animada sube por encima de todo y las fichas ya puestas se reordenan. */
async function primerosPlanos() {
  let mapa;
  try { mapa = await (await fetch(`modules/${ID}/content/primer-plano-escenas.json`)).json(); } catch { return; }
  for (const scene of game.scenes) {
    const slug = scene.flags?.[ID]?.slug;
    if (!slug) continue;
    const marca = scene.tiles.filter((t) => t.texture.src?.endsWith("marca/mr-marca.webm") && t.elevation < 1000);
    if (marca.length) await scene.updateEmbeddedDocuments("Tile", marca.map((t) => ({ _id: t.id, elevation: 1000 })));
    const objetos = mapa[slug];
    if (!objetos?.length || scene.tiles.some((t) => typeof t.flags?.[ID]?.primerPlano === "number")) continue;
    const viejas = scene.tiles.filter((t) => t.flags?.[ID]?.primerPlano === true).map((t) => t.id);
    if (viejas.length) await scene.deleteEmbeddedDocuments("Tile", viejas);
    const W = scene.width, H = scene.height;
    await scene.createEmbeddedDocuments("Tile", objetos.map((o) => ({
      texture: { src: o.src, alphaThreshold: 0.75 }, x: Math.round(o.x * W), y: Math.round(o.y * H), width: Math.round(o.w * W),
      height: Math.round(o.h * H), elevation: Math.round(o.base * 10000) / 100, locked: true, occlusion: { mode: 0, alpha: 0 },
      restrictions: { light: false, weather: false }, flags: { [ID]: { primerPlano: o.base } }
    })));
    const fichas = scene.tokens.map((t) => ({ _id: t.id, elevation: elevacionPies(scene, t._source.x, t._source.y, t._source.height) }));
    if (fichas.length) await scene.updateEmbeddedDocuments("Token", fichas, { mrPrimerPlano: true, animate: false });
  }
}

/** Listas de música de mundos importados antes de la 1.5.0: se ponen al día con las del compendio (pistas nuevas, nombres nuevos,
 *  fuera las retiradas). Solo toca los sonidos del módulo; lo que haya añadido el máster se queda. */
async function musicaNueva() {
  const lista = (slug) => game.playlists.find((p) => p.flags?.[ID]?.slug === slug);
  if (!lista("musica") || lista("musica").sounds.some((s) => s.flags?.[ID]?.slug === "azathoth")) return;
  const [adv] = await game.packs.get(PACK).getDocuments();
  for (const src of adv.playlists) {
    const pl = lista(src.flags?.[ID]?.slug);
    if (!pl) continue;
    const nuevos = new Map(src.sounds.map((s) => [s.flags[ID].slug, s]));
    const fuera = pl.sounds.filter((s) => s.flags?.[ID]?.slug && !nuevos.has(s.flags[ID].slug)).map((s) => s.id);
    const cambiar = [], crear = [];
    for (const [slug, s] of nuevos) {
      const ya = pl.sounds.find((x) => x.flags?.[ID]?.slug === slug);
      if (!ya) crear.push(s.toObject?.() ?? s);
      else if (ya.path !== s.path || ya.name !== s.name) cambiar.push({ _id: ya.id, path: s.path, name: s.name });
    }
    if (fuera.length) await pl.deleteEmbeddedDocuments("PlaylistSound", fuera);
    if (cambiar.length) await pl.updateEmbeddedDocuments("PlaylistSound", cambiar);
    if (crear.length) await pl.createEmbeddedDocuments("PlaylistSound", crear, { keepId: true });
  }
}

/** Escenas de la 1.6.0 en mundos importados antes: crea las que faltan y renombra las del módulo para que la numeración
 *  «NN · …» siga el orden de la aventura. No toca escenas que no sean del módulo. */
async function escenasNuevas() {
  const delModulo = (slug) => game.scenes.find((s) => s.flags?.[ID]?.slug === slug);
  if (delModulo("e39")) return;
  const [adv] = await game.packs.get(PACK).getDocuments();
  const crear = [], cambiar = [];
  for (const s of adv.scenes) {
    const slug = s.flags?.[ID]?.slug, ya = slug && delModulo(slug);
    if (!slug) continue;
    if (!ya) {
      const datos = s.toObject?.() ?? foundry.utils.deepClone(s);
      if (datos.folder && !game.folders.has(datos.folder)) datos.folder = null;
      crear.push(datos);
    } else if (ya.name !== s.name) cambiar.push({ _id: ya.id, name: s.name, navName: s.navName, navOrder: s.navOrder });
  }
  if (cambiar.length) await Scene.updateDocuments(cambiar);
  if (crear.length) await Scene.createDocuments(crear, { keepId: true });
}

Hooks.once("init", () => {
  registrarPrimerPlano();
  game.settings.register(ID, "piel", {
    name: "MRT.Ajustes.piel.Name", hint: "MRT.Ajustes.piel.Hint", scope: "client", config: true, type: Boolean, default: true,
    onChange: (v) => document.body.classList.toggle("mrt-piel-on", v)
  });
  game.settings.register(ID, "importada", { scope: "world", config: false, type: Boolean, default: false });
  game.settings.register(ID, "portada", { scope: "world", config: false, type: Boolean, default: false });
  // Piel: solo una clase en las ventanas nativas de CoC7; el CSS hace el resto.
  Hooks.on("renderActorSheet", (app, html) => raiz(app.element ?? html)?.classList?.add("mrt-piel"));
  Hooks.on("renderActorSheetV2", (app) => app.element?.classList.add("mrt-piel"));
  Hooks.on("renderChatMessageHTML", (_m, html) => { if (html.querySelector?.(".coc7, .chat-card, .roll-result, .dice-roll")) html.classList.add("mrt-piel"); });
  Hooks.on("renderApplicationV2", (app) => { if (app.element?.classList.contains("coc7")) app.element.classList.add("mrt-piel"); });
  Hooks.on("renderDialog", (app, html) => { const el = raiz(app.element ?? html); if (el?.classList?.contains("coc7")) el.classList.add("mrt-piel"); });
});

/** Vacío = sin escenas ni actores: entonces se importa sin preguntar. */
const mundoVacio = () => game.scenes.size <= 1 && !game.actors.size && !game.journal.size; // la escena de serie de un mundo nuevo no cuenta
const importada = () => game.settings.get(ID, "importada") || game.scenes.some((s) => s.flags?.[ID]?.slug);

async function importar({ preguntar = true } = {}) {
  const pack = game.packs.get(PACK);
  if (!pack) return ui.notifications.error(t("Importar.SinPack"));
  if (preguntar) {
    const ok = await foundry.applications.api.DialogV2.confirm({
      window: { title: t("Importar.Titulo"), icon: "fa-solid fa-file-import" },
      content: `<p>${t("Importar.Aviso")}</p>`, yes: { label: t("Importar.Si"), icon: "fa-solid fa-file-import" },
      no: { label: t("Importar.No"), icon: "fa-solid fa-xmark" }, rejectClose: false
    });
    if (!ok) { await game.settings.set(ID, "importada", true); return; }
  }
  ui.notifications.info(t("Importar.Empieza"));
  const [adv] = await pack.getDocuments();
  await adv.import({ dialog: false });
  await game.settings.set(ID, "importada", true);
  await ponerPortada();
  // Con MR- Dirección activa la portada ella, para que su música mande.
  const portada = game.scenes.find((s) => s.flags?.[ID]?.slug === "e00");
  const dir = game.modules.get("mr-direccion");
  if (portada) await (dir?.active && dir.api?.dispatch ? dir.api.dispatch("activate", portada.id) : portada.activate());
  ui.notifications.info(t("Importar.Hecho"));
  game.journal.find((j) => j.flags?.[ID]?.clave === "guia")?.sheet.render(true);
}

/** Portada del mundo: la primera vez que el módulo está activo pone la suya (aunque haya la genérica de CoC), salvo que ya sea
 *  del módulo; después se respeta lo que elija el máster. La descripción solo si no hay ninguna. */
async function ponerPortada() {
  const cambios = {}, propia = `modules/${ID}/`, bg = game.world.background ?? "";
  if (!game.settings.get(ID, "portada") && !bg.startsWith(propia)) cambios.background = `${propia}assets/portada-mundo.webp`;
  if (!game.world.description?.trim() && game.i18n.has("MRT.DescripcionMundo")) cambios.description = t("DescripcionMundo");
  if (Object.keys(cambios).length) {
    try {
      const r = await foundry.utils.fetchJsonWithTimeout(foundry.utils.getRoute("setup"), {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: "editWorld", id: game.world.id, ...cambios })
      });
      if (r?.error) throw new Error(r.error);
    } catch (e) { return console.warn(`${ID} | portada del mundo:`, e); }
  }
  if (!game.settings.get(ID, "portada")) await game.settings.set(ID, "portada", true);
}

// MR- Dirección: el paquete con música, efectos, figuras, ayudas, motivos, relojes e hitos de cada escena.
let registrado = false;
async function registrarDireccion(api) {
  if (registrado || !api?.registerPack) return;
  try {
    api.registerPack(await (await fetch(`modules/${ID}/content/direccion-es.json`)).json());
    registrado = true;
  } catch (e) { console.error(`${ID} | no se pudo registrar el paquete de MR- Dirección`, e); }
}
Hooks.on("mrDireccion.ready", registrarDireccion);

Hooks.once("ready", async () => {
  document.body.classList.toggle("mrt-piel-on", game.settings.get(ID, "piel"));
  const dir = game.modules.get("mr-direccion");
  if (dir?.active && dir.api) await registrarDireccion(dir.api);
  game.modules.get(ID).api = { importar: () => importar({ preguntar: !mundoVacio() }) };
  if (!game.user.isGM) return;
  if (importada()) { await primerosPlanos(); await animosActores(); await musicaNueva().catch((e) => console.warn(`${ID} | listas de música:`, e));
    await escenasNuevas().catch((e) => console.warn(`${ID} | escenas nuevas:`, e)); return ponerPortada(); }
  await importar({ preguntar: !mundoVacio() });
});
