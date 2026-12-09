# Arma cada logo en el lienzo estándar: arco dorado, dibujo, línea superior, nombre, adorno y lema.
import math, json
from texto import texto_path, ancho, alto_mayus

CG = "cormorant-garamond.woff2"
CX, CY, R = 500, 410, 200          # arco dorado (centro y radio)
ABRE = 25                          # grados bajo la horizontal donde termina el arco
Y_SUP, Y_NOM, Y_ORN, Y_LEMA = 712, 828, 878, 940
ANCHO_NOMBRE = 860

def arco(r, a0, a1):
    # a en grados matemáticos (0 = derecha, 90 = arriba); se dibuja de a0 a a1 pasando por arriba
    p = lambda a: (CX + r * math.cos(math.radians(a)), CY - r * math.sin(math.radians(a)))
    x0, y0 = p(a0); x1, y1 = p(a1)
    return f"M{x0:.1f} {y0:.1f}A{r} {r} 0 1 0 {x1:.1f} {y1:.1f}" if False else f"M{x0:.1f} {y0:.1f}A{r} {r} 0 1 1 {x1:.1f} {y1:.1f}"

def sol():
    a0, a1 = 180 + ABRE, -ABRE        # de abajo-izquierda a abajo-derecha por arriba
    return (f'<path d="{arco(R, a0, a1)}" fill="none" stroke="var(--oro)" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="{arco(R - 10, a0 - 6, a1 + 6)}" fill="none" stroke="var(--oro)" stroke-width="2.4" stroke-linecap="round"/>')

def linea_con_texto(txt, y, size, peso=600, tracking=0.32, largo=118, hueco=28):
    if ancho(txt, CG, peso, size, tracking) > 520: tracking = 0.24
    d, w = texto_path(txt, CG, peso, size, tracking, CX, y)
    cy = y - alto_mayus(CG, peso, size) / 2
    l = CX - w / 2 - hueco; r = CX + w / 2 + hueco
    return (f'<path d="{d}" fill="var(--tinta)"/>'
            f'<path d="M{l - largo:.1f} {cy:.1f}H{l:.1f}M{r:.1f} {cy:.1f}H{r + largo:.1f}" stroke="var(--oro)" stroke-width="3" stroke-linecap="round"/>')

def nombre(txt):
    n = len(txt.replace(" ", ""))
    tr = max(0.12, min(0.28, 0.28 - (n - 5) * 0.022))
    w1 = ancho(txt, CG, 500, 1, tr)
    size = min(104, ANCHO_NOMBRE / w1)
    d, w = texto_path(txt, CG, 500, size, tr, CX, Y_NOM)
    return f'<path d="{d}" fill="var(--tinta)"/>', size

def lema(txt):
    partes = [p.strip() for p in txt.split("·")]
    size, tr, sep = 25, 0.26, 40
    ws = [ancho(p.upper(), CG, 600, size, tr) for p in partes]
    total = sum(ws) + sep * (len(partes) - 1)
    if total > 820:
        f = 820 / total; size *= f; sep *= f
        ws = [ancho(p.upper(), CG, 600, size, tr) for p in partes]
        total = sum(ws) + sep * (len(partes) - 1)
    x = CX - total / 2; out = []
    cy = Y_LEMA - alto_mayus(CG, 600, size) / 2
    for i, (p, w) in enumerate(zip(partes, ws)):
        d, _ = texto_path(p.upper(), CG, 600, size, tr, x, Y_LEMA, ancla="izq")
        out.append(f'<path d="{d}" fill="var(--tinta)"/>')
        x += w
        if i < len(partes) - 1:
            out.append(f'<circle cx="{x + sep / 2:.1f}" cy="{cy:.1f}" r="3.6" fill="var(--oro)"/>')
            x += sep
    return "".join(out), total

def logo(e, emblema_svg, adorno_svg):
    sup = linea_con_texto(e["sup"], Y_SUP, 40)
    nom, _ = nombre(e["nombre"])
    lem, _ = lema(e["lema"])
    orn = (f'<path d="M{CX - 190} {Y_ORN}H{CX - 34}M{CX + 34} {Y_ORN}H{CX + 190}" stroke="var(--oro)" stroke-width="3" stroke-linecap="round"/>'
           f'<g transform="translate({CX} {Y_ORN})">{adorno_svg}</g>')
    return f'<svg viewBox="0 0 1000 1000" xmlns="http://www.w3.org/2000/svg"><g class="emb">{emblema_svg}</g>{sup}{nom}{orn}{lem}</svg>'
