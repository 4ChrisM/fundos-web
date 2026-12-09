# Texto a contornos (sin depender de fuentes instaladas): Cormorant Garamond y Mulish, instanciadas en un peso.
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts") + os.sep
_cache = {}
def fuente(nombre, peso):
    k = (nombre, peso)
    if k not in _cache:
        t = TTFont(F + nombre)
        _cache[k] = instantiateVariableFont(t, {"wght": peso})
    return _cache[k]

def ancho(texto, nombre, peso, size, tracking):
    f = fuente(nombre, peso); upm = f["head"].unitsPerEm; cmap = f.getBestCmap(); hm = f["hmtx"]
    w = 0
    for i, ch in enumerate(texto):
        g = cmap.get(ord(ch)); adv = hm[g][0] if g else upm * 0.3
        w += adv * size / upm
        if i < len(texto) - 1: w += tracking * size
    return w

def texto_path(texto, nombre, peso, size, tracking, x, y, ancla="centro"):
    """Devuelve (d, ancho). y = línea base. tracking en em."""
    f = fuente(nombre, peso); upm = f["head"].unitsPerEm; cmap = f.getBestCmap(); gs = f.getGlyphSet(); hm = f["hmtx"]
    w = ancho(texto, nombre, peso, size, tracking)
    cx = x - w / 2 if ancla == "centro" else x
    pen = SVGPathPen(gs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    k = size / upm
    for i, ch in enumerate(texto):
        g = cmap.get(ord(ch))
        if g:
            tp = TransformPen(pen, (k, 0, 0, -k, cx, y))
            gs[g].draw(tp)
            cx += hm[g][0] * k
        else:
            cx += upm * 0.3 * k
        cx += tracking * size
    return pen.getCommands(), w

def alto_mayus(nombre, peso, size):
    f = fuente(nombre, peso); upm = f["head"].unitsPerEm
    bp = BoundsPen(f.getGlyphSet()); f.getGlyphSet()[f.getBestCmap()[ord("H")]].draw(bp)
    return bp.bounds[3] * size / upm
