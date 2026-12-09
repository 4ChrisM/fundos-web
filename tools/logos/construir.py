# Logos de los proyectos (aprobados por el equipo de Fundos el 9-dic-2026): arma cada uno en el lienzo estándar, lo
# recorta a lo que dibuja y lo escribe en color y en crema, listo para la página y para Recorridos.
#
#   python3 tools/logos/construir.py            todos
#   python3 tools/logos/construir.py talca      solo los que se nombran
#
# Salida: assets/logos/<id>.svg (tinta y oro, para fondos claros) y assets/logos/crema/<id>.svg (para fondos oscuros).
# Necesita fontTools (pip install fonttools brotli), Node con Playwright (mide cada logo en Chromium) y, para dejarlos
# livianos, svgo con npx (sin red, quedan sin optimizar). Las fuentes son las del sitio (assets/fonts).
# Los dibujos de los cuatro logos que ya tenía el cliente salen de emblemas-originales.json, que arma originales.py
# desde originales/ (pip install numpy opencv-python-headless pillow potracer); los nuevos, de escenas.py.
import json, os, re, shutil, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
from componer import logo          # noqa: E402
from adornos import ADORNOS        # noqa: E402
from proyectos import PROYECTOS    # noqa: E402
from emblemas import emblema       # noqa: E402

COLORES = {"": ("#12301B", "#A8812E"), "crema": ("#F3ECDD", "#D3B36C")}   # tinta y oro
MARGEN = 24                                                              # aire alrededor, en unidades del lienzo


def titulo(e):
    sup = e["sup"].capitalize().replace("del río de", "del Río de")
    return (sup + " " + e["nombre"].title()).replace(" De ", " de ").replace(" Del ", " del ")


def medir(svgs):
    """Caja de lo dibujado en cada SVG (getBBox en Chromium): {id: [x, y, ancho, alto]}."""
    with tempfile.TemporaryDirectory() as tmp:
        for k, s in svgs.items():
            open(os.path.join(tmp, k + ".svg"), "w", encoding="utf-8").write(s)
        r = subprocess.run(["node", os.path.join(AQUI, "medir.cjs"), tmp], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)


def main(ids):
    elegidos = [e for e in PROYECTOS if not ids or e["id"] in ids]
    if not elegidos:
        sys.exit("No hay proyectos con esos ids: " + ", ".join(ids))
    svgs = {e["id"]: logo(e, f'<g fill="var(--tinta)">{emblema(e["id"])}</g>', ADORNOS[e["adorno"]]()) for e in elegidos}
    cajas = medir(svgs)
    for carpeta, (tinta, oro) in COLORES.items():
        dest = os.path.join(RAIZ, "assets", "logos", carpeta)
        os.makedirs(dest, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            for e in elegidos:
                x, y, w, h = cajas[e["id"]]
                vb = f"{x - MARGEN:.0f} {y - MARGEN:.0f} {w + 2 * MARGEN:.0f} {h + 2 * MARGEN:.0f}"
                s = svgs[e["id"]].replace('viewBox="0 0 1000 1000"', f'viewBox="{vb}" role="img" aria-label="{titulo(e)}"', 1)
                s = s.replace("var(--tinta)", tinta).replace("var(--oro)", oro)
                open(os.path.join(tmp, e["id"] + ".svg"), "w", encoding="utf-8").write(s)
            if not optimizar(tmp):
                print("Aviso: sin svgo, los logos quedan sin optimizar (pesan cerca del doble)")
            for f in os.listdir(tmp):
                shutil.copy(os.path.join(tmp, f), os.path.join(dest, f))
    print(f"{len(elegidos)} logos en assets/logos/ y assets/logos/crema/")


def optimizar(carpeta):
    npx = shutil.which("npx")
    if not npx:
        return False
    r = subprocess.run([npx, "-y", "svgo@3.3.2", "-q", "--config", os.path.join(AQUI, "svgo.config.mjs"), "-f", carpeta],
                       capture_output=True, text=True)
    return r.returncode == 0


if __name__ == "__main__":
    main(set(sys.argv[1:]))
