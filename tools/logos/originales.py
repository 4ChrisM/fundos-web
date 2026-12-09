# Dibujos de los cuatro logos reales, vectorizados y llevados al lienzo estándar (1000 × 1000).
import numpy as np, cv2, json, os
from masks import *
from trazar import ajustar_grosor, trazar

GROSOR = 4.0   # grosor de línea objetivo en unidades del lienzo
SUBE = 3

def componentes(k, umbral=0.5):
    m = (k > umbral).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    return lab, st

def preparar(k, escala, trazo_nativo, quitar=None, sube=SUBE, ox=0, oy=0, ajuste=None):
    """escala: unidades de lienzo por px nativo de k. trazo_nativo: grosor medido de las líneas finas (px de k)."""
    k = k.copy()
    if quitar is not None:
        k[quitar] = 0
    delta = (GROSOR / escala - trazo_nativo) / 2 if ajuste is None else ajuste
    m = ajustar_grosor(k, sube, delta)
    return trazar(m, s=escala / sube, ox=ox, oy=oy, turd=6 * sube)

def todos():
    out = {}
    # Malalcahuello: el círculo pasa a ser el arco dorado estándar (centro 480,462 r 461 en el recorte)
    d = malalcahuello(); k = d["tinta"]
    lab, st = componentes(k)
    circ = np.argmax([st[i, 2] * (st[i, 3] > 600) if i else 0 for i in range(len(st))])
    quitar = cv2.dilate((lab == circ).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    e = 200 / 461
    out["malalcahuello"] = preparar(k, e, 8.8, None, ox=500 - 480 * e, oy=410 - 462 * e)
    # Marchigüe
    d = marchigue(); k = d["tinta"]
    e = 640 / 1078
    out["marchigue"] = preparar(k, e, 5.6, ox=500 - (48 + 539) * e, oy=612 - 388 * e)
    # Maule: se quita el arco dorado (vuelve como el arco estándar)
    d = maule(); k = d["tinta"]
    oro = cv2.dilate(d["dorado"].astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    k2 = k.copy(); k2[oro] = 0
    ys, xs = np.where(k2 > 0.5)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    e = 660 / (x1 - x0)
    out["maule"] = preparar(k, e, 4.0, oro, ox=500 - (x0 + x1) / 2 * e, oy=615 - y1 * e)
    ko = k.copy(); ko[~oro] = 0
    out["maule_oro"] = preparar(ko, e, 4.0, None, ox=500 - (x0 + x1) / 2 * e, oy=615 - y1 * e)
    out["_maule_box"] = [int(x0), int(x1), int(y0), int(y1)]
    # Puerto Varas (ya viene 4x)
    d = puerto_varas(); k = d["tinta"]
    ys, xs = np.where(k > 0.5)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    e = 680 / (x1 - x0)
    out["puerto-varas"] = preparar(k, e, 8.0, sube=1, ox=500 - (x0 + x1) / 2 * e, oy=612 - y1 * e)
    return out

if __name__ == "__main__":
    o = todos()
    json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "emblemas-originales.json"), "w"))
    print({k: (len(v) if isinstance(v, str) else v) for k, v in o.items()})
