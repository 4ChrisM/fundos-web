// Proyectos por publicar (porPublicar del manifiesto): aparecen solo cuando la disponibilidad de Fundos 360° los trae.
// Simula la respuesta de Fundos 360° (page.route): sin ellos, el sitio queda como siempre; con Fundos del Maule, Mirador
// de Vichuquén y Fundos del Río de Liucura publicados, revisa la pestaña del plano, los lotes y precios en vivo, la superficie,
// las etiquetas de lote de Vichuquén (T12, 24-1), «Nuestros proyectos», «Cotiza también…», el formulario de visita y
// «Fundos en todo Chile» (nombre comercial y la tarjeta antigua reemplazada), y el crédito directo de Fundos del Maule
// en «Cómo pagarlo» (los tramos y las cuotas de su propuesta comercial del 2026-12-08).
const { chromium } = require("playwright");
const { sinBanner } = require("./_cookies");
const { vista } = require("./_vista");
const B = "http://127.0.0.1:8765/";
const BASE = {
  "puerto-varas": { disponibles: [[1, 27990000, null, 5000], [2, 27990000, null, 5000]] },
  malalcahuello: { disponibles: [[5, 9990000, null, 5000]] },
  marchigue: { disponibles: [[31, 7990000, null, 5000]] },
};
const CON_PUBLICADOS = Object.assign({}, BASE, {
  "fundo-del-maule": { disponibles: [[22, 27990000, null, 5300], [23, 27990000, null, 7800], [24, 24990000, null, 5200], [29, 22990000, null, 5180]] },
  "mirador-vichuquen": { disponibles: [[12, 17990000, null, 5000], [112, 45990000, null, 5913]] },
  "fundos-del-rio-de-liucura": { disponibles: [[45, 15990000, null, 5000]] },
});

async function abrir(browser, proyectos, viewport) {
  const ctx = await browser.newContext({ viewport: viewport || { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  const logs = [], planos = [];
  page.on("pageerror", (e) => logs.push("pageerror: " + e.message));
  page.on("console", (x) => { if (x.type() === "error" && !/Failed to load resource/.test(x.text())) logs.push(x.text()); });
  page.on("request", (r) => { if (/\/lib\/planos\/[a-z-]+\.js/.test(r.url())) planos.push(r.url().split("/lib/planos/")[1]); });
  await page.route("**/api/planos/disponibilidad", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: JSON.stringify({ actualizado: new Date().toISOString(), proyectos }) }));
  await page.goto(B, { waitUntil: "networkidle" });
  await page.waitForTimeout(800);
  return { ctx, page, logs, planos };
}

(async () => {
  const browser = sinBanner(await chromium.launch({ executablePath: "/opt/pw-browsers/chromium", args: ["--proxy-server=" + process.env.HTTPS_PROXY] }));
  const out = {}, errores = [];

  // ---------- Sin publicar: nada nuevo ----------
  let a = await abrir(browser, BASE);
  out.sinPublicar = await a.page.evaluate(() => ({
    pestanas: [...document.querySelectorAll("[data-plan] .tabs [data-tab]")].map((t) => t.getAttribute("data-tab")),
    franja: document.querySelectorAll(".pv-proys li").length,
    otros: document.querySelectorAll("#otros-proyectos .otro").length,
    visita: [...document.querySelectorAll("#v-proyecto option")].map((o) => o.value),
  }));
  out.sinPublicar.planosPedidos = a.planos;
  errores.push(...a.logs);
  await a.ctx.close();

  // ---------- Con tres publicados ----------
  a = await abrir(browser, CON_PUBLICADOS);
  const p = a.page;
  out.publicados = await p.evaluate(() => ({
    pestanas: [...document.querySelectorAll("[data-plan] .tabs [data-tab]")].map((t) => t.textContent.trim()),
    franja: [...document.querySelectorAll(".pv-proys li strong")].map((x) => x.textContent.trim()),
    franjaMaule: (document.querySelector('.pv-proys [data-pv-proy="fundo-del-maule"] small') || {}).textContent,
    otros: [...document.querySelectorAll("#otros-proyectos .otro h3")].map((x) => x.textContent.trim()),
    otroMaule: (document.querySelector('#otros-proyectos [data-otro="fundo-del-maule"] .otro-dl') || {}).textContent,
    visita: [...document.querySelectorAll("#v-proyecto option")].map((o) => o.value),
    portada: [...document.querySelectorAll("[data-pv-lead-proy] option")].map((o) => o.textContent),
  }));
  out.publicados.planosPedidos = a.planos.sort();
  // Plano: Fundos del Maule
  await p.evaluate(() => document.querySelector("#plano .plan").scrollIntoView({ behavior: "instant" }));
  await p.click('[data-plan] .tabs [data-tab="fundo-del-maule"]');
  await p.waitForTimeout(700);
  out.maule = await p.evaluate(() => ({
    disponibles: [...document.querySelectorAll("#plano .pin.pin-disponible")].map((g) => g.getAttribute("data-n")),
    vendidos: document.querySelectorAll("#plano .pin.pin-vendida").length,
    colores: [...document.querySelectorAll("#plano .pin.pin-disponible")].map((g) => g.getAttribute("data-n") + "=" + getComputedStyle(g.querySelector("circle, .pin-c") || g).fill),
    chips: [...document.querySelectorAll("[data-plan] [data-cats] button, [data-plan] .cats button")].map((b) => b.textContent.replace(/\s+/g, " ").trim()),
  }));
  const pin23 = p.locator('#plano .pin[data-n="23"]');
  const b23 = await pin23.boundingBox();
  await p.mouse.click(b23.x + b23.width / 2, b23.y + b23.height / 2);
  await p.waitForTimeout(600);
  out.maule.detalle = await p.evaluate(() => ({ titulo: document.querySelector("[data-d-title]").textContent, m2: document.querySelector("[data-d-m2]").textContent, precio: document.querySelector("[data-d-price]").textContent, proyecto: document.querySelector("[data-d-project]").textContent }));
  // Cómo pagarlo: crédito directo, las dos opciones
  const pago = () => p.evaluate(() => ({
    seg: [...document.querySelectorAll("[data-d-pago] [data-pago]")].map((b) => b.textContent + (b.getAttribute("aria-pressed") === "true" ? "*" : "")),
    segOculto: document.querySelector("[data-d-pago] .lot-pago-seg").hidden,
    opciones: [...document.querySelectorAll("[data-d-pago] [data-opcion]")].map((b) => b.textContent + (b.getAttribute("aria-pressed") === "true" ? "*" : "")),
    pieOculto: document.querySelector("[data-d-pago] .lot-pago-pie").hidden,
    filas: [...document.querySelectorAll("[data-d-pago] [data-pago-dl] > div")].map((x) => x.textContent.replace(/\s+/g, " ").trim()),
    wa: decodeURIComponent((document.querySelector("[data-d-pago] [data-pago-wa]").href.split("text=")[1] || "")),
  }));
  await p.click('[data-d-pago] [data-pago="cuotas"]');
  await p.waitForTimeout(200);
  out.maule.pago24 = await pago();
  await p.screenshot({ path: "ux/publicados-maule.png" });
  await p.click('[data-d-pago] [data-opcion="1"]');
  await p.waitForTimeout(200);
  out.maule.pago6 = await pago();
  const pin29 = p.locator('#plano .pin[data-n="29"]');
  const b29 = await pin29.boundingBox();
  await p.mouse.click(b29.x + b29.width / 2, b29.y + b29.height / 2);
  await p.waitForTimeout(500);
  await p.click('[data-d-pago] [data-opcion="0"]');
  await p.waitForTimeout(200);
  out.maule.pago29 = await pago();
  // Plano: Mirador de Vichuquén, con las etiquetas del plano
  await p.click('[data-plan] .tabs [data-tab="mirador-vichuquen"]');
  await p.waitForTimeout(800);
  out.vichuquen = await p.evaluate(() => ({
    pines: [...document.querySelectorAll("#plano .pin.pin-disponible")].map((g) => g.getAttribute("data-n") + "=" + g.querySelector(".pin-t").textContent),
    vendidos: document.querySelectorAll("#plano .pin.pin-vendida").length,
  }));
  const pin112 = p.locator('#plano .pin[data-n="112"]');
  const b112 = await pin112.boundingBox();
  await p.mouse.click(b112.x + b112.width / 2, b112.y + b112.height / 2);
  await p.waitForTimeout(600);
  out.vichuquen.detalle = await p.evaluate(() => ({ titulo: document.querySelector("[data-d-title]").textContent, m2: document.querySelector("[data-d-m2]").textContent }));
  // Sin crédito: «Cómo pagarlo» vuelve a ser solo contado
  out.vichuquen.pago = await p.evaluate(() => ({ segOculto: document.querySelector("[data-d-pago] .lot-pago-seg").hidden, filas: [...document.querySelectorAll("[data-d-pago] [data-pago-dl] > div")].map((x) => x.textContent.replace(/\s+/g, " ").trim()) }));
  await p.screenshot({ path: "ux/publicados-vichuquen.png" });
  // Fundos en todo Chile
  await vista(p, "proyectos");
  await p.waitForTimeout(800);
  out.chile = await p.evaluate(() => {
    const nombres = [...document.querySelectorAll("[data-mch-list] .mch-tile-b, [data-mch-list] [data-p]")].map((x) => x.textContent.replace(/\s+/g, " ").trim()).filter(Boolean);
    return { cuantos: document.querySelectorAll("[data-mch-list] > li").length, conMaule: nombres.some((n) => /Fundos del Maule/.test(n)), conRetiro: nombres.some((n) => /Fundos de Retiro/.test(n)), conNombreViejo: nombres.some((n) => /Río Liucura|Riberas del Liucura/.test(n)), conRioDeLiucura: nombres.some((n) => /Fundos del Río de Liucura/.test(n)), conVichuquen: nombres.some((n) => /Mirador de Vichuquén/.test(n)) };
  });
  await p.goto(B + "#proyecto-fundo-del-maule", { waitUntil: "networkidle" });
  await p.waitForTimeout(1200);
  out.fichaMaule = await p.evaluate(() => { const f = document.querySelector("[data-mch-ficha]"); return f && f.open ? { titulo: f.querySelector(".mf-t").textContent, stats: f.querySelector(".py-stats").textContent.replace(/\s+/g, " "), destacados: [...f.querySelectorAll(".py-feat li, .py-destacados li")].map((x) => x.textContent.trim()) } : null; });
  await p.screenshot({ path: "ux/publicados-ficha.png" });
  await p.goto(B + "#proyecto-mirador-vichuquen", { waitUntil: "networkidle" });
  await p.waitForTimeout(1200);
  out.fichaVichuquen = await p.evaluate(() => { const f = document.querySelector("[data-mch-ficha]"); return f && f.open ? { titulo: f.querySelector(".mf-t").textContent, logo: (f.querySelector(".mf-emb img.emb-logo") || {}).getAttribute?.("src") || null } : null; });
  errores.push(...a.logs);
  await a.ctx.close();

  // ---------- Celular: sin desborde ----------
  a = await abrir(browser, CON_PUBLICADOS, { width: 390, height: 844 });
  out.celular = await a.page.evaluate(() => ({ desborde: document.documentElement.scrollWidth - window.innerWidth }));
  errores.push(...a.logs);
  await a.ctx.close();

  await browser.close();
  console.log(JSON.stringify(out, null, 1));
  console.log(errores.length ? errores.join("\n") : "no errors");
})();
