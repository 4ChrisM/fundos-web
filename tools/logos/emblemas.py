# Dibujo de cada proyecto: los reales (vectorizados) y los nuevos (escenas.py)
import json, os
_O = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "emblemas-originales.json")))
def emblema(id):
    if id in _O:
        oro = f'<path d="{_O[id + "_oro"]}" fill-rule="evenodd" fill="var(--oro)"/>' if id + "_oro" in _O else ""
        return oro + f'<path d="{_O[id]}" fill-rule="evenodd"/>'
    try:
        import escenas
        return escenas.ESCENAS[id]() if id in escenas.ESCENAS else ""
    except ImportError:
        return ""
