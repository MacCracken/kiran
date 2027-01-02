#!/usr/bin/env python3
"""Holds the references (refs.py) against a second method (second.cpp) and against the known conflicts with 1.1.0
(docs/development/conflicts.md), each with the exact value as it is written there.

    scripts/oracle/cross.py              30 cases for each function
    scripts/oracle/cross.py 200          as many as one likes; below 30 the known conflicts with an hour of frames stay out
    scripts/oracle/cross.py 30 camera    only the functions whose names begin so

Two results are the same when they agree to 2^-400 of their size, and round to the same number of the format that kiran
stores. It builds second.cpp into build/ with g++, MPFR and GMP."""
import math, os, random, subprocess, sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exact import F32, F64, _exactly, _real, tan
from refs import REFS, kinds, results

ROOT = os.path.dirname(os.path.dirname(HERE))


def f(*a):
    return [F32.text(str(x)) for x in a]


def d(*a):
    return [F64.text(str(x)) for x in a]


# Latitudes and days of the year, few of them, as an exact day takes a third of a second.
LIGHT = (45, 79), (45, 364), (-33.875, 171), (60.25, 355), (66.5, 172), (23, 264)

WATER = d(2100, 4186, 2080), d(273.15, 334000, 373.15, 2260000)


def plain(t, c, m):
    """Something that neither melts nor boils."""
    return d(t, c, c, c, m, 0, 0, 0, 0) + [0]


def thing(n, water=True):
    """Something that is given heat n times: water, or what melts and boils elsewhere, or only one of them or neither. Its numbers are such
    that it is what it can be at its temperature, and that what it is given takes it through some of that."""
    m = near(Q(1, 10), 50, 1, F64)
    if water and random.random() < 0.4:
        c, points = WATER
        low, high, kind = 200, 450, 3
    else:
        c = near(100, 5000, 1, F64) * 3
        points = near(300, 1000) + near(10**4, 10**6) + near(1100, 3000) + near(10**5, 10**7)
        points = [F64.nearest(F32.value(b)) for b in points]
        kind = random.choice((3, 3, 1, 0))
        if kind < 3: points[2:] = d(0, 0)
        if kind < 1: points[:2] = d(0, 0)
        low, high = 100, 4000
    t = near(low, high, 1, F64)
    v, (melts, _, boils, _) = F64.value(t[0]), [F64.value(b) for b in points]
    phase = random.randrange(3) if not kind else (v > melts) + (kind == 3 and v > boils)
    much = F64.value(m[0]) * random.choice((10**4, 10**6, 5 * 10**6))
    return t + c + m + points + [phase] + near(-much, much, n, F64)


def time():
    """Some seconds: a frame, a while or a day."""
    return random.choice((near(0, Q(1, 10), 1, F64), near(0, 1000, 1, F64), near(0, 90000, 1, F64)))


# ── cases ────────────────────────────────────────────────────────────────────────────────────────────────────────────

def near(low, high, n=1, form=F32):
    """Random numbers of a format from low to high."""
    return [form.nearest(Q(low) + (Q(high) - Q(low)) * Q(random.getrandbits(60), 1 << 60)) for _ in range(n)]


def wild(n=1, form=F32, spread=None):
    """Random finite numbers of any size and sign, or only 2^±spread."""
    out = []
    while len(out) < n:
        b = random.getrandbits(form.width)
        if spread:
            half = (1 << (form.e - 1)) - 1
            b = b & ~form.infinity | random.randrange(half - spread, half + spread) << form.m
        if form.finite(b):
            out.append(b)
    return out


def frames(form=F32, n=None):
    """Frame times: steady ones, uneven ones, and now and then a long one or none."""
    n = n or random.randrange(1, 90)
    if random.random() < 0.5:
        return [form.nearest(Q(1, random.choice((24, 30, 60, 75, 120, 144, 240))))] * n
    return [form.nearest(random.choice((Q(random.randrange(1, 60000), 10**6), Q(random.randrange(1, 60000), 10**6), Q(0), Q(1, 4)))) for _ in range(n)]


def once():
    """A clip that plays once, at a speed that stays or changes, and now and then so that a tick ends right at one of its ends."""
    length = random.choice((f(0.5), f(1), f(0.1), near(Q(1, 100), 3)))
    speeds = random.choice((f(1), f(-1), near(Q(1, 2), 2), near(-2, 2, 40), f(1, 1, 1, -1, -2, 0)))
    a = length + random.choice((f(0), length, [F32.nearest(F32.value(length[0]) / random.randrange(2, 9))]))
    for k, dt in enumerate(random.choice((frames(), [F32.nearest(F32.value(length[0]) / random.randrange(1, 40))] * random.randrange(1, 45)))):
        a += [dt, speeds[k % len(speeds)]]
    return a


def rounds():
    """A clip that begins again and again, for a moment or for months, at a speed that stays or changes, also backwards."""
    length = random.choice((f(1), f("0.1"), f("1.2"), near(Q(1, 20), 9)))
    start = random.choice((f(0), near(0, 20), near(0, 700000), near(-700000, 0), near(0, 3 * 10**7), [F32.nearest(F32.value(length[0]) * random.randrange(1, 9000))]))
    speeds = random.choice((f(1), f(-1), near(Q(1, 2), 2), near(-2, 2, 40)))
    return length + start + [x for k, dt in enumerate(frames()) for x in (dt, speeds[k % len(speeds)])]


def systems():
    """Systems in one stage or in several, some with the same name, and rules that may go round in circles."""
    n = random.choice((random.randrange(1, 7), random.randrange(1, 7), random.randrange(7, 20), random.randrange(60, 80)))
    stages, names = random.choice((1, 1, 4)), random.choice((2, n + 1, 3 * n + 3))
    rules = random.randrange(n + 1)
    return [n] + [x for v in range(n) for x in (random.randrange(stages), random.choice((v, random.randrange(names))))] + [
        x for _ in range(rules) for x in (random.randrange(n), random.randrange(2), random.randrange(names))]


def turn():
    """A quaternion as a game has it: near length 1, and rounded."""
    q = [random.gauss(0, 1) for _ in range(4)]
    s = sum(x * x for x in q) ** 0.5
    return [F32.nearest(Q(x / s)) for x in q]


def turn_f64():
    """The same in f64s, as a body has it."""
    q = [random.gauss(0, 1) for _ in range(4)]
    s = sum(x * x for x in q) ** 0.5
    return [F64.nearest(Q(x / s)) for x in q]


def unit_vector():
    v = [random.gauss(0, 1) for _ in range(3)]
    s = sum(x * x for x in v) ** 0.5
    return [F32.nearest(Q(x / s)) for x in v]


def unit_quat():
    v = [random.gauss(0, 1) for _ in range(4)]
    s = sum(x * x for x in v) ** 0.5
    return [F32.nearest(Q(x / s)) for x in v]


def sides():
    """Somebody who listens and a sound around them: near, far, almost straight to one side, or exactly."""
    ears, right = near(-20, 20, 3), random.choice((unit_vector(), near(-9, 9, 3), f(1, 0, 0)))
    away = random.choice((near(-30, 30, 3), near(-1, 1, 3), [F32.nearest(F32.value(x) * random.randrange(-20, 21)) for x in right]))
    at = [F32.nearest(F32.value(x) + F32.value(y) + Q(random.choice((0, 0, 1, -3)), 1 << random.randrange(4, 30))) for x, y in zip(ears, away)]
    if random.random() < 0.3:
        ears, at = f(0, 0, 0), away                      # exact: nothing was rounded in between
    return ears + right + at + random.choice((f(50), near(1, 100)))


def pose():
    return near(Q(1, 4), 4, 3) + turn() + near(-50, 50, 3)


def chain():
    """Poses that hang on each other; now and then each is undone by the next one, but for what rounding leaves, or all are
    quarter turns, so that parts cancel out."""
    way = random.random()
    if way < 0.5:
        return [x for _ in range(random.randrange(1, 9)) for x in pose()]
    out = []
    for _ in range(random.randrange(1, 5)):
        if way < 0.75:                               # there and back
            x, y, z, w = q = [float(F32.value(b)) for b in turn()]
            p = [random.choice((1.5, -7.25, 100.125, 0.1)) for _ in range(3)]
            n = x * x + y * y + z * z + w * w
            t = [2 * (y * p[2] - z * p[1]), 2 * (z * p[0] - x * p[2]), 2 * (x * p[1] - y * p[0])]
            back = [-(p[0] - w * t[0] + y * t[2] - z * t[1]) / n, -(p[1] - w * t[1] + z * t[0] - x * t[2]) / n, -(p[2] - w * t[2] + x * t[1] - y * t[0]) / n]
            out += f(1, 1, 1, *q, *p) + f(1, 1, 1, -x, -y, -z, w, *back)
        else:
            axis = random.randrange(3)
            half = [0, 0, 0]
            half[axis] = random.choice((1, -1)) * 0.70710677
            out += f(*[random.choice((1, 2, -1)) for _ in range(3)], *half, 0.70710677, *[random.choice((0, 1, -1, 3)) for _ in range(3)])
    return out


def camera():
    up = random.choice((f(0, 1, 0), f(0, 1, 0), near(-1, 1, 3), f(0, 0, 0), f(0, 0, 1)))
    where = near(-100, 100, 3)
    kind = random.random()
    target = where if kind < 0.1 else where[:2] + near(-100, 100) if kind < 0.2 else near(-100, 100, 3)
    return where + target + up


def lens():
    return near(Q(1, 10), 3) + near(Q(1, 2), 3) + near(Q(1, 100), 1) + near(10, 5000)


def sight():
    """A camera, its lens, and the size of its picture."""
    return camera() + lens() + random.choice((f(1280, 720), f(100, 100), near(1, 4000, 2)))


def before(c, spread=1.0):
    """A place before a camera, more or less: mostly what it sees."""
    p, (ahead, side, above), rest = camera_axes(c)
    deep = random.choice((rest[2] * random.uniform(0.5, 3), random.uniform(0, 200), rest[3] * random.uniform(0.9, 1.1)))
    high = math.tan(rest[0] / 2) * deep * spread
    x, y = random.uniform(-1.2, 1.2) * high * rest[1], random.uniform(-1.2, 1.2) * high
    return [F32.nearest(Q(a + b * deep + e * x + g * y)) for a, b, e, g in zip(p, ahead, side, above)]


def pixel(c):
    """One of a picture, often the very middle, or a little beside the picture."""
    w, h = [F32.value(b) for b in c[13:15]]
    if random.random() < 0.15:
        return [F32.nearest(w / 2), F32.nearest(h / 2)]
    return [F32.nearest(w * Q(random.uniform(-0.1, 1.1))), F32.nearest(h * Q(random.uniform(-0.1, 1.1)))]


def clicked():
    """A ball, and a pixel on it or near it."""
    c = sight()
    at, radius = before(c), near(Q(1, 100), 5)
    x, y, w = [], [], [float(F32.value(b)) for b in c]
    p, (ahead, side, above), rest = camera_axes(c)
    q = [float(F32.value(b)) - e for b, e in zip(at, p)]
    deep, right, up = [sum(a * b for a, b in zip(q, d)) for d in (ahead, side, above)]
    if abs(deep) < 1e-6 or random.random() < 0.2:
        return c + pixel(c) + at + radius
    high = math.tan(rest[0] / 2) * abs(deep)
    off = [random.uniform(-1.5, 1.5) * float(F32.value(radius[0])) for _ in range(2)]
    return c + [F32.nearest(Q(((right + off[0]) / (high * rest[1]) + 1) * w[13] / 2)), F32.nearest(Q((1 - (up + off[1]) / high) * w[14] / 2))] + at + radius


def box():
    c, h = near(-30, 30, 3), near(0, 5, 3)
    pairs = [sorted((F32.value(a) - F32.value(b), F32.value(a) + F32.value(b))) for a, b in zip(c, h)]
    return [F32.nearest(p[0]) for p in pairs] + [F32.nearest(p[1]) for p in pairs]


def camera_axes(c):
    """What a camera looks along, and to its right and up, as Python's own floats: near enough to find an edge."""
    v = [float(F32.value(b)) for b in c]
    p, d, u = v[:3], [b - a for a, b in zip(v[:3], v[3:6])], v[6:9]
    if not any(d):
        d = [0.0, 0.0, -1.0]
    side = across(d, u)
    if not any(side):
        side = across(d, [1.0, 0.0, 0.0] if abs(d[0]) < abs(d[1]) + abs(d[2]) else [0.0, 1.0, 0.0])
    above = across(side, d)
    return p, [[x / math.hypot(*w) for x in w] for w in (d, side, above)], v[9:]


def across(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def planes_of(c):
    """The six planes of a camera's view, (x, y, z, w): a point is before one when x·px + y·py + z·pz + w >= 0."""
    p, (ahead, right, above), (fov, aspect, close, far) = camera_axes(c)
    h = 1 / math.tan(fov / 2)
    out = [([g * a + b for a, b in zip(side, ahead)], 0.0) for side, g in ((right, h / aspect), (right, -h / aspect), (above, h), (above, -h))]
    out += [(ahead, -close), ([-a for a in ahead], far)]
    return [n + [w - sum(a * b for a, b in zip(n, p))] for n, w in out]


def planes(m):
    """Those of a matrix by columns."""
    v = [float(F32.value(b)) for b in m]
    rows = [v[r::4] for r in range(4)]
    return [[a + s * b for a, b in zip(rows[3], rows[r])] for r in (0, 1) for s in (1, -1)] + [rows[2], [a - b for a, b in zip(rows[3], rows[2])]]


def at_the_edge(sides):
    """A box beyond one plane but for its corner, which is as near to the plane as f32s can be, before or behind it."""
    n = random.choice(sides)
    far, near_corner = [random.uniform(-30, 30) for _ in range(3)], []
    k = max(range(3), key=lambda i: abs(n[i]))
    if n[k] == 0:
        return box()
    far[k] = -(sum(n[i] * far[i] for i in range(3) if i != k) + n[3]) / n[k]
    corner = [F32.nearest(Q(x)) if abs(x) < 1e30 else 0 for x in far]
    corner[k] = corner[k] + random.randrange(-2, 3) if corner[k] & ~F32.sign > 2 else corner[k]
    other = [F32.nearest(F32.value(b) - Q(random.uniform(0.01, 5)) * (1 if a > 0 else -1)) for a, b in zip(n, corner)]
    pairs = [(b, a) if x > 0 else (a, b) for a, b, x in zip(corner, other, n)]
    return [a for a, _ in pairs] + [b for _, b in pairs]


def hair_of_matrix():
    """A matrix and a box that lies beyond one of its planes but for a hair's breadth, or for not even that: less than an f64 can
    tell from none beside the 1 that it is taken from."""
    k, tiny = random.randrange(6), random.choice((1, -1)) * Q(1, 1 << random.randrange(49, 100))
    m = [Q(int(i % 5 == 0)) for i in range(16)]
    low, high = [Q(0)] * 3, [Q(1, 2)] * 3
    if k < 4:                                        # x or y is beyond -1 or 1, and moved
        low[k // 2], high[k // 2] = (Q(1), Q(2)) if k % 2 else (Q(-2), Q(-1))
        m[12 + k // 2] = tiny
    elif k == 4:                                     # z - 1 with a little of x
        m[14], m[2], high[2] = Q(-1), tiny, Q(1)
    else:
        m[14], low[2], high[2] = tiny, Q(1), Q(2)
    return [F32.nearest(x) for x in m + low + high]


def hair_of_camera():
    """The same for a camera that looks along -z. It stands beside 0 by so little that the edge goes past the box's corner. Of some
    lenses the one that leaves the least between them."""
    k, best = random.randrange(6), None
    eye, low, high = [Q(0)] * 3, [Q(-1, 8), Q(-1, 8), Q(-8)], [Q(1, 8), Q(1, 8), Q(-7)]
    for _ in range(24 if k < 4 else 1):
        fov, aspect = (F32.value(b) for b in near(Q(1, 2), 2, 2))
        edge = Q((8 * (aspect if k < 2 else 1) * tan(fov / 2)).bounds(200)[0], 1 << 200)
        corner = F32.value(F32.nearest(edge))
        beside = F32.value(F32.nearest(corner - edge))
        if best is None or abs(corner - beside - edge) < best[0]:
            best = abs(corner - beside - edge), fov, aspect, corner, beside
    _, fov, aspect, corner, beside = best
    if k < 4:
        side = 1 if k % 2 else -1
        eye[k // 2] = side * beside
        low[k // 2], high[k // 2] = (corner, corner + 1) if k % 2 else (-corner - 1, -corner)
    else:
        eye[2] = random.choice((1, -1)) * Q(1, 1 << random.randrange(46, 90))
        low[2], high[2] = (Q(-1), Q(-1, 2)) if k == 4 else (Q(-20), Q(-16))
    return [F32.nearest(x) for x in eye + eye[:2] + [Q(-7), Q(0), Q(1), Q(0), fov, aspect, Q(1), Q(16)] + low + high]


def quarters():
    """An angle that is nearly so many quarters of a circle, where nothing is left of the sine or the cosine."""
    return [F64.nearest(F64.value(F64.nearest(Q(random.randrange(-2000, 2000)) * Q(math.pi) / 2)) + random.choice((Q(0), Q(1, 1 << 40))))]


def cancelled():
    """Numbers of which next to nothing is left, or nothing: c·√(d² + e²) is about -a·b."""
    if random.random() < 0.4:
        x, y, z = random.choice(((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (0, 1, 1)))
        s = Q(2) ** random.randrange(-40, 40)
        c = random.choice(near(-9, 9))
        return [c ^ F32.sign, F32.nearest(z * s), c, F32.nearest(x * s), F32.nearest(y * s)]
    a, c, x, y = (F32.value(b) for b in near(1, 9, 4))
    return [F32.nearest(-c * Q(math.hypot(x, y)) / a), F32.nearest(a), F32.nearest(c), F32.nearest(x), F32.nearest(y)]


def volumes():
    """Products of three f32s that are added or taken away: of any size, or powers of 2 and their neighbours, whose sums are long
    rows of ones and zeros. Now and then all are taken away again, in another order, but for the last bit of one."""
    form = random.choice((lambda: near(-9, 9)[0], lambda: wild()[0], lambda: random.randrange(1, 255) << 23 | random.choice((0, 0, 1, (1 << 23) - 1)) | random.getrandbits(1) << 31))
    out = [[random.choice(f(0, 1)), form(), form(), form()] for _ in range(random.randrange(1, 12))]
    if random.random() < 0.5:
        back = [[a ^ F32.text("1")] + random.sample(b, 3) for a, *b in random.sample(out, len(out))]
        if random.random() < 0.5:
            back[0][1] ^= 1
        out += back
    return [b if F32.finite(b) else 0 for t in out for b in t]


def flights():
    """Frames of a flight. Now and then it goes there and back again, by the same way."""
    out = [near(-9, 9) + near(Q(-3, 2), Q(3, 2)) + near(-1, 1, 3) + near(0, Q(1, 10)) for _ in range(random.randrange(1, 12))]
    if random.random() < 0.4:
        out += [t[:2] + [b ^ F32.sign for b in t[2:5]] + t[5:] for t in random.sample(out, len(out))]
    return [x for t in out for x in t]


def room():
    """A box that is turned and rounded, or a tetrahedron, as triangles that are wound the same way round."""
    if random.random() < 0.3:
        p = [near(-9, 9, 3) for _ in range(4)]
        faces = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
        return near(Q(1, 100), 1) + [x for face in faces for k in face for x in p[k]]
    a = random.random() * 6.3
    return near(Q(1, 100), 1) + turned(math.cos(a), math.sin(a), *(Q(random.randrange(20, 300), 10) for _ in range(3)))


def turned(c, s, length, width, height):
    p = [[F32.nearest(Q(x)) for x in (c * float(x) - s * float(y), s * float(x) + c * float(y), z)] for z in (Q(0), height) for y in (Q(0), width) for x in (Q(0), length)]
    sides = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6))
    return [x for a, b, c, d in sides for k in (a, b, c, a, c, d) for x in p[k]]


def decimal():
    """A number as people write one, or with far more digits than it needs, or right beside the middle of two f32."""
    kind = random.random()
    if kind < 0.4:
        return [f"{random.uniform(-100, 100):.{random.randrange(8)}f}"]
    if kind < 0.7:
        return [f"{random.randrange(-10**18, 10**18)}.{random.randrange(10**40):040}e{random.randrange(-60, 20)}"]
    b = random.randrange(1 << 30, 5 << 28)
    middle = (F32.value(b) + F32.value(b + 1)) / 2
    digits = f"{middle.numerator * 10**80 // middle.denominator:081}"
    return [(digits[:-80] or "0") + "." + digits[-80:].rstrip("0") + "0" * 9 + random.choice(("", "1"))]


def bins():
    n = random.choice((3, 256))
    raw = [random.randrange(1, 1000) for _ in range(n)]
    return [F64.nearest(Q(x, sum(raw))) for x in raw]


def heap(n, form=F32):
    """Numbers to add up: of any size, or like times, and now and then the opposite of the one before."""
    a = wild(n, form) if random.random() < 0.5 else wild(n, form, 24)
    for i in range(1, n):
        if random.random() < 0.1:
            a[i] = a[i - 1] ^ form.sign
    return a


def three(size=200):
    """A triple-double: each part at most half an ulp of the one before."""
    x = F64.value(wild(1, F64, size)[0])
    out = [x]
    for _ in range(2):
        x = x * Q(random.randrange(-(1 << 52), 1 << 52), 1 << 105)
        x = F64.value(F64.nearest(x))
        out.append(x)
    return [F64.nearest(y) for y in out]


def halfway():
    """Right on the middle of two f32s or f64s, or the least bit beside it."""
    form = random.choice((F32, F64))
    b = wild(1, form, 60)[0]
    x = (form.value(b) + form.value(b + 1)) / 2
    h = F64.nearest(x)
    m = x - F64.value(h)
    return [h, F64.nearest(m), F64.nearest(random.choice((Q(0), Q(1), Q(-1))) * abs(x) / (1 << 120))]


def near_opposite(a):
    """The opposite of a triple-double but for what is left after losing up to 100 bits."""
    x = -sum(F64.value(b) for b in a) * (1 + Q(random.randrange(-9, 10), 1 << random.randrange(4, 100)))
    out = []
    for _ in range(3):
        out.append(F64.nearest(x))
        x -= F64.value(out[-1])
    return out


def axis_turn():
    """An axis and degrees: as somebody writes them, or as a program works them out, or of any size."""
    how = random.random()
    if how < 0.5:
        a = random.choice(([0, 0, 1], [0, 1, 0], [-1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 2, 3], [-0.5, 0, 0.25]))
        return d(*a) + d(random.choice((random.randrange(-24, 49) * 15, random.randrange(-3600, 3600) / 10)))
    if how < 0.8:
        return near(-1, 1, 3, F64) + near(-360, 720, 1, F64)
    return wild(3, F64, 200) + random.choice((wild(1, F64, 60), wild(1, F64), near(-1, 1, 1, F64)))


def scene_body():
    """A body as a scene has it, and what it hangs on: upright, mirrored, tipped out of the picture, or anyhow."""
    size = random.choice((f(1, 1, 1), f(2, 2, 2), f(2, 3, 0.5), f(-1, 1, 1), f(1, -2, 1), near(-4, 4, 3)))
    own = near(-50, 50, 3, F64) + random.choice((d(0, 0, 0, 0), d(0, 0, 1) + d(random.randrange(-24, 49) * 15), d(0, 1, 0, 180), d(1, 0, 0) + d(random.choice((90, 180, 37))), axis_turn())) + size
    around_z = lambda: (lambda a: [F32.nearest(Q(x)) for x in (0.0, 0.0, math.sin(a), math.cos(a))])(random.randrange(-12, 12) * math.pi / 12)
    for _ in range(random.randrange(4)):
        way = random.random()
        k = random.choice((0.5, 2, 3, -1))
        own += random.choice((f(1, 1, 1), f(k, k, k), near(Q(1, 4), 4, 3))) + (turn() if way < 0.3 else around_z() if way < 0.8 else f(0, 1, 0, 0)) + near(-50, 50, 3)
    return own


def shown(flat):
    """A body before a step and after it, a part of the way, and for one in 2D how its entity was turned; and what it hangs on."""
    def place():
        if flat:
            return near(-50, 50, 3, F64) + random.choice((near(-4, 4, 1, F64), near(-4, 4, 1, F64), d(0), near(-900, 900, 1, F64)))
        return near(-50, 50, 3, F64) + random.choice((turn_f64(), d(0, 0, 0, 1)))
    before = place()
    how = random.random()
    after = before if how < 0.2 else place() if how < 0.4 else [F64.nearest(F64.value(b) + Q(random.randrange(-999, 999), 7000)) for b in before]
    part = d(random.choice((0, 1, 0.5, 0.25, 0.1))) if random.random() < 0.4 else near(0, 1, 1, F64)
    own = random.choice((f(0, 0, 0, 1), f(0, 0, 0, 1), f(0, 1, 0, 0), f(1, 0, 0, 1), turn())) if flat else []
    return before + after + part + own + scene_body()[10:]


def trail():
    """A camera behind somebody: how it follows, and then some steps in which they go somewhere, turn, or are put elsewhere."""
    far, high = near(Q(1, 2), 9), random.choice((near(-4, 9), f(0), f(2.5)))
    lags = [random.choice((f(0), f(0.15), near(Q(1, 50), 2)))[0], random.choice((f(-1), f(0), near(Q(1, 50), 2)))[0], random.choice((f(0), f(0.3), near(Q(1, 50), 2)))[0]]
    size = math.hypot(F32.value(far[0]), F32.value(high[0]))
    limit = random.choice((f(0), f(0), near(Q(size) + Q(1, 100), Q(size) + 3), f(1)))
    part = d(random.choice((0, 1, 0.5, 0.25))) if random.random() < 0.5 else near(0, 1, 1, F64)
    at, angle, steps = [random.uniform(-50, 50) for _ in range(3)], random.uniform(-3, 3), []
    for _ in range(random.randrange(1, 5)):
        steps += [F32.nearest(Q(x)) for x in at] + random.choice(([F32.nearest(Q(x)) for x in (0.0, math.sin(angle / 2), 0.0, math.cos(angle / 2))], f(0, 0, 0, 1), turn()))
        jump = random.choice((0.1, 5))
        at, angle = [x + random.uniform(-jump, jump) for x in at], angle + random.uniform(-1, 1)
    return far + high + lags + limit + part + steps


def drives():
    """Nine drives and how much each counts: as an animal has them, or so that some pull alike, or are just at 0.2."""
    level = [random.choice((near(0, 1), f(0.2), f("0.19999999"), f(0), f(1), f(0.5)))[0] for _ in range(9)]
    weight = random.choice((f(1.5, 1.8, 2, 0.7, 0.8, 1, 0.5, 1, 1), near(0, 2, 9), f(*[random.choice((0, 0.5, 1, 2)) for _ in range(9)])))
    return level + weight + [random.randrange(-1, 9)]


CASES = {
    "sum.f32": lambda: heap(random.randrange(1, 200)),
    "sum.products": lambda: heap(2 * random.randrange(1, 100)),
    "sum.f64": lambda: heap(random.randrange(1, 100), F64),
    "sum.f64_times": lambda: [random.choice((1, 10, 60, 144, 60000, 2**31 - 1, random.randrange(2**31)))] + heap(random.randrange(1, 100), F64),
    "sum.reaches": lambda: (lambda a: [F32.nearest(sum(F32.value(b) for b in a)), F64.nearest(sum(F32.value(b) for b in a))] + a)(near(-10, 10, random.randrange(1, 60))),
    "wide.sum": lambda: (lambda a: a + (three() if random.random() < 0.5 else near_opposite(a)))(three()),
    "wide.difference": lambda: (lambda a: a + (three() if random.random() < 0.5 else [b ^ F64.sign for b in near_opposite(a)]))(three()),
    "wide.product": lambda: three() + three(),
    "wide.quotient": lambda: three() + three(),
    "wide.root": lambda: [b & ~F64.sign if i == 0 else b for i, b in enumerate(three())],
    "wide.exact": lambda: wild(2, F64, 200),
    "wide.rounded": lambda: random.choice((three(), three(20), three(20), wild(3, F64, 140), halfway())),
    "wide.sincos": lambda: random.choice((near(-9, 9, 1, F64), [F64.nearest(F32.value(b)) for b in near(-9, 9)], wild(1, F64, 60), quarters())),
    "wide.decay": lambda: [b & ~F64.sign for b in random.choice((near(0, 3, 1, F64), near(0, Q(1, 5), 1, F64), wild(1, F64, 9), near(0, Q(1, 1 << random.randrange(1, 200)), 1, F64)))],
    "exact.sum": lambda: volumes(),
    "exact.root_sum": lambda: random.choice((near(-9, 9, 5), wild(5), cancelled())),
    "camera.default": lambda: [],
    "camera.view_matrix": camera,
    "camera.projection_matrix": lens,
    "camera.view_projection": lambda: camera() + lens(),
    "ortho.projection_matrix": lambda: near(-100, 0) + near(1, 2000) + near(1, 2000) + near(-100, 0) + near(-10, 0) + near(1, 100),
    "aabb.from_center": lambda: random.choice((near(-100, 100, 6), wild(6))),
    "aabb.center": lambda: random.choice((near(-100, 100, 6), wild(6))),
    "aabb.is_visible": lambda: hair_of_matrix() if random.random() < 0.3 else (lambda m: m + (box() if random.random() < 0.5 else at_the_edge(planes(m))))(near(-3, 3, 16)),
    "aabb.is_visible_from": lambda: hair_of_camera() if random.random() < 0.3 else (lambda c: c + (box() if random.random() < 0.4 else at_the_edge(planes_of(c))))(camera() + lens()),
    "orbit.rotate": lambda: near(-3, 3) + near(-1, 1) + f(-1.4, 1.4) + near(Q(-1, 2), Q(1, 2), 2 * random.randrange(1, 60)),
    "orbit.zoom": lambda: near(1, 100) + f(1, 100) + near(-9, 9, random.randrange(1, 60)),
    "orbit.apply": lambda: near(1, 100) + near(-9, 9, 2) + near(-50, 50, 3),
    "fly.rotate": lambda: near(-3, 3) + near(-1, 1) + near(Q(-1, 2), Q(1, 2), 2 * random.randrange(1, 60)),
    "fly.directions": lambda: near(-9, 9) + near(Q(-3, 2), Q(3, 2)),
    "fly.fly": lambda: near(1, 20) + near(-9, 9) + near(Q(-3, 2), Q(3, 2)) + near(-50, 50, 3) + near(-1, 1, 3) + near(0, Q(1, 10)) + [random.randrange(1, 50)],
    "fly.flights": lambda: near(1, 20) + near(-50, 50, 3) + flights(),
    "follow.path": lambda: near(0, 20) + near(-9, 9, 3) + near(-50, 50, 3) + [x for _ in range(random.randrange(1, 12)) for x in near(-50, 50, 3) + near(Q(-1, 100), Q(1, 4))],
    "follow.follow": lambda: near(0, 20) + near(-9, 9, 3) + near(-50, 50, 6) + near(Q(-1, 100), Q(1, 4)) + [random.randrange(1, 9)],
    "transform.matrix": pose,
    "transform.propagate": chain,
    "model.place": lambda: random.choice((near(-3, 3, 32), near(-1, 1, 16) + f(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1), wild(32, spread=20))),
    "figure.between": lambda: random.choice((near(-9, 9, 2) + near(0, 1), (lambda a: a + [a[0] ^ F32.sign])(near(-9, 9)) + near(Q(49, 100), Q(51, 100)))),
    "nav.step": lambda: near(-20, 20, 4) + random.choice((f(0.5), near(0, 3))) + near(1, 10) + [random.randrange(2)],
    "npc.stimulate": lambda: near(-1, 1) + near(Q(-1, 2), Q(1, 2), random.randrange(1, 30)),
    "npc.decay": lambda: near(-1, 1) + near(0, Q(1, 20)) + [random.randrange(1, 600)],
    "npc.intensity": lambda: near(-1, 1, 6),
    "nav.reached": lambda: near(-2, 2, 4) + near(0, 3),
    "scene.number_f32": decimal,
    "scene.number_f64": decimal,
    "scene.saved": lambda: random.choice((near(-100, 100), wild())),
    "turn.set": axis_turn,
    "turn.saved": axis_turn,
    "input.mouse_delta": lambda: near(0, 1920, random.randrange(1, 12), F64),
    "input.scroll_delta": lambda: random.choice((near(-3, 3, random.randrange(1, 12), F64), [random.choice(d(0.1, -0.1, 1.2)) for _ in range(9)])),
    "world.order": systems,
    "clock.steps": lambda: random.choice((d(0.1), d(0.02), [F64.nearest(Q(1, 60))], [F64.nearest(Q(1, 144))])) + frames(F64),
    "follow.trail": trail,
    "sight.point": lambda: (lambda c: c + (before(c) if random.random() < 0.8 else near(-100, 100, 3)))(sight()),
    "sight.line": lambda: (lambda c: c + before(c) + (before(c) if random.random() < 0.5 else near(-100, 100, 3)))(sight()),
    "sight.ray": lambda: (lambda c: c + pixel(c))(sight()),
    "sight.hit": clicked,
    "sight.sees": lambda: (lambda c: c + before(c, 1.3) + near(0, 20))(sight()),
    "clock.part": lambda: random.choice((d(0.1), d(0.02), [F64.nearest(Q(1, 60))], [F64.nearest(Q(1, 144))], near(Q(1, 1000), 2, 1, F64))) + frames(F64),
    "clock.part_at_rate": lambda: random.choice(([60, 1], [10, 1], [144, 1], [60000, 1001], [random.randrange(1, 2**31), random.randrange(1, 2**31)])) + frames(F64),
    "clock.pending": lambda: random.choice((d(0.1), [F64.nearest(Q(1, 60))], near(Q(1, 1000), 2, 1, F64))) + frames(F64) if random.random() < 0.6 else [b & ~F64.sign | 1 for b in random.choice((wild(1, F64), wild(1, F64, 40)))] + random.choice((wild(5, F64), wild(5, F64, 40))),
    "clock.pending_at_rate": lambda: random.choice(([60, 1], [60000, 1001], [2**31 - 1, 1], [1, 2**31 - 1], [random.randrange(1, 2**31), random.randrange(1, 2**31)])) + random.choice((frames(F64), wild(5, F64, 40))),
    "clock.steps_at_rate": lambda: random.choice(([60, 1], [10, 1], [30, 1], [144, 1], [60000, 1001])) + frames(F64),
    "anim.tick": lambda: random.choice((f(0), f(0.25), f(1), f(-1), near(0, 2))) + random.choice((near(Q(1, 2), 2, 2), near(-2, 2, 2), wild(2, spread=60))) + frames(),
    "anim.once": lambda: once(),
    "anim.around": lambda: rounds(),
    "sound.step_fade": lambda: near(0, 1) + near(0, 1) + [random.randrange(2)] + [x for t in frames() for x in (t, random.choice((F32.text("1"), F32.text("0.3"), F32.text("2"), F32.text("0") if random.random() < 0.02 else F32.text("1.5"))))],
    "sound.spatial_gain": lambda: random.choice((near(0, 120) + f(100), wild(2))),
    "sound.spatial_pan": lambda: random.choice((near(-60, 60) + f(50), wild(2))),
    "sound.sides": lambda: sides(),
    "sound.effective": lambda: near(0, 1, 2),
    "acoustics.speed_of_sound": lambda: near(-60, 60),
    "acoustics.doppler": lambda: near(20, 20000) + near(-100, 100, 2) + near(-40, 50),
    "acoustics.distance_attenuation": lambda: near(0, 10) + random.choice((near(Q(1, 100), 500), f(0), wild(1, spread=40))),
    "acoustics.rt60": lambda: near(1, 5000) + near(Q(1, 2), 500),
    "acoustics.room": room,
    "sound.position": lambda: [random.randrange(10**6), random.choice((44100, 48000, 22050, 96000))],
    "acoustics.directivity": lambda: [random.randrange(5)] + unit_vector() + random.choice((unit_vector(), f(0, 0, -1))),
    "acoustics.wall": lambda: near(20, 16000) + random.choice((f(10, 2500, 0.014), f(20, 2500, 0.02), f(350, 130, 0.01), f(15, 2000, 0.02), near(1, 400) + near(50, 5000) + near(0, Q(1, 5)))),
    "acoustics.portal": lambda: near(-20, 20, 6) + unit_vector() + near(Q(1, 2), 4, 2) + near(-20, 20, 3) + near(-20, 40),
    "acoustics.delays": lambda: random.choice((near(2, 60, 3), [F32.nearest(Q(random.randrange(4, 120), 2)) for _ in range(3)])) + [random.choice((44100, 48000))],
    "acoustics.absorption": lambda: near(50, 16000) + near(0, 100) + near(-20, 50),
    "net.interpolate": lambda: random.choice((near(-100, 100, 6), wild(6))) + random.choice((near(0, Q(1, 10), random.randrange(1, 20)), f(0.5), f(1), f(-1, 0.25), f(5))),
    "turn.further": lambda: random.choice((lambda: unit_quat() + unit_quat(), lambda: near(-3, 3, 8), lambda: wild(8, spread=60)))(),
    "net.turn": lambda: random.choice((lambda a: a + [F32.nearest(F32.value(b) + Q(random.randrange(-99, 100), 1000)) for b in a], lambda a: a + unit_quat(), lambda a: wild(8)))(unit_quat()) + random.choice((near(0, Q(1, 10), random.randrange(1, 20)), f(0.5), f(0.8), f(5))),
    "net.contains": lambda: near(-2, 2, 3) + near(0, 3) + near(-2, 2, 3) if random.random() < 0.7 else wild(7),
    "net.check_prediction": lambda: near(-2, 2, 6) + near(0, 3) if random.random() < 0.7 else wild(7),
    "net.clock_sync": lambda: d(1.7e12) + [x for k in range(random.randrange(1, 30)) for x in [F64.nearest(Q(17 * 10**11 + 1000 * k) + Q(random.randrange(10**6), 1000) + t) for t in (0, 480 + random.randrange(40), random.randrange(-3, 90))]],
    "grading.exposure": lambda: random.choice((near(-5, 5), f(random.randrange(-5, 6)), f("1e-8"))) + [random.randrange(256)],
    "histogram.average": bins,
    "simd.sum": lambda: random.choice((near(-9, 9, 40), wild(40, spread=60), wild(9))),
    "simd.each": lambda: near(-3, 3) + near(-1000, 1000, random.choice((1, 3, 63, 64, 65, 130))) if random.random() < 0.6 else wild(random.randrange(2, 9)),
    "simd.dot": lambda: random.choice((near(-9, 9, 40), wild(40, spread=60), wild(8))),
    "profiler.average_fps": lambda: [random.randrange(10**6, 4 * 10**7) for _ in range(random.randrange(1, 130))],
    "profiler.default_limit": lambda: [],
    "profiler.slow": lambda: (lambda t: [F64.nearest(Q(t + random.choice((0, 0, 1, -1)), 10**6))] + [t + random.randrange(-2, 3) for _ in range(9)])(random.randrange(10**4, 10**8)),
    "profiler.overlay": lambda: random.choice(([random.randrange(10**6, 4 * 10**7) for _ in range(random.randrange(1, 130))], [16666667] * random.randrange(1, 9), [5000 * random.randrange(1, 9999)], [random.randrange(2000) for _ in range(random.randrange(1, 9))])),
    "profiler.system_average": lambda: [random.randrange(10**3, 10**7) for _ in range(random.randrange(1, 90))],
    "profiler.slow_percentage": lambda: (lambda n: [random.randrange(n + 1), n])(random.randrange(1, 10**6)),
    "profiler.system_text": lambda: random.choice(([random.randrange(10**8)], [1000 * random.randrange(10**5) + 500])),
    "profiler.slow_text": lambda: (lambda n: [random.randrange(n + 1), n])(random.choice((random.randrange(1, 10**6), 2000, 400, 16000))),
    "fluid.emit": lambda: random.choice((f(1), f(3), f(100), near(0, 5000))) + [random.choice((1, 20, 1000))] + frames(),
    "fluid.buoyancy": lambda: near(0, 10) + near(1, 2000, 1, F64) + near(-20, 20, 3, F64) + near(-1, 2) if random.random() < 0.7 else wild(1) + wild(4, F64) + near(0, 1),
    "thermal.apply_heat": lambda: near(200, 400, 1, F64) + near(100, 5000, 1, F64) + near(Q(1, 10), 50, 1, F64) + near(-90000, 90000, random.randrange(1, 60), F64),
    "heat.given": lambda: thing(random.randrange(1, 12)),
    "heat.air": lambda: thing(0) + near(1, 3000, 1, F64) + time() + near(Q(1, 100), 20, 1, F64) + random.choice((near(0, 1000, 1, F64), d(0), d(10))) + random.choice((near(0, 1, 1, F64), d(0), d(1))),
    "heat.touch": lambda: time() + [x for _ in range(2) for x in thing(0, False) + near(Q(1, 100), 20, 1, F64) + near(Q(1, 100), 2000, 1, F64)],
    "heat.cube": lambda: near(Q(1, 1000), 10**5, 1, F64) + near(1, 20000, 1, F64),
    "heat.kelvin": lambda: random.choice((near(-300, 3000), near(-274, -272), wild())),
    "heat.celsius": lambda: random.choice((near(0, 3000, 1, F64), near(273, 274, 1, F64), wild(1, F64))),
    "npc.fade": lambda: near(-1, 1) + random.choice((near(1, 600, 1, F64), d(300), d(0))) + near(0, random.choice((Q(1, 30), 5, 300)), random.randrange(1, 40), F64),
    "mind.decision_time": lambda: [random.choice((random.randrange(1, 9), random.randrange(1, 1000), 1 << random.randrange(63), random.randrange(1, 1 << 63)))] + random.choice((near(-1, 1, 1, F64), d(0.155), wild(1, F64), wild(1, F64, 1000))),
    "mind.movement_time": lambda: random.choice((near(Q(1, 100), 10, 2, F64), (lambda w: [F64.nearest(F64.value(w) / 2 * (1 + Q(random.randrange(-99, 99), 1 << random.randrange(8, 54)))), w])(near(Q(1, 100), 10, 1, F64)[0]), [b & ~F64.sign for b in wild(2, F64, 1000)])),
    "mind.retention": lambda: random.choice((near(0, 500, 1, F64) + near(1, 300, 1, F64), near(0, 750, 1, F64) + near(1, Q(11, 10), 1, F64), [b & ~F64.sign for b in wild(2, F64, 1000)])),
    "drive.need": lambda: random.choice((near(0, 1), f(0), f(1))) + random.choice((near(1, 48), f(8), f(0))) + [random.choice((1, 1, 1, -2))] + near(0, random.choice((Q(1, 30), 60, 9000)), random.randrange(1, 40), F64),
    "drive.fear": lambda: random.choice((near(0, 1), f(0), f(1))) + near(0, random.choice((Q(1, 30), 90)), 1, F64) + random.choice((near(1, 60), f(20))) + (lambda p: p + random.choice((near(-30, 30, 3), [F32.nearest(F32.value(b) + random.randrange(-9, 9)) for b in p], p)))(near(-30, 30, 3)),
    "drive.strongest": drives,
    "germs.count": lambda: random.choice((near(1, 10**6, 1, F64) + near(-1, 5, 1, F64) + near(10**3, 10**9, 1, F64), near(10**6, 10**7, 1, F64) + near(0, 2, 1, F64) + near(10**5, 10**7, 1, F64), [max(b & ~F64.sign, 1) for b in wild(1, F64, 60)] + near(0, 1, 1, F64) + [max(b & ~F64.sign, 1) for b in wild(1, F64, 60)])) + near(0, random.choice((Q(1, 30), 3600, 90000)), random.randrange(1, 12), F64),
    "germs.rate": lambda: random.choice((near(Q(1, 100), 100), [max(b & ~F32.sign, 1) for b in wild()])),
    "decay.activity": lambda: near(0, 10**9, 1, F64) + random.choice((near(1, 10**9, 1, F64), d("166344191.55648"), [max(b & ~F64.sign, 1) for b in wild(1, F64, 60)])) + near(0, random.choice((Q(1, 30), 10**6, 10**9)), random.randrange(1, 20), F64),
    "plant.light": lambda: (lambda a: d(*a) + near(0, 90000, 1, F64) + near(0, random.choice((Q(1, 30), 5000, 100000)), 1, F64))(random.choice(LIGHT)),
    "plant.rate": lambda: near(Q(1, 100), 300, 1, F64) + near(100, 250, 1, F64),
    "plant.height": lambda: random.choice((near(1, 90, 1, F64) + near(Q(1, 100), 1, 1, F64), near(1, 90, 2, F64), d(25, 0.1))) + near(0, Q(1, 5), 1, F64) + random.choice((near(0, 1, 1, F64), d(0.5), d(0))) + near(0, random.choice((Q(1, 10**6), 1, 900)), random.randrange(1, 20), F64),
    "plant.tree_rate": lambda: near(Q(1, 100), 300, 1, F64) + near(100, 250, 1, F64) + random.choice((near(Q(1, 2), 8, 1, F64), d(1.28))),
    "plant.tree": lambda: random.choice((near(1, 90, 1, F64) + near(Q(1, 100), 1, 1, F64), near(1, 90, 2, F64), d(28.4, 0.1))) + near(0, Q(1, 5), 1, F64) + random.choice((near(0, 1, 1, F64), d(0.5), d(0))) + random.choice((near(Q(1, 2), 8, 1, F64), d(1.28))) + near(0, random.choice((Q(1, 10**6), 1, 900)), random.randrange(1, 20), F64),
    "plant.shown": lambda: random.choice((near(-3, 3), wild())) + near(0, 30, 1, F64) + near(1, 90, 1, F64),
    "runner.effort": lambda: random.choice((near(Q(1, 50), 5000), f(70))) + random.choice((near(0, Q(1, 3), 1, F64), d(0))) + random.choice((near(Q(-1, 3), Q(1, 3), 1, F64), d(0))) + random.choice((near(Q(1, 200), Q(1, 10), 1, F64), near(1, 60, 1, F64))),
    "runner.tired": lambda: random.choice((d(1, 1), near(0, 1, 2, F64))) + [b for _ in range(random.randrange(1, 12)) for b in random.choice((near(1, 25, 1, F64), d(1), d(1.5), d(6))) + near(0, random.choice((Q(1, 30), 60, 9000)), 1, F64)],
    "planet.place": lambda: near(1, random.choice((100, 10**12)), 1, F64) + random.choice((near(0, Q(99, 100), 1, F64), d(0), d(0.5), d(0.9999))) + random.choice((near(-2, 2, 1, F64), d(0))) + random.choice((near(0, 6, 1, F64), d(0), near(-9, 9, 1, F64))) + near(1000, 10**8, 1, F64) + near(0, random.choice((Q(1, 30), 10**5, 10**9)), random.randrange(1, 12), F64),
    "planet.period": lambda: near(1, random.choice((10**3, 10**12)), 1, F64) + [F64.nearest(Q(random.randrange(1, 10**6)) * 10 ** random.randrange(3, 26)) for _ in range(2)],
    "sky.sun": lambda: random.choice((near(-90, 90, 1, F64), d(45), d(0), d(90), d(-90))) + random.choice((near(1, 365, 1, F64), [F64.nearest(Q(random.randrange(2, 730), 2))])) + random.choice((near(0, 10**7, 1, F64), d(0), d(43200), d(21600))),
    "sky.light": lambda: random.choice((near(0, 1, 1, F64), near(0, Q(1, 20), 1, F64), near(-1, 0, 1, F64))) + random.choice((near(0, 1, 1, F64), d(0), d(1), d(0.5))),
    "sky.color": lambda: near(random.choice((-1, Q(-1, 5))), 1, 1, F64) + random.choice((near(0, 1, 1, F64), d(0), d(1))),
    "weather.temperature": lambda: near(220, 320, 1, F64) + random.choice((near(-90, 90, 1, F64), d(45), d(66.5))) + near(1, 365, 1, F64) + near(0, random.choice((86400, 10**8)), 1, F64) + random.choice((near(0, 1, 1, F64), d(0), d(1))),
    "weather.change": lambda: near(-20, 1000, 2, F64) + random.choice((near(0, 9, 1, F64), d(2), d(0))) + near(0, random.choice((60, 9000)), random.randrange(1, 9), F64),
    "weather.here": lambda: near(-90, 90, 3) + near(200, 300) + [b for _ in range(random.randrange(5)) for b in near(-90, 90, 3) + random.choice((f(0), near(1, 300), f(100), f(200))) + near(200, 300)],
    "weather.wind": lambda: near(0, 60, 1, F64) + random.choice((near(0, 6, 1, F64), near(-9, 9, 1, F64), d("3.141592653589793"))),
    "weather.way": lambda: random.choice((near(-60, 60, 2), f(4, 0), f(0, 4), f(-4, 0), f(0, -4), wild(2))),
    "weather.push": lambda: near(Q(1, 1000), 1000, 1, F64) + near(Q(1, 1000), 20, 1, F64) + random.choice((near(-60, 60, 3, F64), d(5, 0, 0))) + near(0, random.choice((Q(1, 30), 60)), 1, F64),
    "weather.water": lambda: near(0, Q(11, 10), 1, F64) + near(0, random.choice((Q(1, 1000), 20)), random.randrange(1, 20), F64),
    "wear.blow": lambda: near(10**6, 10**12, 1, F64) + near(0, Q(1, 2), 1, F64) + near(Q(1, 1000), 1, 1, F64) + near(Q(1, 100), 2, 1, F64) + random.choice((near(Q(1, 1000), 1000, 1, F64), d(0))) + random.choice((near(10**6, 10**12, 1, F64), d(0))) + near(0, Q(1, 2), 1, F64) + near(Q(1, 100), 100, 1, F64) + near(Q(1, 1000), 1000, 1, F64) + near(-100, 100, 1, F64),
    "wear.damage": lambda: (lambda s, n: [F64.nearest(s), n] + near(-s * Q(6, 5), s * Q(6, 5), random.randrange(1, 40), F64))(random.randrange(10**6, 10**9), random.randrange(1, 13)),
    "wings.force": lambda: near(Q(1, 10), 100, 1, F64) + near(0, Q(1, 10), 1, F64) + random.choice((near(1, 20, 1, F64), d(0), near(40, 60, 1, F64))) + random.choice((near(Q(1, 2), 1, 1, F64), d(0))) + random.choice((near(Q(1, 10), Q(2, 5), 1, F64), d(0), near(1, 2, 1, F64))) + near(Q(1, 10), 2, 1, F64) + random.choice((near(-100, 100, 2, F64), near(5, 100, 1, F64) + near(-10, 10, 1, F64))),
    "wings.radians": lambda: random.choice((near(-90, 90, 1, F64), wild(1, F64, 60))),
    "wings.degrees": lambda: random.choice((near(-4, 4, 1, F64), wild(1, F64, 60))),
    "plant.mature": lambda: random.choice((near(0, 30, 1, F64), wild(1, F64))),
    "plant.total_mass": lambda: random.choice((near(0, 30, 3, F64), wild(3, F64))),
    "physics.debug_shape": lambda: near(-50, 50, 3, F64) + near(-9, 9, 1, F64) + near(-3, 3, 3, F64),
    "physics.scene_body": scene_body,
    "physics3.outline": lambda: near(-50, 50, 3, F64) + turn_f64() + near(-3, 3, 3, F64),
    "physics3.unit": lambda: random.choice((turn_f64(), near(-2, 2, 4, F64), d(0, 0, 1, 1), d(0, 3, 0, -4))),
    "physics3.scene_body": scene_body,
    "physics.shown": lambda: shown(True), "physics3.shown": lambda: shown(False),
}

# Right on an edge, where < and <= part, or where there is nothing to divide by.
unit = f(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)
past, short = [F32.text("1") + 1], [F32.text("-1") + 1]  # the next f32 beyond 1 and beyond -1
EDGES = [
    ("sum.f32", []), ("sum.f32", f("1e-45", "1e-45")), ("sum.f32", f("3.4028235e38", "3.4028235e38", "-3.4028235e38")), ("sum.f32", f("3.4028235e38", "3.4028235e38")), ("sum.f32", f("-3.4028235e38") * 3),
    ("sum.f32", f(16777216, 1)), ("sum.f32", f(16777216, 1, "1e-45")), ("sum.f32", f(16777218, 1)), ("sum.f32", f("3.4028235e38", "1.0141204e31")), ("sum.f32", f("3.4028235e38", "1.0141204e31", "-1e-45")),
    ("sum.f32", f(-1)), ("sum.f32", f(-1, "-1e-45")), ("sum.f32", f("-3e38", 1)), ("sum.f32", f(-16777218, -1)), ("sum.f32", f(-16777216, -1)), ("sum.f64", d(-9007199254740994, -1)), ("sum.f32", f("-1e-45", "4e-45", "-4e-45")), ("sum.products", f("-1e-45", "1e-45")), ("sum.products", f(-1, 1)), ("sum.f64", d(-1)), ("sum.f64", d(-1, -1)), ("sum.f64", d("-1e300", 1)),
    ("sum.products", []), ("sum.products", f("1e-45", "1e-45")), ("sum.products", f("1e-45", 0.5)), ("sum.products", f("1e-45", 0.5, "1e-45", "1e-45")), ("sum.products", f("3e38", "3e38", "-3e38", "3e38", 1, 2)),
    ("sum.f64", []), ("sum.f64", d("5e-324", "5e-324")), ("sum.f64", d("1.7976931348623157e308", "1.7976931348623157e308")), ("sum.f64", d("1.7976931348623157e308", "1.7976931348623157e308", "-1.7976931348623157e308")),
    ("sum.f64", d(9007199254740992, 1)), ("sum.f64", d(9007199254740992, 1, "5e-324")), ("sum.f64_times", [2**31 - 1] + d("1.7976931348623157e308", "-1.7976931348623157e308", 1)), ("sum.f64_times", [0] + d(1)),
    ("sum.reaches", f(1) + d(1) + f(0.5, 0.5)), ("sum.reaches", f(1) + d(1) + f(0.5, 0.5, "-1e-45")), ("sum.reaches", f(-1) + d(-1) + f(-1, "-1e-45")), ("sum.reaches", f(0) + d(0)), ("sum.reaches", f("1e-45") + d("5e-324")),
    ("wide.sum", d(1, 0, 0, -1, 0, 0)), ("wide.product", d(0, 0, 0, 5, 0, 0)), ("wide.root", d(0, 0, 0)), ("wide.root", d(4, 0, 0)), ("wide.quotient", d(1, 0, 0, 3, 0, 0)), ("wide.exact", d(0, 0)), ("wide.exact", d(1, -1)),
    ("wide.rounded", d(0, 0, 0)), ("wide.rounded", d(1, "1.1102230246251565e-16", 0)), ("wide.rounded", d(1, "1.1102230246251565e-16", "1e-40")), ("wide.rounded", d(1, "1.1102230246251565e-16", "-1e-40")),
    ("transform.matrix", f(1, 1, 1, 0, 0, 0, 1, 0, 0, 0)), ("transform.matrix", f(0, -1, 2, 0, 0, 0, 0, 1, 2, 3)), ("transform.matrix", f(1, 1, 1, "0.70710677", "0.70710677", 0, 0, 0, 0, 0)),
    ("turn.set", d(0, 0, 1, 60)), ("turn.set", d(0, 0, 1, 360)), ("turn.set", d(0, 0, -2, 180)), ("turn.set", d(1, 1, 0, 90)), ("turn.set", d(0, 3, 4, 720)),
    ("turn.set", d("1e300", "-1e300", 0, 45)), ("turn.set", d("5e-324", 0, 0, 30)), ("turn.set", d(1, "1e-300", 0, 90)), ("turn.set", d(1, 0, 0, "1e-300")), ("turn.set", d(1, 0, 0, "1e300")),
    ("turn.set", d(1, 0, 0, "179.99999999999997")), ("turn.set", d(1, 2, 3, "-539.9999999999999")), ("turn.saved", d(0, 0, 1, 60)), ("turn.saved", d(1, 2, 3, 360)), ("turn.saved", d(1, 0, 0, "1e-300")),
    ("transform.matrix", f(1, 1, 1, 0, "0.70710635", "0.0007792111", 0, 0, 0, 0)),  # 1.2e-14 of 1 is left of the first element
    ("transform.propagate", f(1, 1, 1, "0.1", "0.2", "0.3", "0.92736185", 0, 0, 0) * 3 + f(1, 1, 1, 0, 0, 0, 1, 12345686016, 0, 0) + f(1, 1, 1, 0, 0, 0, 1, -12345678848, 0, 0) + f(1, 1, 1, 0, 0, 0, 1, -7168, 0, 0)),
    ("transform.propagate", f(1, 1, 1, 0, 0, 0, 1, 5, "1e30", "1e-30") + f(1, 1, 1, 0, 0, 0, 1, -5, "-1e30", "-1e-30")), ("transform.propagate", f("1e-30", 1, 1, 0, 0, 0, 1, 0, 0, 0) * 3 + f("1e30", 1, 1, 0, 0, 0, 1, 0, 0, 0) * 3),
    ("camera.view_matrix", f(1, 2, 3, 1, 2, 3, 0, 1, 0)), ("camera.view_matrix", f(0, 0, 0, 0, 5, 0, 0, 1, 0)), ("camera.view_matrix", f(0, 0, 0, 0, 0, 2, 0, 0, 0)),
    ("camera.view_matrix", f(1, 2, 3, 0, 0, 0, 1, 2, 3)), ("camera.view_matrix", f(1, 2, 3, 0, 0, 0, -2, -4, -6)), ("camera.view_matrix", f(5, 7, -3, 5, 1, -3, 0, 1, 0)), ("camera.view_matrix", f(-1, -2, -3, 1, 2, 3, 1, 2, 3)),
    ("camera.view_matrix", f(0.1, 0.2, 0.3, 0.2, 0.4, 0.6, 1, 2, 3)), ("camera.view_matrix", f(1, 1, 1, 2, 2, 2, 1, 1, "1.0000001")), ("camera.view_matrix", f(0, 0, 0, 1, 1, "1e-30", 1, 1, 0)), ("camera.view_matrix", f(3, 4, 0, -4, 3, 9, 0, 0, 1)),
    ("camera.view_projection", f(0, 0, 3, 0, 0, 0, 0, 1, 0, 1, 1, 3, 9)), ("camera.view_projection", f(0, 3, 4, 0, 0, 0, 0, 1, 0, 1, 1, 5, 9)), ("camera.view_projection", f(0, 3, 4, 0, 0, 0, 0, 1, 0, 1, 1, "5.0000005", 9)),
    *(("aabb.is_visible_from", f(0, 0, 0, *way, 0, 1, 0, 1, 1, 5, 25) + f(*a)) for way, a in (((0, 0, -7), (-1, -1, -5, 1, 1, -1)), ((0, 0, -7), (-1, -1, "-4.9999995", 1, 1, -1)), ((0, 0, -7), (-1, -1, -30, 1, 1, -25)), ((0, 0, -7), (-1, -1, -30, 1, 1, "-25.000002")),
                                                                              ((0, 3, 4), (0, 0, 0, 1, 3, 4)), ((0, 3, 4), (0, 0, 0, 1, 3, "3.9999998")), ((0, 3, 4), (0, 15, 20, 1, 16, 21)), ((0, 3, 4), (0, 15, "20.000002", 1, 16, 21)))),
    *(("aabb.is_visible_from", f(1, 2, 3, *to, *up, 1, 1, *deep) + f(*a)) for to, up, deep, a in (((1, 2, 0), (0, 1, 0), (1, 9), (1, 2, 3, 1, 2, 3)), ((1, 2, 3), (0, 1, 0), (1, 9), (0, 0, 0, 2, 4, 1)), ((1, 0, 3), (0, 1, 0), (1, 9), (0, 0, 2, 2, 1, 4)), ((1, 2, 0), (0, 1, 0), (9, 1), (0, 0, 0, 2, 4, 1)), ((1, 2, 0), (0, 1, 0), (-1, 9), (0, 0, 0, 2, 4, 1)))),
    *(("physics.scene_body", d(1, 2, 3, *turn) + f(*size) + f(*above)) for turn, size, above in (
        ((0, 0, 1, 90), (1, 1, 1), ()), ((0, 0, -3, 90), (2, 3, 4), ()), ((0, 0, 1, 180), (1, 1, 1), ()), ((0, 0, 1, -180), (1, 1, 1), ()), ((0, 0, 1, 360), (1, 1, 1), ()), ((1, 1, 1, 120), (1, 1, 1), ()), ((1, 1, 1, 240), (1, 2, 3), ()),
        ((0, 1, 0, 180), (1, 1, 1), ()), ((0, 1, 0, 90), (1, 1, 1), ()), ((1, 0, 0, 90), (1, 1, 1), ()), ((1, 0, 0, 90), (-1, 1, 1), ()), ((1, 0, 0, 180), (1, 1, 1), ()), ((1, 0, 0, 90), (0, 1, 1), ()),
        ((0, 0, 1, "1e-300"), (1, 1, 1), ()), ((0, 0, "5e-324", 30), (1, 1, 1), ()), (("1e300", 0, "-1e300", 45), (1, 1, 1), ()), ((0, 0, 1, "1e300"), (1, 1, 1), ()), ((0, 0, 1, "179.99999999999997"), (1, 1, 1), ()), ((0, 0, 1, "-1e-45"), (1, 1, 1), ()),
        ((0, 0, 1, 90), (0, 0, 0), ()), ((0, 0, 1, 90), (1, 0, 1), ()), ((0, 0, 1, 90), (-1, 1, 1), ()), ((0, 0, 1, 90), (1, -1, 1), ()), ((0, 0, 1, 90), (-1, -1, 1), ()), ((0, 0, 1, 90), (1, 1, -1), ()),
        ((0, 0, 1, 90), (1, 1, 1), (2, 2, 2, 0, 0, 1, 1, -5, 0, 0)), ((0, 0, 1, -90), (1, 1, 1), (1, 1, 1, 0, 0, "0.70710677", "0.70710677", -5, 0, 0)), ((0, 0, 0, 0), (1, 1, 1), (1, 1, 1, 0, 0, 0, 0, -1, -2, -3)), ((0, 0, 0, 0), (1, 1, 1), (3, 2, 1, 0, 0, 3, 1, 0, 0, 0)),
        ((0, 0, 0, 0), (1, 1, 1), (1, 1, 1, 0, 0, "1e-45", 1, 0, 0, 0)), ((0, 0, 0, 0), (1, 1, 1), ("1e-30", "1e-30", "1e-30", 0, 0, 1, 1, 0, 0, 0, "1e30", "1e30", "1e30", 0, 0, -1, 1, 0, 0, 0)), ((0, 0, 0, 0), (1, 1, 1), (-1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, -1, 1, 0, 0, 1, 2, 0, 0, 0)),
        ((0, 0, 0, 0), (1, 1, 1), (1, 1, 1, 0, 0, 1, 3, 3, -4, 0, 1, 1, 1, 0, 0, -1, 3, 0, 0, 0)), ((0, 0, 0, 0), (1, 1, 1), (1, 1, 1, 1, 0, 0, 1, 0, 0, 0)), ((0, 0, 1, 90), (1, 1, 1), (1, 1, 1, 1, 0, 0, 1, 0, 0, 0)))),
    ("physics.scene_body", d(1, 0, 0, 0, 0, 0, 0) + f(1, 1, 1, 1, 1, 1, 0, 0, "1e-15", 1, -1, 0, 0)),  # -2e-30 is left of 1 - 1
    ("physics.scene_body", d(3, 4, 0, 0, 0, 0, 0) + f(1, 1, 1, 1, 1, 1, 0, 0, 1, 3, 0, 0, 0)), ("physics.scene_body", d(4, -3, 0, 0, 0, 0, 0) + f(1, 1, 1, 1, 1, 1, 0, 0, 1, 3, 0, 0, 0)),  # 2.4 - 2.4, across and up
    *(("physics.scene_body", d(0, 0, 0, 0, 0, 0, 0) + f(1, 1, 1, 1, 1, 1, 0, 0, 0, 1, x, y, 0, 1, 1, 1, 0, 0, 1, 3, 0, 0, 0)) for x, y in ((3, 4), (4, -3))),
    *(("physics.scene_body", d(1, 0, 0, 0, 0, 0, 0) + f(1, 1, 1, 1, 1, 1, 0, a, 0, 3, 0, 0, 0, 1, 1, 1, 0, b, 0, 2, 0, 0, 0)) for a, b in ((1, 1), (-1, -1))),  # a quarter around y in two turns: seen from the side
    *(("physics.scene_body", d(1, 0, 0, 0, 0, 0, 0) + f(1, 1, 1, 1, 1, 1, 0, a, 0, 2, 0, 0, 0, 1, 1, 1, 0, b, 0, 3, 0, 0, 0)) for a, b in ((1, 1), (-1, -1))),
    *(("physics.scene_body", d(1, 2, 3, 0, 0, 1, 30) + f(1, 2, 3, 2, 1, 1, *half, 0, 1, 1, 1)) for half in ((1, 0, 0), (0, 2, 0), (0, 0, -3))),    # half around, by a quaternion that ends in 0
    ("physics.scene_body", d("1e-60", 0, 0, 0, 0, 0, 0) + f(1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 0, 0, 1, -1, 0, 0)), ("physics.debug_shape", d(-1, 0, 0, 0, 1, 0, 0)), ("physics.debug_shape", d(0, 0, 0, "1e300", 1, 2, 3)), ("physics.debug_shape", d(1, 1, 1, "5e-324", 0, 1, 0)),
    ("wide.sincos", d(0)), ("wide.sincos", d("1e-300")), ("wide.sincos", d("7.450580596923828e-09")), ("wide.sincos", d("-7.450580596923827e-09")), ("wide.sincos", d("3.4028234663852886e38")), ("wide.sincos", d("1.5707963267948966")),
    ("wide.decay", d(0)), ("wide.decay", d("1e-300")), ("wide.decay", d("1.1102230246251565e-16")), ("wide.decay", d("1.1102230246251564e-16")), ("wide.decay", d("0.015625")), ("wide.decay", d("599.9999999999999")),
    ("exact.sum", []), ("exact.sum", f(1, 0, 5, 5, 0, 0, 0, 0)), ("exact.sum", f(0, *["3.4028235e38"] * 3) * 9), ("exact.sum", f(0, *["1e-45"] * 3, 1, *["1e-45"] * 3, 0, 1, 1, -1)),
    ("exact.root_sum", f(0, 1, 0, 1, 1)), ("exact.root_sum", f(-5, 1, 1, 3, 4)), ("exact.root_sum", f(-5, "1.0000001", 1, 3, 4)), ("exact.root_sum", f(1, 1, 0, 0, 0)), ("exact.root_sum", f("3.4028235e38", "3.4028235e38", "-3.4028235e38", "3.4028235e38", 0)), ("exact.root_sum", f("1e-45", "1e-45", "1e-45", "1e-45", 0)),
    ("exact.root_sum", f("3.4028235e38", "3.4028235e38", "-3.4028235e38", "3.4028235e38", "1e-45")),
    ("fly.flights", f(10, 0, 0, 0, 0.7, 0.4, 1, 1, 1, 0.016, 0.7, 0.4, -1, -1, -1, 0.016)), ("fly.flights", f("1e30", 0, 0, 0, 1, 1, "1e30", 0, 0, "1e30", 1, 1, "-1e30", 0, 0, "1e30", 0, 0, 0, 0, 1, "1e-30")),
    ("follow.path", f(5, 0, 0, 0, 1, 2, 3, 4, 5, 6, 0)), ("follow.path", f(5, 0, 0, 0, "1e-30", 0, 0, "1e30", 0, 0, 0)), ("follow.path", f(5, 1, 0, 0, 1, 0, 0, -1, 0, 0, 1000)), ("follow.path", f(-5, 1, 0, 0, 1, 0, 0, -1, 0, 0, 1)),
    ("follow.path", f("1e-20", 0, 0, 0, 1, 1, 1, "3e38", 0, 0, "1e-19")),
    ("aabb.is_visible", unit + f(1, 0, 0, 2, 1, 1)), ("aabb.is_visible", unit + past + f(0, 0, 2, 1, 1)),
    ("aabb.is_visible", unit + f(-2, 0, 0, -1, 1, 1)), ("aabb.is_visible", unit + f(-2, 0, 0) + short + f(1, 1)),
    ("aabb.is_visible", unit + f(0, 1, 0, 1, 2, 1)), ("aabb.is_visible", unit + f(0) + past + f(0, 1, 2, 1)),
    ("aabb.is_visible", unit + f(0, -2, 0, 1, -1, 1)), ("aabb.is_visible", unit + f(0, -2, 0, 1) + short + f(1)),
    ("aabb.is_visible", unit + f(0, 0, -1, 1, 1, 0)), ("aabb.is_visible", unit + f(0, 0, -1, 1, 1, "-1e-45")),
    ("aabb.is_visible", unit + f(0, 0, 1, 1, 1, 2)), ("aabb.is_visible", unit + f(0, 0) + past + f(1, 1, 2)),
    ("nav.step", f(1, 1, 4, 5, 5, 3) + [0]), ("nav.step", f(0, 0, 3, 4, 1.25, 2) + [1]), ("nav.step", f(0, 0, 0, 0, 0, 2) + [1]), ("nav.step", f(0, 0, 3, 4, 1, 2) + [0]),
    ("npc.stimulate", f(0.5, 5, -2)), ("npc.decay", f(1, 1) + [1]), ("npc.decay", f(-1, 2) + [3]), ("npc.intensity", f(0, 0, 0, 0, 0, 0)),
    *(("acoustics.directivity", [p] + f(0, 0, z, 0, 0, -1)) for p in range(5) for z in (-1, 1)), ("acoustics.directivity", [4] + f(1, 0, 0, 0, 0, -1)), ("acoustics.directivity", [1] + f(3, 0, -3, 0, 0, -1)),
    ("acoustics.wall", f(1250, 10, 2500, 0.014)), ("acoustics.wall", f(5000, 10, 2500, 0.014)), ("acoustics.wall", f(1, 1, 2500, 0.014)), ("acoustics.wall", f(9000, 10, 2500, 0)),
    ("acoustics.portal", f(0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 2, 3, 0, 0, 20)), ("acoustics.portal", f(0, 0, 0, 0.1, 0, 0, 1, 0, 0, 1, 2, 0.2, 0, 0, 20)), ("acoustics.portal", f(0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 2, 3, 0, 0, 20)),
    ("acoustics.delays", f(0, 0, 0) + [48000]), ("sound.step_fade", f(0, 1) + [0] + f(1, "1e-39")),
    ("nav.reached", f("1e-7", 0, 0, 0, "1e-9")), ("nav.reached", f("1.2e-7", 0, 0, 0, "1e-9")), ("nav.step", f("1e-7", 0, 0, 0, 0, 2) + [0]), ("nav.step", f("1.2e-7", 0, 0, 0, 0, 2) + [1]),
    ("nav.reached", f(1, 1, 4, 5, 5)), ("nav.reached", f(0, 0, 0, 0, 0)), ("nav.reached", f(0.6, 0, 0, 0.8, 1)),
    ("world.order", [1, 0, 0, 0, 0, 0]), ("world.order", [3, 0, 0, 0, 1, 0, 2, 2, 0, 0, 1, 1, 1, 2, 0, 0, 1]),
    ("clock.steps", d(0.25, 0.25, 0.125, 0.125, 1)), ("clock.steps", d(0.5, -1, 0, 0.5)), ("clock.steps_at_rate", [4, 1] + d(0.25, 0.125, 0.125, 1)),
    ("clock.pending", d(0.25)), ("clock.pending", d(0.25, 0.75)), ("clock.pending", d(1, 4294967295)), ("clock.pending", d(1, 4294967296)), ("clock.pending", d("5e-324", "1.7976931348623157e308")),
    ("clock.pending", d("1.7976931348623157e308", "1.7976931348623157e308", "1.7976931348623157e308")), ("clock.pending", d("5e-324", "5e-324")), ("clock.pending_at_rate", [2**31 - 1, 2**31 - 1] + d(1)), ("clock.pending_at_rate", [10, 1] + d(1)),
    ("anim.tick", f(0.5, 1, 1, 0.25, 0.25)), ("anim.tick", f(0.5, 1, 1, 0.25, 0.25, 0.25)), ("anim.tick", f(0, 1, 2, 0)), ("anim.tick", f(0.5, 1, 1, -1)), ("anim.tick", f(0.5, 1, 1, 0.25, "0.24999999")), ("anim.tick", f("0.0244140625", 1, 1, *["3.0517578125e-05"] * 800)), ("anim.tick", f("1e-45", 1, "3e38", 0)), ("anim.tick", f("1e-45", 1, "3e38", "1e-45")),
    ("anim.once", f(1, 0, 0.5, 1, 0.5, 1)), ("anim.once", f(1, 0, 0.5, 1, "0.49999997", 1)), ("anim.once", f(1, 0, 5, 1, 0.25, -1)), ("anim.once", f(1, 1, 0.5, -1, 0.5, -1)), ("anim.once", f(1, 1, 1, "-0.99999994")), ("anim.once", f(1, 1, 3, -1, 0.5, 2)),
    ("anim.around", f(1, 0, 1, 1)), ("anim.around", f(1, 518400, 0.5, 1)), ("anim.around", f(1, 0, 0.25, -1)), ("anim.around", f(1, 0, "1e-30", -1)), ("anim.around", f(0.1, 0) + f(0.1, 1) * 10), ("anim.around", f("1.2", 31536000) + f("0.016666668", 1) * 30),
    ("anim.once", f(1, 0, 1, "0.99999994", "1e-10", "1e-10")), ("anim.once", f(1, 0, "0.9999999", 1, "1e-10", 1)), ("anim.once", f(1, 1, 1, 0)), ("anim.once", f(1, 0.5, 1, 0)),
    ("sound.step_fade", f(1, 1) + [1] + f(0.25, 1) * 4), ("sound.step_fade", f(1, 1) + [1] + f(0.25, 1) * 3), ("sound.step_fade", f(0, 1) + [0] + f(0.25, 1) * 4),
    ("sound.spatial_gain", f(100, 100)), ("sound.spatial_gain", f(0, 100)), ("sound.spatial_gain", f(-5, 100)), ("sound.spatial_gain", f(0, 0)), ("sound.spatial_gain", f(-1, 0)),
    *(("sound.sides", f(*x)) for x in ((0, 0, 0, 1, 0, 0, 10, 0, 0, 50), (0, 0, 0, 1, 0, 0, -10, 0, 0, 50), (0, 0, 0, 1, 0, 0, 0, 0, -10, 50), (1, 2, 3, 1, 0, 0, 1, 2, 3, 50), (0, 0, 0, 1, 0, 0, 0.5, 0, 0, 50), (0, 0, 0, 1, 0, 0, -1, 0, 0, 50),
        (0, 0, 0, 0, 0, 0, 10, 0, 0, 50), (0, 0, 0, 1, 0, 0, 50, 0, 0, 50), (0, 0, 0, 1, 0, 0, 5, 0, 0, 0), (0, 0, 0, 1, 0, 0, 0, 0, 0, 0), (0, 0, 0, 1, 0, 0, 5, 0, 0, -3), (0, 0, 0, 3, 0, 4, 6, 0, 8, 20), (0, 0, 0, 3, 0, 4, -6, 0, -8, 20),
        (0, 0, 0, 0.1, 0.2, 0.3, 0.7, 1.4, 2.1, 9), (0, 0, 0, 1, 0, 0, -10, "1e-6", 0, 50), (0, 0, 0, 1, 0, 0, 10, "1e-20", 0, 50))),
    ("sound.spatial_pan", f(50, 50)), ("sound.spatial_pan", f(-50, 50)), ("sound.spatial_pan", f(3, 0)), ("sound.spatial_pan", f(3, -1)),
    ("net.interpolate", f(1, 2, 3, 4, 5, 6, 0.5, 0.5)), ("net.interpolate", f(1, 2, 3, 4, 5, 6, 1) + short),
    ("turn.further", f(0, 0, 0, 1, 0, 0, 0, 1)), ("turn.further", f(1, 0, 0, 0, 0, 1, 0, 0)), ("turn.further", f(0, 1, 0, 0, 1, 0, 0, 0)), ("turn.further", f(0, 0, 0, 0, 0, 0, 0, 1)), ("turn.further", f(1, 2, 3, 4, 0, 0, 0, 0)), ("turn.further", f(0, 0, 3, 4, 0, 0, -3, 4)),
    ("net.turn", f(0, 0, 0, 1, 0, 0, 0, 1, 0.5)), ("net.turn", f(0, 0, 0, 1, 1, 0, 0, 0, 0.5)), ("net.turn", f(0, 0, 0, 1, 0, 0, 0, -1, 0.5)), ("net.turn", f(0, 0, 0, 1, 0, 1, 0, 0, 0)), ("net.turn", f(0, 0, 0, 1, 0, 3, 0, 0, 0.5, 0.5)), ("net.turn", f(0, 0, 0, 0, 0, 0, 0, 0, 0.5)), ("net.turn", f(0, 0, 0, 0, 0, 0, 0, 1, 0)), ("net.turn", f(1, 0, 0, 0, "1e-30", 1, 0, 0, "1e-30")),
    ("net.contains", f(0, 0, 0, 3, 1, 2, 2)), ("net.contains", f(1, 1, 1, 0, 1, 1, 1)), ("net.contains", f(1, 1, 1, -1, 1, 1, 1)), ("net.contains", f("1e-30", 0, 0, 0, 0, 0, 0)),
    ("net.check_prediction", f(1, 2, 2, 0, 0, 0, 3)), ("net.check_prediction", f(1, 2, 2, 0, 0, 0, 2.9)), ("net.check_prediction", f(1, 1, 1, 1, 1, 1, 0)), ("net.check_prediction", f(1, 1, 1, 1, 1, 1, -1)),
    ("net.clock_sync", d(5, 1, 3, 1)), ("net.clock_sync", d(5, 1, 3, 0)), ("net.clock_sync", d(5)),
    ("grading.exposure", f(-1) + [1]), ("grading.exposure", f(-1) + [255]), ("grading.exposure", f(-3) + [4]), ("grading.exposure", f(-3) + [3]), ("grading.exposure", f(1) + [128]), ("grading.exposure", f("1.1920929e-7") + [77]), ("grading.exposure", f("1.192093e-7") + [255]),
    ("histogram.average", d(*[0] * 51, 1, *[0] * 204)), ("histogram.average", d(*[0] * 204, 1, *[0] * 51)), ("histogram.average", d(*[0] * 256)), ("histogram.average", d("0.2", *[0] * 254, "0.8")), ("histogram.average", d("0.8", *[0] * 254, "0.2")),
    ("simd.sum", []), ("simd.sum", f(1, "1e30", -1, "-1e30")), ("simd.sum", f("3e38", "3e38", "-3e38")), ("simd.dot", []), ("simd.each", f(1, "3.4028235e38", "-1e-45", 0)), ("simd.dot", f("1e30", "1e30", "-1e30", "1e30")),
    ("fly.rotate", f(0, 0, 0, 1.5)), ("fly.rotate", f(0, 0, 0, -2, 0, 1)), ("input.mouse_delta", d(5)), ("input.scroll_delta", []),
    ("profiler.system_text", [500]), ("profiler.system_text", [1500]), ("profiler.system_text", [0]), ("profiler.slow_text", [1, 2000]), ("profiler.slow_text", [3, 2000]), ("profiler.slow_text", [0, 7]),
    ("profiler.slow", d("16.666666666666668") + [16666666, 16666667]), ("profiler.slow", d(0) + [0, 1]), ("profiler.slow", d("1e300") + [2**62]), ("profiler.slow", d("5e-324") + [0, 1]), ("profiler.slow", d(1) + [1000000, 1000001]),
    ("profiler.slow", d("4.000001") + [4000000, 4000001, 4000002]), ("profiler.slow", d("9223372036854.7") + [2**63 - 1024, 2**63 - 1]), ("profiler.slow", d("9300000000000") + [2**63 - 1]),
    ("profiler.overlay", [0]), ("profiler.overlay", [0, 0, 1]), ("profiler.overlay", [400000000]), ("profiler.overlay", [2000000000]), ("profiler.overlay", [5000]), ("profiler.overlay", [4999]), ("profiler.overlay", [2**61, 2**61, 2**61 - 1]),
    ("fluid.emit", f(1) + [9] + f(0.5, 0.5)), ("fluid.emit", f(4) + [2] + f(1, 0.5, 0.25)), ("fluid.emit", f(-3) + [2] + f(1)),
    ("heat.given", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(80)), ("heat.given", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(80, 20)), ("heat.given", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(80, 10, -10)),
    ("heat.given", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(80, 10, -11)), ("heat.given", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(288)), ("heat.given", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(289, -29, -160)),
    ("heat.given", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(290, -500, 0)), ("heat.given", d(20, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(0)), ("heat.given", d(20, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d("1e-300")),
    ("heat.given", d(20, 2, 2, 2, 4, 20, 0, 40, 0) + [0] + d(170, -300)), ("heat.given", d(20, 2, 2, 2, 4, 0, 0, 0, 0) + [2] + d(170, -300)), ("heat.given", d(20, 2, 2, 2, 4, 0, 0, 0, 0) + [1] + d(-300, 80)),
    *(("heat.air", [*plain(a[0], a[3], a[4]), *d(*a[1:3]), *d(*a[5:])]) for a in ((300, 300, 1, 500, 2, 1, 10, 0.9), (300, 0, 1, 500, 2, 1, 10, 0.9), (300, 0, 100000, 500, 2, 1, 10, 0.9), (0, 300, 1, 500, 2, 1, 10, 1), (300, 200, 5, 500, 2, 1, 0, 0),
        (300, 200, "1e-300", 500, 2, 1, 10, 1), (3, 2.7, 1000000, 500, 2, 1, 10, 1), (6000, 2.7, 1000, 500, 2, 1, 10, 1))),
    ("heat.air", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(20, 1000, 1, 10, 0)), ("heat.air", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(20, 100000, 1, 10, 0)), ("heat.air", d(20, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(21, 2, 1, 10, 0)),
    ("heat.air", d(20, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(21, 2.1, 1, 10, 0)), ("heat.air", d(10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(60, 1000, 1, 10, 0)), ("heat.air", d(90, 2, 2, 2, 4, 20, 5, 40, 7) + [2] + d(1, 1000, 1, 10, 0)),
    ("heat.air", d(30, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(30, 1, 1, 10, 0)), ("heat.air", d(30, 2, 2, 2, 4, 20, 5, 40, 7) + [2] + d(35, 1, 1, 10, 0)),
    *(("heat.touch", d(a[0]) + plain(*a[1:4]) + d(*a[4:6]) + plain(*a[6:9]) + d(*a[9:])) for a in ((1, 300, 500, 2, 1, 50, 300, 500, 2, 1, 50), (1000000, 1000, 500, 2, 1, 50, 0, 500, 2, 1, 50), ("1e-9", 1000, 500, 2, 1, 50, 10, 500, 20000, 4, 0.02))),
    ("heat.touch", d(1, 20, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(1, 50, 20, 2, 2, 2, 4, 20, 5, 40, 7) + [1] + d(1, 50)), ("heat.touch", d(100, 10, 2, 2, 2, 4, 20, 5, 40, 7) + [0] + d(1, 50, 60, 2, 2, 2, 4, 20, 5, 40, 7) + [2] + d(1, 50)),
    ("heat.cube", d(1000, 1000)), ("heat.cube", d(8, 1)), ("heat.cube", d(0.1, 1000)), ("heat.kelvin", f(0)), ("heat.kelvin", f("-273.15")), ("heat.kelvin", f(20)), ("heat.celsius", d(273.15)), ("heat.celsius", d(0)), ("heat.celsius", d("273.1500000000001")),
    ("npc.fade", f(0.8) + d(300, 300)), ("npc.fade", f(-0.8) + d(300, 100, 100, 100, 300)), ("npc.fade", f(1) + d(0, 5)), ("npc.fade", f(1) + d(1, -5, 1)), ("npc.fade", f(1) + d(1, 160)),
    ("mind.decision_time", [1] + d(0.155)), ("mind.decision_time", [2] + d(0.155)), ("mind.decision_time", [8] + d(-0.155)), ("mind.decision_time", [2**63 - 1] + d(1)), ("mind.decision_time", [3] + d("1e-310")), ("mind.decision_time", [3] + d("1e308")), ("mind.decision_time", [3] + d(0)),
    ("mind.movement_time", d(1, 2)), ("mind.movement_time", d(4, 1)), ("mind.movement_time", d("0.50000000000000011102230246251565", 1)), ("mind.movement_time", d("0.49999999999999994448884876874217", 1)), ("mind.movement_time", d("1e308", "1e-308")), ("mind.movement_time", d("5e-324", "1.7e308")), ("mind.movement_time", d("1.7e308", "1.7e308")),
    ("mind.retention", d(0, 5)), ("mind.retention", d(5, 5)), ("mind.retention", d(3725, 5)), ("mind.retention", d(3000, 5)), ("mind.retention", d("1e-300", "1e300")), ("mind.retention", d("1e300", "1e-300")), ("mind.retention", d("1e-310", "1e-310")), ("mind.retention", d("1.5e308", "1.7e308")),
    ("drive.need", f(0, 8) + [1] + d(28800)), ("drive.need", f(0, 8) + [1] + d(20000, 20000)), ("drive.need", f(1, 8) + [-2] + d(14400)), ("drive.need", f(1, 8) + [-2] + d(9000, 9000)), ("drive.need", f(0.4, 0) + [1] + d(5000)), ("drive.need", f(0.4, 8) + [1] + d(0)),
    ("drive.fear", f(0) + d(1) + f(20, 0, 0, 0, 0, 0, 0)), ("drive.fear", f(0) + d(1) + f(20, 0, 0, 0, 20, 0, 0)), ("drive.fear", f(0) + d(1) + f(20, 0, 0, 0, 0, 12, 16)), ("drive.fear", f(0) + d(1) + f(20, 0, 0, 0, 3, 0, 4)), ("drive.fear", f(1) + d(25) + f(20, 0, 0, 0, 10, 0, 0)), ("drive.fear", f(1) + d(25) + f(20, 0, 0, 0, 100, 0, 0)), ("drive.fear", f(1) + d(0) + f(20, 0, 0, 0, 100, 0, 0)),
    ("drive.strongest", f(*[0] * 9, *[1] * 9) + [3]), ("drive.strongest", f(*[0.5] * 9, *[1] * 9) + [3]), ("drive.strongest", f(*[0.5] * 9, *[1] * 9) + [-1]), ("drive.strongest", f(*[0.5] * 9, *[0] * 9) + [2]), ("drive.strongest", f(1, 0.5, 0.9, 0, 0, 0, 0, 0, 1, 1.5, 1.8, 2, 0.7, 0.8, 1, 0.5, 1, 1) + [0]),
    ("drive.strongest", f(0.2, 0.19999999, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2, 0.7, 0.8, 1, 0.5, 1, 1) + [1]),
    ("germs.count", d(1000, 0.5, "1e9", 3600)), ("germs.count", d(1000, 0.5, 1000, 3600)), ("germs.count", d(2000, 0.5, 1000, 3600)), ("germs.count", d(1000, -0.5, 100, 3600, 3600)), ("germs.count", d(1000, 0, 100, 3600)), ("germs.count", d(1000, 9, "1e9", 360000)),
    ("germs.rate", f(1)), ("germs.rate", f(1.4)), ("decay.activity", d(1000000, 100, 50, 50)), ("decay.activity", d(1, 1, 1074)), ("decay.activity", d(1, 1, 5000)), ("decay.activity", d(0, 1, 5)), ("decay.activity", d(7, 3, 0)),
    ("plant.light", d(45, 80, 0, 86400)), ("plant.light", d(0, 80, 0, 90000)), ("plant.light", d(90, 172, 0, 90000)), ("plant.light", d(90, 355, 0, 90000)), ("plant.light", d(45, 365.5, 0, 86400)), ("plant.light", d(45, 1, 0, 0)), ("plant.light", d(0, 80, 0, 86400 * 900)), ("plant.light", d(45, 80, 86400 * 365, 86400)),
    ("plant.rate", d(90, 182.5)), ("plant.height", d(25, 0.1, 0.005, 1, 0)), ("plant.height", d(25, 0.1, 0.005, 0, 500)), ("plant.height", d(25, 25, 0.005, 1, 500)), ("plant.height", d(25, 40, 0.005, 1, 500)), ("plant.height", d(25, 0.1, 0.005, 0.56, 500)), ("plant.height", d(25, 0.1, 0.005, 5, 100000)),
    ("plant.tree_rate", d(90, 182.5, 1.28)), ("plant.tree_rate", d(1, 100, 1)), ("plant.tree", d(28.4, 0.1, 0.000133, 1, 1.28, 0)), ("plant.tree", d(28.4, 0.1, 0.000133, 0, 1.28, 500)), ("plant.tree", d(28.4, 28.4, 0.000133, 1, 1.28, 500)), ("plant.tree", d(28.4, 40, 0.000133, 1, 1.28, 500)), ("plant.tree", d(28.4, 0.1, 0.000133, 0.56, 1.28, 9125)), ("plant.tree", d(28.4, 0.1, 0.000133, 5, 1.28, "1e8")), ("plant.tree", d(15.66, 0.1, 0.2, 1, 6.88, 20, 20)),
    ("plant.shown", f(1) + d(3, 25)), ("plant.shown", f(-2) + d(25, 25)), ("plant.shown", f(1) + d(40, 25)),
    ("runner.effort", f(70) + d(0, 0, 1)), ("runner.effort", f(70) + d(0, -5, 1)), ("runner.effort", f(70) + d(3, 0, 1)), ("runner.effort", f(70) + d(0, 1, 1)), ("runner.effort", f(1) + d(3, 1, 1)), ("runner.effort", f(100000) + d(0.001, 0, 1)),
    ("runner.tired", d(1, 1, 18, 30)), ("runner.tired", d(1, 1, 8.5, 90000)), ("runner.tired", d(0.2, 0.9, 1, 30)), ("runner.tired", d(1, 0.5, 1.5, 36000)), ("runner.tired", d(1, 0.5, 1.6, 36000)), ("runner.tired", d(0.5, 0.25, 6, 0)), ("runner.tired", d(1, 0.99, 1, 90000)), ("runner.tired", d(1, 0.01, 20, 600)),
    ("planet.place", d(40, 0, 0, 0, 86400, 0)), ("planet.place", d(40, 0, 0, 0, 86400, 21600)), ("planet.place", d(40, 0.5, 0, 0, 86400, 43200)), ("planet.place", d(40, 0.5, 0, 0, 86400, 86400)), ("planet.place", d(1, 0.9999999999999999, 0, 0, 1000, 1)), ("planet.place", d(1, 0.9999999999999999, 0.3, "1e-9", 1000, 0)),
    ("planet.place", d(1, 0.99, 1.5707963267948966, 3.141592653589793, 1000, 0)), ("planet.place", d(1, 0.99, 0, -1, "1e9", "1e-9")), ("planet.place", d(5000000, 0.75, 0.125, 3.5, "3e-8", "5.7e-9", "1.8e-9", 973992753.9668379)), ("planet.place", d(1, 0.25, 0, 1, "1e-9", 900000001.3)), ("planet.period", d(384400000, "5.9722e24", "7.342e22")), ("planet.period", d("1.496e11", "1.989e30", 0)),
    ("sky.sun", d(0, 80, 43200)), ("sky.sun", d(90, 172, 0)), ("sky.sun", d(-90, 172, 0)), ("sky.sun", d(45, 1, 0)), ("sky.sun", d(45, 365.5, 43200)), ("sky.sun", d(66.56, 172, 0)), ("sky.light", d(0, 0)), ("sky.light", d(1, 0)), ("sky.light", d(1, 1)), ("sky.light", d(0.0093, 0)), ("sky.light", d(0.0092, 2)), ("sky.light", d("1e-300", 0)),
    ("sky.color", d(-0.1, 0)), ("sky.color", d(0.2, 0)), ("sky.color", d(1, -1)), ("weather.temperature", d(281.15, 45, 80, 0, 0)), ("weather.temperature", d("4.598482493212904", "-34.54099247051497", "1.011311227478012", "0.002676834514079514", "0.0649865490338631")), ("weather.temperature", d("0.5", 45, 80, 0, 0)), ("weather.temperature", d(281.15, 0, 80, 54000, 0)), ("weather.temperature", d(281.15, 90, 172, 54000, 0)), ("weather.temperature", d(281.15, 90, 355, 54000, 0)), ("weather.temperature", d(281.15, -45, 80, 31536000, 1)),
    ("weather.change", d(0, 4, 2, 0)), ("weather.change", d(0, 4, 2, 7200)), ("weather.change", d(0, 4, 2, 7200, 1)), ("weather.change", d(1, 4, 0, 3600)), ("weather.change", d(3, 3, 2, 60, 9000)),
    ("weather.here", f(0, 0, 0, 288)), ("weather.here", f(80, 0, 0, 288, 0, 0, 0, 100, 270)), ("weather.here", f(100, 0, 0, 288, 0, 0, 0, 100, 270)), ("weather.here", f(0, 0, 0, 288, 0, 0, 0, 0, 270, 0, 0, 0, 0, 260)), ("weather.here", f(0, 0, 0, 288, 0, 0, 0, 100, 270, 0, 0, 0, 200, 260, 0, 0, 0, 0, 250)),
    ("weather.here", f(90, 0, 0, 288, 0, 0, 0, 100, 270, 0, 0, 0, 100, 260)), ("weather.wind", d(15, 0)), ("weather.wind", d(0, 1)), ("weather.way", f(0, 0)), ("weather.push", d(1, 1, 0, 0, 0, 1)), ("weather.push", d(1, 1, 5, 0, 0, 0)), ("weather.water", d(1, 5)), ("weather.water", d(0.5, 75)), ("weather.water", d(0.5, 75, 1)), ("weather.water", d(1.5, 1)),
    ("wear.blow", d("7e10", 0.2, 0.05, 0.05, 1.3, "3.3e10", 0.2, 50, 0, 7)), ("wear.blow", d("3.3e10", 0.2, 1, 50, 0, "7e10", 0.2, 0.05, 1.3, 7)), ("wear.blow", d("7e10", 0.2, 0.003, 1, 0, 0, 0, 0.05, 1.3, -7)),
    ("wear.blow", d("7e10", 0.2, "1e9", 0.05, 1.3, "3.3e10", 0.2, 50, 0, 7)), ("wear.blow", d("7e10", 0.2, "3.4e8", 0.05, 1.3, "3.3e10", 0.2, 50, 0, 7)), ("wear.blow", d("7e10", 0.2, "1e-9", 0.05, 1.3, "3.3e10", 0.2, 50, 0, 7)), ("wear.blow", d("7e10", 0.2, 0.05, 0.05, 1.3, "3.3e10", 0.2, 50, 0, "1e-60")),
    ("wear.damage", d("4e8") + [10] + d("4e8")), ("wear.damage", d("4e8") + [10] + d("2e8", "-2e8", "4e7", "3.9e7")), ("wear.damage", d("4e8") + [0] + d("2e8")), ("wear.damage", d("4e8") + [10] + d("2.4e8") * 7),
    ("wings.force", d(2, 0.02, 6, 0.85, "0.2617993877991494", 1.225, 12, 0)), ("wings.force", d(2, 0.02, 6, 0.85, "0.2617993877991494", 1.225, 12, -1)), ("wings.force", d(2, 0.02, 6, 0.85, "0.2617993877991494", 1.225, 0, -5)),
    ("wings.force", d(2, 0.02, 6, 0.85, "0.2617993877991494", 1.225, -12, -1)), ("wings.force", d(2, 0.02, 0, 0, 0, 1.225, 3, 4)), ("wings.force", d(2, 0, 50, 1, 0.2, 1, 3, -4)), ("wings.force", d(2, 0, 51, 1, 0.2, 1, 3, -4)), ("wings.force", d(2, 0.02, 6, 0.85, 1.5, 1, 1, -9)),
    ("wings.radians", d(15)), ("wings.radians", d(0)), ("wings.radians", d(-180)), ("wings.degrees", d("0.2617993877991494")), ("wings.degrees", d(0)), ("wings.degrees", d("3.141592653589793")),
    ("thermal.apply_heat", d(10, 2, 4, -80, 8)), ("thermal.apply_heat", d(10, 2, 4, -88, 8)),
]


# ── known values ─────────────────────────────────────────────────────────────────────────────────────────────────────
# Rows of docs/development/conflicts.md: the call, which of its results, the exact value as printed there, and what 1.1.0 gave, which
# has to be more than 1 ulp off (None: it was an infinity or a NaN, or a neighbour of the exact value). A value with fewer
# digits than its format has is only compared as far as it is printed. C12 is a citation, with nothing to work out.

sixtieth, thirtieth, frame144 = F32.nearest(Q(1, 60)), F32.nearest(Q(1, 30)), F32.nearest(Q(1, 144))
follow = f(5, 0, 0, 0, 0, 0, 0, 1, 0, 0)
# A picture between two places: at either end and in the middle, turned to where a half of the angle is not defined twice, on
# its head, beside a mirror, on a card, on a line, from the side, and tipped twice.
EDGES += [("physics.shown", d(1, 2, 3, a, 3, 2, 3, b, part) + f(*own) + f(*above)) for a, b, part in ((0, 0, 0), (0, 1, 1), (-1, 1, 0.5), (3, 3.5, 0.5), (2, "1e9", "1e-9"), ("1e-300", 0, 0.5)) for own, above in (
    ((0, 0, 0, 1), ()), ((0, 0, 1, 0), ()), ((0, 1, 0, 0), ()), ((1, 0, 0, 0), ()), ((1, 0, 0, 1), ()), ((3, 4, 0, 0), ()), ((1, 1, 1, 1), ()), ((0, 0, 0, 0), ()),
    ((0, 0, 0, 1), (-1, 1, 1, 0, 0, 0, 1, 1, 2, 3)), ((0, 1, 0, 0), (1, -1, 1, 0, 0, 1, 1, 1, 2, 3)), ((0, 0, 0, 1), (2, 2, 0, 0, 0, 1, 1, 1, 0, 0)), ((0, 0, 0, 1), (0, 1, 1, 0, 0, 0, 1, 0, 0, 0)),
    ((0, 0, 0, 1), (1, 1, 1, 0, 1, 0, 1, 0, 0, 0)), ((1, 0, 0, 2), (1, 1, 1, 0, 1, 0, 3, 0, 0, 0)), ((0, 0, 0, 1), (1, 1, 1, 0, 1, 0, 3, 0, 0, 0)), ((0, 0, 0, 1), (3, 1, 1, 0, 0, 1, 3, 1, 2, 3, 1, 2, 1, 0, 0, -1, 3, 0, 0, 0)),
    ((0, 1, 0, 0), (1, 1, 1, 0, 1, 0, 0, 0, 0, 0)))]
EDGES += [("physics3.shown", d(1, 2, 3, *a, 3, 2, 3, *b, part) + f(*above)) for a, b, part in (((0, 0, 0, 1), (0, 0, 0, 1), 0), ((0, 0, 0, 1), (0, 0, 0, -1), 0.5), ((0, 0, 0, 1), (1, 0, 0, 0), 0.5), ((1, 0, 0, 0), (-1, 0, 0, 0), 0.25),
    ((0, 1, 0, 0), (0, 0.6, 0.8, 0), 0.5), ((0.5, 0.5, 0.5, 0.5), (0.5, -0.5, 0.5, -0.5), 1), ((0.5, 0.5, 0.5, 0.5), (-0.5, -0.5, -0.5, 0.5), 0.5)) for above in ((), (-1, 1, 1, 0, 0, 0, 1, 1, 2, 3), (1, -2, 1, 0, 0, 1, 1, 1, 2, 3), (2, 2, 0, 0, 0, 1, 1, 1, 0, 0),
    (0, 1, 1, 0, 0, 0, 1, 0, 0, 0), (-1, -1, -1, 1, 0, 0, 1, 0, 0, 0, -1, 1, 1, 0, 1, 0, 3, 0, 0, 0), (1, 1, 1, 0, 0, 0, 0, 1, 2, 3))]
# Places on both planes and in the middle, balls that are only touched, lines that lie in a plane or end on it, and a camera that looks straight down.
AHEAD = f(0, 0, 10, 0, 0, 0, 0, 1, 0, 1, 1, 1, 100, 100, 100)
DOWN = f(0, 9, 0, 0, 0, 0, 0, 1, 0, 1, 2, 1, 100, 200, 100)
EDGES += [("sight.point", c + f(*at)) for c in (AHEAD, DOWN) for at in ((0, 0, 0), (0, 0, 9), (0, 0, "9.000001"), (0, 0, -90), (0, 0, "-90.00001"), (1, 0, 0), (0, 1, 0), (0, 8, 0), (0, -91, 0), (0, 0, 10), (0, 9, 0), (0, 0, 11))]
EDGES += [("sight.line", AHEAD + f(*ends)) for ends in ((0, 0, 0, 1, 0, 0), (0, 0, 9, 1, 0, 0), (0, 0, 20, 1, 1, 0), (1, 1, 0, 0, 0, 20), (1, 0, 9, 0, 1, 9), (0, 0, 20, 1, 0, 30), (1, 0, 9, 1, 0, 11), (0, 0, 9, 0, 0, 20))]
EDGES += [("sight.ray", c + f(*at)) for c in (AHEAD, DOWN) for at in ((50, 50), (100, 50), (0, 0), (100, 100), (50, 0), (-7, 50))]
EDGES += [("sight.hit", AHEAD + f(50, 50, *ball)) for ball in ((0, 0, 0, 1), (1, 0, 0, 1), (1, 0, 0, "0.99999994"), (0, 0, 0, 10), (0, 0, 0, 11), (0, 0, 20, 1), (0, 0, 0, 0), (3, 4, 0, 5))]
EDGES += [("sight.sees", AHEAD + f(*ball)) for ball in ((0, 0, 10, 1), (0, 0, 10, "0.99999994"), (0, 0, -91, 1), (0, 0, -92, 1), (0, 0, 0, 0), (50, 0, 0, 1), (0, 0, 30, 21), (0, 0, 30, 20))]
# A camera behind somebody who stands, goes, turns by a quarter, or lies on their side; straight behind, and with a limit that its arm is longer than.
EDGES += [("follow.trail", f(6, high, lag, -1, lag, limit) + d(part) + f(1, 2, 3, 0, 0, 0, 1, *to)) for high in (0, 2.5) for lag in (0, 0.25) for limit in (0, 7, 3) for part in (0, 1, 0.5)
          for to in ((1, 2, 3, 0, 0, 0, 1), (1, 2, -60, 0, 0, 0, 1), (4, 2, 3, 0, 1, 0, 1), (1, 9, 3, 0, 0, 1, 1))]
EDGES += [("follow.trail", f(6, 2.5, 0, -1, 0, 0) + d(part) + f(1, 2, 3, 0, 1, 0, 2, 1, 2, 3, 0, 0, 0, 1)) for part in (0, 1, 0.5)]
EDGES += [("follow.trail", f(6, 2.5, 0.15, 0.5, 0.3, 10) + d(0.5) + f(1, 2, 3, 0, 0, 0, 1)), ("follow.trail", f(6, 2.5, 0.15, 0.5, 0.3, 10) + d(0.5) + f(1, 2, 3, 0, 0, 1, 1, 4, 5, 6, 0, 0, 1, 1))]
EDGES += [("clock.part", d(0.1, 0.1)), ("clock.part", d(0.1, 0.7)), ("clock.part", d("5e-324", "5e-324")), ("clock.part", d(3, 1, 0.5)), ("clock.part", d(1, -1, "1e-300")), ("clock.part_at_rate", [3, 1] + d(1, 0.5)), ("clock.part_at_rate", [60, 1] + d("0.016666666666666666"))]
EDGES += [("physics3.scene_body", a) for n, a in EDGES if n == "physics.scene_body"]
EDGES += [("physics3.scene_body", d(1, 2, 3, *axis, degrees) + f(1, 1, 1)) for axis in ((0, 0, 1), (0, -2, 0), (1, 2, 2), (1, 1, 0)) for degrees in (-450, -360, -90, 270, 360, 450, 540, 630, 720, "89.99999999999999")]
EDGES += [("physics3.unit", d(*q)) for q in ((0, 0, 0, 1), (0, 0, 0, -5), (1, 1, 1, 1), ("1e300", "1e300", 0, "-1e300"), ("5e-324", 0, 0, "5e-324"), ("1e-300", 0, 0, 1), (0.6, 0, 0, 0.8),
    ("-2.5296212816862643e-168", "9.731829376673503e-26", "-2.7561176742441987e-179", "-2.346993633295203e147"), ("1e-310", 0, 0, 3), ("-1e-323", 0, 0, 3), ("5e-324", "1e-100", 0, "1.7e308"))]
EDGES += [("physics3.outline", d(*q)) for q in ((1, 2, 3, 0, 0, 0, 1, 4, 5, 6), (0, 0, 0, 1, 0, 0, 1, 0, 1, 1), (-1, 0, 0, 0, 0, 1, 1, 0, -1, 0), (0, 0, 0, 0, 0, 1, 3, 3, 4, 0), (0, 0, 0, 1, 2, 3, 4, "1e300", "1e-300", 0), ("1.1", 0, 0, 0, 0, "0.7071067811865476", "0.7071067811865476", 0, "1.1", 0), ("0.1", "0.2", "0.3", "0.5", "0.5", "0.5", "0.5", "-0.3", "-0.1", "-0.2"))]

link = f(1, 1, 1, 0.1, 0.2, 0.3, 0.92736185, 0.1, 1.7, -0.3)
sync = d(0) + [F64.nearest(17 * 10**11 + Q(x)) for x in ("0.1", "500.3", "40.7")]
KNOWN = [
    ("C1", "follow.follow", follow + [thirtieth, 30], 0, "0.993262", "0.9957873"),
    ("C1", "follow.follow", follow + [sixtieth, 60], 0, "0.993262", "0.9945964"),
    ("C1", "follow.follow", follow + [frame144, 144], 0, "0.993262", "0.9938351"),
    ("C1", "follow.follow", follow + f(0.25) + [1], 0, "0.7134952", "1.0"),
    ("C2", "clock.steps", [F64.nearest(Q(1, 60))] + d(1), 1, 60, 59),
    ("C2", "clock.steps", d(0.1, 0.7), 1, 6, 7),
    ("C2", "clock.steps", d(0.1, 1), 1, 9, 10),
    ("C2", "clock.steps_at_rate", [10, 1] + d(1), 0, 10, 9),
    ("C2", "clock.pending", d(0.1, 1), 0, 9, 10),
    ("C3", "acoustics.rt60", f(240, 5.36), 0, "7.208955", "14.598136"),
    ("C3", "acoustics.room", f(0.02) + turned(0.5**0.5, 0.5**0.5, 10, 8, 3), 0, "240", "486.00003"),
    ("C3", "acoustics.room", f(0.02) + turned(0.5**0.5, 0.5**0.5, 10, 8, 3), 1, "7.208955", "14.598136"),
    # Only the corner that lies nearest to the edge is in the plan; the other end decides nothing.
    ("C4", "aabb.is_visible_from", f(0, 5, 10, 0, 0, 0, 0, 1, 0) + [F32.text("1.0471975511965976")] + [F32.nearest(Q(16, 9))] + f(0.1, 1000, 2.9780054, 3.7024512, 7.4049025, 3.5405025, 4.7, 8.4), 0, 1, 0),
    ("C5", "scene.number_f64", ["0.1"], 0, "0.1", "0.10000000149011612"),
    ("C5", "scene.number_f64", ["9.81"], 0, "9.81", "9.8100004196167"),
    ("C6", "anim.tick", f(1, 1, 1) + [sixtieth] * 70, 0, 60, 61),
    ("C7", "anim.tick", f(0.25, 1, 1, 0.1, 0.1, 0.1), 1, "0.3", "0.1"),
    ("C78", "anim.once", f(0.5, 0) + [x for _ in range(60) for x in (sixtieth, F32.text("1"))], 1, "0.5", "0.9999997"),
    ("C79", "anim.tick", f(0.3, 1, 1) + [sixtieth] * 9, 2, "0.15", "0.0"),
    ("C8", "sound.step_fade", f(1, 1) + [1] + [sixtieth, F32.text("1")] * 70, 2, 60, 61),
    ("C8", "sound.step_fade", f(1, 1) + [1] + [sixtieth, F32.text("2")] * 130, 2, 120, 121),
    ("C9", "net.interpolate", f(0, 0, 0, 1, 1, 1) + [sixtieth] * 60, 1, 1, 0),
    ("C10", "fluid.emit", f(1) + [1000] + [sixtieth] * 60, 1, 1, 0),
    ("C10", "fluid.emit", f(3) + [1000] + f(0.02) * 36000, 1, 2159, 2160),
    ("C11", "net.contains", f(0, 0, 0, 1, 0.6, 0.8, 0), 0, 0, 1),
    ("C11", "net.contains", f(0, 0, 0, 1.9e19, 2e19, 0, 0), 0, 0, 1),
    ("C13", "anim.tick", f(0, 1, 1) + [sixtieth] * 216000, 1, "3600.0002", "3597.2068"),
    ("C13", "simd.sum", f(524288) + [sixtieth] * 60, 0, "524289.0", "524288.0"),
    ("C14", "clock.steps", d(1000) + [F64.nearest(Q(1, 144))] * 518400, 0, "3600.0", "3599.999999964119"),
    ("C15", "fly.fly", f(10, 0.7, 0.4, 0, 0, 0, 1, 0, 0) + [sixtieth, 6000], 0, "593.36383", "593.3808"),
    ("C16", "orbit.apply", f(50, 2, -1.4, -7, 49, 3.5), 1, "-0.2724863", "-0.27248764"),
    ("C17", "transform.propagate", link * 64, 6, "0.017578648", "0.017579243"),
    ("C17", "transform.propagate", link * 64, 12, "10.088756", "10.088749"),
    ("C18", "camera.view_matrix", f(3, 7, -2, 0.1, 0.2, 0.3, 0, 1, 0), 13, "-0.19053467", "-0.19053471"),
    ("C19", "net.clock_sync", sync, 0, "479.9000244140625", "479.900146484375"),
    ("C20", "sound.spatial_gain", f(99.9, 100), 0, "0.0009999848", "0.0009999871"),
    ("C21", "net.interpolate", f(16777216, 0, 0, 1, 0, 0, 0.3), 2, "11744051", None),  # 11744052 is the other neighbour, and allowed
    ("C22", "thermal.apply_heat", d(293.15, 4186, 0.3) + d(0.7) * 1000, 0, "293.7074136008918", "293.70741360091586"),
    ("C23", "acoustics.absorption", f(1000, 50, 20), 0, "0.0046647317", "0.0046647293"),
    ("C24", "simd.sum", f("1e8", 1, "-1e8", 1), 0, "2", "1"),
    ("C25", "scene.number_f32", ["1.0000000596046447753906250000001"], 0, "1.0000001", None),  # 1.0 is a neighbour too: rounded twice, but within the limit
    ("C26", "aabb.center", f("3e38", 0, 0, "3.2e38", 0, 0), 0, "3.1e38", None),
    ("C27", "net.interpolate", f("-3e38", 0, 0, "3e38", 0, 0, 0.5), 2, "0", None),
    ("C28", "net.check_prediction", f("3e19", "4e19", 0, 0, 0, 0, 0), 1, "5e19", None),
    ("C28", "net.check_prediction", f("3e-23", "4e-23", 0, 0, 0, 0, 0), 1, "5e-23", "5.293956e-23"),
    ("C29", "fluid.buoyancy", f("1e30") + d("1e10", 0, "-1e-5", 0) + f(1), 1, "1e35", None),
    ("C30", "profiler.average_fps", [16666666, 16666667], 0, "60.0000006", "60.0000024"),
    ("C31", "profiler.default_limit", [], 0, "16.666666666666668", "16.67"),
    ("C37", "orbit.rotate", f(0, 0, -1.4, 1.4) + f(0.01, 0) * 600, 0, "6.0", "6.0000424"),
    ("C38", "orbit.zoom", f(50, 1, 100) + f(0.1) * 400, 0, "9.999999", "10.000191"),
    ("C39", "fly.rotate", f(0, 0) + f(0, 0.001) * 1000, 1, "1.0", "0.9999907"),
    ("C40", "input.mouse_delta", d(0.1, 1000.3, 0.4), 0, "0.30000000000000004", "0.2999999999999545"),
    ("C41", "input.scroll_delta", d(0.1, 0.2, -0.3), 0, "2.7755575615628914e-17", "5.551115123125783e-17"),
    ("C42", "transform.matrix", f(1, 1, 1, 0, 0, 0.70710677, 0.70710677, 0, 0, 0), 0, "3.4228542e-8", "5.9604645e-8"),
    ("C43", "camera.projection_matrix", f(1, 1.25, 0.1, 100), 0, "1.4643902", "1.46439"),
    ("C44", "ortho.projection_matrix", f(-16, 10, -9, 5, 0.1, 10), 12, "0.23076923", "0.23076925"),
    ("C45", "fly.directions", f(-2.5, -1), 2, "-0.43285975", "-0.4328597"),
    ("C46", "profiler.system_average", [1000004] + [1000000] * 1000, 0, "1000000.0", "1000004.0"),
    ("C47", "profiler.slow_percentage", [209, 354], 0, "59.03954802259887", "59.03954802259888"),
    ("C48", "profiler.system_text", [68064500], 0, 68065, 68064),
    ("C48", "profiler.slow_text", [273, 400], 0, 683, 682),
    ("C49", "camera.view_matrix", f(0, 0, 0, "2e19", 0, 0, 0, 1, 0), 8, "1.0", "0.0"),
    ("C49", "camera.view_matrix", f(0, 0, 0, "2e-23", 0, 0, 0, 1, 0), 8, "1.0", "0.0"),
    ("C49", "camera.view_matrix", f(0, 0, 0, 1, 1, 0, 0, 0, "2e19"), 8, "0.0", "0.70710683"),
    ("C50", "aabb.is_visible", f("2e30", 0, 0, "1e30", 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, "1e10", 0, 0, "2e10", 1, 1), 0, 0, 1),
    ("C51", "simd.sum", f("3e38", "3e38", "-3e38"), 0, "3e38", None),
    ("C51", "simd.dot", f("1e30", "1e30", "-1e30", "1e30"), 0, "0", None),
    ("C52", "fly.fly", f("1e30", 0, 0, 0, 0, 0, "1e10", 0, 0, "1e-10") + [1], 2, "1e30", None),
    ("C52", "transform.propagate", f("1e30", 1, 1, 0, 0, 0, 1, 0, 0, 0) * 2 + f("1e-30", 1, 1, 0, 0, 0, 1, 0, 0, 0), 0, "1e30", None),
    ("C56", "acoustics.directivity", [1] + f(3, 0, -3, 0, 0, -1), 0, "0.8535534", "1.0"),
    ("C56", "acoustics.portal", f(0, 0, 0, 1, 0, 0, 2, 0, 0, 1, 1, 3, 0, 0, 20), 4, "0.014808748", "0.059234988"),
    ("C58", "nav.reached", f(0.6, 0, 0, 0.8, 1), 0, 0, 1),
    ("C59", "acoustics.doppler", f(100, -30, 10, 30), 0, "112.52035", "112.520355"),
    ("C60", "acoustics.distance_attenuation", f(0.1, 51), 0, "3.0594954e-06", "3.059495e-06"),
    ("C61", "acoustics.rt60", f(48, 17), 0, "0.45458823", "0.4545882"),
    ("C62", "acoustics.directivity", [1] + f(0.28, 0, 0.96, 0, 0, -1), 0, "0.020000001", "0.02000001"),
    ("C34", "world.order", [4, 2, 0, 2, 1, 2, 2, 2, 3, 0, 0, 1, 2, 0, 3, 3, 0, 2], 0, 1, 0),
    ("C34", "world.order", [4, 2, 0, 2, 1, 2, 2, 2, 3, 0, 0, 1, 2, 0, 3, 3, 0, 2], 1, 0, 1),
    ("C63", "acoustics.wall", f(4000, 10, 2500, 0.014), 0, "28.184488", "28.18449"),
    ("C63", "acoustics.wall", f(250, 350, 130, 0.01), 1, "8.173056e-05", "8.173066e-05"),
    ("C64", "acoustics.portal", f(-5, 0, 2, 0, 0, 0, 1, 0, 0, 1, 2, 3, 0, 3, 20), 2, "0.0001015417", "0.000101541744"),
    ("C65", "acoustics.delays", f(41, 56.5, 28) + [44100], 5, 10850, 10851),
    ("C66", "sound.step_fade", f(1, 1) + [1] + f(0.1, 1) * 9, 1, "0.09999999", "0.09999993"),
    ("C67", "histogram.average", d(*[0] * 35, "0.7", *[0] * 74, "0.3", *[0] * 145), 0, "0.22549019607843135", "0.2254901960784314"),
    ("C68", "nav.step", f(0, 0, 8, 11, 0.5, 3) + [1], 1, "1.764515", "1.7645149"),
    ("C69", "npc.stimulate", f(0) + f(0.1) * 7 + f(-0.1) * 7, 0, "0.0", "1.4901161e-08"),
    ("C70", "npc.decay", f(1, 0.02) + [600], 0, "5.440584e-06", "5.440646e-06"),
    ("C71", "fluid.buoyancy", f(0.7) + d(1000, 0, -9.81, 0) + f(0.5), 1, "3433.5", "3433.5002"),
    ("C72", "plant.total_mass", d(0.2, 0.4, 0.3), 1, "0.9", "0.9000000000000001"),
    ("C73", "physics.debug_shape", d(1, 0, 0, 3, 1, 0, 0), 0, "0.010007503399554543", "0.010007503399554585"),
    ("C74", "sound.step_fade", f(0, 1) + [0] + f(1, "1e-39"), 1, "1.0", "0.0"),
    ("C75", "nav.step", f(0, 0, "2e19", 0, 0.5, 5) + [0], 1, "5.0", "0.0"),
]


def main():
    random.seed(20261229)
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    if set(CASES) != set(REFS):
        sys.exit(f"without cases, or without a reference: {set(CASES) ^ set(REFS)}")
    binary = os.path.join(ROOT, "build", "second")
    source = os.path.join(HERE, "second.cpp")
    os.makedirs(os.path.dirname(binary), exist_ok=True)
    if not os.path.exists(binary) or os.path.getmtime(binary) < os.path.getmtime(source):
        subprocess.run(["g++", "-O1", "-Wall", "-Wextra", "-std=c++20", source, "-lgmpxx", "-lmpfr", "-lgmp", "-o", binary], check=True)
    names = [n for n in REFS if not sys.argv[2:] or n.startswith(tuple(sys.argv[2:]))]
    jobs = [(name, CASES[name]()) for name in names for _ in range(count if REFS[name].args else 1)]
    jobs += [e for e in EDGES if e[0] in names]
    known = len(jobs)
    rows = [k for k in KNOWN if k[1] in names and (count >= 30 or len(k[2]) < 9999)]
    jobs += [(k[1], k[2]) for k in rows]
    text = "".join(f"{n} {' '.join(k + ':' + (str(b) if k in "is" else format(b, 'x')) for k, b in zip(kinds(REFS[n].args, len(a)), a))}\n" for n, a in jobs)
    lines = subprocess.run([binary], input=text, capture_output=True, text=True, check=True).stdout.splitlines()
    assert len(lines) == len(jobs), (len(lines), len(jobs))
    wrong, numbers, decisions, firsts = 0, 0, 0, []
    for (name, bits), line in zip(jobs, lines):
        first = results(name, bits)
        firsts.append(first)
        second = [Q(int(n, 16), int(m or "1", 16)) for n, _, m in (x.partition("/") for x in line.split())] if line != "missing" else []
        problem = None if len(first) == len(second) else f"{len(first)} results, and {len(second)} by the second method"
        for i, (kind, a, b) in enumerate(zip(kinds(REFS[name].out, len(first)), first, second)):
            if problem:
                break
            if kind == "i":
                decisions += 1
                if a != b:
                    problem = f"result {i}: {a}, and {b} by the second method"
                continue
            numbers += 1
            if kind == "w":
                a = a.exact
            # MPFR rounds to 16,400 digits, so what is 0 may come out of it as 2^-16000; no input leads to anything that small.
            room = max(abs(b) / 2**400, Q(1, 2**8000))
            if _exactly(a):
                differ = abs(a - b) > room
            else:
                p = 420 + max(0, b.denominator.bit_length() - b.numerator.bit_length() + 1)
                differ = max(map(abs, _real(a - b).bounds(p))) > room * 2**p + 1
            if differ:
                problem = f"result {i}: they differ"
            form = F32 if kind == "f" else F64
            if form.nearest(a) != form.nearest(b) and form.nearest(a) & ~form.sign | form.nearest(b) & ~form.sign:  # 0 has no sign here
                problem = f"result {i}: {form.show(form.nearest(a))}, and {form.show(form.nearest(b))} by the second method"
        if problem:
            wrong += 1
            if wrong <= 12:
                print(f"{name} {[hex(b) if isinstance(b, int) else b for b in bits[:24]]}: {problem}")
    for (row, name, bits, i, want, rust), got in zip(rows, firsts[known:]):
        kind = kinds(REFS[name].out, len(got))[i]
        if kind == "i":
            ok, differs = got[i] == want, got[i] != rust
        else:
            form = F32 if kind == "f" else F64
            mine = form.nearest(got[i])
            digits = len(want.lstrip("-0.").replace(".", "").split("e")[0])
            ok = mine == form.text(want) or format(float(form.value(mine)), f".{digits}g") == format(float(want), f".{digits}g")
            differs = rust is None or not form.within(form.text(rust), got[i])
        if not (ok and differs):
            wrong += 1
            shown = got[i] if kind == "i" else form.show(mine)
            print(f"{row} {name}: {shown}, the register has {want}" + ("" if differs else f", and {rust} would pass"))
    print(f"{len(names)} references, {known} cases: {numbers} numbers and {decisions} decisions by two methods; {len(rows)} known conflicts. Wrong: {wrong}")
    sys.exit(wrong > 0)


if __name__ == "__main__":
    main()
