# Dibujos nuevos, en la línea de los logos reales: siluetas rellenas para árboles y objetos, trazo de 4 para la tierra.
# Lienzo 1000 × 1000; arco dorado con centro (500, 410) y radio 200; el suelo va cerca de y = 545.
import math, random

W = 4.0
def L(d, w=W):
    return f'<path d="{d}" fill="none" stroke="var(--tinta)" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def F(d, regla=""):
    return f'<path d="{d}"{" fill-rule=" + chr(34) + regla + chr(34) if regla else ""}/>'
def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")
def poli(pts, cerrar=True):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + ("Z" if cerrar else "")
def suave(pts, cerrar=True):
    # curva que pasa por los puntos (Catmull-Rom a Bézier)
    if cerrar:
        P = pts[-1:] + pts + pts[:2]
    else:
        P = pts[:1] + pts + pts[-1:]
    d = f"M{n(P[1][0])} {n(P[1][1])}"
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} {n(p2[0])} {n(p2[1])}"
    return d + ("Z" if cerrar else "")

# ---------- piezas ----------
def pino(x, y, h, w=None, semilla=1):
    """Conífera de capas con puntas, como las de Malalcahuello."""
    r = random.Random(semilla)
    w = w or h * 0.42
    capas = max(4, int(h / 11))
    tope = y - h
    alto = h * 0.86
    izq, der = [], []
    for i in range(capas):
        t = (i + 1) / capas
        yb = tope + alto * t
        hw = w / 2 * (0.25 + 0.75 * t) * (1 + r.uniform(-0.08, 0.08))
        yi = yb - alto / capas * 0.45
        der += [(x + hw * 0.5, yi), (x + hw, yb + 1.5)]
        izq += [(x - hw * 0.5, yi), (x - hw, yb + 1.5)]
    pts = [(x, tope)] + der + [(x + w * 0.06, tope + alto), (x + w * 0.06, y), (x - w * 0.06, y), (x - w * 0.06, tope + alto)] + izq[::-1]
    return F(poli(pts))

def cipres(x, y, h, w=None):
    w = w or h * 0.22
    return F(f"M{n(x)} {n(y - h)}C{n(x + w * 0.8)} {n(y - h * 0.7)} {n(x + w * 0.62)} {n(y - h * 0.18)} {n(x + w * 0.1)} {n(y - h * 0.03)}"
             f"L{n(x + w * 0.1)} {n(y)}L{n(x - w * 0.1)} {n(y)}L{n(x - w * 0.1)} {n(y - h * 0.03)}"
             f"C{n(x - w * 0.62)} {n(y - h * 0.18)} {n(x - w * 0.8)} {n(y - h * 0.7)} {n(x)} {n(y - h)}Z")

def alamo(x, y, h, w=None, semilla=3):
    """Álamo: copa angosta y alta, borde de hojas."""
    r = random.Random(semilla)
    w = w or h * 0.2
    copa_alto = h * 0.88
    N = 22
    der, izq = [], []
    for i in range(N + 1):
        t = i / N
        perfil = math.sin(math.pi * min(1, t ** 0.75)) ** 0.8
        yy = y - h + copa_alto * t
        der.append((x + w / 2 * perfil * (1 + r.uniform(-0.18, 0.18)), yy))
        izq.append((x - w / 2 * perfil * (1 + r.uniform(-0.18, 0.18)), yy))
    pts = der[:-1] + [(x + 2.5, y - h + copa_alto), (x + 2.5, y), (x - 2.5, y), (x - 2.5, y - h + copa_alto)] + izq[-2::-1]
    return F(poli(pts))

def copa(x, y, h, w=None, semilla=5, tronco=0.32):
    """Árbol de copa redonda (boldo, olivo, roble): tronco con horquilla y copa en racimos."""
    r = random.Random(semilla)
    w = w or h * 1.0
    ty = y - h * tronco
    s = L(f"M{n(x)} {n(y)}C{n(x - 1)} {n(y - h * 0.15)} {n(x + 2)} {n(ty + 10)} {n(x)} {n(ty)}", 6)
    s += L(f"M{n(x)} {n(ty + 8)}q{n(-w * 0.12)} -8 {n(-w * 0.2)} -18M{n(x + 1)} {n(ty + 6)}q{n(w * 0.1)} -10 {n(w * 0.18)} -16", 4)
    cy = y - h * 0.62
    pts = []
    N = 11
    for i in range(N):
        a = math.pi * 2 * i / N + r.uniform(-0.1, 0.1)
        pts.append((x + math.cos(a) * w / 2 * r.uniform(0.86, 1.0), cy + math.sin(a) * h * 0.36 * r.uniform(0.86, 1.0)))
    # borde festoneado: entre punto y punto, un arco hacia afuera
    d = f"M{n(pts[0][0])} {n(pts[0][1])}"
    for i in range(N):
        p, q = pts[i], pts[(i + 1) % N]
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        ox, oy = mx - x, my - cy; l = math.hypot(ox, oy) or 1
        b = math.hypot(q[0] - p[0], q[1] - p[1]) * 0.42
        d += f"Q{n(mx + ox / l * b)} {n(my + oy / l * b)} {n(q[0])} {n(q[1])}"
    return s + F(d + "Z")

def eucalipto(x, y, h, semilla=7, inclina=0):
    r = random.Random(semilla)
    s = L(f"M{n(x)} {n(y)}C{n(x + inclina * 0.3)} {n(y - h * 0.4)} {n(x + inclina * 0.7)} {n(y - h * 0.65)} {n(x + inclina)} {n(y - h * 0.82)}", 5)
    s += L(f"M{n(x + inclina * 0.5)} {n(y - h * 0.52)}q{n(-h * 0.08)} {n(-h * 0.08)} {n(-h * 0.14)} {n(-h * 0.2)}", 3.4)
    for (dx, dy, rx, ry) in [(0, -0.9, 0.14, 0.09), (-0.12, -0.74, 0.12, 0.07), (0.1, -0.7, 0.13, 0.075), (-0.14, -0.56, 0.09, 0.055), (0.05, -0.98, 0.09, 0.05)]:
        cx, cy = x + inclina * 0.8 + dx * h, y + dy * h
        pts = []
        for i in range(9):
            a = math.pi * 2 * i / 9
            pts.append((cx + math.cos(a) * rx * h * r.uniform(0.75, 1.1), cy + math.sin(a) * ry * h * r.uniform(0.7, 1.1)))
        s += F(suave(pts))
    return s

def ave(x, y, s=1.0, w=3.2):
    return L(f"M{n(x)} {n(y)}q{n(6 * s)} {n(-7 * s)} {n(13 * s)} -1q{n(6 * s)} {n(-6 * s)} {n(13 * s)} 1", w)

def olas(x, y, largo, filas=3, paso=12, w=3.2):
    d = ""
    for k in range(filas):
        xx, yy, ll = x + k * 14, y + k * paso, largo - k * 18
        if ll <= 10: break
        seg = 4
        d += f"M{n(xx)} {n(yy)}"
        for i in range(seg):
            d += f"q{n(ll / seg / 2)} {-5} {n(ll / seg)} 0"
    return L(d, w)

def agua(x0, x1, y, filas=3, paso=12, w=3):
    """Líneas de agua cortas y quebradas."""
    r = random.Random(int(x0 + y))
    d = ""
    for k in range(filas):
        yy = y + k * paso
        x = x0 + k * 10 + r.uniform(0, 18)
        while x < x1 - 20 - k * 10:
            l = r.uniform(24, 60)
            d += f"M{n(x)} {n(yy)}h{n(min(l, x1 - x))}"
            x += l + r.uniform(16, 34)
    return L(d, w)

def juncos(x, y, s=1.0, w=3):
    return L(f"M{n(x)} {n(y)}q{n(-2 * s)} {n(-18 * s)} {n(-9 * s)} {n(-30 * s)}M{n(x + 4 * s)} {n(y)}q0 {n(-22 * s)} {n(4 * s)} {n(-36 * s)}"
             f"M{n(x + 8 * s)} {n(y)}q{n(4 * s)} {n(-15 * s)} {n(14 * s)} {n(-24 * s)}M{n(x - 3 * s)} {n(y)}q{n(-7 * s)} {n(-10 * s)} {n(-17 * s)} {n(-13 * s)}", w)

def pasto(x, y, s=1.0, w=3):
    return L(f"M{n(x)} {n(y)}l{n(-5 * s)} {n(-12 * s)}M{n(x + 3 * s)} {n(y)}l{n(1 * s)} {n(-16 * s)}M{n(x + 6 * s)} {n(y)}l{n(7 * s)} {n(-11 * s)}", w)

def helecho(x, y, largo, dir=1, w=3):
    ex, ey = x + dir * largo * 0.9, y - largo * 0.75
    cx, cy = x + dir * largo * 0.1, y - largo * 1.05
    d = f"M{n(x)} {n(y)}Q{n(cx)} {n(cy)} {n(ex)} {n(ey)}"
    hj = ""
    for k in range(1, 11):
        t = k / 11
        px = (1 - t) ** 2 * x + 2 * (1 - t) * t * cx + t * t * ex
        py = (1 - t) ** 2 * y + 2 * (1 - t) * t * cy + t * t * ey
        tx = 2 * (1 - t) * (cx - x) + 2 * t * (ex - cx); ty = 2 * (1 - t) * (cy - y) + 2 * t * (ey - cy)
        l = math.hypot(tx, ty); nx, ny = -ty / l, tx / l
        ln = largo * 0.2 * (1 - t * 0.75)
        for sg in (1, -1):
            hj += f"M{n(px)} {n(py)}q{n(sg * nx * ln * 0.6 + tx / l * ln * 0.3)} {n(sg * ny * ln * 0.6 + ty / l * ln * 0.3)} {n(sg * nx * ln + tx / l * ln * 0.55)} {n(sg * ny * ln + ty / l * ln * 0.55)}"
    return L(d, w + 0.4) + L(hj, w - 0.6)

def montes(pts, nieve=(), w=W):
    """Contorno de cordillera y nieve en las cumbres: nieve = [(x_cumbre, y_cumbre, ancho, alto)]."""
    s = L(suave(pts, False) if False else poli(pts, False), w)
    for (x, y, a, h) in nieve:
        r = random.Random(int(x))
        pts2 = [(x, y), (x + a * 0.5, y + h * 0.8)]
        k = 5
        for i in range(k):
            t = 1 - (i + 1) / (k + 1)
            pts2.append((x - a * 0.5 + a * t, y + h * (0.55 + 0.45 * (i % 2)) * r.uniform(0.8, 1.05)))
        pts2.append((x - a * 0.5, y + h * 0.8))
        s += F(poli(pts2))
    return s

def tierra(d, w=W):
    return L(d, w)

# ---------- escenas ----------
def santo_domingo():
    s = ""
    # mar al fondo, visto por el portón
    s += L("M300 470H700", 3.4) + agua(330, 690, 484, 2, 12, 2.8)
    s += ave(600, 418, 1.0) + ave(632, 404, 0.8)
    # pilares de piedra con remate
    for x0 in (398, 560):
        x1 = x0 + 42
        s += L(f"M{x0} 548V418H{x1}V548", 4.2)
        s += F(f"M{x0 - 7} 418h{42 + 14}v-9h-{42 + 14}z") + F(f"M{x0 + 4} 409l{17} -16l{17} 16z")
        for i, yy in enumerate(range(436, 548, 16)):
            s += L(f"M{x0} {yy}H{x1}", 2.6)
            xm = x0 + (14 if i % 2 else 28)
            s += L(f"M{xm} {yy}v-16", 2.4)
    # reja de hierro con arco
    s += L("M440 546H560M440 440Q500 418 560 440", 3.4)
    for x in range(450, 556, 10):
        top = 440 - 22 * (1 - ((x - 500) / 60) ** 2)
        s += L(f"M{x} {n(top + 2)}V546", 2.4)
        s += F(f"M{x} {n(top - 7)}l3 7h-6z")
    s += L("M500 432V546", 3.2) + L("M440 492H560", 2.6)
    # muro bajo a los lados
    s += L("M250 548V512H398M602 512H750V548", 3.6) + L("M262 530H398M602 530H738", 2.4)
    # olivo a la derecha, ramas sobre el muro
    s += L("M690 548C684 528 694 512 686 494C680 480 690 468 702 460M688 500C700 494 712 492 724 482M686 520C676 508 664 504 652 494", 5)
    r = random.Random(11)
    for i in range(46):
        a = r.uniform(0, math.pi * 2); rr = r.uniform(8, 52)
        cx = 696 + math.cos(a) * rr * 1.25; cy = 466 + math.sin(a) * rr * 0.62
        ang = r.uniform(-40, 40)
        s += f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="7.5" ry="2.8" transform="rotate({n(ang)} {n(cx)} {n(cy)})"/>'
    # arbusto a la izquierda
    s += copa(300, 512, 46, 60, semilla=21, tronco=0.18)
    # suelo y camino hacia el portón
    s += L("M190 548H810", 4.2) + L("M470 548L420 612M530 548L585 612", 3.2) + L("M486 566L470 600M514 566L528 600", 2.4)
    return s

def altos_de_rapel():
    s = ""
    s += L("M486 462c30-10 52-12 84-6s60 14 96 6 50-14 80-6 40 12 70 8", 3.4)  # cerros del otro lado
    s += L("M508 500H830", 4) + agua(524, 820, 516, 3, 14, 3)
    # velero
    s += F("M640 500h66l-10 12h-48z") + L("M668 500V398", 3)
    s += F("M671 404C690 432 700 466 702 494H671z") + F("M665 418C652 444 640 470 634 494H665z")
    s += L("M646 524h36M654 538h20", 2.6)
    # ladera con pinos (los altos)
    s += L("M160 590C220 540 280 486 350 462C396 448 432 452 470 470C496 482 516 498 534 520", 4.2)
    for (x, y, h, sm) in [(250, 540, 78, 1), (288, 512, 96, 2), (330, 492, 70, 3), (372, 470, 60, 4), (214, 566, 56, 5)]:
        s += pino(x, y, h, semilla=sm)
    s += L("M190 612C260 600 330 600 420 606", 3.2) + L("M450 560c30-6 60-8 90-6", 2.6)
    s += ave(520, 382, 1.0) + ave(552, 368, 0.82)
    return s

def bosques_de_bucalemu():
    s = ""
    # mar y acantilado a la izquierda
    s += L("M210 478H520", 3.4) + olas(232, 498, 150, 3, 13) + olas(392, 504, 110, 2, 13)
    s += L("M170 600C200 590 214 560 226 540C238 520 262 518 280 530", 4.2)
    s += ave(300, 410, 1.0) + ave(334, 396, 0.8) + ave(276, 430, 0.7)
    # campo
    s += L("M330 548C430 538 560 532 820 540", 4.2)
    for k in range(4):
        s += L(f"M{460 + k * 30} {560 + k * 13}C{560 + k * 20} {552 + k * 12} {680 + k * 10} {552 + k * 11} {830} {556 + k * 12}", 3)
    # eucaliptos (el bosque)
    for (x, h, sm, inc) in [(588, 182, 7, -6), (632, 214, 8, 4), (676, 192, 9, 8), (720, 158, 10, -4), (552, 132, 12, 2)]:
        s += eucalipto(x, 546, h, sm, inc)
    return s

def bosques_de_san_fabian():
    s = ""
    pts = [(200, 520), (260, 470), (300, 486), (360, 400), (400, 432), (452, 338), (512, 410), (548, 384), (602, 440), (650, 392), (720, 470), (760, 456), (810, 512)]
    s += montes(pts, [(360, 400, 40, 26), (452, 338, 58, 40), (548, 384, 34, 20), (650, 392, 44, 28)])
    s += L("M470 360l-10 24M440 370l-8 18M640 404l-6 14", 2.4)
    # bosque denso de coníferas
    r = random.Random(4)
    xs = list(range(196, 450, 18)) + list(range(556, 820, 18))
    for i, x in enumerate(xs):
        h = r.uniform(46, 92) * (1.0 if x < 450 else 0.95)
        s += pino(x + r.uniform(-4, 4), 548 + r.uniform(-2, 3), h, semilla=30 + i)
    s += L("M170 550H452M548 550H830", 4.2)
    # río que baja entre los bosques
    s += L("M466 550C456 570 476 580 458 596C446 606 424 610 412 618", 3.8) + L("M534 550C540 570 524 584 540 598C552 608 574 612 588 618", 3.8)
    s += agua(462, 548, 572, 3, 14, 2.6)
    return s

def rio_de_liucura():
    s = ""
    pts = [(190, 512), (240, 470), (290, 482), (340, 424), (390, 452), (440, 404), (498, 442), (540, 420), (604, 470), (660, 440), (720, 486), (810, 506)]
    s += montes(pts, [(340, 424, 36, 22), (440, 404, 46, 30), (540, 420, 30, 18), (660, 440, 30, 18)])
    # río ancho que viene del fondo
    s += L("M478 520C440 536 520 548 470 566C420 584 340 586 300 612", 4) + L("M520 520C500 538 580 552 534 574C488 596 420 600 392 616", 4)
    s += agua(360, 520, 586, 2, 12, 2.6)
    s += L("M200 528C300 520 400 518 474 520M524 520C620 518 720 522 820 530", 4.2)
    # álamos
    for (x, h, sm) in [(610, 160, 3), (642, 186, 4), (674, 168, 5), (706, 196, 6), (740, 150, 7)]:
        s += alamo(x, 524, h, semilla=sm)
    s += juncos(250, 560, 1.1) + juncos(280, 566, 0.85) + pasto(700, 574, 1.2) + pasto(740, 580, 1)
    return s

def el_boldal():
    s = ""
    s += L("M220 470C280 448 330 452 380 466C430 480 470 470 520 452C580 432 640 436 700 456C740 470 770 472 800 466", 3.2)
    s += L("M170 530C240 506 320 500 400 514C470 526 520 520 590 500C660 482 740 488 830 512", 4.2)
    s += copa(400, 518, 150, 150, semilla=41)
    s += copa(296, 514, 92, 96, semilla=42)
    s += copa(640, 492, 106, 108, semilla=43)
    s += copa(724, 494, 66, 70, semilla=44)
    # camino de tierra y pasto seco
    s += L("M512 524C500 548 548 562 520 584C500 600 470 606 462 616", 3.4) + L("M548 522C546 546 588 562 566 586C550 602 526 608 520 616", 3.4)
    s += L("M190 572C250 562 330 562 420 570M620 568C690 562 760 564 820 572", 3.2)
    s += pasto(260, 556) + pasto(700, 552) + pasto(760, 556, 0.8)
    s += ave(560, 372, 1.0) + ave(592, 358, 0.8)
    return s

def cisne(x, y, s=1.0):
    return F(f"M{n(x)} {n(y)}C{n(x + 10 * s)} {n(y + 12 * s)} {n(x + 46 * s)} {n(y + 12 * s)} {n(x + 58 * s)} {n(y - 2 * s)}"
             f"C{n(x + 50 * s)} {n(y - 4 * s)} {n(x + 44 * s)} {n(y - 10 * s)} {n(x + 46 * s)} {n(y - 22 * s)}"
             f"C{n(x + 47 * s)} {n(y - 32 * s)} {n(x + 56 * s)} {n(y - 38 * s)} {n(x + 62 * s)} {n(y - 32 * s)}l{n(7 * s)} {n(3 * s)}l{n(-7 * s)} {n(1 * s)}"
             f"C{n(x + 56 * s)} {n(y - 33 * s)} {n(x + 51 * s)} {n(y - 28 * s)} {n(x + 52 * s)} {n(y - 20 * s)}"
             f"C{n(x + 54 * s)} {n(y - 10 * s)} {n(x + 40 * s)} {n(y - 12 * s)} {n(x + 28 * s)} {n(y - 10 * s)}"
             f"C{n(x + 18 * s)} {n(y - 8 * s)} {n(x + 6 * s)} {n(y - 6 * s)} {n(x)} {n(y)}Z")

def mirador_vichuquen():
    s = ""
    # cerro con el mirador en la cumbre
    s += L("M170 590C220 540 270 470 320 432C350 410 380 404 410 414C450 430 480 470 520 500", 4.2)
    s += L("M352 412V368M392 412V368M346 368H398M352 390H392M352 368L392 390M392 368L352 390", 3)
    s += F("M340 368h64v-6h-64z") + L("M344 362V346M372 362V346M400 362V346M342 346H402", 2.8)
    s += F("M336 346L372 324L408 346z")
    for (x, y, h, sm) in [(250, 548, 70, 8), (282, 510, 84, 9), (226, 576, 50, 10), (430, 456, 56, 11), (462, 478, 44, 12)]:
        s += pino(x, y, h, semilla=sm)
    # laguna con cisne de cuello negro y juncos
    s += L("M500 508C580 500 680 498 830 504", 4) + agua(540, 820, 524, 3, 14, 3)
    s += cisne(620, 516, 0.95)
    s += juncos(770, 506, 1.0) + juncos(796, 508, 0.8)
    s += L("M560 470c40-10 80-12 120-8s70 8 110 4", 3)   # cerros y mar al fondo
    s += L("M200 612C290 600 380 600 470 606", 3.2)
    s += ave(560, 380, 0.95) + ave(590, 368, 0.78)
    return s

def talca():
    s = ""
    s += montes([(200, 486), (250, 460), (300, 472), (360, 430), (410, 452), (470, 418), (530, 450), (590, 428), (650, 462), (720, 444), (800, 482)], [(360, 430, 30, 16), (470, 418, 36, 20), (590, 428, 30, 16)], 3.4)
    # pueblo con la torre de la iglesia
    s += L("M330 520V500l18-12 18 12v20M400 520V496h40v24M612 520V502l16-10 16 10v18M660 520V498h36v22", 3.2)
    s += L("M478 520V448h44v72", 4) + F("M474 448h52l-26-30z") + L("M500 418v-16M494 408h12", 3)
    s += L("M490 470v-10a10 10 0 0 1 20 0v10", 3) + L("M478 486H522", 2.6) + F("M494 520v-18h12v18z")
    # palmera
    s += L("M262 520C266 494 262 470 268 448", 4.4)
    for d in ("M268 448c-14-8-30-6-40 4", "M268 448c-4-16-16-24-30-24", "M268 448c8-14 22-20 36-16", "M268 448c16-4 30 4 36 16", "M268 448c-2 10-8 18-18 22"):
        s += L(d, 3.6)
    s += L("M200 522H800", 4.2)
    # hileras de viña
    for k in range(-5, 6):
        s += L(f"M{500 + k * 26} 534L{500 + k * 74} 616", 3)
    s += L("M250 540C330 536 420 534 500 534S670 536 750 540", 2.6)
    return s

def cobquecura():
    s = ""
    s += L("M430 478H830", 3.4)
    # la Iglesia de Piedra: roquerío con arcos
    s += F("M560 520C562 492 572 462 590 446C600 436 612 438 620 428C636 410 664 414 676 432C690 428 704 436 708 452C722 462 726 490 724 520z"
           "M604 520C604 500 612 486 624 486C636 486 642 502 642 520zM664 520C664 506 670 496 678 496C686 496 692 506 692 520z", "evenodd")
    s += L("M612 452l10 16M650 430l-6 22M690 446l4 18", 2.4)
    # lobo marino sobre una roca
    s += F("M740 520C744 506 760 500 776 502C790 504 800 512 804 520z")
    s += F("M752 504C750 494 756 484 766 480C772 478 778 482 776 488C774 494 768 496 772 502z")
    s += olas(560, 534, 170, 3, 13) + olas(448, 498, 100, 3, 13)
    # loma con pinos a la izquierda
    s += L("M170 560C220 520 270 486 330 478C380 472 420 484 450 506", 4.2)
    for (x, y, h, sm) in [(240, 528, 70, 15), (276, 500, 82, 16), (312, 486, 60, 17), (206, 552, 48, 18)]:
        s += pino(x, y, h, semilla=sm)
    s += L("M190 600C280 586 380 586 480 594", 3.2)
    s += ave(470, 400, 1.0) + ave(502, 386, 0.82) + ave(448, 420, 0.7)
    return s

def rio_negro():
    s = ""
    s += L("M330 470c40-16 80-24 120-14s60 18 100 8 70-22 110-10 50 14 90 10", 3.2)
    s += L("M200 508H820", 4) + agua(250, 790, 528, 3, 14, 3)
    # bote y pescador
    s += F("M470 520h92l-12 16h-70z")
    s += f'<circle cx="514" cy="476" r="8"/>' + F("M504 486h20l4 34h-28z") + F("M501 470h26v-5h-26z")
    s += L("M524 494l20-16", 4) + L("M540 482L612 404", 2.6) + L("M612 404Q632 440 628 506", 1.8)
    s += f'<circle cx="628" cy="508" r="3"/>'
    s += L("M484 548h60M500 562h30", 2.6)
    # orilla con pinos y juncos
    s += L("M170 600C220 586 260 560 300 540C330 526 360 520 400 520", 4.2)
    for (x, y, h, sm) in [(230, 520, 104, 20), (270, 512, 130, 21), (306, 514, 92, 22), (200, 540, 70, 23)]:
        s += pino(x, y, h, semilla=sm)
    s += juncos(740, 506, 1.1) + juncos(770, 508, 0.9) + juncos(360, 532, 0.8)
    return s

def alerce(x, y, h, semilla=9):
    r = random.Random(semilla)
    s = F(f"M{n(x - 7)} {n(y)}L{n(x - 4)} {n(y - h * 0.62)}L{n(x + 4)} {n(y - h * 0.62)}L{n(x + 7)} {n(y)}z")
    s += L(f"M{n(x - 7)} {n(y)}q-8 2 -14 8M{n(x + 7)} {n(y)}q8 2 14 8", 3.4)
    # copa en pisos separados, más angosta arriba (se ve el tronco entre pisos)
    for i in range(7):
        t = i / 6
        cy = y - h * (0.44 + 0.5 * t)
        hw = h * (0.21 - 0.15 * t) * r.uniform(0.88, 1.08)
        hh = h * 0.03
        dx = r.uniform(-6, 6)
        pts = [(x + dx - hw, cy + hh * 0.3), (x + dx - hw * 0.6, cy - hh), (x + dx, cy - hh * 1.2), (x + dx + hw * 0.6, cy - hh), (x + dx + hw, cy + hh * 0.3), (x + dx + hw * 0.5, cy + hh), (x + dx - hw * 0.5, cy + hh)]
        s += F(suave(pts))
    s += L(f"M{n(x)} {n(y - h * 0.6)}V{n(y - h * 0.98)}", 4)
    return s

def puerto_montt():
    s = ""
    s += L("M210 500c50-20 100-26 150-14M640 486c50-12 100-8 150 14", 3.2)
    for (x, h, sm) in [(270, 90, 50), (300, 110, 51), (700, 104, 52), (734, 84, 53)]:
        s += pino(x, 540, h, semilla=sm)
    s += alerce(500, 548, 270)
    s += helecho(470, 548, 96, -1) + helecho(530, 548, 96, 1) + helecho(480, 548, 64, -0.55) + helecho(520, 548, 64, 0.55)
    s += helecho(380, 552, 62, -1) + helecho(620, 552, 62, 1)
    s += L("M180 550H820", 4.2) + L("M240 574C330 566 420 566 500 572M540 572C620 566 700 566 780 574", 3.2)
    s += ave(600, 360, 0.9) + ave(628, 348, 0.74)
    return s

ESCENAS = {
    "santo-domingo": santo_domingo, "altos-de-rapel": altos_de_rapel, "bosques-de-bucalemu": bosques_de_bucalemu,
    "bosques-de-san-fabian": bosques_de_san_fabian, "rio-de-liucura": rio_de_liucura, "el-boldal": el_boldal,
    "mirador-vichuquen": mirador_vichuquen, "talca": talca, "cobquecura": cobquecura, "rio-negro": rio_negro,
    "puerto-montt": puerto_montt,
}
