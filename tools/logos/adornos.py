# Adornos dorados bajo el nombre (centrados en 0,0; alto ±24)
import math
def hoja():
    c = "M0 4C-8 -6 -7 -19 0 -27C7 -19 8 -6 0 4Z"
    i = "M-2 14C-8 5 -19 2 -27 -1C-22 9 -12 15 -2 14Z"
    d = "M2 14C8 5 19 2 27 -1C22 9 12 15 2 14Z"
    return f'<path d="{c}{i}{d}" fill="var(--oro)"/><path d="M0 22V-4" stroke="var(--oro)" stroke-width="2.6" stroke-linecap="round"/>'

def espiga():
    s = '<path d="M-24 16Q-2 6 24 -16" fill="none" stroke="var(--oro)" stroke-width="2.6" stroke-linecap="round"/>'
    for t in (0.42, 0.58, 0.74, 0.9):
        x = (1 - t) ** 2 * -24 + 2 * (1 - t) * t * -2 + t * t * 24
        y = (1 - t) ** 2 * 16 + 2 * (1 - t) * t * 6 + t * t * -16
        for lado in (-1, 1):
            a = -38 + lado * 42
            ox, oy = 5.2 * math.cos(math.radians(a)), 5.2 * math.sin(math.radians(a))
            s += f'<ellipse cx="{x + ox:.1f}" cy="{y + oy:.1f}" rx="5.4" ry="2.3" transform="rotate({a:.0f} {x + ox:.1f} {y + oy:.1f})" fill="var(--oro)"/>'
    return s + '<ellipse cx="25.5" cy="-18.5" rx="5" ry="2.2" transform="rotate(-40 25.5 -18.5)" fill="var(--oro)"/>'

def rombo():
    return '<path d="M0 -12L12 0L0 12L-12 0Z" fill="var(--oro)"/>'

def ola():
    return ('<path d="M-27 -2q6.75 -8 13.5 0t13.5 0t13.5 0t13.5 0" fill="none" stroke="var(--oro)" stroke-width="2.8" stroke-linecap="round"/>'
            '<path d="M-17 8q5.7 -6.5 11.3 0t11.3 0t11.3 0" fill="none" stroke="var(--oro)" stroke-width="2.4" stroke-linecap="round"/>')

ADORNOS = {"hoja": hoja, "espiga": espiga, "rombo": rombo, "ola": ola}
