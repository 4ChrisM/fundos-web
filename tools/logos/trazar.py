# Vectoriza una máscara (True = tinta) con potrace y devuelve el "d" de un path en coordenadas de destino.
import numpy as np, cv2, potrace

def ajustar_grosor(k, sube, delta):
    """k: tinta 0..1 a resolución nativa. sube: factor de aumento. delta: px nativos a sumar a cada lado (negativo adelgaza)."""
    big = cv2.resize(k.astype(np.float32), None, fx=sube, fy=sube, interpolation=cv2.INTER_CUBIC)
    m = (big > 0.5).astype(np.uint8)
    if abs(delta) < 1e-6:
        return m.astype(bool)
    r = abs(delta) * sube
    if delta > 0:
        dout = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
        return dout <= r
    din = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    return din > r

def trazar(mask, s=1.0, ox=0.0, oy=0.0, turd=8, alpha=1.0, tol=0.25):
    bm = potrace.Bitmap(~mask.astype(bool))  # potracer toma False como tinta
    path = bm.trace(turdsize=turd, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY, alphamax=alpha, opticurve=True, opttolerance=tol)
    f = lambda p: f"{p.x * s + ox:.1f} {p.y * s + oy:.1f}"
    out = []
    for c in path:
        d = ["M" + f(c.start_point)]
        for seg in c.segments:
            if seg.is_corner:
                d.append("L" + f(seg.c) + "L" + f(seg.end_point))
            else:
                d.append("C" + f(seg.c1) + " " + f(seg.c2) + " " + f(seg.end_point))
        out.append("".join(d) + "Z")
    return "".join(out)
