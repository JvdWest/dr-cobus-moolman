"""Generates docs/assets/leg.bin, the particle skeleton. Only rerun to change bone shapes (needs numpy).

Units are cm. Origin = knee centre, +x lateral, +y up, +z front.
Record: 3 x int16 position (cm*400), 3 x int8 normal, 1 x uint8 part id.
"""
from pathlib import Path
import numpy as np

rng = np.random.default_rng(7)
V = lambda *a: np.array(a, float)


def ell(p, c, r):
    q = p - V(*c)
    r = V(*r)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / r**2, axis=1) + 1e-9
    return k0 * (k0 - 1) / k1


def cap(p, a, b, ra, rb):
    a, b = V(*a), V(*b)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1) - (ra + (rb - ra) * t)


def join(k, *ds):
    d = ds[0]
    for e in ds[1:]:
        h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1)
        d = e + (d - e) * h - k * h * (1 - h)
    return d


def cut(d, e, k=0.4):
    return -join(k, -d, e)


def chain(p, pts, k=0.6):
    return join(k, *[cap(p, a[:3], b[:3], a[3], b[3]) for a, b in zip(pts, pts[1:])])


HEAD = (-0.6, 44.5, 0.8)


def femur(p):
    shaft = chain(p, [(4.0, 39, 0, 1.75), (3.5, 31, .7, 1.4), (2.3, 21, 1.1, 1.3), (1.1, 12, .6, 1.4), (.4, 7, .2, 1.9)])
    d = join(1.1, shaft,
             cap(p, HEAD, (3.7, 40, .1), 1.35, 1.75),
             ell(p, (5.0, 41.1, -.6), (1.5, 2.5, 1.9)),
             ell(p, (2.3, 36.3, -1.3), (1.0, 1.3, 1.0)))
    d = join(.35, d, ell(p, HEAD, (2.4, 2.4, 2.4)))
    d = join(1.5, d, ell(p, (0, 5.0, .2), (3.5, 3.0, 2.0)),
             ell(p, (-2.35, 2.4, -.9), (1.8, 2.5, 3.2)), ell(p, (2.35, 2.5, -.8), (1.8, 2.5, 3.2)))
    d = cut(d, cap(p, (0, .4, -4.5), (0, .4, .8), 1.25, .9), .6)
    return cut(d, cap(p, (0, 1.5, 3.6), (0, 5.5, 3.2), 1.0, .7), .6)


def tibia(p):
    top = np.maximum(ell(p, (0, -2.0, -.3), (3.9, 2.1, 2.7)), p[:, 1] + .75)
    d = join(1.3, top, chain(p, [(0, -3.4, 0, 2.3), (-.1, -8, .1, 1.55), (-.4, -20, 0, 1.15), (-.4, -31, 0, 1.2), (-.4, -35.4, 0, 1.8)]))
    d = join(.8, d, ell(p, (.3, -5.0, 1.8), (.9, 1.7, .8)), ell(p, (0, -.9, -.4), (.8, .55, .8)))
    return join(.6, np.maximum(d, -p[:, 1] - 36.4), ell(p, (-1.8, -36.6, 0), (.7, 1.5, 1.0)))


def fibula(p):
    return join(.7, ell(p, (3.5, -3.6, -1.5), (1.0, 1.2, 1.0)),
                chain(p, [(3.4, -4, -1.4, .75), (3.1, -14, -1.4, .5), (2.7, -26, -.9, .5), (2.0, -35, -.3, .7)]),
                ell(p, (2.0, -37.2, -.2), (.7, 1.8, .95)))


def patella(p):
    return join(.8, ell(p, (0, 3.9, 4.2), (2.05, 1.7, .95)), ell(p, (0, 2.6, 4.1), (1.0, 1.5, .75)))


def pelvis(p):
    # iliac wing: thin curved plate, flared outwards towards the crest
    q = p - V(-1.4, 54.0, -1.2)
    q[:, 0] -= .32 * q[:, 1] - .035 * q[:, 2] ** 2
    wing = ell(q, (0, 0, 0), (.75, 6.6, 7.2))
    d = join(1.8, wing, ell(p, (-1.9, 46.3, -.2), (2.7, 3.6, 3.7)))
    d = join(.9, d, chain(p, [(-3.4, 45, 2, 1.2), (-6.5, 44.6, 4.2, .85), (-9.0, 43.4, 5.0, 1.25)]),
             chain(p, [(-2.8, 43, -2.2, 1.5), (-3.6, 38.6, -2.8, 1.6)]),
             chain(p, [(-3.6, 38.2, -2.4, 1.2), (-6.4, 38.8, 1.2, .75), (-9.0, 42.6, 4.6, .95)]))
    return cut(d, cap(p, HEAD, (4, 42.5, 1.3), 2.75, 3.1), .25)


def menisci(p):
    def ring(cx):
        q = p - V(cx, -.35, -.6)
        q[:, 2] /= 1.25
        tube = np.hypot(np.hypot(q[:, 0], q[:, 2]) - 1.3, q[:, 1] * 1.3) - .3
        return np.maximum(tube, 1.0 - np.abs(p[:, 0]))  # open towards the middle: a C, not an O
    return np.minimum(ring(-1.95), ring(1.95))


def sample(f, n, lo, hi):
    out = []
    have = 0
    e = .02
    grad = lambda p: np.stack([f(p + e * a) - f(p - e * a) for a in np.eye(3)], 1) / (2 * e)
    while have < n:
        p = rng.uniform(lo, hi, (400_000, 3))
        p = p[np.abs(f(p)) < .15]
        for _ in range(5):
            g = grad(p)
            p = p - (f(p) / np.maximum((g * g).sum(1), .2))[:, None] * g
        p = p[np.abs(f(p)) < .02]
        out.append(p)
        have += len(p)
    p = np.concatenate(out)[:n]
    g = grad(p)
    return p, g / np.linalg.norm(g, axis=1, keepdims=True)


PARTS = [(femur, 8500, (-5, -2, -6), (8, 48, 5)), (tibia, 5200, (-5, -40, -5), (5, 1, 5)),
         (fibula, 1500, (0, -40, -4), (6, -1, 2)), (patella, 1500, (-3, 0, 2), (3, 7, 6)),
         (pelvis, 6200, (-12, 35, -11), (7, 63, 9)), (menisci, 1100, (-4, -1, -4), (4, 1, 3))]

rec = np.dtype([("p", "<i2", 3), ("n", "i1", 3), ("part", "u1")])
rows = []
for i, (f, n, lo, hi) in enumerate(PARTS):
    p, nrm = sample(f, n, lo, hi)
    r = np.zeros(n, rec)
    r["p"], r["n"], r["part"] = np.round(p * 400), np.round(nrm * 127), i
    rows.append(r)
a = np.concatenate(rows)
rng.shuffle(a)  # any prefix is an even sample, so phones can draw fewer points
assert rec.itemsize == 10 and np.abs(a["p"]).max() < 32767
out = Path(__file__).parent.parent / "docs/assets/leg.bin"
out.write_bytes(a.tobytes())
print(len(a), "points", out.stat().st_size, "bytes")
