#!/usr/bin/env python3
"""Plants faults in the oracle, one after the other, and sees whether cross.py notices each. A check that cannot fail is none.

Works on a copy in build/faults, which it deletes."""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COPY = os.path.join(ROOT, "build", "faults")
WORK = os.path.join(COPY, "scripts", "oracle")

# The reference that has to disagree, what is wrong, the file, and what is put in place of what.
FAULTS = [
    ("transform.matrix", "a sign in the turn of a quaternion", "refs.py", "2 * (x * y + w * z)", "2 * (x * y - w * z)"),
    ("physics.scene_body", "a body that is turned the other way", "refs.py", "turn = atan2(-ux * mirrored[1]", "turn = atan2(ux * mirrored[1]"),
    ("physics.shown", "a picture in a mirror that turns as its body does", "refs.py", "way = mirrored[which] * (1 if plane > 0 else -1)", "way = mirrored[which]"),
    ("physics3.shown", "a picture that is turned back on the wrong side", "refs.py", "q = after([-x, -y, -z, w], q)", "q = after(q, [-x, -y, -z, w])"),
    ("clock.part", "a part that is behind by a step", "refs.py", "left -= whole(left / step) * step", "left -= (whole(left / step) - 1) * step"),
    ("sight.point", "a picture whose y goes up", "refs.py", "(1 - way[1] / (way[2] * self.high)) * self.size[1] / 2", "(1 + way[1] / (way[2] * self.high)) * self.size[1] / 2"),
    ("sight.line", "a line that is cut off in the wrong place", "refs.py", "part = (s.near - out[2]) / (other[2] - out[2])", "part = (s.near - out[2]) / (other[2] - out[2]) / 2"),
    ("sight.ray", "a way through a pixel that isn't 1 long", "refs.py", "(x, y, Q(1)))) / long for i", "(x, y, Q(1)))) for i"),
    ("sight.hit", "where a ray leaves a ball", "refs.py", "return [1, b - sqrt(b * b - c)]", "return [1, b + sqrt(b * b - c)]"),
    ("sight.sees", "a ball whose size doesn't count in front", "refs.py", "s.beyond(q, s.near - radius) < 0", "s.beyond(q, s.near) < 0"),
    ("follow.trail", "a camera that falls behind as far as it likes", "refs.py", "if farthest > 0 and less(", "if farthest > 99 and less("),
    ("camera.projection_matrix", "near in place of far in the depth", "refs.py", "r = far / (near - far)", "r = near / (near - far)"),
    ("acoustics.absorption", "the last digit of a constant of ISO 9613-1", "refs.py", 'D("4.6151")', 'D("4.6152")'),
    ("clock.steps", "a step that is due exactly now", "refs.py", "while left >= step:", "while left > step:"),
    ("net.contains", "a player exactly on the edge of an area", "refs.py", "zip(p, center)) <= radius", "zip(p, center)) < radius"),
    ("turn.further", "a turn about its own axes instead of the world's", "refs.py", "(x, y, z, w), (p, q, r, s) = a[:4], a[4:]", "(p, q, r, s), (x, y, z, w) = a[:4], a[4:]"),
    ("net.turn", "a turn that goes the longer way round", "refs.py", "way = -1 if dot(start, end) < 0", "way = -1 if dot(start, end) > 0"),
    ("net.check_prediction", "a prediction exactly as far off as is allowed", "refs.py", "far2 > threshold", "far2 >= threshold"),
    ("aabb.is_visible", "a box that only touches a plane", "refs.py", "all(less(plane(c), 0)", "all(not less(0, plane(c))"),
    ("net.clock_sync", "the weight of a clock sample", "refs.py", "Q(9, 10) + o / 10", "Q(9, 10) + o / 11"),
    ("fly.fly", "one frame too few", "refs.py", "way = n * speed * dt", "way = (n - 1) * speed * dt"),
    ("grading.exposure", "half a level to the even one", "refs.py", "int(pixel * Q(2) ** int(stops) + Q(1, 2))", "round(pixel * Q(2) ** int(stops))"),
    ("follow.follow", "the exponential, off by 2^-90", "exact.py", "return _down(low, 1 << (q - p)), _up(high, 1 << (q - p))\n    return Real(bounds)\n\n\ndef _atanh",
     "off = 1 << max(q - 90, 0)\n        return _down(low + off, 1 << (q - p)), _up(high + off, 1 << (q - p))\n    return Real(bounds)\n\n\ndef _atanh"),
    ("scene.number_f32", "a decimal that is rounded twice", "refs.py", 'def _(decimal):\n    return [decimal]\n\n\n@ref("scene.number_f64"', 'def _(decimal):\n    return [F64.value(F64.nearest(decimal))]\n\n\n@ref("scene.number_f64"'),
    ("anim.once", "a clip that goes on past its end", "refs.py", "            now = length\n", "            pass\n"),
    ("weather.temperature", "a night that is colder than 0 K", "refs.py", "return [over(said + year + span / 2 * turned(now - Q(15, 24))[1])]", "return [said + year + span / 2 * turned(now - Q(15, 24))[1]]"),
    ("anim.around", "a round more than there is", "refs.py", "(now / length).__floor__()", "(now / length).__ceil__()"),
    ("anim.tick", "a new clip that begins when its blend is over", "refs.py", "now, new, ended = new, Q(0), k", "now, new, ended = Q(0), Q(0), k"),
    ("heat.given", "ice that begins to melt a moment too late", "refs.py", "not (less(q, need) if up else less(need, q))", "(less(need, q) if up else less(q, need))"),
    ("heat.air", "a glow that is as strong as at the end of the time", "refs.py", "(a.kelvin ** 2 + air ** 2) * (a.kelvin + air)", "(a.kelvin ** 2 + air ** 2) * (air + air)"),
    ("heat.touch", "two that touch with the side of the larger one", "refs.py", "face = min(area_a, area_b) / 6", "face = max(area_a, area_b) / 6"),
    ("npc.fade", "a feeling that also fades backwards", "refs.py", "max(t, Q(0)) for t in times", "abs(t) for t in times"),
    ("mind.movement_time", "a target with half of its width", "refs.py", "log2(2 * distance / width)", "log2(4 * distance / width)"),
    ("drive.need", "a need that is only limited at the end", "second.cpp", "at = at < 0 ? Q(0) : at > whole ? whole : at; }", "}"),
    ("drive.fear", "a threat that is seen just where it isn't any more", "refs.py", "halved(dt / 25)", "halved(dt / 24)"),
    ("germs.count", "germs that multiply by the minute", "second.cpp", "a[1].q * a[k].q / 3600", "a[1].q * a[k].q / 3599"),
    ("plant.light", "the declination that Cooper has printed", "refs.py", 'declination = D("23.44")', 'declination = D("23.45")'),
    ("plant.tree", "a tree whose curve is a little flatter", "second.cpp", "out(Exp(Ln(was * left + root * (R(1) - left)) * a[4].r));", "out(Exp(Ln(was * left + root * (R(1) - left)) * a[4].r * R(Q(1000001, 1000000))));"),
    ("plant.height", "a plant that needs a little more water", "refs.py", 'crowded(height, most, rate * limited(water / D("0.56")', 'crowded(height, most, rate * limited(water / D("0.57")'),
    ("runner.effort", "somebody who climbs as well as a machine", "second.cpp", 'dec("980665", "25000")', 'dec("980665", "26000")'),
    ("runner.tired", "a reserve that comes back a little later", "refs.py", "back, use = 2 * ln(2)", "back, use = 2 * ln(Q(199, 100))"),
    ("planet.place", "an ellipse around its middle and not around its focus", "refs.py", "x, y = cos(at) - e, narrow", "x, y = cos(at), narrow"),
    ("sky.sun", "a sun that rises in the west", "refs.py", "return [-(c * west)", "return [(c * west)"),
    ("sky.light", "a sun that is gone at once when it sets", "refs.py", 'min(up / D("0.0093"), Q(1))', "Q(1)"),
    ("weather.temperature", "a year that is warmest on its longest day", "refs.py", "turned((now - 200) / 365)", "turned((now - 172) / 365)"),
    ("weather.change", "weather that has changed a little too early", "second.cpp", "long_ = most(a[2].q, 0) * 3600", "long_ = most(a[2].q, 0) * 3599"),
    ("weather.here", "a climate that fades in its last quarter", "refs.py", "left = 5 - 5 * sqrt", "left = 4 - 4 * sqrt"),
    ("weather.way", "a wind that comes from where it goes", "refs.py", "way = atan2(-east, south)", "way = atan2(east, -south)"),
    ("weather.push", "air that brakes as if the step were over at once", "refs.py", "(k / (1 + k))", "k"),
    ("drive.strongest", "a drive that has to be above 0.2", "refs.py", 'if a[k] >= D("0.2") else None', 'if a[k] > F32.value(F32.text("0.2")) else None'),
    ("wear.blow", "a disc that is a hair too large", "refs.py", "Q(15, 16) * speed ** 2", "Q(1500001, 1600000) * speed ** 2"),
    ("wear.damage", "a blow of exactly a tenth", "refs.py", "if abs(s) * 10 >= strength:", "if abs(s) * 10 > strength:"),
    ("wings.force", "a plate with less drag than it has", "refs.py", 'D("1.11") + D("0.018") * ratio', 'D("1.11") + D("0.017") * ratio'),
    ("profiler.overlay", "a number on the screen that is cut off", "refs.py", "return whole(x + Q(1, 2))", "return whole(x)"),
    ("turn.set", "a turn past half around, the other way", "refs.py", "if 180 < degrees < 540", "if 180 < degrees < 360"),
    ("world.order", "the last system that is ready in place of the first", "refs.py", "u = heapq.heappop(ready)[1]", "u = ready.pop()[1]"),
    ("world.order", "a circle that takes everybody's rules", "refs.py", "sum(part[u] != part[v] and v in later[u]", "sum(len(set(part.values())) == n and v in later[u]"),
]


def main():
    missed = 0
    if subprocess.run([sys.executable, os.path.join(HERE, "cross.py"), "4"], stdout=subprocess.DEVNULL).returncode:
        sys.exit("cross.py fails without a fault")
    for reference, what, name, old, new in FAULTS:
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
        run = subprocess.run([sys.executable, os.path.join(WORK, "cross.py"), "12", reference], capture_output=True, text=True)
        lines = run.stdout.splitlines()
        caught = run.returncode == 1 and not run.stderr and len(lines) > 1  # by a disagreement, and not because it broke
        missed += not caught
        print(f"{'caught' if caught else 'MISSED'}: {what} ({reference if caught else run.stderr[-300:]})")
    shutil.rmtree(COPY)
    print(f"{len(FAULTS)} faults, {missed} missed")
    sys.exit(missed > 0)


if __name__ == "__main__":
    main()
