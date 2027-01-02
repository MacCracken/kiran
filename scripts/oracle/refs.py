"""The references: what the functions of kiran compute, written from their documentation and from cited sources in exact
arithmetic (exact.py). Never from the order in which Rust computes, and never from the port.

REFS has one entry for each function: where it is in 1.1.0, the kinds of its arguments and results, and the function that
works out the exact results. A kind is f (f32), d (f64), i (a whole number), s (a decimal as it stands in a file) or, for
results, n (kept as a whole number of units, such as nanoseconds, so that 1 unit is its ulp) or w (three f64s that together are
to lie within 2^-147 of a size that the reference gives); a digit in front repeats it,
and a star behind takes all that is left. Numbers go in as their bits and come out as fractions or
Reals; decisions are whole numbers.

second.cpp has the same functions by another way, and cross.py holds the two against each other.

A constant is the decimal that its source prints (the plan, section 3.1), so 0.606 is 606/1000.

    scripts/oracle/refs.py                                       lists the references
    scripts/oracle/refs.py camera.projection_matrix 1 1.5 0.1 100    prints one's results for these arguments, as they are stored
    scripts/oracle/refs.py net.contains 0 0 0 0x40a00000 3 4 0       an argument may be given as its bits as well
"""
import collections, functools, heapq, math, re, sys
from fractions import Fraction as Q

from exact import F32, F64, _exactly, atan2, cos, exp, kepler, less, ln, pi, power, sign, sin, sqrt, tan, whole

Ref = collections.namedtuple("Ref", "name rust args out work")
Wide = collections.namedtuple("Wide", "exact size")    # a result of kind w
REFS = {}


def ref(name, rust, args, out):
    def keep(work):
        REFS[name] = Ref(name, rust, args, out, work)
        return work
    return keep


def kinds(text, count):
    """The kinds of `count` arguments, one letter each: "3fd*" with 6 is fffddd."""
    out, rest = "", None
    for n, k, star in re.findall(r"(\d*)([fdisnw])(\*?)", text):
        if star:
            rest = (n and int(n) or 1) * k
        else:
            out += k * (int(n) if n else 1)
    while rest and len(out) < count:
        out += rest
    assert len(out) == count, (text, count)
    return out


def results(name, bits):
    """The exact results of a function for arguments given as bits."""
    r = REFS[name]
    values = [{"f": F32.value, "d": F64.value, "i": int, "s": Q}[k](b) for k, b in zip(kinds(r.args, len(bits)), bits)]
    return r.work(*values)


D = Q                                                # a constant from its decimal: D("0.606")


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Q(0))


def limited(x, low, high):
    """x, not below `low`, and then not above `high`, whichever way round the two are."""
    return min(max(x, low), high)


def times(a, b):
    """The product of two 4 × 4 matrices by columns."""
    return [sum((a[4 * k + r] * b[4 * c + k] for k in range(4)), Q(0)) for c in range(4) for r in range(4)]


# ── the port's own arithmetic: src/sum.cyr and src/wide.cyr ──────────────────────────────────────────────────────────

def bits(form, x):
    """The number of the format that is nearest to x, as its bits in a signed word."""
    b = form.nearest(x)
    return b - (1 << 64) if b >> 63 else b


def both(x):
    return [bits(F32, x), bits(F64, x)]


@ref("sum.f32", "the port: a sum of f32s, read as the nearest f32 and f64", "f*", "2i")
def _(*a):
    return both(sum(a, Q(0)))


@ref("sum.products", "the port: a sum of products of two f32s", "2f*", "2i")
def _(*a):
    return both(dot(a[::2], a[1::2]))


@ref("sum.f64", "the port: a sum of f64s", "d*", "2i")
def _(*a):
    return both(sum(a, Q(0)))


@ref("sum.f64_times", "the port: a sum of f64s, each times a whole number", "id*", "2i")
def _(k, *a):
    return both(k * sum(a, Q(0)))


@ref("sum.reaches", "the port: whether a sum of f32s, and the same of f64s, is at least so much", "fdf*", "2i")
def _(goal, wide_goal, *a):
    return [int(sum(a, Q(0)) >= goal), int(sum(a, Q(0)) >= wide_goal)]


@ref("wide.sum", "the port: the sum of two triple-doubles", "3d3d", "w")
def _(*a):
    return [Wide(sum(a, Q(0)), max(abs(sum(a[:3])), abs(sum(a[3:]))))]


@ref("wide.difference", "the port: the difference of two", "3d3d", "w")
def _(*a):
    return [Wide(sum(a[:3]) - sum(a[3:]), max(abs(sum(a[:3])), abs(sum(a[3:]))))]


@ref("wide.product", "the port: their product", "3d3d", "w")
def _(*a):
    x = sum(a[:3]) * sum(a[3:])
    return [Wide(x, abs(x))]


@ref("wide.quotient", "the port: their quotient", "3d3d", "w")
def _(*a):
    x = sum(a[:3]) / sum(a[3:])
    return [Wide(x, abs(x))]


@ref("wide.root", "the port: the square root of one", "3d", "w")
def _(*a):
    x = sqrt(sum(a, Q(0)))
    return [Wide(x, x)]


@ref("wide.exact", "the port: the sum and the product of two f64s, without any error", "2d", "2w")
def _(x, y):
    return [Wide(x + y, 0), Wide(x * y, 0)]


@ref("wide.rounded", "the port: a triple-double as the nearest f32 and f64", "3d", "2i")
def _(*a):
    return both(sum(a, Q(0)))


@ref("wide.sincos", "the port: sine and cosine of an f64, to 2^-147 of themselves", "d", "2w")
def _(x):
    return [Wide(sin(x), sin(x)), Wide(cos(x), cos(x))]


@ref("wide.decay", "the port: e^-x, and what is gone, 1 - e^-x", "d", "2w")
def _(x):
    left = exp(-x)
    return [Wide(left, left), Wide(1 - left, 1 - left)]


@ref("exact.sum", "the port: a sum of products of three f32s, each added, or taken away where the f32 before it is not 0", "4f*", "iw")
def _(*a):
    x = sum((a[k + 1] * a[k + 2] * a[k + 3] * (-1 if a[k] else 1) for k in range(0, len(a), 4)), Q(0))
    return [(x > 0) - (x < 0), Wide(x, x)]


@ref("exact.root_sum", "the port: a·b + c·√(d² + e²), however little is left of it", "5f", "w")
def _(a, b, c, d, e):
    x = a * b + c * sqrt(d * d + e * e)
    return [Wide(x, x)]


# ── render.rs ────────────────────────────────────────────────────────────────────────────────────────────────────────

@ref("camera.default", "Camera::default", "", "2f")
def _():
    return [pi / 3, Q(16, 9)]                        # a view 60 degrees high, 16 to 9


def root_sum(a, c, square):
    """a + c·√square, for fractions: 0 where it is 0, and not only as near to it as one likes."""
    if a * a == c * c * square and a * c <= 0:
        return Q(0)
    return a + c * sqrt(square)


def looking(p, target, up):
    """How far a way goes to the right of a camera, up from it, and ahead: a function of the way. Every answer is a fraction
    over a root, or a sum of two such, so what is 0 is known to be 0."""
    d = [b - a for a, b in zip(p, target)]
    if not any(d):
        d = [Q(0), Q(0), Q(-1)]
    far2, side = dot(d, d), cross(d, up)
    if any(side):
        above, across2 = cross(side, d), dot(side, side)
        return lambda q: [dot(side, q) / sqrt(across2), dot(above, q) / sqrt(across2 * far2), dot(d, q) / sqrt(far2)]
    # Some other direction that is upright to d: Duff and others, "Building an Orthonormal Basis, Revisited", JCGT 2017, which is
    # what 1.1.0 takes. For n = d/|d| and s, the sign of n.z, up is (-s·n.x·n.y/(1 + |n.z|), s - s·n.y²/(1 + |n.z|), -n.y), and right is
    # (n.x²/(1 + |n.z|) - 1, n.x·n.y/(1 + |n.z|), s·n.x). Below both stand times |d|·(|d| + |d.z|), in parts without a root and with one.
    x, y, z = d
    s = 1 if z >= 0 else -1
    right = [-(y * y + z * z), x * y, x * z], [-abs(z), Q(0), s * x]
    above = [-s * x * y, s * (x * x + z * z), -y * abs(z)], [Q(0), z, -y]
    size = sqrt(far2) * (sqrt(far2) + abs(z))
    return lambda q: [root_sum(dot(right[0], q), dot(right[1], q), far2) / size, root_sum(dot(above[0], q), dot(above[1], q), far2) / size, dot(d, q) / sqrt(far2)]


def view(p, target, up):
    """The matrix from the world to the camera: its rows are the directions right, up and back."""
    axes = looking(p, target, up)
    one = Q(1)
    columns = [axes(q) for q in ([one, 0, 0], [0, one, 0], [0, 0, one])] + [[-x for x in axes(p)]]
    return [x for k, (right, above, ahead) in enumerate(columns) for x in (right, above, -ahead, Q(k == 3))]


def perspective(fov, aspect, near, far):
    """Right-handed, depth from 0 at the near plane to 1 at the far one."""
    h = 1 / tan(fov / 2)
    r = far / (near - far)
    o = Q(0)
    return [h / aspect, o, o, o, o, h, o, o, o, o, r, Q(-1), o, o, r * near, o]


@ref("camera.view_matrix", "Camera::view_matrix", "3f3f3f", "16f")
def _(*a):
    return view(a[:3], a[3:6], a[6:])


@ref("camera.projection_matrix", "Camera::projection_matrix", "4f", "16f")
def _(*a):
    return perspective(*a)


@ref("camera.view_projection", "Camera::view_projection", "3f3f3f4f", "16f")
def _(*a):
    return times(perspective(*a[9:]), view(a[:3], a[3:6], a[6:9]))


class Sight:
    """What is seen through a camera on a picture of so many pixels."""
    def __init__(self, a):
        self.eye, self.axes = a[:3], looking(a[:3], a[3:6], a[6:9])
        d = [q - p for p, q in zip(a[:3], a[3:6])]
        self.ahead = d if any(d) else [Q(0), Q(0), Q(-1)]
        self.high = tan(a[9] / 2)
        self.wide = self.high * a[10]
        self.near, self.far, self.size = a[11], a[12], a[13:15]

    def beyond(self, q, plane):
        """Whether the way q ends beyond a plane so far ahead: 1, 0 on it, or -1. By squares, so that 0 is known."""
        d = dot(self.ahead, q)
        return sign(d * abs(d) - plane * abs(plane) * dot(self.ahead, self.ahead))

    def flat(self, way):
        """Where a way of so much to the right, up and ahead is on the picture."""
        return [(way[0] / (way[2] * self.wide) + 1) * self.size[0] / 2, (1 - way[1] / (way[2] * self.high)) * self.size[1] / 2]

    def through(self, x, y):
        """How far to the right and up a step of 1 ahead goes, for the ray through a pixel, and how long it is."""
        x, y = [(2 * at / size - 1) * by if 2 * at != size else Q(0) for at, size, by in ((x, self.size[0], self.wide), (y, self.size[1], self.high))]
        return x, -y if y != 0 else y, sqrt(1 + x * x + y * y) if x != 0 or y != 0 else Q(1)


def summed(pairs):
    """A sum of products, without those in which something is 0."""
    return sum((p * q for p, q in pairs if p != 0 and q != 0), Q(0))


@ref("sight.point", "the port: where a place is on the picture of a camera, in pixels from the upper left corner, and its depth, 0 at the near plane and 1 at the far one; or nothing for one outside of these. The camera, its lens, the picture's size, the place", "3f3f3f4f2f3f", "i3f")
def _(*a):
    s, q = Sight(a), [x - p for x, p in zip(a[15:], a[:3])]
    before, beyond = s.beyond(q, s.near), s.beyond(q, s.far)
    if before < 0 or beyond > 0 or dot(s.ahead, q) <= 0:
        return [0, Q(0), Q(0), Q(0)]
    way = s.axes(q)
    return [1] + s.flat(way) + [Q(0) if before == 0 else Q(1) if beyond == 0 else s.far * (way[2] - s.near) / ((s.far - s.near) * way[2])]


@ref("sight.line", "the port: where a line between two places is on the picture of a camera, cut off at the near plane, or nothing when all of it is before that", "3f3f3f4f2f3f3f", "i4f")
def _(*a):
    s, ends = Sight(a), [[x - p for x, p in zip(a[k:k + 3], a[:3])] for k in (15, 18)]
    within, ways = [s.beyond(q, s.near) >= 0 for q in ends], [s.axes(q) for q in ends]
    if not any(within):
        return [0] + [Q(0)] * 4
    if not all(within):
        out, other = ways[within[0]], ways[1 - within[0]]
        part = (s.near - out[2]) / (other[2] - out[2])
        ways[within[0]] = [p + (q - p) * part if p != 0 or q != 0 else Q(0) for p, q in zip(out[:2], other)] + [s.near]
    return [1] + s.flat(ways[0]) + s.flat(ways[1])


@ref("sight.ray", "the port: the way in the world from a camera through a pixel, 1 long", "3f3f3f4f2f2f", "3f")
def _(*a):
    s, axis = Sight(a), lambda i: [Q(k == i) for k in range(3)]
    x, y, long = s.through(*a[15:])
    return [summed(zip(s.axes(axis(i)), (x, y, Q(1)))) / long for i in range(3)]


@ref("sight.hit", "the port: how far from a camera the ray through a pixel meets a ball, or nothing when it goes past, or the camera is in it", "3f3f3f4f2f2f3f1f", "if")
def _(*a):
    s, q, radius = Sight(a), [x - p for x, p in zip(a[17:20], a[:3])], a[20]
    c, d, d2 = dot(q, q) - radius * radius, dot(s.ahead, q), dot(s.ahead, s.ahead)
    if c <= 0:
        return [0, Q(0)]
    x, y, long = s.through(*a[15:17])
    if long == 1:
        if d <= 0 or d * d < c * d2:
            return [0, Q(0)]
        return [1, d / sqrt(d2) - (sqrt(d * d / d2 - c) if d * d != c * d2 else Q(0))]
    b = summed(zip(s.axes(q), (x, y, Q(1)))) / long
    if sign(b) <= 0 or less(b * b, c):
        return [0, Q(0)]
    return [1, b - sqrt(b * b - c)]


@ref("sight.sees", "the port: whether any of a ball may be seen by a camera: not when all of it is beyond one of the six planes of its view", "3f3f3f4f2f3f1f", "i")
def _(*a):
    s, q, radius = Sight(a), [x - p for x, p in zip(a[15:18], a[:3])], a[18]
    if s.beyond(q, s.near - radius) < 0 or s.beyond(q, s.far + radius) > 0:
        return [0]
    right, up, ahead = s.axes(q)
    for side, by in ((right, s.wide), (up, s.high)):
        # How far it is beyond the plane that leans by the angle with this tangent.
        for out in (side, -side) if side != 0 else (Q(0),):
            if less(radius, (out - ahead * by) / sqrt(1 + by * by) if out != 0 or ahead != 0 else Q(0)):
                return [0]
    return [1]


@ref("ortho.projection_matrix", "OrthoCamera::projection_matrix", "6f", "16f")
def _(left, right, bottom, top, near, far):
    o, w, h, r = Q(0), right - left, top - bottom, 1 / (near - far)
    return [2 / w, o, o, o, o, 2 / h, o, o, o, o, r, o, -(left + right) / w, -(top + bottom) / h, r * near, Q(1)]


@ref("aabb.from_center", "AABB::from_center", "6f", "6f")
def _(*a):
    c, h = a[:3], [abs(x) for x in a[3:]]
    return [x - y for x, y in zip(c, h)] + [x + y for x, y in zip(c, h)]


@ref("aabb.center", "AABB::center", "6f", "3f")
def _(*a):
    return [(x + y) / 2 for x, y in zip(a[:3], a[3:])]


def corners(low, high):
    return [[(low, high)[k >> i & 1][i] for i in range(3)] for k in range(8)]


def seen(clips):
    """0 if all corners of a box lie beyond one of the six planes: -w <= x <= w, -w <= y <= w, 0 <= z <= w."""
    planes = [lambda c: c[0] + c[3], lambda c: c[3] - c[0], lambda c: c[1] + c[3], lambda c: c[3] - c[1], lambda c: c[2], lambda c: c[3] - c[2]]
    return [int(not any(all(less(plane(c), 0) for c in clips) for plane in planes))]


@ref("aabb.is_visible", "AABB::is_visible, for the matrix that is given", "16f6f", "i")
def _(*a):
    return seen([[sum((a[4 * c + r] * p[c] for c in range(3)), a[12 + r]) for r in range(4)] for p in corners(a[16:19], a[19:])])


@ref("aabb.is_visible_from", "AABB::is_visible, for the camera itself", "3f3f3f4f6f", "i")
def _(*a):
    p, (fov, aspect, near, far) = a[:3], a[9:13]
    axes, h, r = looking(p, a[3:6], a[6:9]), 1 / tan(fov / 2), far / (near - far)
    ways = [axes([x - y for x, y in zip(c, p)]) for c in corners(a[13:16], a[16:])]
    return seen([[h / aspect * right, h * above, r * (near - ahead), ahead] for right, above, ahead in ways])


@ref("orbit.rotate", "OrbitController::rotate, again and again", "4f2f*", "2f")
def _(yaw, pitch, low, high, *turns):
    for a, b in zip(turns[::2], turns[1::2]):
        yaw, pitch = yaw + a, limited(pitch + b, low, high)
    return [yaw, pitch]


@ref("orbit.zoom", "OrbitController::zoom, again and again", "3ff*", "f")
def _(distance, low, high, *steps):
    for s in steps:
        distance = limited(distance - s, low, high)
    return [distance]


@ref("orbit.apply", "OrbitController::apply", "6f", "3f")
def _(distance, yaw, pitch, *target):
    way = [cos(pitch) * sin(yaw), sin(pitch), cos(pitch) * cos(yaw)]
    return [t + distance * w for t, w in zip(target, way)]


@ref("fly.rotate", "FlyController::rotate, again and again", "2f2f*", "2f")
def _(yaw, pitch, *turns):
    for a, b in zip(turns[::2], turns[1::2]):
        yaw, pitch = yaw + a, limited(pitch + b, Q(-3, 2), Q(3, 2))
    return [yaw, pitch]


@ref("fly.directions", "FlyController::forward and right", "2f", "6f")
def _(yaw, pitch):
    return [cos(pitch) * sin(yaw), sin(pitch), cos(pitch) * cos(yaw), -cos(yaw), Q(0), sin(yaw)]


@ref("fly.fly", "FlyController::fly, n times", "3f3f4fi", "6f")
def _(speed, yaw, pitch, x, y, z, forward, right, up, dt, n):
    f = [cos(pitch) * sin(yaw), sin(pitch), cos(pitch) * cos(yaw)]
    r = [-cos(yaw), Q(0), sin(yaw)]
    way = n * speed * dt
    at = [p + way * (a * forward + b * right + c * up) for p, a, b, c in zip((x, y, z), f, r, (0, 1, 0))]
    return at + [p + a for p, a in zip(at, f)]


@ref("fly.flights", "FlyController::fly, one frame after the other, each with its own yaw, pitch and length", "4f6f*", "6f")
def _(speed, x, y, z, *a):
    ahead, aside = {}, {}                            # how far in each direction: what goes there and back again is 0
    for k in range(0, len(a), 6):
        yaw, pitch, forward, right, up, dt = a[k:k + 6]
        ahead[yaw, pitch] = ahead.get((yaw, pitch), 0) + speed * dt * forward
        aside[yaw] = aside.get(yaw, 0) + speed * dt * right
        y = y + speed * dt * up
    for (yaw, pitch), way in ahead.items():
        x, y, z = x + way * (cos(pitch) * sin(yaw)), y + way * sin(pitch), z + way * (cos(pitch) * cos(yaw))
    for yaw, way in aside.items():
        x, z = x - way * cos(yaw), z + way * sin(yaw)
    yaw, pitch = a[-6:-4]
    return [x, y, z, x + cos(pitch) * sin(yaw), y + sin(pitch), z + cos(pitch) * cos(yaw)]


@ref("follow.path", "FollowController::follow, a target that moves, and frames of any length", "f3f3f4f*", "3f")
def _(smoothing, *a):
    offset, at = a[:3], a[3:6]
    for k in range(6, len(a), 4):
        left = exp(-max(smoothing * a[k + 3], Q(0)))
        at = [t + o + (p - t - o) * left for p, t, o in zip(at, a[k:k + 3], offset)]
    return at


@ref("follow.follow", "FollowController::follow, n times, with the exponential of D3", "f3f3f3ffi", "3f")
def _(smoothing, *a):
    offset, at, target, dt, n = a[:3], a[3:6], a[6:9], a[9], a[10]
    left = exp(-max(smoothing * dt, Q(0))) ** n      # each frame leaves this part of the way that the last one left
    return [t + o + (p - t - o) * left for p, t, o in zip(at, target, offset)]


@ref("follow.trail", "the port: where a camera behind somebody is, and how it is turned, a part of the way between the last two of some steps of 1/60 s: how far behind and above, the lags for the way, the height and the turn, the limit, the part, and where they are and how turned in each step", "6fd7f*", "7f")
def _(far, high, lag, height_lag, turn_lag, farthest, part, *steps):
    """Of the way to whom it follows half is left after each lag. Behind is where their z points, as seen from above."""
    dt, old, now = F64.value(F64.nearest(Q(1, 60))), None, None
    def left(half):
        return exp(-ln(Q(2)) * dt / half) if half > 0 else Q(0)
    def turned(x):
        while less(pi, x):
            x -= 2 * pi
        while less(x, -pi):
            x += 2 * pi
        return x
    def arm(way):
        return [far * sin(way), high, far * cos(way)] if way != 0 else [Q(0), high, far]
    for k in range(0, len(steps), 7):
        goal, (x, y, z, w) = steps[k:k + 3], steps[k + 3:k + 7]
        across, along = w * w + x * x - y * y - z * z, 2 * (x * z - w * y)          # which way their x points, from above
        way = (atan2(-along, across) if across or along else now and now[3]) or Q(0)
        if now is None:
            old = now = list(goal) + [way]
            continue
        old, rests = now, [left(l) for l in (lag, height_lag if height_lag >= 0 else lag, lag)]
        mid = [g + (p - g) * r if r != 0 else g for p, g, r in zip(old, goal, rests)]
        r = left(turn_lag)
        way = way + turned(old[3] - way) * r if r != 0 else way
        a, behind = arm(way), [p - g for p, g in zip(mid, goal)]
        if farthest > 0 and less(farthest * farthest, dot([p + q for p, q in zip(behind, a)], [p + q for p, q in zip(behind, a)])):
            # The part of the way behind that is left: the larger root of a quadratic, or none when the arm is too long by itself.
            one, two, three = dot(behind, behind), dot(behind, a), high * high + far * far - farthest * farthest
            share = (sqrt(two * two - one * three) - two) / one if three < 0 else Q(0)
            mid = [g + b * share for g, b in zip(goal, behind)] if three < 0 else list(goal)
        now = mid + [turned(way)] if way != 0 else mid + [Q(0)]
    at = [p + (q - p) * part for p, q in zip(old[:3], now[:3])]
    # At an end it is that end: old + (now - old) is never known to be 0, however narrow its bounds.
    way = now[3] if part == 1 or old[3] is now[3] else old[3] if part == 0 else old[3] + turned(now[3] - old[3]) * part
    a, flat, long = arm(way), far, sqrt(high * high + far * far)
    down, level = (-high / long / sqrt((1 + flat / long) / 2) / 2, sqrt((1 + flat / long) / 2)) if high else (Q(0), Q(1))
    s, c = (sin(way / 2), cos(way / 2)) if way != 0 else (Q(0), Q(1))
    if sign(c) < 0:
        s, c = -s, -c
    return [p + q for p, q in zip(at, a)] + [c * down if high else Q(0), s * level if way != 0 else Q(0), -s * down if high and way != 0 else Q(0), c * level]


# ── scene.rs ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def placed(sx, sy, sz, x, y, z, w, px, py, pz):
    """Scale, then the turn of a quaternion, then the position."""
    turn = [[1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)],
            [2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)],
            [2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)]]
    return [s * a for s, axis in zip((sx, sy, sz), turn) for a in axis + [Q(0)]] + [px, py, pz, Q(1)]


@ref("transform.matrix", "Transform::matrix", "10f", "16f")
def _(*a):
    return placed(*a)


@ref("transform.propagate", "propagate_transforms, the last of a chain", "10f*", "16f")
def _(*a):
    m = placed(*a[:10])
    for k in range(10, len(a), 10):
        m = times(m, placed(*a[k:k + 10]))
    return m


# ── the port's models: src/figures.cyr and src/stage.cyr ─────────────────────────────────────────────────────────────

@ref("model.place", "the port: where a piece of a model is, by the entity's matrix and its own", "32f", "16f")
def _(*a):
    return times(a[:16], a[16:])


@ref("figure.between", "the port: a part of the way from one pose to another", "3f", "f")
def _(a, b, part):
    return [a + (b - a) * part]


# ── nav.rs, personality.rs ───────────────────────────────────────────────────────────────────────────────────────────

@ref("nav.step", "NavAgent::step: whether the waypoint is reached, and else the velocity toward it", "6fi", "i2f")
def _(x, y, tx, ty, radius, speed, last):
    """Straight to the waypoint at full speed. Within four radii of the last one the speed goes down with the distance.
    Nearer than 2^-23 raasta knows no way any more, and it is reached."""
    dx, dy = tx - x, ty - y
    far2 = dx * dx + dy * dy
    if far2 <= radius ** 2 or far2 < Q(1, 1 << 46):
        return [1, Q(0), Q(0)]
    if last and far2 < (4 * radius) ** 2:
        return [0, dx * speed / (4 * radius), dy * speed / (4 * radius)]
    return [0, dx * speed / sqrt(far2), dy * speed / sqrt(far2)]


@ref("npc.stimulate", "Personality::stimulate, one emotion, again and again", "ff*", "f")
def _(mood, *by):
    for x in by:
        mood = limited(mood + limited(x, Q(-1), Q(1)), Q(-1), Q(1))
    return [mood]


@ref("npc.decay", "decay_all_moods, one emotion, n times", "2fi", "f")
def _(mood, factor, n):
    return [mood * (1 - limited(factor, Q(0), Q(1))) ** n]


@ref("npc.intensity", "Personality::emotional_intensity: the length of the mood", "6f", "f")
def _(*a):
    return [sqrt(dot(a, a))]


@ref("nav.reached", "NavAgent::step: whether a waypoint is within the arrival radius", "5f", "i")
def _(x, y, tx, ty, radius):
    far2 = (tx - x) ** 2 + (ty - y) ** 2
    return [int(far2 <= radius ** 2 or far2 < Q(1, 1 << 46))]


@ref("scene.number_f32", "SceneDefinition: a decimal that is kept as f32", "s", "f")
def _(decimal):
    return [decimal]


@ref("scene.number_f64", "SceneDefinition: a decimal that is kept as f64 (D5)", "s", "d")
def _(decimal):
    return [decimal]


@ref("scene.saved", "save_scene, and load_scene after it: a position", "f", "f")
def _(x):
    return [x]


def around(x, y, z, degrees):
    """The quaternion of a turn, by the formulas for half an angle. Written as roots, what is rational is seen to be."""
    degrees %= 720
    rational = {0: Q(1), 60: Q(1, 2), 90: Q(0), 120: Q(-1, 2), 180: Q(-1), 240: Q(-1, 2), 270: Q(0), 300: Q(1, 2)}
    c = rational[int(degrees % 360)] if degrees % 360 in rational else cos(degrees * pi / 180)
    far2 = x * x + y * y + z * z
    out = [sqrt((1 - c) / 2 * v * v / far2) * (1 if (v > 0) == (degrees < 360) else -1) for v in (x, y, z)]
    return out + [sqrt((1 + c) / 2) * (-1 if 180 < degrees < 540 else 1)]


@ref("turn.set", "the port: a turn around an axis by so many degrees, as a quaternion", "4d", "4f")
def _(*a):
    return around(*a)


@ref("turn.saved", "the port: such a turn in a world, saved as a scene and loaded again", "4d", "4f")
def _(*a):
    return around(*a)


# ── input.rs ─────────────────────────────────────────────────────────────────────────────────────────────────────────

@ref("input.mouse_delta", "InputState::mouse_delta, one axis: where the mouse was, and where each event put it", "dd*", "d")
def _(before, *to):
    return [(to[-1] if to else before) - before]


@ref("input.scroll_delta", "InputState::scroll_delta, one axis", "d*", "d")
def _(*by):
    return [sum(by, Q(0))]


# ── world.rs ─────────────────────────────────────────────────────────────────────────────────────────────────────────

@ref("clock.steps", "GameClock: all ticks, consuming what is due after each", "dd*", "dii")
def _(step, *ticks):
    elapsed = left = Q(0)
    done = longest = 0
    for dt in ticks:
        dt = max(dt, Q(0))
        elapsed, left = elapsed + dt, left + dt
        due = 0
        while left >= step:
            left, due = left - step, due + 1
        done, longest = done + due, max(longest, due)
    return [elapsed, done, longest]


@ref("clock.steps_at_rate", "kiran_clock_set_rate (D4): a step is seconds/steps", "iid*", "i")
def _(steps, seconds, *ticks):
    left, done = Q(0), 0
    for dt in ticks:
        left += max(dt, Q(0)) * steps
        while left >= seconds:
            left, done = left - seconds, done + 1
    return [done]


@ref("clock.pending", "GameClock::pending_fixed_steps after some ticks, as an u32", "dd*", "i")
def _(step, *ticks):
    return [min(whole(sum((max(dt, Q(0)) for dt in ticks), Q(0)) / step), 2**32 - 1)]


@ref("clock.pending_at_rate", "the same with a step of seconds/steps (D4)", "iid*", "i")
def _(steps, seconds, *ticks):
    return [min(whole(sum((max(dt, Q(0)) for dt in ticks), Q(0)) * steps / seconds), 2**32 - 1)]


@ref("clock.part", "kiran_clock_part: how far the next step is due, when all that are due are done", "dd*", "d")
def _(step, *ticks):
    left = Q(0)
    for dt in ticks:
        left += max(dt, Q(0))
        left -= whole(left / step) * step
    return [left / step]


@ref("clock.part_at_rate", "the same with a step of seconds/steps (D4)", "iid*", "d")
def _(steps, seconds, *ticks):
    left = Q(0)
    for dt in ticks:
        left = (left + max(dt, Q(0)) * steps) % seconds
    return [left / seconds]


@ref("world.order", "Scheduler: how many systems, the stage and the name of each, and for each rule whose it is, whether it runs before or after, and whom (C34)", "i*", "i*")
def _(n, *rest):
    stage, name, rules = rest[:2 * n:2], rest[1:2 * n:2], rest[2 * n:]
    later = [set() for _ in range(n)]                # who runs after each
    for who, before, whom in zip(rules[::3], rules[1::3], rules[2::3]):
        for other in range(n):
            if name[other] == whom and stage[other] == stage[who]:
                later[who if before else other].add(other if before else who)
    # Tarjan's strongly connected components: who waits for each other in a circle.
    seen, low, part, stack = {}, {}, {}, []
    def visit(v):
        seen[v] = low[v] = len(seen)
        stack.append(v)
        for w in later[v]:
            if w not in seen:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w not in part:
                low[v] = min(low[v], seen[w])
        if low[v] == seen[v]:
            while part.get(v) is None:
                part[stack.pop()] = v
    for v in range(n):
        if v not in seen:
            visit(v)
    waits = [sum(part[u] != part[v] and v in later[u] for u in range(n)) for v in range(n)]
    ready, order = [(stage[v], v) for v in range(n) if not waits[v]], []
    heapq.heapify(ready)
    while ready:
        u = heapq.heappop(ready)[1]
        order.append(u)
        for v in later[u]:
            if part[u] != part[v]:
                waits[v] -= 1
                if not waits[v]:
                    heapq.heappush(ready, (stage[v], v))
    return order


# ── animation.rs ─────────────────────────────────────────────────────────────────────────────────────────────────────

@ref("anim.tick", "AnimState::tick: a blend that begins with the first tick, and the new clip with it", "3ff*", "i3f")
def _(duration, speed, next_speed, *ticks):
    now, new, gone, ended = Q(0), Q(0), Q(0), 0      # how far the old clip is and the new one, and the blend's age
    for k, dt in enumerate(ticks, 1):
        dt = max(dt, Q(0))
        if ended:
            now += dt * next_speed
            continue
        now, new, gone = now + dt * speed, new + dt * next_speed, gone + dt
        if gone >= duration:
            now, new, ended = new, Q(0), k           # the new one goes on from where it is
    return [ended, now, new, Q(0) if ended else gone / duration]


@ref("anim.once", "AnimState::tick: a clip that plays once, from within it, with a length of time and a speed for each tick", "ff2f*", "if")
def _(length, start, *a):
    now, over = start, 0
    for dt, speed in zip(a[::2], a[1::2]):
        now += max(dt, Q(0)) * speed
        if speed > 0 and now >= length:
            now = length
        elif speed < 0 and now <= 0:
            now = Q(0)
        over = now <= 0 if speed < 0 else now >= length
    return [int(over), now]


@ref("anim.around", "where a clip of a length is that begins again and again, from within it, with a time and a speed for each tick", "ff2f*", "f")
def _(length, start, *a):
    now = start + sum(max(dt, Q(0)) * speed for dt, speed in zip(a[::2], a[1::2]))
    return [now - length * (now / length).__floor__()]


# ── audio.rs, acoustics.rs ───────────────────────────────────────────────────────────────────────────────────────────

@ref("sound.step_fade", "SoundSource::step_fade: the volume, the fade, and the tick on which it stops", "2fi2f*", "ffi")
def _(fade, volume, out, *steps):
    stopped = 0
    for k, (dt, duration) in enumerate(zip(steps[::2], steps[1::2]), 1):
        step = max(dt, Q(0)) / duration if duration > 0 else Q(1)
        fade = max(fade - step, Q(0)) if out else min(fade + step, Q(1))
        if out and fade == 0 and not stopped:
            stopped = k
    return [volume * fade, fade, stopped]


@ref("sound.spatial_gain", "AudioEngine::spatial_gain", "2f", "f")
def _(distance, most):
    return [limited(1 - distance / most, Q(0), Q(1)) if distance < most and most != 0 else Q(int(distance < most))]


@ref("sound.spatial_pan", "AudioEngine::spatial_pan", "2f", "f")
def _(x, most):
    return [limited(x / most, Q(-1), Q(1)) if most > 0 else Q(0)]


@ref("sound.sides", "the port: how loud a sound is on the left and on the right: ears, what is right for them, the sound, how far it reaches", "10f", "2d")
def _(*a):
    ears, right, at, most = a[:3], a[3:6], a[6:9], a[9]
    way = [x - y for x, y in zip(at, ears)]
    far, length, side = dot(way, way), dot(right, right), dot(way, right)
    if most <= 0 or far >= most * most:
        return [Q(0), Q(0)]
    gain = 1 - sqrt(far) / most
    if not length:
        return [gain * sqrt(Q(1, 2))] * 2
    # s = side / (the longer of the way and a metre), and 1 - s and 1 + s as (m² - side²) / (m · (m ± side)).
    m2 = length * max(far, Q(1))
    m = sqrt(m2)
    small, large = sqrt((m2 - side * side) / (2 * m * (m + abs(side)))), sqrt((m + abs(side)) / (2 * m))
    return [gain * small, gain * large] if side >= 0 else [gain * large, gain * small]


@ref("sound.effective", "MixBusVolumes::effective", "2f", "f")
def _(bus, master):
    return [bus * master]


def speed_of_sound(celsius):
    return D("331.3") + D("0.606") * celsius         # the simplified law that goonj documents (the plan, section 3.5)


@ref("acoustics.speed_of_sound", "goonj::speed_of_sound", "f", "f")
def _(celsius):
    return [speed_of_sound(celsius)]


@ref("acoustics.doppler", "AcousticsEngine::doppler_at_temp", "4f", "f")
def _(hz, source, listener, celsius):
    c = speed_of_sound(celsius)
    return [hz * (c + listener) / (c + source)]


@ref("acoustics.distance_attenuation", "AcousticsEngine::distance_attenuation", "2f", "f")
def _(power_, distance):
    return [power_ / (4 * pi * distance * distance) if distance > 0 else Q(0)]


@ref("acoustics.rt60", "RoomAcoustics: Sabine's reverberation time", "2f", "f")
def _(volume, absorption):
    return [D("0.161") * volume / absorption]


@ref("acoustics.room", "RoomAcoustics::from_room: the volume that the walls enclose, and the reverberation time", "f9f*", "2f")
def _(absorbs, *a):
    """The walls as triangles, all wound the same way round, and what part of the sound they absorb."""
    volume, area = Q(0), Q(0)
    for k in range(0, len(a), 9):
        p, q, r = a[k:k + 3], a[k + 3:k + 6], a[k + 6:k + 9]
        volume += dot(p, cross(q, r)) / 6            # the tetrahedron between the triangle and the origin, with its sign
        n = cross([x - y for x, y in zip(q, p)], [x - y for x, y in zip(r, p)])
        area += sqrt(dot(n, n)) / 2
    return [abs(volume), D("0.161") * abs(volume) / (area * absorbs)]


@ref("sound.position", "AudioEngine::position_secs, after n buffers of 1,024 frames", "ii", "d")
def _(buffers, rate):
    return [Q(1024 * buffers, rate)]


def angle(a, b):
    """The cosine between two directions of any length."""
    c = dot(a, b)
    if not any(cross(a, b)):
        return Q(1 if c > 0 else -1) if any(a) and any(b) else Q(1, 0)
    return c / sqrt(dot(a, a) * dot(b, b))


@ref("acoustics.directivity", "AcousticSource::gain_toward: all alike, cardioid, wide, super, figure of eight", "i3f3f", "f")
def _(pattern, *a):
    c = angle(a[:3], a[3:])
    if pattern == 4:
        return [-c if less(c, 0) else c]
    base, share = [(1, 0), (D("0.5"), D("0.5")), (D("0.75"), D("0.25")), (D("0.37"), D("0.63"))][pattern]
    gain = base + share * c
    return [Q(0) if less(gain, 0) else gain]


@ref("acoustics.wall", "WallTransmission::loss_db and coefficient, for hertz, kg/m2, critical hertz and loss factor", "4f", "2f")
def _(hz, mass, critical, damping):
    """The mass law and what goonj documents around and above the critical frequency, with 415 for the air's impedance."""
    def lg(x):
        return ln(x) / ln(10)
    loss = 20 * lg(pi * hz * mass / 415) - 3
    if hz >= 2 * critical:
        loss = loss + 10 * lg(max(damping, D("0.001"))) + 5
    elif hz >= critical / 2:
        loss = loss + 10 * lg(damping + mass / (485 * sqrt(hz)))
    if less(loss, 0):
        return [Q(0), Q(1)]
    return [loss, power(Q(10), -loss / 10)]


@ref("acoustics.portal", "AcousticPortal::energy_transfer, for 63 to 8,000 Hz", "3f3f3f2f3ff", "8f")
def _(*a):
    source, at, normal, (width, height), listener, celsius = a[:3], a[3:6], a[6:9], a[9:11], a[11:14], a[14]
    there, on = [q - p for p, q in zip(source, at)], [q - p for p, q in zip(at, listener)]
    if not any(there) or not any(on) or width * height <= 0:
        return [Q(0)] * 8
    size = sqrt(width * height)
    share = abs(dot(there, normal) * dot(on, normal)) / dot(normal, normal) / sqrt(dot(there, there) * dot(on, on))
    spread = width * height / (4 * pi * dot(there, there) * dot(on, on))
    if less(1, spread):
        spread = Q(1)
    out = []
    for hz in (63, 125, 250, 500, 1000, 2000, 4000, 8000):
        ratio = size * hz / speed_of_sound(celsius)
        out.append(ratio / (1 + ratio) * share * spread)
    return out


@ref("acoustics.delays", "ReverbProcessor::for_room: the lengths of the delay lines, in samples", "3fi", "8i")
def _(x, y, z, rate):
    """There and back at 20 degrees, for each side and what goonj documents beside them, cut to whole samples."""
    c = speed_of_sound(Q(20))
    return [max(whole(2 * d * rate / c), 1) for d in (x, y, z, (x + y) / 2, (x + z) / 2, (y + z) / 2, (x + y + z) / 3, max(x, y, z))]


@ref("acoustics.absorption", "AcousticsEngine::atmospheric_absorption_at, dB/m at one atmosphere", "3f", "f")
def _(hz, humidity, celsius):
    """ISO 9613-1:1993, equations 3 to 5 and B.1 to B.3, with the constants as it prints them."""
    t = celsius + D("273.15")
    t0, triple = D("293.15"), D("273.16")
    saturation = power(Q(10), D("-6.8346") * power(triple / t, D("1.261")) + D("4.6151"))
    h = humidity * saturation
    oxygen = 24 + 40400 * h * (D("0.02") + h) / (D("0.391") + h)
    nitrogen = power(t / t0, Q(-1, 2)) * (9 + 280 * h * exp(D("-4.170") * (power(t / t0, Q(-1, 3)) - 1)))
    f2 = hz * hz
    relaxed = D("0.01275") * exp(D("-2239.1") / t) / (oxygen + f2 / oxygen) + D("0.1068") * exp(D("-3352.0") / t) / (nitrogen + f2 / nitrogen)
    return [D("8.686") * f2 * (D("1.84e-11") * power(t / t0, Q(1, 2)) + power(t / t0, Q(-5, 2)) * relaxed)]


# ── net.rs ───────────────────────────────────────────────────────────────────────────────────────────────────────────

@ref("net.interpolate", "NetInterpolation: set, advance by each step, current", "6ff*", "fi3f")
def _(*a):
    start, end, alpha = a[:3], a[3:6], Q(0)
    for s in a[6:]:
        alpha = min(alpha + max(s, Q(0)), Q(1))
    return [alpha, int(alpha == 1)] + [p + (q - p) * alpha for p, q in zip(start, end)]


@ref("turn.further", "the port: a turn, turned further by another one, and as long as 1", "8f", "4f")
def _(*a):
    (x, y, z, w), (p, q, r, s) = a[:4], a[4:]
    out = [s * x + p * w + q * z - r * y, s * y - p * z + q * w + r * x, s * z + p * y - q * x + r * w, s * w - p * x - q * y - r * z]
    length = dot(out, out)
    return [v / sqrt(length) for v in out] if length else [x, y, z, w]


@ref("net.turn", "the port: a turn on the way to another one, after each step", "8ff*", "4f")
def _(*a):
    """Mixed as places are, the shorter way round, and as long as 1. One that is there, or was the same, is as it was given."""
    start, end = a[:4], a[4:8]
    alpha = min(sum((max(s, Q(0)) for s in a[8:]), Q(0)), Q(1))
    way = -1 if dot(start, end) < 0 else 1
    mixed = [p * (1 - alpha) + way * q * alpha for p, q in zip(start, end)]
    length = dot(mixed, mixed)
    if alpha == 1 or start == end or length == 0:
        return list(end)
    return [x / sqrt(length) for x in mixed]


@ref("net.contains", "InterestArea::contains", "7f", "i")
def _(*a):
    center, radius, p = a[:3], a[3], a[4:]
    return [int(radius >= 0 and sum((x - y) ** 2 for x, y in zip(p, center)) <= radius ** 2)]


@ref("net.check_prediction", "PredictionBuffer::check_prediction", "7f", "if")
def _(*a):
    server, predicted, threshold = a[:3], a[3:6], a[6]
    far2 = sum((x - y) ** 2 for x, y in zip(server, predicted))
    wrong = threshold < 0 or far2 > threshold ** 2
    return [int(wrong), sqrt(far2) if wrong else Q(0)]


@ref("net.clock_sync", "ClockSync: samples of (sent, server, received), then both conversions", "d3d*", "4d")
def _(local, *samples):
    offset = trip = None
    for sent, server, received in zip(samples[::3], samples[1::3], samples[2::3]):
        t = received - sent
        if t < 0:
            continue
        o = server + t / 2 - received
        offset, trip = (o, t) if offset is None else (offset * Q(9, 10) + o / 10, trip * Q(9, 10) + t / 10)
    offset, trip = offset or Q(0), trip or Q(0)
    return [offset, trip, local + offset, local - offset]


# ── gpu.rs, pool.rs, profiler.rs ─────────────────────────────────────────────────────────────────────────────────────

@ref("grading.exposure", "ColorGrading: a pixel after the exposure", "fi", "i")
def _(stops, pixel):
    if abs(stops) <= Q(1, 1 << 23):
        return [pixel]
    return [min(whole(pixel * power(Q(2), stops) + Q(1, 2)), 255)] if stops.denominator != 1 else [min(int(pixel * Q(2) ** int(stops) + Q(1, 2)), 255)]


@ref("histogram.average", "FrameHistogram::average_luminance, is_underexposed, is_overexposed", "d*", "dii")
def _(*bins):
    """The two limits are held against the average as it is returned. The f64 nearest to 0.8 is a hair more than 4/5, and a frame
    that is white to 80 % is not above it."""
    mean = sum((Q(i, 255) * v for i, v in enumerate(bins)), Q(0))
    seen = F64.value(F64.nearest(mean))
    return [mean, int(seen < F64.value(F64.text("0.2"))), int(seen > F64.value(F64.text("0.8")))]


@ref("simd.sum", "SimdVec::sum", "f*", "f")
def _(*a):
    return [sum(a, Q(0))]


@ref("simd.dot", "SimdVec::dot", "2f*", "f")
def _(*a):
    return [dot(a[::2], a[1::2])]


@ref("simd.each", "SimdVec::scale, Soa3d::translate and SimdVec::add_assign: each times the first, plus it, and plus itself", "ff*", "f*")
def _(k, *a):
    return [x * k for x in a] + [x + k for x in a] + [x + x for x in a]


@ref("profiler.average_fps", "FrameProfiler::average_fps, of frames in nanoseconds", "i*", "d")
def _(*frames):
    return [Q(10**9 * len(frames), sum(frames))]


@ref("profiler.default_limit", "FrameProfiler::default: a frame at 60 Hz, in milliseconds", "", "d")
def _():
    return [Q(1000, 60)]


@ref("profiler.system_average", "FrameProfiler: the running average of a system, in nanoseconds", "i*", "n")
def _(first, *later):
    mean = Q(first)
    for t in later:
        mean += (t - mean) / 10
    return [mean]


@ref("profiler.slow_percentage", "FrameProfiler::slow_frame_percentage", "ii", "d")
def _(slow, total):
    return [Q(100 * slow, total)]


def printed(x, digits):
    """x with so many digits behind the point, as a whole number of the last one: rounded once, and a tie away from 0."""
    x *= 10**digits
    return whole(x + Q(1, 2))


@ref("profiler.system_text", "FrameProfiler::overlay_text: a system's nanoseconds as milliseconds, in thousandths", "i", "i")
def _(nanoseconds):
    return [printed(Q(nanoseconds, 10**6), 3)]


@ref("profiler.slow_text", "FrameProfiler::overlay_text: the slow frames in per cent, in tenths", "ii", "i")
def _(slow, total):
    return [printed(Q(100 * slow, total), 1)]


@ref("profiler.slow", "FrameProfiler::end_frame: how many frames pass a limit in milliseconds", "di*", "i")
def _(limit, *frames):
    return [sum(t > limit * 10**6 for t in frames)]


@ref("profiler.overlay", "FrameProfiler::overlay_text: frames a second, the average in ms and the worst, in hundredths; and average_frame_time", "i*", "3in")
def _(*frames):
    total = sum(frames)
    return [printed(Q(10**9 * len(frames), total), 0) if total else 0, printed(Q(total, 10**6 * len(frames)), 2), printed(Q(max(frames), 10**6), 2),
            Q(total, len(frames))]


# ── fluids.rs, dynamics.rs, biology.rs, physics.rs ───────────────────────────────────────────────────────────────────

@ref("fluid.emit", "FluidEmitter::particles_to_emit: the last tick's, and all", "fif*", "ii")
def _(rate, most, *ticks):
    waiting, last, total = Q(0), 0, 0
    for dt in ticks:
        waiting += max(rate * dt, Q(0))
        last = int(waiting)
        waiting -= last
        last = min(last, most)
        total += last
    return [last, total]


@ref("fluid.buoyancy", "FluidBody::compute_buoyancy", "fd3df", "3f")
def _(volume, density, x, y, z, part):
    weight = density * volume * limited(part, Q(0), Q(1))
    return [-g * weight for g in (x, y, z)]


@ref("thermal.apply_heat", "ThermalBody::apply_heat, again and again", "3dd*", "d")
def _(kelvin, specific, mass, *joules):
    for e in joules:
        kelvin = max(kelvin + e / (mass * specific), Q(0))
    return [kelvin]


class Thing:
    """Something with a temperature that melts and boils: `takes` are its J/(kg K) as a solid, a liquid and a gas, and it `stands` at
    the first or the second of its points, with the heat `stored` in what has gone over, or at none, 0."""
    def __init__(self, kelvin, takes, mass, points, heats, phase):
        self.kelvin, self.takes, self.mass, self.points, self.heats, self.phase = kelvin, takes, mass, points, heats, phase
        self.stands, self.stored = 0, Q(0)

    def ahead(self, up):
        """The heat until it begins to go over or is done with it, and None if that never comes."""
        if self.stands:
            return (self.mass * self.heats[self.stands - 1] if up else 0) - self.stored
        k = self.phase + up
        return (self.points[k - 1] - self.kelvin) * self.mass * self.takes[self.phase] if k in (1, 2) and self.points[k - 1] else None

    def change(self, up):
        if self.stands:
            self.phase, self.stands, self.stored = self.stands if up else self.stands - 1, 0, Q(0)
        else:
            self.stands = self.phase + up
            self.kelvin, self.stored = self.points[self.stands - 1], Q(0) if up else self.mass * self.heats[self.stands - 1]

    def give(self, q):
        while sign(q) != 0:
            up = sign(q) > 0
            need = self.ahead(up)
            if need is not None and not (less(q, need) if up else less(need, q)):
                self.change(up)
                q = q - need
                continue
            return self.put(q)

    def put(self, q):
        """Gives it heat that changes nothing else."""
        if self.stands:
            self.stored = self.stored + q
        else:
            self.kelvin = self.kelvin + q / (self.mass * self.takes[self.phase])
            if sign(self.kelvin) < 0:
                self.kelvin = Q(0)

    def settle(self):
        """What is hotter or colder than it can be has the heat for it, and that counts."""
        for up in (0, 1):
            need = self.ahead(up)
            if need is not None and not self.stands and (need < 0 if up else need > 0):
                self.change(up)
                self.give(-need)

    def ease(self):
        return Q(0) if self.stands else 1 / (self.mass * self.takes[self.phase])

    def says(self):
        whole = self.mass * self.heats[self.stands - 1] if self.stands else 0
        return [self.kelvin, self.stored / whole if whole else Q(0), self.stands, self.phase]


@ref("heat.given", "the port: what something is after it was given heat, or gave it away, again and again: how hot, how much of it has melted or boiled, whether it is at that, and what it is. From its temperature, its J/(kg K) as a solid, a liquid and a gas, its mass, both points with their J/kg, and what it was", "9did*", "2d2i")
def _(kelvin, solid, liquid, gas, mass, melts, melting, boils, boiling, phase, *joules):
    a = Thing(kelvin, (solid, liquid, gas), mass, (melts, boils), (melting, boiling), phase)
    for q in joules:
        a.settle()
        a.give(q)
    return a.says()


STEFAN_BOLTZMANN = D("5.670374419e-8")               # W/(m^2 K^4), CODATA 2018


def flowing(a, b, way, time):
    """Heat between two, or between one and what has always the same temperature, for some time: part by part, from one change to the
    next. In each part e^-x of the difference is left, and nothing from x = 600 on, as the port says."""
    while less(0, time):
        apart = (b.kelvin if isinstance(b, Thing) else b) - a.kelvin
        both = [a, b] if isinstance(b, Thing) else [a]
        if apart == 0:
            return
        ease, w = sum(t.ease() for t in both), way()
        x = w * ease * time
        flows = apart * (1 - (exp(-x) if less(x, 600) else 0)) / ease if ease else w * apart * time
        needs = [(abs(n), k) for k, t in enumerate(both) for n in [t.ahead((apart > 0) == (k == 0))] if n is not None]
        need, who = min(needs, default=(None, 0))
        if need is None or need * ease >= abs(apart) or less(flows if apart > 0 else -flows, need):
            for k, t in enumerate(both):
                t.put(-flows if k else flows)
            return
        time = time - (-ln(1 - need * ease / abs(apart)) / (w * ease) if ease else need / (w * abs(apart)))
        for k, t in enumerate(both):
            if k == who:
                t.change((apart > 0) == (k == 0))
            else:
                t.give(need if (apart > 0) == (k == 0) else -need)


@ref("heat.air", "the port: what something is after some time in air of a temperature, by Newton's law and by its glow, e s (T^4 - U^4), which is as at the beginning of each part of the time: the numbers of heat.given, and how warm the air is, s, m^2, W/(m^2 K) and emissivity", "9di5d", "2d2i")
def _(kelvin, solid, liquid, gas, mass, melts, melting, boils, boiling, phase, air, dt, area, exchange, emissivity):
    a = Thing(kelvin, (solid, liquid, gas), mass, (melts, boils), (melting, boiling), phase)
    a.settle()
    flowing(a, air, lambda: area * (exchange + emissivity * STEFAN_BOLTZMANN * (a.kelvin ** 2 + air ** 2) * (a.kelvin + air)), dt)
    return a.says()


@ref("heat.touch", "the port: what two are after they have touched for some time, each through half of itself with a side of the smaller one: s, and for each the numbers of heat.given, m^2 and W/(m K)", "d9di2d9di2d", "2d2i2d2i")
def _(dt, *numbers):
    (a, area_a, ka), (b, area_b, kb) = [(Thing(n[0], n[1:4], n[4], n[5:9:2], n[6:9:2], n[9]), n[10], n[11]) for n in (numbers[:12], numbers[12:])]
    a.settle(), b.settle()
    face = min(area_a, area_b) / 6
    hinders = sqrt(area_a / 6) / (2 * ka * face) + sqrt(area_b / 6) / (2 * kb * face)
    flowing(a, b, lambda: 1 / hinders, dt)
    return a.says() + b.says()


@ref("heat.cube", "the port: the area of a cube of this mass and density", "2d", "d")
def _(mass, density):
    volume = mass / density
    side = Q(*(round(n ** (1 / 3)) for n in (volume.numerator, volume.denominator)))
    return [6 * side ** 2 if side ** 3 == volume else 6 * power(volume, Q(2, 3))]


@ref("heat.kelvin", "the port: so many degrees Celsius in K", "f", "d")
def _(celsius):
    return [celsius + D("273.15")]


@ref("heat.celsius", "the port: so many K in degrees Celsius", "d", "f")
def _(kelvin):
    return [kelvin - D("273.15")]


@ref("wear.blow", "the port: the stress in the middle of something that is met, by Hertz's impact of two balls and Boussinesq's formula for a disc that presses on what is deep: E, nu, how deep its middle is, how far it reaches and kg; the same of the other one, but for its depth, with 0 for an E that doesn't give and for kg that nothing moves; and m/s", "10d", "d")
def _(e, nu, deep, reach, mass, other, nu2, reach2, mass2, speed):
    gives = (1 - nu ** 2) / e + ((1 - nu2 ** 2) / other if other else 0)
    light = sum(1 / m for m in (mass, mass2) if m)
    bent = 1 / reach + 1 / reach2
    disc = power(Q(15, 16) * speed ** 2 * gives / (light * bent ** 2), Q(1, 5))
    return [Q(4, 3) * disc * bent / gives / pi * (1 - power(1 + (disc / deep) ** 2, Q(-3, 2)))]


@ref("wear.damage", "the port: the damage that blows leave, by Basquin's law and Miner's rule: the strength, the slope, and the stresses", "did*", "d")
def _(strength, slope, *stresses):
    whole = Q(0)
    for s in stresses:
        if abs(s) * 10 >= strength:
            whole += min(abs(s) / strength, Q(1)) ** slope
    return [whole]


@ref("wings.force", "the port: the force on a wing to its front and above itself, by the lifting line up to its stall and by Viterna and Corrigan beyond: m^2, its drag, its aspect ratio, Oswald's number, its stall in radians, the air's kg/m^3, and how fast it goes to its front and above itself", "8d", "2d")
def _(area, cd0, ratio, oswald, stall, density, along, up):
    speed = sqrt(along * along + up * up)
    s, c = abs(up) / speed, abs(along) / speed
    slope = 2 * pi * ratio / (2 + sqrt(ratio * ratio + 4)) if ratio > 0 else 2 * pi

    def brakes(lift):
        return cd0 + lift * lift / (pi * ratio * oswald) if ratio > 0 and oswald > 0 else cd0 + 0 * lift
    if stall <= 0 or stall >= D("1.5") or not less(sin(stall), s):
        lift = slope * s
        drag = brakes(lift)
    else:
        most = min(D("1.11") + D("0.018") * ratio, D("2.01")) if ratio > 0 else D("1.11")
        ss, cs = sin(stall), cos(stall)
        there = slope * ss
        a2 = (there - most * ss * cs) * ss / (cs * cs)
        b2 = (brakes(there) - most * ss * ss) / cs
        lift = most * s * c + a2 * c * c / s
        drag = most * s * s + b2 * c
    much = density * area / 2 * speed
    way = (-1 if up > 0 else 1) * (-1 if along < 0 else 1)   # it is pushed to where the air goes
    return [-(way * lift * up + drag * along) * much, (way * lift * along - drag * up) * much]


@ref("wings.radians", "the port: degrees in radians", "d", "d")
def _(degrees):
    return [pi * (degrees / 180)]


@ref("wings.degrees", "the port: radians in degrees", "d", "d")
def _(radians):
    return [radians * 180 / pi]


def halved(times):
    """What is left of 1 after it was halved so many times: a Fraction for a whole number of them."""
    return Q(2) ** -int(times) if times == int(times) else power(2, -times)


def log2(x):
    """How often x is 2, a whole number where it is that."""
    k = x.numerator.bit_length() - x.denominator.bit_length()
    for whole_k in (k, k + 1, k - 1):
        if x == Q(2) ** whole_k:
            return Q(whole_k)
    return ln(x) / ln(2)


@ref("npc.fade", "the port: a feeling that is half as strong after so many seconds, or never for 0, after these times", "fdd*", "f")
def _(mood, half, *times):
    return [mood * halved(sum((max(t, Q(0)) for t in times), Q(0)) / half) if half > 0 else mood]


@ref("mind.decision_time", "Cognition::decision_time: Hick's law, how long it takes to choose among so many: b for each time that they are halved", "id", "d")
def _(choices, b):
    return [b * log2(Q(choices))]


@ref("mind.movement_time", "Cognition::movement_time: Fitts' law, how hard something is to hit that is so far away and so wide, in bits", "2d", "d")
def _(distance, width):
    return [log2(2 * distance / width)]


@ref("mind.retention", "Cognition::retention: Ebbinghaus' law, how much is still known after a time, by how firmly it was known", "2d", "d")
def _(time, stability):
    return [exp(-time / stability)]


@ref("drive.need", "the port: a need from 0 to 1 that is 1 after so many hours, or stays for 0, or sinks twice as fast, for -2: how strong it is after these seconds of the world", "ffid*", "f")
def _(level, hours, way, *times):
    if hours > 0:
        for t in times:
            level = limited(level + way * t / (3600 * hours), Q(0), Q(1))
    return [level]


@ref("drive.fear", "the port: how afraid somebody is after some seconds, half as much every 25, or by how near a threat is, of what is noticed at so many metres", "fdf6f", "f")
def _(fear, dt, notices, *places):
    far = sqrt(sum((a - b) ** 2 for a, b in zip(places[:3], places[3:])))
    fades = fear * halved(dt / 25)
    if not less(far, notices):
        return [fades]
    near = 1 - far / notices
    return [near if less(fades, near) else fades]


@ref("drive.strongest", "the port: which of nine drives is the strongest, by how strong each is and how much it counts; one below 0.2 doesn't, the one that it was stays if no other is stronger, and else it is the first of them; or -1", "18fi", "i")
def _(*a):
    pull = [a[k] * a[9 + k] if a[k] >= D("0.2") else None for k in range(9)]
    there = [k for k in range(9) if pull[k] is not None and pull[k] > 0]
    if not there:
        return [-1]
    most = max(pull[k] for k in there)
    return [a[18] if a[18] in there and pull[int(a[18])] == most else next(k for k in there if pull[k] == most)]


@ref("plant.mature", "PlantState::mature: leaf, stem and root", "d", "3d")
def _(height):
    return [D("0.1") * height, D("0.5") * height, D("0.3") * height]


@ref("plant.total_mass", "PlantState::above_ground_mass and total_mass", "3d", "2d")
def _(leaf, stem, root):
    return [leaf + stem, leaf + stem + root]


def crowded(n, most, x):
    """How many there are of n, of whom there is room for `most`, once they would be e^x times as many with room for all."""
    return most if n == most else most * n / (n + (most - n) * exp(-x))


@ref("germs.count", "the port: Verhulst's law, how many germs there are after these seconds, by their number, how fast they multiply in an hour, and how many there is room for; those that die do so without regard to room", "3dd*", "d")
def _(n, rate, most, *times):
    x = rate * sum(times, Q(0)) / 3600
    return [n * exp(x) if rate < 0 else crowded(n, most, x)]


@ref("germs.rate", "the port: how fast those multiply who are twice as many after so many hours", "f", "d")
def _(hours):
    return [ln(2) / hours]


@ref("decay.activity", "the port: how active something is after these seconds, by its activity at first and its half-life in seconds", "2dd*", "d")
def _(activity, half_life, *times):
    return [activity * halved(sum(times, Q(0)) / half_life)]


@functools.lru_cache(maxsize=None)
def day_light(day, latitude):
    """What a day of the year, 1 to 365, leaves of growth, an f64 as vanaspati gives it (its season.cyr): from nothing at 8 hours
    of daylight to all of it at 16. Its declination is Cooper's of 1969 with 23.44 degrees, and the day ends when the sun's middle sets."""
    where = limited(latitude, -D("89.99"), D("89.99"))
    a, b = math.radians(where), math.radians(23.44 * math.sin(math.tau * (284 + day) / 365))
    noon = -math.tan(a) * math.tan(b)                 # the cosine of how far the sun turns until it sets, nearly
    turn = pi / 180
    declination = D("23.44") * sin(2 * pi * Q(284 + day, 365)) * turn
    up, across = sin(where * turn) * sin(declination), cos(where * turn) * cos(declination)
    # Exact numbers take long, and tell only where the nearly right ones can't.
    if noon > 1.000001 or (noon > 0.999999 and not less(-across, up)):
        return Q(0)                                  # the sun doesn't come up
    if noon < -1.000001 or (noon < -0.999999 and not less(up, across)):
        return Q(1)                                  # nor does it set
    light = (24 * atan2(sqrt(across * across - up * up), -up) / pi - 8) / 8
    nearly = math.acos(min(max(noon, -1), 1)) * 3 / math.pi - 1
    if nearly < -0.000001 or (nearly < 0.000001 and less(light, 0)):
        return Q(0)
    if nearly > 1.000001 or (nearly > 0.999999 and less(1, light)):
        return Q(1)
    return F64.value(F64.nearest(light))


@ref("plant.light", "the port: how many days of full light there are for plants at a latitude, from a day of the year on, 1 to 365 and its part, after so many seconds and for so many", "4d", "d")
def _(latitude, day, after, seconds):
    at = day - 1 + after / 86400
    end = at + seconds / 86400
    total = Q(0)
    years = (end - at) // 365
    if years > 0:
        total += years * sum(day_light(k, latitude) for k in range(1, 366))
        end -= 365 * years
    while at < end:
        k = at.numerator // at.denominator
        to = min(Q(k + 1), end)
        total += (to - at) * day_light(k % 365 + 1, latitude)
        at = to
    return [total]


@ref("plant.rate", "the port: how fast a plant grows in a day of full light that is at 95 % of its height after so many years, from a hundredth of it, by how many such days a year has", "2d", "d")
def _(years, light):
    return [ln(99 * 19) / (years * light)]


@ref("plant.height", "the port: how tall a plant is, by how tall it can get, its height at first, how fast it grows in a day of full light, how much water it has, and these days of full light", "4dd*", "d")
def _(most, height, rate, water, *days):
    return [crowded(height, most, rate * limited(water / D("0.56"), Q(0), Q(1)) * sum(days, Q(0)))]


@ref("plant.tree_rate", "the port: how fast a tree grows in a day of full light that is at 95 % of its height after so many years from nothing on, by how many such days a year has, on a curve of this shape", "3d", "d")
def _(years, light, shape):
    return [-ln(1 - exp(ln(D("0.95")) / shape)) / (years * light)]


@ref("plant.tree", "the port: how tall a tree is on forestry's curve, by how tall it can get, its height at first, how fast it grows in a day of full light, how much water it has, the shape, and these days of full light", "5dd*", "d")
def _(most, height, rate, water, shape, *days):
    """By how long it would have taken from nothing on, as far as it isn't too tall."""
    x = rate * limited(water / D("0.56"), Q(0), Q(1)) * sum(days, Q(0))
    if height == most or x == 0:
        return [height]
    far = exp(ln(height / most) / shape)
    return [most * exp(shape * ln(1 - (1 - far) * exp(-x)))]


@ref("plant.shown", "the port: how large a plant is shown whose size is that of the grown one, by its height and how tall it can get", "f2d", "f")
def _(size, height, most):
    return [size * height / most]


@ref("runner.effort", "the port: how many times as much somebody of this mass uses up as at rest who goes so far across and up in these seconds", "f3d", "d")
def _(mass, across, up, seconds):
    # Taylor, Heglund and Maloiy 1982, by the mass and the speed; Margaria 1968, a quarter of what climbing takes lifts;
    # Kleiber 1961, 70 kcal a day at rest for each kg^0.75.
    if across == 0 and up <= 0:
        return [Q(1)]
    going = D("10.7") * power(mass, -D("0.316")) * across / seconds + D("6.03") * power(mass, -D("0.303"))
    climbing = 4 * D("9.80665") * max(up, Q(0)) / seconds
    effort = (going + climbing) / (Q(70 * 4184, 86400) * power(mass, -Q(1, 4)))
    return [effort if less(1, effort) else Q(1)]


@ref("runner.tired", "the port: how tired somebody is, from 0 to 1, by the two reserves that they have at first, after these efforts, each for so many seconds", "2d2d*", "f")
def _(quick, long, *steps):
    # rasayan's: the quick reserve comes back by half in half a minute, and is used by 0.25 a minute for each MET above 6.
    for effort, seconds in zip(steps[::2], steps[1::2]):
        minutes = seconds / 60
        above = max(effort - 6, Q(0))
        back, use = 2 * ln(2), D("0.25") * above
        rest = back / (back + use) if use else Q(1)   # where it goes
        quick = rest + (quick - rest) * exp(-(back + use) * minutes)
        net = D("0.0006") * (effort - 1) + D("0.00025") * above ** 2 - (D("0.001") if effort <= D("1.5") else 0)
        long = limited(long - net * minutes, Q(0), Q(1))
    return [1 - (quick if less(quick, long) else long)]


# ── astronomy.rs ─────────────────────────────────────────────────────────────────────────────────────────────────────

def turned(turns):
    """The sine and the cosine of so many turns, a Fraction; exact ones at each quarter."""
    turns = turns % 1
    if (4 * turns).denominator == 1:
        return ((Q(0), Q(1)), (Q(1), Q(0)), (Q(0), Q(-1)), (Q(-1), Q(0)))[int(4 * turns)]
    return sin(2 * pi * turns), cos(2 * pi * turns)


@ref("planet.place", "the port: where something on an ellipse is after these seconds, by half of its longest way across, its eccentricity, its tilt, the true anomaly at first, and the seconds that it takes to go round; and its true anomaly then", "5dd*", "3fd")
def _(radius, e, tilt, anomaly, period, *times):
    narrow, turns = sqrt(1 - e * e), sum(times, Q(0)) / period
    # Whoever begins at the nearest point is there again after whole turns, and across from it after half ones; on a circle a turn
    # is as long everywhere.
    if anomaly == 0 and (e == 0 or (2 * turns).denominator == 1):
        s, c = turned(turns)
        x, y, now = c - e, s, 2 * pi * (turns % 1)
    elif turns.denominator == 1:                     # nothing has changed
        far = (1 - e * e) / (1 + e * cos(anomaly))
        x, y, narrow = far * cos(anomaly), far * sin(anomaly), 1
        now = anomaly - 2 * pi * whole(anomaly / (2 * pi)) if anomaly < 0 or anomaly > 6 else anomaly
    else:
        first = atan2(narrow * sin(anomaly), e + cos(anomaly))
        at = kepler(first - e * sin(first) + 2 * pi * turns, e)
        x, y = cos(at) - e, narrow * sin(at)
        now = atan2(y, x)
        now = now if not less(now, 0) else now + 2 * pi
    return [radius * x, radius * y * sin(tilt), -(radius * y * cos(tilt)), now]


@ref("planet.period", "the port: in how many seconds something goes round another by Kepler's third law, by half of its longest way across and both masses", "3d", "d")
def _(radius, mass, other):
    # Newton's constant, 6.67430e-11 by CODATA 2018 and 2022.
    return [2 * pi * sqrt(radius ** 3 / (D("6.67430e-11") * (mass + other)))]


def declination(days):
    """How far north the sun is, in turns, by the days since the beginning of a year: badal's formula, which counts from noon to noon."""
    return -(D("23.44") * turned((days + D("10.5")) / 365)[1]) / 360


@ref("sky.sun", "the port: the way to the sun, east, up and south, by the latitude in degrees, the day of the year with its part, and the seconds since", "3d", "3d")
def _(latitude, day, seconds):
    days = day - 1 + seconds / 86400
    (up, north), tilt = turned(latitude / 360), 2 * pi * declination(days)
    west, noon = turned(days - Q(1, 2))
    s, c = sin(tilt), cos(tilt)
    return [-(c * west), up * s + north * c * noon, up * c * noon - north * s]


def dimmed(clouds):
    """What clouds leave of the light of the sun and the sky together, 1 - 0.75 n^3.4: Kasten and Czeplak, 1980."""
    return 1 - D("0.75") * power(clouds, D("3.4")) if clouds > 0 else Q(1)


@ref("sky.light", "the port: how brightly the sun shines, 1 when it is overhead in a clear sky, by the sine of its height and how much of the sky is cloudy", "2d", "f")
def _(up, clouds):
    if up <= 0:
        return [Q(0)]
    clouds = limited(clouds, Q(0), Q(1))
    # Kasten and Young, 1989: how much air there is in its way; Meinel and Meinel, 1976: 0.7^(air^0.678) gets through. While it
    # sets, which takes its own width of 0.0093, less and less of it is there.
    zenith = atan2(sqrt(1 - up * up), up) * 180 / pi
    air = 1 / (up + D("0.50572") * power(D("96.07995") - zenith, -D("1.6364")))
    straight = lambda n: (1 - D("0.9") * n) / ((1 - D("0.9") * n) + (D("0.1") + D("0.85") * n))
    there = min(up / D("0.0093"), Q(1))
    return [there * power(D("0.7"), power(air, D("0.678")) - 1) * dimmed(clouds) * (straight(clouds) / straight(Q(0)))]


@ref("sky.color", "the port: the colour of the sky, red, green and blue, and how much light comes from all of it, by the sine of the sun's height and the clouds", "2d", "4f")
def _(up, clouds):
    day = limited((up + D("0.1")) / D("0.3"), Q(0), Q(1))
    clouds = limited(clouds, Q(0), Q(1))
    night, clear, grey = (D("0.01"), D("0.01"), D("0.015")), (D("0.25"), D("0.45"), D("0.8")), (D("0.55"), D("0.57"), D("0.6"))
    return [n + (c + (g - c) * clouds - n) * day for n, c, g in zip(night, clear, grey)] + [D("0.03") + D("0.32") * day]


@ref("weather.temperature", "the port: how warm it is where so many K were said for a day as the mean of day and night, by the latitude, that day, the seconds since, and the clouds; nothing is colder than 0 K", "5d", "d")
def _(said, latitude, day, seconds, clouds):
    then, now = day - 1, day - 1 + seconds / 86400
    clouds = limited(clouds, Q(0), Q(1))
    up, across = turned(latitude / 360)
    # The year: 27 K times the sine of the latitude (Gorczynski, 1920), warmest on day 201. The day: warmest at three in the
    # afternoon, by six hours of what the sun gives at noon and not at midnight into a kilometre of air (badal).
    year = D("13.5") * up * (turned((now - 200) / 365)[1] - turned((then - 200) / 365)[1])
    tilt = 2 * pi * declination(now)
    noon, midnight = up * sin(tilt) + across * cos(tilt), up * sin(tilt) - across * cos(tilt)
    over = lambda x: x if less(0, x) else Q(0)
    gives = 1361 * D("0.75") * D("0.77") * dimmed(clouds) * (over(noon) - over(midnight))
    span = gives * (1 - clouds / 2) * 21600 / (1000 * D("1.225") * 1005)
    return [over(said + year + span / 2 * turned(now - Q(15, 24))[1])]


@ref("weather.change", "the port: what a number of the weather is, on the way from one to another in so many hours, after these seconds; and all of it together in that time, times hours", "3dd*", "2d")
def _(old, new, hours, *times):
    gone = sum(times, Q(0)) / 3600
    on = min(gone, max(hours, Q(0)))
    part = on / hours if hours > 0 else Q(1)
    return [old + (new - old) * part, on * (old + (new - old) * part / 2) + (gone - on) * new]


@ref("weather.here", "the port: a number of the weather at a place, where it is as at first but for the climates around it, each with its place, its reach and its number: the widest first, and each fades in the last fifth of its reach", "4f5f*", "d")
def _(x, y, z, base, *zones):
    rows = [zones[k:k + 5] for k in range(0, len(zones), 5)]
    for a, b, c, reach, value in sorted(rows, key=lambda r: -r[3] if r[3] > 0 else -Q(10) ** 40):
        part = Q(1)
        if reach > 0:
            left = 5 - 5 * sqrt((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2) / reach
            part = Q(0) if not less(0, left) else left if less(left, 1) else Q(1)
        base = value if isinstance(part, Q) and part == 1 else base + (value - base) * part
    return [base]


@ref("weather.wind", "the port: a wind of this speed that comes from there, in radians from north to the east: how fast the air goes to the east and to the south", "2d", "2d")
def _(speed, way):
    return [-(speed * sin(way)), speed * cos(way)]


@ref("weather.way", "the port: and the other way round, its speed and where it comes from", "2f", "2d")
def _(east, south):
    if east == 0 and south == 0:
        return [Q(0), Q(0)]
    way = atan2(-east, south)
    return [sqrt(east * east + south * south), way if not less(way, 0) else way + 2 * pi]


@ref("weather.push", "the port: how much faster the air makes a body in a step, by its mass, the area that it has against the air, how fast it goes through the air, and the seconds", "6d", "3d")
def _(mass, area, x, y, z, dt):
    # Half the air's density at sea level, 1.225 kg/m³, for what brakes like a cube, and all of the time at once: v / (1 + k v t).
    k = D("1.225") * area / (2 * mass) * sqrt(x * x + y * y + z * z) * dt
    return [-(v * (k / (1 + k))) for v in (x, y, z)]


@ref("weather.water", "the port: how wet the soil is, 1 when it is full, after so many millimetres of rain", "dd*", "d")
def _(water, *rain):
    return [max(water, min(water + sum(rain, Q(0)) / 150, Q(1)))]


@ref("physics.debug_shape", "PhysicsEngine::debug_shapes: where a collider is", "7d", "3d")
def _(x, y, z, turn, ox, oy, oz):
    s, c = sin(turn), cos(turn)
    return [x + ox * c - oy * s, y + ox * s + oy * c, z + oz]


def swung(x, y, z, degrees):
    """Where a turn around an axis brings the three axes: Rodrigues' formula. Written as a root, what is rational is seen to be."""
    far2 = x * x + y * y + z * z
    if not far2:
        return [[Q(1), Q(0), Q(0)], [Q(0), Q(1), Q(0)], [Q(0), Q(0), Q(1)]]
    degrees %= 360
    c = {0: Q(1), 60: Q(1, 2), 90: Q(0), 120: Q(-1, 2), 180: Q(-1), 240: Q(-1, 2), 270: Q(0), 300: Q(1, 2)}.get(degrees)
    if c is None:
        c, s = cos(degrees * pi / 180), sin(degrees * pi / 180) / sqrt(far2)
    else:
        s = sqrt((1 - c * c) / far2) * (1 if degrees <= 180 else -1)
    a, less_ = (x, y, z), [[Q(0), z, -y], [-z, Q(0), x], [y, -x, Q(0)]]
    return [[a[i] * a[k] / far2 + s * less_[k][i] + (int(i == k) - a[i] * a[k] / far2) * c for i in range(3)] for k in range(3)]


def climbed(a):
    """An entity as a scene has it, seen from all that it hangs on, the nearest one first: where it is, how long each of its axes
    is there, whether that is mirrored, and the axes, as the world sees them."""
    at, axes, own = list(a[:3]), swung(*a[3:7]), a[7:10]
    mirrored = [1 if s >= 0 else -1 for s in own]
    above = [[Q(int(i == k)) for i in range(3)] for k in range(3)]     # three columns, without the entity itself
    for k in range(10, len(a), 10):
        sizes, (x, y, z, w), to = a[k:k + 3], a[k + 3:k + 7], a[k + 7:k + 10]
        n = x * x + y * y + z * z + w * w or Q(1)
        w2 = w * w if any((x, y, z)) else n                            # no turn at all, also without any length
        turn = [[w2 + x * x - y * y - z * z, 2 * (w * z + x * y), 2 * (x * z - w * y)], [2 * (x * y - w * z), w2 + y * y - x * x - z * z, 2 * (y * z + w * x)],
                [2 * (x * z + w * y), 2 * (y * z - w * x), w2 + z * z - x * x - y * y]]
        def through(v):
            return [sum((turn[c][r] * sizes[c] * v[c] / n for c in range(3)), Q(0)) for r in range(3)]
        at = [p + q for p, q in zip(through(at), to)]
        above = [through(v) for v in above]
        mirrored = [m * (1 if s >= 0 else -1) for m, s in zip(mirrored, sizes)]
    seen = [[sum((above[c][r] * v[c] for c in range(3)), Q(0)) * s for r in range(3)] for v, s in zip(axes, own)]
    # A turn makes nothing longer, so what is as large each way above leaves a size of the entity's own as it is.
    grown = [[dot(u, v) for v in above] for u in above]
    size = []
    for v, s in zip(axes, own):
        rest = sum(((grown[i][j] - (grown[0][0] if i == j else 0)) * v[i] * v[j] for i in range(3) for j in range(3)), Q(0))
        size.append(sqrt((grown[0][0] + rest) * s * s))
    return at, size, mirrored, seen


@ref("physics.scene_body", "apply_physics_def, with what 1.1.0 leaves out: a body's place, its turn around z and its size, from a scene and all above it, the nearest one first", "3d4d3f10f*", "7d")
def _(*a):
    """How the world sees the entity's axes tells all of it. The upright one says how far it is turned in the picture, or if that
    points out of it the one to the right. Whichever of the two is then mirrored makes up for what a turn can't do."""
    at, size, mirrored, seen = climbed(a)
    (rx, ry), (ux, uy) = seen[0][:2], seen[1][:2]
    if sign(ux) or sign(uy):
        turn = atan2(-ux * mirrored[1], uy * mirrored[1])
        way = sign(rx * uy - ry * ux)
        if way:
            mirrored[0] = mirrored[1] * way
    else:
        turn = atan2(ry * mirrored[0], rx * mirrored[0]) if sign(rx) or sign(ry) else Q(0)
    return at + [turn] + [m * s for m, s in zip(mirrored, size)]


@ref("physics3.outline", "PhysicsEngine::debug_shapes in 3D: where a collider is on a body, by the body's place and its turn, a quaternion, and the offset", "3d4d3d", "3d")
def _(px, py, pz, x, y, z, w, *o):
    n = x * x + y * y + z * z + w * w
    rows = [[w * w + x * x - y * y - z * z, 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (w * z + x * y), w * w + y * y - x * x - z * z, 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), w * w + z * z - x * x - y * y]]
    return [p + dot(row, o) / n for p, row in zip((px, py, pz), rows)]


@ref("physics3.unit", "the port: a quaternion that a game writes, brought to length 1", "4d", "4d")
def _(*q):
    return [x / sqrt(dot(q, q)) for x in q]


@ref("physics3.scene_body", "the port: a body in 3D, its place, its turn as a quaternion and its size, from a scene and all above it, the nearest one first", "3d4d3f10f*", "10d")
def _(*a):
    """The turns on the way up, one after the other, as Hamilton's product of quaternions. What hangs on something mirrored is
    seen in that mirror, where a turn around an axis goes the other way around the axis's image."""
    at, size, mirrored, _seen = climbed(a)
    far2, degrees = dot(a[3:6], a[3:6]), a[6] % 720
    if not far2:
        q, n = [Q(0), Q(0), Q(0), Q(1)], Q(1)
    elif degrees % 180 == 90:                        # the sine and cosine of half the angle are alike, but for their signs
        q, n = [v if degrees < 360 else -v for v in a[3:6]] + [sqrt(far2) * (1 if degrees in (90, 630) else -1)], far2 * 2
    else:                                            # by the cosine of the whole, which can be rational, and with roots of all of it
        whole_ = {0: Q(1), 60: Q(1, 2), 120: Q(-1, 2), 180: Q(-1), 240: Q(-1, 2), 300: Q(1, 2)}.get(degrees % 360)
        if whole_ is None:
            s, c = sin(degrees * pi / 360) / sqrt(far2), cos(degrees * pi / 360)
        else:
            s, c = sqrt((1 - whole_) / 2 / far2) * (1 if degrees < 360 else -1), sqrt((1 + whole_) / 2) * (1 if degrees < 180 or degrees > 540 else -1)
        q, n = [v * s for v in a[3:6]] + [c], Q(1)
    def after(a, b):
        """Hamilton's product: the turn b, and then a."""
        (x, y, z, w), (i, j, l, r) = a, b
        return [w * i + x * r + y * l - z * j, w * j + y * r + z * i - x * l, w * l + z * r + x * j - y * i, w * r - x * i - y * j - z * l]
    def mirrored_by(q, flip):
        return [v * f * flip[0] * flip[1] * flip[2] for v, f in zip(q, flip)] + [q[3]]
    # First all that is above, which is rational, so that what cancels out there is seen to be 0.
    above, flips = [Q(0), Q(0), Q(0), Q(1)], [1, 1, 1]
    for k in range(10, len(a), 10):
        flip, turn = [1 if v >= 0 else -1 for v in a[k:k + 3]], a[k + 3:k + 7]
        turn = turn if any(turn) else [Q(0), Q(0), Q(0), Q(1)]
        above = after(turn, mirrored_by(above, flip))
        flips, n = [f * g for f, g in zip(flips, flip)], n * dot(turn, turn)
    q = after(above, mirrored_by(q, flips))
    # q and -q are the same turn. This is the one that ends above 0, or that has its first number above it.
    way = sign(q[3]) or sign(q[0]) or sign(q[1]) or sign(q[2])
    return at + [way * v / sqrt(n) for v in q] + [m * s for m, s in zip(mirrored, size)]


def under(chain):
    """Somebody who isn't turned, at the middle of what it hangs on, the nearest one first: its three axes, where it is, and whether
    each axis is mirrored. All of it is rational."""
    at, _size, mirrored, seen = climbed([Q(0)] * 7 + [Q(1)] * 3 + list(chain))
    return seen, at, mirrored


def solved(columns, to):
    """x, y and z of such a one for a place: the three equations by their inverse, or None when something is flat."""
    a, b, c = columns
    whole_ = dot(a, cross(b, c))
    return [dot(to, n) / whole_ for n in (cross(b, c), cross(c, a), cross(a, b))] if whole_ else None


def seen_there(place, columns, at):
    """Where a place is for somebody who hangs there. On a card, which has no depth, it has its x and y, and on a line none."""
    to = [p - q for p, q in zip(place, at)]
    own = solved(columns, to)
    if own is None and not any(columns[2]):
        own = solved(columns[:2] + [[Q(0), Q(0), Q(1)]], to)
        own = own and own[:2] + [Q(0)]
    return own or [Q(0)] * 3


def mixed(a, b, u, v):
    """a·root(u) + b·root(v), where what cancels out is seen to be 0."""
    if _exactly(u) and _exactly(v) and a * b < 0 and a * a * u == b * b * v:
        return Q(0)
    return (a * sqrt(u) if a else Q(0)) + (b * sqrt(v) if b else Q(0))


@ref("physics.shown", "the port: where the picture of a body in 2D is, and how it is turned, a part of the way from one place to another, from how its entity was turned and what that hangs on, the nearest one first", "4d4dd4f10f*", "7f")
def _(*a):
    """The body's turn says where the entity's upright axis points in the picture, or the one to the right when the upright one points
    straight out of it. What the entity hangs on says which way that is there, and around its parent's z it is turned so far."""
    place, own, chain = [p + (q - p) * a[8] for p, q in zip(a[:4], a[4:8])], a[9:13], a[13:]
    columns, at, mirrored = under(chain)
    here = seen_there(place[:3], columns, at)
    x, y, z, w = own if own[0] or own[1] else (Q(0), Q(0), Q(0), Q(1))
    which, axis = 1, (2 * (x * y - w * z), w * w - x * x + y * y - z * z, 2 * (y * z + w * x))
    if not axis[0] and not axis[1]:
        which, axis = 0, (w * w + x * x - y * y - z * z, 2 * (w * z + x * y), 2 * (x * z - w * y))
    (ax, ay), (bx, by), (cx, cy) = (c[:2] for c in columns)
    plane = ax * by - ay * bx
    if not plane or axis[2] and (cx or cy):
        return here + list(own)
    # Everything here is a sine times one fraction and a cosine times another: (sine's, cosine's).
    goal = ((Q(-1), Q(0)), (Q(0), Q(1))) if which else ((Q(0), Q(1)), (Q(1), Q(0)))
    way = mirrored[which] * (1 if plane > 0 else -1)
    there = [[way * (p * goal[0][k] + q * goal[1][k]) for k in range(2)] for p, q in ((by, -bx), (-ay, ax))]
    s, c = (Q(0), Q(1)) if not place[3] else (sin(place[3]), cos(place[3]))
    def told(p, q):
        out = [u * v for u, v in ((p, s), (q, c)) if u and not (_exactly(v) and v == 0)]
        return sum(out[1:], out[0]) if out else Q(0)
    along = told(*(axis[0] * there[0][k] + axis[1] * there[1][k] for k in range(2)))
    aside = told(*(axis[0] * there[1][k] - axis[1] * there[0][k] for k in range(2)))
    if _exactly(aside) and not aside:
        cosine = Q(1 if sign(along) > 0 else -1)
    elif _exactly(along) and not along:
        cosine = Q(0)
    else:
        cosine = along / sqrt(along * along + aside * aside)
    half = 1 if sign(aside) >= 0 else -1                   # which way around; half a turn is one to the left
    less_, more = (1 - cosine) / 2, (1 + cosine) / 2
    length = sqrt(x * x + y * y + z * z + w * w)
    return here + [mixed(p, half * q, more, less_) / length for p, q in ((x, -y), (y, x), (z, w), (w, -z))]


@ref("physics3.shown", "the port: the same in 3D, where the picture is turned as the body is", "7d7dd10f*", "7f")
def _(*a):
    """Along the straight line between the two quaternions, by the nearer one of the two that are the later turn."""
    part, chain = a[14], a[15:]
    columns, at, _mirrored = under(chain)
    here = seen_there([p + (q - p) * part for p, q in zip(a[:3], a[7:10])], columns, at)
    first, last = a[3:7], a[10:14]
    last = [-v for v in last] if dot(first, last) < 0 else last
    q = [u + (v - u) * part for u, v in zip(first, last)]
    def after(a, b):
        (x, y, z, w), (i, j, l, r) = a, b
        return [w * i + x * r + y * l - z * j, w * j + y * r + z * i - x * l, w * l + z * r + x * j - y * i, w * r - x * i - y * j - z * l]
    # From the top down each turn is taken back, and what is mirrored there looked at in the mirror.
    for k in range(len(chain) - 10, -1, -10):
        x, y, z, w = chain[k + 3:k + 7] if any(chain[k + 3:k + 7]) else (Q(0), Q(0), Q(0), Q(1))
        flip = [1 if v >= 0 else -1 for v in chain[k:k + 3]]
        q = after([-x, -y, -z, w], q)
        q = [v * f * flip[0] * flip[1] * flip[2] for v, f in zip(q, flip)] + [q[3]]
    way = sign(q[3]) or sign(q[0]) or sign(q[1]) or sign(q[2])
    return here + [way * v / sqrt(dot(q, q)) for v in q]


def main():
    if len(sys.argv) == 1:
        for r in REFS.values():
            print(f"{r.name:28}{r.args:16}{r.out:8}{r.rust}")
        return
    name, words = sys.argv[1], sys.argv[2:]
    if name not in REFS:
        sys.exit(f"there is no reference {name}")
    forms = {"f": F32, "d": F64}
    bits = [w if k == "s" else int(w, 0) if k == "i" or w.startswith("0x") else forms[k].text(w) for k, w in zip(kinds(REFS[name].args, len(words)), words)]
    out = results(name, bits)
    for i, (k, x) in enumerate(zip(kinds(REFS[name].out, len(out)), out)):
        print(i, x if k == "i" else f"{float(x)} units" if k == "n" else x.exact if k == "w" else forms[k].show(forms[k].nearest(x)))


if __name__ == "__main__":
    main()
