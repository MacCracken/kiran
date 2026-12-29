#!/usr/bin/env python3
"""P4: works out the sums of p4_sums.cyr again in exact fractions, and compares them, on all three targets."""
import concurrent.futures, importlib.util, os, struct, sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("run", os.path.join(HERE, "run.py"))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
M = (1 << 64) - 1
seed = 88172645463325252


def signed(x):
    return x - (1 << 64) if x >> 63 else x


def step():
    global seed
    seed ^= (seed << 13) & M
    seed ^= seed >> 7
    seed ^= (seed << 17) & M
    return seed


def exact(bits, mantissa, exponents):
    """The number with these bits, as a fraction."""
    m, e = bits & ((1 << mantissa) - 1), (bits >> mantissa) & ((1 << exponents) - 1)
    sign = -1 if bits >> (mantissa + exponents) & 1 else 1
    bias = (1 << (exponents - 1)) - 1 + mantissa
    if e:
        m |= 1 << mantissa
    return sign * Fraction(m) * Fraction(2) ** (max(e, 1) - bias)


def nearest(q, mantissa, exponents):
    """The bits of the number nearest to q, ties to even; written from the definition of the format."""
    if q == 0:
        return 0
    sign, q = (1, -q) if q < 0 else (0, q)
    bias = (1 << (exponents - 1)) - 1 + mantissa
    e = 1
    low, high = 1, (1 << exponents) - 2
    while low < high:                                # the smallest exponent whose numbers reach q
        mid = (low + high) // 2
        if q < Fraction(2) ** (mid - bias + mantissa + 1):
            high = mid
        else:
            low = mid + 1
    e = low
    m = q / Fraction(2) ** (e - bias)
    n = m.numerator // m.denominator
    rest = m - n
    if rest > Fraction(1, 2) or (rest == Fraction(1, 2) and n & 1):
        n += 1
    bits = n if n < 1 << mantissa else n + ((e - 1) << mantissa)
    bits = min(bits, ((1 << exponents) - 1) << mantissa)  # larger than any number of the format: infinity
    return bits | sign << (mantissa + exponents)


want = []
for turn in range(400):
    many = 1 + ((step() >> 8) & 127) + (turn & 63)
    a = b = Fraction(0)
    x0 = y0 = 0
    for _ in range(many):
        r = step()
        x, y = r & 0xFFFFFFFF, step()
        if turn & 1:
            x = (r & 0x807FFFFF) | ((107 + ((r >> 40) % 24)) << 23)
            y = (y & 0x800FFFFFFFFFFFFF) | ((1003 + ((r >> 40) % 24)) << 52)
            if (r >> 50) & 7 == 0:
                x, y = x0 ^ 0x80000000, y0 ^ 0x8000000000000000
        if (x >> 23) & 255 == 255:
            x ^= 0x40000000
        if (y >> 52) & 2047 == 2047:
            y ^= 0x4000000000000000
        a, b = a + exact(x, 23, 8), b + exact(y, 52, 11)
        x0, y0 = x, y
    want.append((nearest(a, 23, 8), nearest(b, 52, 11), nearest(b, 23, 8) if turn & 1 else None))
# The nearest() above against Python's own rounding, where that is defined.
assert nearest(Fraction(2) ** 128, 23, 8) == 0x7F800000 and nearest(-Fraction(2) ** 128 + 1, 23, 8) == 0xFF800000
for q in (Fraction(1, 3), Fraction(-7, 10), Fraction(2) ** -1074, Fraction(1, 60)):
    assert nearest(q, 52, 11) == struct.unpack(">Q", struct.pack(">d", q.numerator / q.denominator))[0]

bad = 0
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    outs = list(pool.map(lambda t: runner.run("p4_sums", [], t), runner.TARGETS))
for t, (text, said) in zip(runner.TARGETS, outs):
    lines = [x.split()[1:] for x in text.splitlines() if x.startswith("= ")]
    wrong = [0, 0, 0]
    for (n, f32, f64, part, _), w in zip(lines, want):
        wrong[0] += int(f32) != w[0]
        wrong[1] += int(f64) & M != w[1]
        wrong[2] += w[2] is not None and int(part) != w[2]
    longest = max((int(x[4]) for x in lines), default=0)
    print(f"{t}: {len(lines)} sums; wrong: fixed f32 {wrong[0]}, fixed f64 {wrong[1]}, expansion {wrong[2]} (up to {longest} parts)", *said)
    bad += sum(wrong) + (len(lines) != 400) + len(said)
    if t == "x86_64":
        print("\n".join(x for x in text.splitlines() if "ns for" in x))
sys.exit(bad > 0)
