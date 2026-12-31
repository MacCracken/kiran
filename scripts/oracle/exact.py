"""Exact numbers for the oracle (docs/adr/006-one-error-limit.md): the formats f32 and f64, real numbers with proven bounds,
and the judge of the one limit. Standard library only, and no float arithmetic: whatever is computed here is a fraction or
a pair of whole numbers that a value lies between.

    F32, F64                the formats: .value(bits), .nearest(x), .around(x), .within(bits, x), .bits(text)
    Real                    a number that can be asked for bounds as narrow as one likes; a Fraction where it is one
    sqrt exp ln power sin cos tan pi      of a Fraction or a Real
    kepler(m, e)            where somebody is on an ellipse, by Kepler's equation
    less(a, b), whole(x)    decisions: whether a is below b, and the largest whole number that is not above x
"""
import math
from fractions import Fraction

LIMIT = 1 << 15                                      # digits after which a decision is given up: the two sides are equal


def _exactly(x):
    return isinstance(x, (Fraction, int)) and not isinstance(x, bool)


class Undecided(Exception):
    """Two numbers agree in more than LIMIT binary digits, so which is larger can't be told."""


# ── real numbers ─────────────────────────────────────────────────────────────────────────────────────────────────────

def _down(n, d):
    return n // d


def _up(n, d):
    return -(-n // d)


class Real:
    """A real number as a function: bounds(p) are whole numbers (low, high) with low <= x·2^p <= high."""

    def __init__(self, bounds):
        self._bounds, self._known = bounds, {}

    def bounds(self, p):
        if p not in self._known:
            low, high = self._bounds(p)
            assert low <= high
            self._known[p] = low, high
        return self._known[p]

    def __add__(self, o):
        return _add(self, o)

    __radd__ = __add__

    def __neg__(self):
        return Real(lambda p: tuple(-x for x in reversed(self.bounds(p))))

    def __sub__(self, o):
        return _add(self, -_real(o))

    def __rsub__(self, o):
        return _add(o, -self)

    def __mul__(self, o):
        return _mul(self, o)

    __rmul__ = __mul__

    def __truediv__(self, o):
        return _mul(self, 1 / Fraction(o) if _exactly(o) else _inverse(o))

    def __rtruediv__(self, o):
        return _mul(o, _inverse(self))

    def __pow__(self, n):
        out, square = Fraction(1), self
        while n:
            if n & 1:
                out = _mul(square, out)
            square, n = _mul(square, square), n >> 1
        return out


def _real(x):
    if isinstance(x, Real):
        return x
    if not _exactly(x):
        raise TypeError(f"{x!r} is no exact number")
    x = Fraction(x)

    def bounds(p):
        n, d = (x.numerator << p, x.denominator) if p >= 0 else (x.numerator, x.denominator << -p)
        return _down(n, d), _up(n, d)
    return Real(bounds)


def _add(a, b):
    a, b = _real(a), _real(b)

    def bounds(p):
        (x, y), (u, v) = a.bounds(p + 2), b.bounds(p + 2)
        return _down(x + u, 4), _up(y + v, 4)
    return Real(bounds)


def _size(x):
    """n with |x| < 2^n."""
    low, high = x.bounds(8)
    return max(abs(low), abs(high)).bit_length() - 8 + 1


def _mul(a, b):
    if _exactly(a) and _exactly(b):
        return Fraction(a) * b
    if (_exactly(a) and a == 0) or (_exactly(b) and b == 0):
        return Fraction(0)
    a, b = _real(a), _real(b)

    def bounds(p):
        q = p + max(_size(a), _size(b), 0) + 4
        (x, y), (u, v) = a.bounds(q), b.bounds(q)
        ends = x * u, x * v, y * u, y * v
        s = 2 * q - p
        return _down(min(ends), 1 << s), _up(max(ends), 1 << s)
    return Real(bounds)


def _inverse(a):
    a = _real(a)

    def bounds(p):
        q = 64
        while True:                                  # until 0 is out of the bounds, with room to spare
            low, high = a.bounds(q)
            if low > 1 << 32 or high < -1 << 32:
                break
            q *= 2
            if q > LIMIT:
                raise Undecided("division by what may be 0")
        q = max(q, p + 2 * max(0, q - min(abs(low), abs(high)).bit_length() + 1) + 8)
        low, high = a.bounds(q)
        n = 1 << (p + q)
        return _down(n, high), _up(n, low)
    return Real(bounds)


def sqrt(x):
    """The root of a number that is not negative; a Fraction where it is one."""
    if _exactly(x):
        x = Fraction(x)
        n, d = math.isqrt(x.numerator), math.isqrt(x.denominator)
        if n * n == x.numerator and d * d == x.denominator:
            return Fraction(n, d)
    x = _real(x)

    def bounds(p):
        low, high = x.bounds(2 * p + 8)
        return _down(math.isqrt(max(low, 0)), 16), _up(math.isqrt(high) + 1, 16)
    return Real(bounds)


def _series(p, low, high, step):
    """Sums terms for both ends of an argument in fixed point; step(x) gives the bounds for one end."""
    a, b = step(low, p), step(high, p)
    return min(a[0], b[0]), max(a[1], b[1])


def _exp_small(x, p):
    """Bounds of e^(x/2^p)·2^p for |x| <= 2^p / 2: Taylor's sum, and twice its last term for the rest."""
    total, term, n = 1 << p, 1 << p, 0
    while term:
        n += 1
        term = abs(term) * abs(x) // (n << p) * (-1 if x < 0 and n & 1 else 1)
        total += term
    return total - 2 * n - 4, total + 2 * n + 4       # each term lost less than 1 by rounding, and the rest is below 2


def exp(x):
    if _exactly(x) and x == 0:
        return Fraction(1)
    x = _real(x)

    def bounds(p):
        k = max(0, _size(x)) + 1                     # e^x = (e^(x/2^k))^(2^k)
        up = max(0, x.bounds(8)[1] >> 8) + 2         # e^x < 4^up
        q = p + 2 * up + k + 24
        low, high = x.bounds(q)
        low, high = _down(low, 1 << k), _up(high, 1 << k)
        low, high = _exp_small(low, q)[0], _exp_small(high, q)[1]
        low = max(low, 0)
        for _ in range(k):
            low, high = _down(low * low, 1 << q), _up(high * high, 1 << q)
        return _down(low, 1 << (q - p)), _up(high, 1 << (q - p))
    return Real(bounds)


def _atanh_inverse(n, p):
    """Bounds of artanh(1/n)·2^p for a whole n > 1."""
    total, power, k = 0, (1 << p) // n, 1
    while power:
        total += power // k
        power //= n * n
        k += 2
    return total - 1, total + k + 2


def _ln2(p):
    low, high = _atanh_inverse(3, p + 2)             # ln 2 = 2·artanh(1/3)
    return _down(2 * low, 4), _up(2 * high, 4)


def _artanh(z, p):
    """Bounds of artanh(z/2^p)·2^p for 0 <= z <= 2^p / 3: z + z³/3 + z⁵/5 + …, whose terms shrink by 9 and more."""
    total, term, k = 0, z, 1
    square = z * z
    while term:
        total += term // k
        term = term * square >> (2 * p)
        k += 2
    return total, total + 2 * k + 2


def ln(x):
    """The natural logarithm of a number above 0: x = m·2^k with m from 1 to 2, and ln m = 2·artanh((m - 1)/(m + 1))."""
    if _exactly(x) and x == 1:
        return Fraction(0)
    x = _real(x)

    def bounds(p):
        q = 64
        while x.bounds(q)[0].bit_length() < 32:      # until its first digits are known
            q *= 2
            if q > LIMIT:
                raise Undecided("the logarithm of what may be 0")
        k = x.bounds(q)[0].bit_length() - 1 - q
        q = p + 16 + max(k, -k).bit_length()
        low, high = x.bounds(q - k)                  # m·2^q
        one = 1 << q
        low, high = max(low, one), max(high, one)    # rounding may have put the lower end a hair below 1
        a = _artanh(_down((low - one) << q, low + one), q)[0]
        b = _artanh(_up((high - one) << q, high + one), q)[1]
        u, v = _ln2(q)
        u, v = (k * u, k * v) if k >= 0 else (k * v, k * u)
        return _down(2 * a + u, 1 << (q - p)), _up(2 * b + v, 1 << (q - p))
    return Real(bounds)


def power(x, y):
    """x^y for x above 0."""
    return exp(_mul(y, ln(x)))


def _atan_inverse(n, p):
    """Bounds of arctan(1/n)·2^p for a whole n > 1."""
    total, power_, k, sign = 0, (1 << p) // n, 1, 1
    while power_:
        total += sign * (power_ // k)
        power_ //= n * n
        k, sign = k + 2, -sign
    return total - k - 2, total + k + 2


def _pi(p):
    a, b = _atan_inverse(5, p + 8), _atan_inverse(239, p + 8)  # Machin: pi = 16·arctan(1/5) - 4·arctan(1/239)
    return _down(16 * a[0] - 4 * b[1], 256), _up(16 * a[1] - 4 * b[0], 256)


pi = Real(_pi)


def _sin_cos_small(x, p):
    """Bounds of sin and cos of x/2^p for |x| <= 2^p: Taylor's sums, whose terms shrink and change sign."""
    s = c = 0
    term, n = 1 << p, 0
    while term:
        if n & 1:
            s += term if n & 2 == 0 else -term
        else:
            c += term if n & 2 == 0 else -term
        n += 1
        term = term * abs(x) // (n << p)
    room = n + 3
    s = -s if x < 0 else s
    return (s - room, s + room), (c - room, c + room)


def _turned(x, quarter):
    """sin(x + quarter·pi/2)."""
    if _exactly(x) and x == 0:
        return Fraction((0, 1, 0, -1)[quarter & 3])
    x = _real(x)

    def bounds(p):
        q = p + 24 + max(0, _size(x))
        low, high = x.bounds(q)
        a, b = _pi(q)
        k = (2 * low + (a >> 1)) // a                # how many quarter turns go
        low, high = low - _up(k * (b if k > 0 else a), 2), high - _down(k * (a if k > 0 else b), 2)
        out = []
        for y in (low, high):
            s, c = _sin_cos_small(y, q)
            out.append(((s, c, (-s[1], -s[0]), (-c[1], -c[0]))[(k + quarter) & 3]))
        width = high - low                           # sin and cos change by no more than their argument
        lows, highs = min(o[0] for o in out) - width, max(o[1] for o in out) + width
        return _down(lows, 1 << (q - p)), _up(highs, 1 << (q - p))
    return Real(bounds)


def sin(x):
    return _turned(x, 0)


def cos(x):
    return _turned(x, 1)


def tan(x):
    return Fraction(0) if _exactly(x) and x == 0 else sin(x) / cos(x)


def _half_angle(x, q, up):
    """t / (1 + sqrt(1 + t²)) for t = x/2^q, the tangent of half the angle, as a whole number that is not below it for `up`, or not above."""
    if x < 0:
        return -_half_angle(-x, q, not up)
    root = (1 << q) + math.isqrt((1 << 2 * q) + x * x)
    return _up(x << q, root) if up else _down(x << q, root + 1)


def _atan(t):
    """The arctangent of t, for |t| not much above 1: half the angle three times over, and then Gregory's series."""
    t = _real(t)

    def bounds(p):
        q = p + 24
        out = []
        ends = t.bounds(q)                           # asked for once, as t can be a long story
        for _ in range(3):
            ends = _half_angle(ends[0], q, False), _half_angle(ends[1], q, True)
        for x in ends:                               # it changes by no more than its argument, and goes the same way
            term, total, n = x, 0, 0
            while term:
                total += (term // (2 * n + 1)) * (-1) ** n
                term = term * x * x >> 2 * q
                n += 1
                if term == -1:                       # what is below 0 is rounded down for ever
                    break
            out.append((total - 2 * n - 2, total + 2 * n + 2))
        return _down(8 * out[0][0], 1 << 24), _up(8 * out[1][1], 1 << 24)
    return Real(bounds)


def atan2(y, x):
    """The angle of the point (x, y), above -pi and up to pi. A number that is 0 has to be exact."""
    y, x = (Fraction(v) if _exactly(v) else v for v in (y, x))
    if _exactly(y) and y == 0:
        return Fraction(0) if less(0, x) else pi
    p, a, b = 64, _real(y), _real(x)
    while max(-a.bounds(p)[1], a.bounds(p)[0], -b.bounds(p)[1], b.bounds(p)[0]) < 1 << 32:
        p *= 2                                       # until it is seen which one is larger; it may be either of two alike
        if p > LIMIT:
            raise Undecided("the angle of what may be nowhere")
    if abs(a.bounds(p)[0]) > abs(b.bounds(p)[0]):
        return pi * Fraction(sign(y), 2) - _atan(x / y)
    return _atan(y / x) + (0 if less(0, x) else pi * sign(y))


def kepler(m, e):
    """The E with E - e sin E = m, for an e from 0 on and below 1: it grows with m all the way, so one place is right. Newton's rule
    finds it, and what is between two places where the left side is below m and above it is proven."""
    if _exactly(m) and m == 0:
        return Fraction(0)
    m, e = _real(m), Fraction(e)

    def off(at, p):                                  # bounds of at / 2^p - e sin(at / 2^p) - m, and of its slope
        x = Fraction(at, 1 << p)
        return (x - e * sin(x) - m).bounds(p), _real(1 - e * cos(x)).bounds(p)

    def bounds(p):
        q = p + 40 + 2 * (1 - e).denominator.bit_length() - 2 * (1 - e).numerator.bit_length()
        low, high = m.bounds(q)
        at = (low + high) // 2 + int(e * (1 << q)) * (1 if low > 0 else -1) * 85 // 100
        for _ in range(400):
            (a, b), (c, d) = off(at, q)
            step = -((a + b) // 2 << q) // max((c + d) // 2, 1)
            most = 1 << q                            # no further than e sin E can be
            at += max(-most, min(most, step))
            if abs(step) < 1 << (q - p - 4):
                break
        room = 1 << (q - p - 1)
        while off(at - room, q)[0][1] >= 0 or off(at + room, q)[0][0] <= 0:
            room *= 2
        return _down(at - room, 1 << (q - p)), _up(at + room, 1 << (q - p))
    return Real(bounds)


def _ask(x, answer):
    """Narrows the bounds of x until answer(low, high), with Fractions, is not None."""
    if _exactly(x):
        return answer(Fraction(x), Fraction(x))
    p = 160
    while p <= LIMIT:
        low, high = x.bounds(p)
        got = answer(Fraction(low, 1 << p), Fraction(high, 1 << p))
        if got is not None:
            return got
        p *= 2
    raise Undecided("the bounds do not get narrow enough")


def sign(x):
    return _ask(x, lambda a, b: 1 if a > 0 else -1 if b < 0 else 0 if a == b == 0 else None)


def less(a, b):
    return sign(a - b) < 0


def whole(x):
    """The largest whole number that is not above x."""
    return _ask(x, lambda a, b: math.floor(a) if math.floor(a) == math.floor(b) else None)


# ── formats ──────────────────────────────────────────────────────────────────────────────────────────────────────────

class Format:
    """A binary format of IEEE 754. Numbers of it are passed around as their bits."""

    def __init__(self, name, mantissa, exponent):
        self.name, self.m, self.e = name, mantissa, exponent
        self.width = 1 + mantissa + exponent
        self.bias = (1 << (exponent - 1)) - 1 + mantissa
        self.infinity = ((1 << exponent) - 1) << mantissa
        self.sign = 1 << (mantissa + exponent)
        self.largest = self.value(self.infinity - 1)

    def finite(self, bits):
        return bits & self.infinity != self.infinity

    def value(self, bits):
        assert self.finite(bits), "infinity and NaN are no numbers"
        m, e = bits & ((1 << self.m) - 1), bits >> self.m & ((1 << self.e) - 1)
        if e:
            m |= 1 << self.m
        x = Fraction(m) * Fraction(2) ** (max(e, 1) - self.bias)
        return -x if bits & self.sign else x

    def _below(self, x):
        """The bits of the largest number of the format that is not above x, for x >= 0; infinity's when x is past the largest."""
        if x > self.largest:
            return self.infinity if x >= Fraction(2) ** ((1 << self.e) - 1 - self.bias + self.m) else self.infinity - 1
        if x == 0:
            return 0
        e = x.numerator.bit_length() - x.denominator.bit_length()
        e = max(e - self.m - 1 + self.bias, 1)
        while x >= Fraction(2) ** (e - self.bias + self.m + 1):
            e += 1
        while e > 1 and x < Fraction(2) ** (e - self.bias + self.m):
            e -= 1
        n = math.floor(x / Fraction(2) ** (e - self.bias))
        return n + ((e - 1) << self.m)               # the leading digit of n adds the 1 that is missing in the exponent

    def _nearest(self, x):
        s, x = (self.sign, -x) if x < 0 else (0, x)
        low = self._below(x)
        if low == self.infinity:
            return s | low
        a = self.value(low)
        if a == x:
            return s | low
        b = Fraction(2) ** ((1 << self.e) - 1 - self.bias + self.m) if low + 1 == self.infinity else self.value(low + 1)
        up = x - a > b - x or (x - a == b - x and low & 1)
        return s | (low + up)

    def nearest(self, x):
        """The bits of the number nearest to x, ties to the even one."""
        def answer(a, b):
            u, v = self._nearest(a), self._nearest(b)
            return u if u == v else None
        return _ask(x, answer)

    def around(self, x):
        """The bits of the two neighbours that x lies between, the lower one first; the same twice where the format holds x."""
        def answer(a, b):
            def low(y):
                if y >= 0:
                    return self._below(y)
                n = self._below(-y)
                return self.sign | (n if n != self.infinity and self.value(n) == -y else n + 1)
            u, v = low(a), low(b)
            if u != v:
                return None
            if a == b and self.finite(u) and self.value(u) == a:
                return u, u
            return u, (u + 1 if not u & self.sign else u - 1 if u != self.sign | 1 else self.sign)
        try:
            return _ask(x, answer)
        except Undecided:                            # it is a number of the format, as far as LIMIT digits can tell: cos 120° is -1/2
            u = self.nearest(x)
            return u, u

    def within(self, bits, x):
        """The one limit: whether `bits` is one of the neighbours around x, and x itself where the format holds it."""
        if bits & ~self.sign > self.infinity:
            return False                             # NaN
        ends = self.around(x)
        return bits in ends or (bits & ~self.sign == 0 and any(e & ~self.sign == 0 for e in ends))

    def text(self, decimal):
        """The bits of the number nearest to a decimal text, rounded once."""
        return self.nearest(Fraction(decimal))

    def show(self, bits):
        return f"{self.name} {bits:#0{self.width // 4 + 2}x} ({float(self.value(bits)) if self.finite(bits) else 'not finite'})"


F32, F64 = Format("f32", 23, 8), Format("f64", 52, 11)
