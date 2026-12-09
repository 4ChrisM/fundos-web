# Máscaras de tinta de los logos reales (solo el dibujo, sin textos), separadas por color.
import numpy as np, cv2
from PIL import Image
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "originales") + os.sep

def rgb(f):
    im = Image.open(S + f)
    if im.mode == "RGBA":
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    return np.asarray(im.convert("RGB")).astype(np.float32)

def inkness(a, bg):
    # 0..1: cuánto se aleja del fondo (antialias incluido)
    d = np.sqrt(((a - np.array(bg, np.float32)) ** 2).sum(2)) / 255.0
    return np.clip(d / 0.9, 0, 1)

def malalcahuello():
    a = rgb("malalcahuello.webp")[360:1270, 520:1480]
    return {"tinta": inkness(a, (255, 255, 255)), "escala": 1.0}

def marchigue():
    a = rgb("marchigue.png")[570:985, 410:1580]
    k = inkness(a, (255, 255, 255))
    return {"tinta": k, "escala": 1.0}

def maule():
    a = rgb("maule.webp")[250:645, 260:1000]
    bg = (252, 249, 243)
    k = inkness(a, bg)
    # dorado: R alto y azul bajo respecto del verde
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dorado = ((r - b) > 70) & (r > 120)
    return {"tinta": k, "dorado": dorado, "escala": 1.0}

def puerto_varas():
    im = Image.open(S + "puerto-varas.png").convert("RGBA")
    al = np.asarray(im).astype(np.float32)[..., 3] / 255.0
    al = al[315:465, 80:535]
    # 4x más grande con interpolación suave antes de vectorizar
    al = cv2.resize(al, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    return {"tinta": np.clip(al, 0, 1), "escala": 4.0}
