#!/usr/bin/env python3
"""Holds a program's own output against the oracle: the port's, or that of 1.1.0, to find where the two part.

    scripts/oracle/sweep.py PROGRAM [CASES] [NAME...]    all references, or those whose names begin with one of these
    scripts/oracle/sweep.py --keep DIR PROGRAM ...       the same, with the calls and the answers kept as files in DIR
    scripts/oracle/sweep.py --self-test                  whether it lets exact answers pass, and none that is a step off

PROGRAM reads the lines that second.cpp reads, a reference's name and its arguments as kind:bits, and answers each with the
bits of its results, f:3f800000 d:3ff0000000000000 i:7 n:12 w:3ff0000000000000,0,0, or with - if it has no such function. It gets the inputs that a game
has (CASES of cross.py), the edges, and for what takes any size of number the whole range of f32.

A result is wrong if it is more than 1 ulp off, which is to say that it is neither of the two numbers that the exact one lies
between, or if a whole number or a decision is another one. Exit code 1 if there is any."""
import collections, os, random, subprocess, sys
from fractions import Fraction as Q

from cross import CASES, EDGES, near, wild
from exact import F32, F64, _exactly, whole
from refs import REFS, kinds, results


def whole_range():
    """Finite f32s of any size, where the exact result is defined all the same."""
    size = random.choice((None, 60, 20))
    def some(n):
        return wild(n, spread=size)
    def turned():
        q = [random.gauss(0, 1) for _ in range(4)]
        s = sum(x * x for x in q) ** 0.5
        return [F32.nearest(Q(x / s)) for x in q]
    pose = some(3) + turned() + some(3)
    base = some(3)
    close = [F32.nearest(F32.value(x) * (1 + Q(random.randrange(-9, 9), 1 << 20))) for x in base]
    up = [F32.text(str(x)) for x in (0, 1, 0)]
    return {
        "camera.view_matrix": random.choice((some(6) + up, some(9), base + close + up)),
        "camera.view_projection": some(9) + CASES["camera.projection_matrix"](), "aabb.is_visible_from": some(9) + CASES["camera.projection_matrix"]() + some(6),
        "aabb.from_center": some(6), "aabb.center": some(6), "aabb.is_visible": some(22),
        "orbit.apply": some(1) + [F32.nearest(Q(random.randrange(-9000, 9000), 1000)) for _ in range(2)] + some(3),
        "transform.matrix": pose, "transform.propagate": pose + some(3) + turned() + some(3),
        "ortho.projection_matrix": some(6), "fly.fly": some(1) + [F32.nearest(Q(random.randrange(-1500, 1500), 1000)) for _ in range(2)] + some(3) + some(4) + [3],
        "fly.flights": some(4) + [b for _ in range(3) for b in [F32.nearest(Q(random.randrange(-1500, 1500), 1000)) for _ in range(2)] + some(4)],
        "follow.path": [F32.text("5")] + some(6) + some(3) + [F32.text("0.1")] + some(3) + [F32.text("0.02")],
        "profiler.average_fps": [random.getrandbits(random.randrange(1, 59)) + 1 for _ in range(9)], "profiler.system_average": [random.getrandbits(random.randrange(1, 63)) for _ in range(9)],
        "profiler.overlay": [random.getrandbits(random.randrange(1, 59)) + 1 for _ in range(9)], "profiler.slow": [F64.nearest(Q(2) ** random.randrange(-60, 60) * Q(random.randrange(1, 9), 7))] + [random.getrandbits(random.randrange(1, 63)) for _ in range(9)],
        "anim.tick": [b & ~F32.sign for b in some(1)] + some(8), "anim.once": (lambda n: [n, n] + some(12))(some(1)[0] & ~F32.sign),
        "anim.around": near(Q(1, 9), 9) + near(-10**6, 10**6) + near(0, 2, 12),
        "follow.follow": [F32.text("5")] + some(9) + [F32.text("0.1"), 3],
        "simd.sum": some(12), "simd.dot": some(12), "simd.each": some(9), "scene.saved": some(1),
        "turn.set": wild(3, F64, size) + wild(1, F64, 80), "turn.saved": wild(3, F64, size) + wild(1, F64, 40),
        "physics.debug_shape": wild(3, F64, size or 200) + wild(1, F64, 60) + wild(3, F64, size or 200),
        "physics.scene_body": wild(3, F64, size or 200) + wild(3, F64, size or 200) + wild(1, F64, 60) + some(3) + pose,
        "physics3.outline": wild(3, F64, size or 200) + wild(4, F64, 20) + wild(3, F64, size or 200), "physics3.unit": wild(4, F64, random.choice((None, 200, 20))),
        "npc.fade": near(-1, 1) + [b & ~F64.sign for b in wild(4, F64, 6)], "npc.intensity": [F32.nearest(F32.value(b) / 2**128) for b in some(6)],
        "mind.decision_time": [random.randrange(1, 1 << random.randrange(1, 64))] + wild(1, F64), "mind.movement_time": [max(b & ~F64.sign, 1) for b in wild(2, F64)], "mind.retention": [max(b & ~F64.sign, 1) for b in wild(2, F64)],
        "germs.count": [max(b & ~F64.sign, 1) for b in wild(1, F64, 60)] + near(-1, 5, 1, F64) + [max(b & ~F64.sign, 1) for b in wild(1, F64, 60)] + near(0, 9000, 4, F64), "germs.rate": [max(b & ~F32.sign, 1) for b in some(1)],
        "decay.activity": [b & ~F64.sign for b in wild(1, F64)] + [max(b & ~F64.sign, 1) for b in wild(1, F64, 60)] + near(0, 10**6, 3, F64),
        "plant.light": [F64.nearest(random.choice((Q(45), Q(-271, 8))))] + [F64.nearest(random.choice((Q(79), Q(171))))] + near(0, 86400, 1, F64) + [b & ~F64.sign for b in wild(1, F64, 9)],
        "plant.rate": near(Q(1, 100), 300, 1, F64) + near(100, 250, 1, F64), "plant.height": [max(b & ~F64.sign, 1) for b in wild(2, F64, 60)] + near(0, 1, 2, F64) + near(0, 900, 3, F64),
        "plant.tree_rate": near(Q(1, 100), 300, 1, F64) + near(100, 250, 1, F64) + near(Q(1, 2), 8, 1, F64), "plant.tree": [max(b & ~F64.sign, 1) for b in wild(2, F64, 60)] + near(0, 1, 2, F64) + near(Q(1, 2), 8, 1, F64) + near(0, 900, 3, F64),
        "plant.shown": some(1) + near(0, 30, 1, F64) + near(1, 90, 1, F64),
        "runner.effort": [F32.nearest(F32.value(b) + Q(1, 100)) for b in near(0, 9000)] + near(0, 1, 1, F64) + near(-1, 1, 1, F64) + near(Q(1, 200), 2, 1, F64), "runner.tired": near(0, 1, 2, F64) + [b for _ in range(5) for b in near(1, 25, 1, F64) + near(0, 60, 1, F64)],
        "planet.place": [max(b & ~F64.sign, 1) for b in wild(1, F64, 60)] + near(0, Q(999999, 10**6), 1, F64) + near(-3, 3, 1, F64) + near(-9, 9, 1, F64) + [max(b & ~F64.sign, 1) for b in wild(1, F64, 30)] + [b & ~F64.sign for b in wild(3, F64, 30)],
        "planet.period": [max(b & ~F64.sign, 1) for b in wild(3, F64, 60)],
        "sky.sun": near(-90, 90, 1, F64) + near(1, 365, 1, F64) + [b & ~F64.sign for b in wild(1, F64, 30)], "sky.light": near(0, 1, 1, F64) + near(-1, 2, 1, F64), "sky.color": near(-1, 1, 1, F64) + near(-1, 2, 1, F64),
        "weather.temperature": near(1, 900, 1, F64) + near(-90, 90, 1, F64) + near(1, 365, 1, F64) + [b & ~F64.sign for b in wild(1, F64, 30)] + near(0, 1, 1, F64), "weather.change": wild(2, F64, 60) + near(0, 99, 1, F64) + [b & ~F64.sign for b in wild(3, F64, 20)],
        "weather.here": some(4) + some(random.choice((5, 10))), "weather.wind": [b & ~F64.sign for b in wild(1, F64, 60)] + near(-99, 99, 1, F64), "weather.way": some(2),
        "weather.push": [max(b & ~F64.sign, 1) for b in wild(2, F64, 30)] + wild(3, F64, 30) + [b & ~F64.sign for b in wild(1, F64, 9)], "weather.water": near(0, 2, 1, F64) + [b & ~F64.sign for b in wild(3, F64, 30)],
        "drive.need": [b & ~F32.sign for b in near(0, 1) + some(1)] + [random.choice((1, -2))] + [b & ~F64.sign for b in wild(3, F64, 60)],
        "drive.fear": near(0, 1) + [b & ~F64.sign for b in wild(1, F64, 9)] + [b & ~F32.sign for b in some(1)] + random.choice((some(6), base + close)),
        "model.place": some(32), "figure.between": some(3),
        "net.interpolate": some(6) + [b & ~F32.sign for b in some(random.randrange(1, 9))], "turn.further": some(8), "net.turn": some(8) + [b & ~F32.sign for b in some(random.randrange(1, 9))],
        "net.contains": some(7), "net.check_prediction": some(7),
        "nav.step": some(4) + [b & ~F32.sign for b in some(2)] + [random.randrange(2)], "nav.reached": random.choice((some(5), base[:2] + close[:2] + some(1))),
        "sound.sides": random.choice((some(10), base + some(3) + close + some(1))), "sound.spatial_gain": some(2), "sound.spatial_pan": some(2),
        "fluid.emit": [b & ~F32.sign for b in some(1)] + [random.choice((3, 1000, 1 << 59))] + some(random.randrange(1, 9)),
        "fluid.buoyancy": some(1) + wild(4, F64, size or 400) + [F32.nearest(Q(random.randrange(-200, 1200), 1000))],
        "physics3.scene_body": wild(3, F64, size or 200) + wild(3, F64, size or 200) + wild(1, F64, 60) + some(3) + pose,
    }


def distance(form, bits, x):
    """How far a finite number is from the exact one, in ulps of the exact one's binade."""
    if not form.finite(bits):
        return float("inf")
    low = form.around(x)[0] & ~form.sign
    e = max(low >> form.m, 1)
    away = (form.value(bits) - x) / Q(2) ** (e - form.bias)
    if not _exactly(away):
        a, b = away.bounds(40)
        away = Q(a + b, 1 << 41)
    return abs(float(away)) if abs(away) < 10**300 else float("inf")


def calls(names, count):
    """[(where the input is from, the reference, its arguments)]"""
    jobs = [("game", n, CASES[n]()) for n in names for _ in range(count if REFS[n].args else 1)]
    jobs += [("edge", n, a) for n, a in EDGES if n in names]
    jobs += [("range", n, a) for _ in range(count) for n, a in whole_range().items() if n in names]
    return jobs


def told(jobs, off):
    """What a program would answer that is always exact, or always just past the limit."""
    lines = []
    for _, name, bits in jobs:
        try:
            exact = results(name, bits)
        except ZeroDivisionError:
            lines.append("-")
            continue
        words = []
        for k, x in zip(kinds(REFS[name].out, len(exact)), exact):
            if k == "w":                             # what is beyond the last f64 goes into it, so that the sum is off by 2^-146
                a, rest = [], x.exact + (x.size or 1) * Q(off, 2**146) if off else x.exact
                for _ in range(3):
                    a.append(F64.nearest(rest))
                    rest = rest - F64.value(a[-1])
                words.append("w:" + ",".join(f"{b:x}" for b in a))
                continue
            if k in "in":
                words.append(f"{k}:{x + off if k == 'i' else whole(x) + 2 * off}")
                continue
            form = F32 if k == "f" else F64
            b = form.nearest(x)
            if off:                                  # one step up from the upper neighbour, or down from the lower one
                b = form.around(x)[1]
                b = b + 1 if not b & form.sign and b < form.infinity - 1 else form.around(x)[0] - 1 if not b & form.sign else b - 1 if b != form.sign else 1
            words.append(f"{k}:{b:x}")
        lines.append(" ".join(words))
    return lines


KEEP = []                                            # the folder of --keep


def ask(program, jobs):
    text = "".join(f"{n} {' '.join(k + ':' + (str(b) if k in 'is' else format(b, 'x')) for k, b in zip(kinds(REFS[n].args, len(a)), a))}\n" for _, n, a in jobs)
    answers = subprocess.run([program], input=text, stdout=subprocess.PIPE, text=True, check=True).stdout
    for d in KEEP:
        for name, content in (("calls", text), ("answers", answers)):
            with open(os.path.join(d, name), "w") as f:
                f.write(content)
    return answers.splitlines()


def judge(jobs, lines, quiet=False):
    """Prints what is wrong with the answers. Returns how many calls there were, and how many of them were wrong."""
    assert len(lines) == len(jobs), f"{len(lines)} answers to {len(jobs)} calls"
    rows = collections.OrderedDict()
    silent = set()
    for (kind, name, bits), line in zip(jobs, lines):
        if line == "-":
            silent.add(name)
            continue
        try:
            exact = results(name, bits)
        except ZeroDivisionError:
            continue                                 # there is no right value
        row = rows.setdefault((kind, name), dict(calls=0, wrong=0, worst=0.0, lost=0, other=0, shown=None))
        row["calls"] += 1
        words = line.split()
        assert len(words) == len(exact), f"{name}: {len(words)} results, and the reference has {len(exact)}"
        bad = False
        for i, (k, word, x) in enumerate(zip(kinds(REFS[name].out, len(exact)), words, exact)):
            assert word[:2] == k + ":", f"{name}: {word}, and the reference has {k}"
            if k == "i":
                if int(word[2:]) == x:
                    continue
                note, off = f"[{i}] {word[2:]} for {x}", None
                row["other"] += not bad
            elif k == "w":
                got = [int(b, 16) for b in word[2:].split(",")]
                size = x.size or Q(1, 1 << 2000)     # without a size it has to be exact
                off = float("inf")
                if all(F64.finite(b) for b in got):
                    away = (sum(F64.value(b) for b in got) - x.exact) / size * 2**147
                    a, b = (away, away) if _exactly(away) else (Q(e, 1 << 20) for e in away.bounds(20))
                    off = float(min(max(abs(a), abs(b)), 10**300))
                if off <= 1:
                    continue
                note = f"[{i}] off by {off:.3g} · 2^-147 of its size"
            elif k == "n":
                off = float(abs(int(word[2:]) - x))
                if off < 1:
                    continue
                note = f"[{i}] {word[2:]} for {float(x)}"
            else:
                form, got = (F32, F64)[k == "d"], int(word[2:], 16)
                if form.within(got, x):
                    continue
                right = form.nearest(x)
                off = distance(form, got, x)
                note = f"[{i}] {form.show(got)} for {form.show(right)}"
                if not form.finite(got) and form.finite(right):
                    row["lost"] += not bad
            bad = True
            size = float("inf") if off is None else off
            if row["shown"] is None or size > row["worst"]:
                row["shown"] = (note, bits)
            row["worst"] = max(row["worst"], size)
        row["wrong"] += bad
    total = 0
    for (kind, name), r in rows.items():
        total += r["wrong"]
        line = f"{kind:6}{name:28}{r['calls']:6} calls{r['wrong']:6} wrong"
        if r["wrong"]:
            line += f"   worst {r['worst']:.4g} ulp" + (f", {r['other']} other decisions" if r["other"] else "") + (f", {r['lost']} lost although they fit" if r["lost"] else "")
            note, bits = r["shown"]
            shown = [b if k in "is" else float((F32, F64)[k == "d"].value(b)) for k, b in zip(kinds(REFS[name].args, len(bits)), bits)]
            line += f"\n        {note}\n        from {str(shown)[:300]}"
        if not quiet:
            print(line)
    if silent and not quiet:
        print("no such function:", ", ".join(sorted(silent)))
    return sum(r["calls"] for r in rows.values()), total


def main():
    random.seed(20261229)
    if sys.argv[1:] == ["--self-test"]:
        jobs = calls(list(REFS), 5)
        (n, wrong), (m, caught) = judge(jobs, told(jobs, 0), True), judge(jobs, told(jobs, 1), True)
        print(f"sweep.py: {n - wrong} of {n} exact answers pass, and {caught} of {m} that are a step off are caught")
        sys.exit(wrong > 0 or caught < m)
    if sys.argv[1:2] == ["--keep"]:
        KEEP.append(sys.argv[2])
        del sys.argv[1:3]
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    names = [n for n in REFS if not sys.argv[3:] or n.startswith(tuple(sys.argv[3:]))]
    first = [("", n, CASES[n]()) for n in names]     # what it has at all
    has = [n for n, line in zip(names, ask(sys.argv[1], first)) if line != "-"]
    if len(has) < len(names):
        print(f"{len(has)} of {len(names)} references; not yet:", ", ".join(n for n in names if n not in has))
    jobs = calls(has, int(sys.argv[2]) if len(sys.argv) > 2 else 200)
    n, wrong = judge(jobs, ask(sys.argv[1], jobs))
    print(f"{n} calls, {wrong} wrong")
    sys.exit(wrong > 0 or n == 0)                    # a program that answers nothing is not right


if __name__ == "__main__":
    main()
