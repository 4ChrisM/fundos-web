// Mide lo que dibuja cada SVG de una carpeta (getBBox en Chromium) y lo imprime como JSON: {id: [x, y, ancho, alto]}.
// Lo usa construir.py para recortar cada logo. Uso: node medir.cjs <carpeta>
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
(async () => {
  const dir = process.argv[2];
  const b = await chromium.launch(fs.existsSync("/opt/pw-browsers/chromium") ? { executablePath: "/opt/pw-browsers/chromium" } : {});
  const p = await b.newPage();
  const out = {};
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".svg"))) {
    await p.setContent(fs.readFileSync(path.join(dir, f), "utf8"));
    out[f.replace(/\.svg$/, "")] = await p.evaluate(() => {
      const r = document.querySelector("svg").getBBox();
      return [r.x, r.y, r.width, r.height].map((n) => Math.round(n));
    });
  }
  await b.close();
  process.stdout.write(JSON.stringify(out));
})();
