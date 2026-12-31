#!/usr/bin/env python3
"""Checks exact.py itself, against things that share no code with it: Python's own conversions, which round correctly; known
digits of constants; identities; and bounds that have to get narrow and stay around the value."""
import os, random, struct, sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact import F32, F64, Real, Undecided, _real, atan2, cos, exp, kepler, less, ln, pi, power, sign, sin, sqrt, tan, whole

random.seed(20261229)
done = 0


def check(ok, what):
    global done
    done += 1
    if not ok:
        sys.exit(f"FAILED: {what}")


def bits64(x):
    return struct.unpack(">Q", struct.pack(">d", x))[0]


def bits32(x):
    try:
        return struct.unpack(">I", struct.pack(">f", x))[0]
    except OverflowError:
        return 0x7F800000 | (0x80000000 if x < 0 else 0)


# The formats: every number comes back as itself, and Python's division and packing round as nearest() does.
for f in (F32, F64):
    for _ in range(2000):
        b = random.getrandbits(f.width)
        if f.finite(b):
            check(f.nearest(f.value(b)) == b or b == f.sign, "a number of the format is its own nearest one")
            check(f.around(f.value(b)) == (b, b) or b == f.sign, "and nothing is around it")
            check(f.within(b, f.value(b)) and not f.within(b ^ 1, f.value(b)), "and only it is within the limit")
    top = Fraction(2) ** (f.infinity >> f.m) / Fraction(2) ** (f.bias - f.m)
    check(f.nearest(f.largest) == f.infinity - 1 and f.nearest(top) == f.infinity, "the largest number, and past it")
    half = (f.largest + top) / 2
    check(f.nearest(half) == f.infinity and f.nearest(half - Fraction(1, 10**9)) == f.infinity - 1, "the last tie goes to infinity")
    small = f.value(1)
    check(f.nearest(small / 2) == 0 and f.nearest(small / 2 + small / 10**9) == 1, "the first tie goes to 0")
    check(f.around(small / 3) == (0, 1) and f.around(-small / 3) == (f.sign | 1, f.sign), "around a number next to 0")
for _ in range(4000):
    n, d = random.getrandbits(random.randrange(1, 200)), random.getrandbits(random.randrange(1, 200)) | 1
    q = Fraction(n, d) * random.choice((1, -1))
    check(F64.nearest(q) == bits64(q.numerator / q.denominator), f"f64 nearest to {q}")
    x = struct.unpack(">d", struct.pack(">Q", (random.getrandbits(64) & 0x800FFFFFFFFFFFFF) | random.randrange(860, 1160) << 52))[0]
    check(F32.nearest(Fraction(x)) == bits32(x), f"f32 nearest to {x!r}")
    a, b = F64.around(q)
    check(F64.value(a) <= q <= F64.value(b) and (a == b or F64.nearest(q) in (a, b)), "around() has the number between its ends")

# Constants, to 60 digits (OEIS A000796, A001113, A002162, A002193).
for x, digits in ((pi, "3.14159265358979323846264338327950288419716939937510582097494"),
                  (exp(1), "2.71828182845904523536028747135266249775724709369995957496696"),
                  (ln(2), "0.693147180559945309417232121458176568075500134360255254120680"),
                  (sqrt(2), "1.41421356237309504880168872420969807856967187537694807317667")):
    d = Fraction(digits)
    check(not less(x, d) and less(x, d + Fraction(1, 10**(len(digits.split(".")[1])))), f"the digits {digits[:12]}…")

check(not less(atan2(1, 2), Fraction("0.463647609000806116214256231461")) and less(atan2(1, 2), Fraction("0.463647609000806116214256231462")), "OEIS A073000")

# Bounds: narrow, and the narrower ones inside the wider.
args = [Fraction(random.randrange(-10**9, 10**9), 10**random.randrange(3, 12)) for _ in range(60)] + [Fraction(1, 2**140), Fraction(-7, 10**30), Fraction(710)]
for q in args:
    made = [sin(q), cos(q), sqrt(abs(q)), pi * q, 1 / (q + pi)]
    if abs(q) < 800:
        made.append(exp(q))
    if q:
        made.append(ln(abs(q)))
        made += [atan2(q, 3), atan2(-3, q), atan2(q, sqrt(2)), atan2(q, q * pi)]
    for x in made:
        x = _real(x)
        (a, b), (c, d) = x.bounds(200), x.bounds(400)
        check(b - a < 1 << 20 and d - c < 1 << 20, "bounds are narrow")
        check(a << 200 <= d and c <= b << 200, "and meet")


def same(a, b, what):
    d = _real(a - b).bounds(300)
    check(d[0] <= 0 <= d[1] and d[1] - d[0] < 1 << 80, what)


# Identities, which tie each function to others that are computed in another way.
for q in args[:40]:
    s, c = sin(q), cos(q)
    same(s * s + c * c, 1, "sin² + cos² = 1")
    same(sin(2 * q), 2 * s * c, "sin 2x = 2 sin x cos x")
    same(sin(q + pi), -s, "sin(x + pi) = -sin x")
    same(sqrt(abs(q)) * sqrt(abs(q)), abs(q), "a root times itself")
    r = q / 10**6
    same(exp(r) * exp(-r), 1, "e^x · e^-x = 1")
    same(exp(ln(abs(q) + 1)), abs(q) + 1, "e^(ln x) = x")
    same(tan(r) * cos(r), sin(r), "tan · cos = sin")
for q in args[:20]:
    for e in (Fraction(0), Fraction(1, 3), Fraction(999, 1000), 1 - Fraction(1, 2**52)):
        at = kepler(q, e)
        same(at - e * sin(at), q, "a place on an ellipse is where Kepler's equation has it")
same(power(Fraction(2), Fraction(1, 2)), sqrt(2), "2^(1/2) is the root of 2")
same(ln(6), ln(2) + ln(3), "ln 6 = ln 2 + ln 3")
same(sin(pi / 6), Fraction(1, 2), "the sine of a twelfth of a turn is a half")

# Decisions.
check(sqrt(Fraction(9, 16)) == Fraction(3, 4), "a root that is a fraction is one")
check(whole(pi * 10**20) == 314159265358979323846 and whole(-pi) == -4 and whole(Fraction(7, 2)) == 3, "whole parts")
check(less(Fraction(355, 113), pi) is False and less(Fraction(333, 106), pi), "which side of pi")
for bad in (lambda: pi * 0.5, lambda: pi / 0.5, lambda: sin(0.5), lambda: pi + 0.5):
    try:
        bad()
        check(False, "a float must not get in")
    except TypeError:
        check(True, "")
try:
    sign(sin(pi / 6) - Fraction(1, 2))
    check(False, "equal numbers of different kinds can't be told apart, and it must say so")
except Undecided:
    check(True, "")
half = F64.nearest(Fraction(1, 2))
check(F64.around(sin(pi / 6)) == (half, half) and F64.within(half, sin(pi / 6)) and not F64.within(half + 1, sin(pi / 6)), "a half that comes out of a sine is one, and nothing next to it is")
print(f"exact.py: {done} checks passed")
