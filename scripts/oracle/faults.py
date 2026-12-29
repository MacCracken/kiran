#!/usr/bin/env python3
"""Plants faults in the oracle, one after the other, and sees whether cross.py notices each. A check that cannot fail is none.

Works on a copy in build/faults, which it deletes."""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COPY = os.path.join(ROOT, "build", "faults")
WORK = os.path.join(COPY, "scripts", "oracle")

FAULTS = [
    ("a sign in the turn of a quaternion", "refs.py", "2 * (x * y + w * z)", "2 * (x * y - w * z)"),
    ("near in place of far in the depth", "refs.py", "r = far / (near - far)", "r = near / (near - far)"),
    ("the last digit of a constant of ISO 9613-1", "refs.py", 'D("4.6151")', 'D("4.6152")'),
    ("a step that is due exactly now", "refs.py", "while left >= step:", "while left > step:"),
    ("a player exactly on the edge of an area", "refs.py", "zip(p, center)) <= radius", "zip(p, center)) < radius"),
    ("a prediction exactly as far off as is allowed", "refs.py", "far2 > threshold", "far2 >= threshold"),
    ("a box that only touches a plane", "refs.py", "all(less(plane(c), 0)", "all(not less(0, plane(c))"),
    ("the weight of a clock sample", "refs.py", "Q(9, 10) + o / 10", "Q(9, 10) + o / 11"),
    ("one frame too few", "refs.py", "way = n * speed * dt", "way = (n - 1) * speed * dt"),
    ("half a level to the even one", "refs.py", "int(pixel * Q(2) ** int(stops) + Q(1, 2))", "round(pixel * Q(2) ** int(stops))"),
    ("the exponential, off by 2^-90", "exact.py", "return _down(low, 1 << (q - p)), _up(high, 1 << (q - p))\n    return Real(bounds)\n\n\ndef _atanh",
     "off = 1 << max(q - 90, 0)\n        return _down(low + off, 1 << (q - p)), _up(high + off, 1 << (q - p))\n    return Real(bounds)\n\n\ndef _atanh"),
    ("a decimal that is rounded twice", "refs.py", 'def _(decimal):\n    return [decimal]\n\n\n@ref("scene.number_f64"', 'def _(decimal):\n    return [F64.value(F64.nearest(decimal))]\n\n\n@ref("scene.number_f64"'),
]


def main():
    missed = 0
    if subprocess.run([sys.executable, os.path.join(HERE, "cross.py"), "4"], stdout=subprocess.DEVNULL).returncode:
        sys.exit("cross.py fails without a fault")
    for what, name, old, new in FAULTS:
        shutil.rmtree(COPY, ignore_errors=True)
        shutil.copytree(HERE, WORK, ignore=shutil.ignore_patterns("__pycache__"))
        os.makedirs(os.path.join(COPY, "build"))
        shutil.copy2(os.path.join(ROOT, "build", "second"), os.path.join(COPY, "build", "second"))
        with open(os.path.join(WORK, name)) as f:
            text = f.read()
        if text.count(old) != 1:
            sys.exit(f"{what}: its place is there {text.count(old)} times")
        with open(os.path.join(WORK, name), "w") as f:
            f.write(text.replace(old, new))
        run = subprocess.run([sys.executable, os.path.join(WORK, "cross.py"), "12"], capture_output=True, text=True)
        lines = run.stdout.splitlines()
        caught = run.returncode == 1 and not run.stderr and len(lines) > 1  # by a disagreement, and not because it broke
        missed += not caught
        print(f"{'caught' if caught else 'MISSED'}: {what} ({lines[0].split()[0] if caught else run.stderr[-300:]})")
    shutil.rmtree(COPY)
    print(f"{len(FAULTS)} faults, {missed} missed")
    sys.exit(missed > 0)


if __name__ == "__main__":
    main()
