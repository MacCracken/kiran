#!/usr/bin/env python3
"""Plants one fault at a time in a copy of the project, and sees whether scripts/gates.sh objects, by the part that is there for it.

    scripts/gates_faults.py              every fault
    scripts/gates_faults.py ledger elf    those that need these parts and no others

The project itself is only read. The copies are in build/gate-faults, which this deletes. Each part first has to pass with nothing
planted: one that always fails would refuse every fault. In the copies the oracle works through fewer cases, and wine keeps the
folder that gates.sh made for it. JOBS copies at a time, 4 otherwise."""
import concurrent.futures, glob, os, re, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPIES = os.path.join(ROOT, "build", "gate-faults")
NOTHING = "nothing"
MAIN = "    test_ganita();\n"
CHECK = '    assert_eq(bits(root), 0x3FF6A09E667F3BCD, "and so is the square root of 2");\n'
ONE = "# One.\n#must_use\nfn one(): i64 { return 1; }\n\n"          # whoever calls it without using it gets a warning
IDLE = sum(open(p).read().count("\nfn kiran_") for p in glob.glob(os.path.join(ROOT, "src", "*.cyr"))) // 3    # so many functions are more than the fifth that may be left out

FUZZER = '''# reach.fcyr — goes to a block's end, or past it.

# The harness.
fn main(): i64 {
    alloc_init();
    var p = alloc(16);
    %s
    return %s;
}

var r = main();
sys_exit_group(r);
'''
SILENT = '''# silent.tcyr — a suite that ends before it says how it went.

# The harness.
fn main(): i64 {
    alloc_init();
    if (load8("a") == 97) { return 0; }
    return assert_summary();
}

var r = main();
sys_exit_group(r);
'''
MARKED = '''# marked.tcyr — ports a test in a function that nothing calls.

# rust src/world.rs: clock_tick
fn test_clock() {
    assert_eq(1, 1, "one is one");
    return 0;
}

# The harness.
fn main(): i64 {
    alloc_init();
    assert_eq(1, 1, "one is one");
    return assert_summary();
}

var r = main();
sys_exit_group(r);
'''


def on(macro, code):
    """The code in the scaffold's suite, for one target only."""
    return ("tests/scaffold.tcyr", CHECK, CHECK + f"#ifdef {macro}\n{code}#endif\n")


# (part, what is planted, [(file, old text or None for a new file, new text)], what the gate has to say)
FAULTS = [
    *((p, NOTHING, [], None) for p in ("hygiene", "ledger", "dist", "examples", "program", "oracle", "elf", "bounds", "aarch64", "pe", "truth", "coverage", "bench", "fuzz", "graphics")),
    ("hygiene", "an edited file in lib/", [("lib/hisab.cyr", "\n", "\n# edited\n")], "=== lock: FAILED"),
    ("hygiene", "a badly formatted line", [("src/main.cyr", "    alloc_init();", "      alloc_init();")], "format of src/main.cyr"),
    ("hygiene", "a line that is too long", [("src/main.cyr", "# Says what the program", "#" + " long" * 25 + "\n# Says what the program")], "lint of src/main.cyr"),
    ("hygiene", "a function without a comment", [("src/main.cyr", "var r = main();", "fn idle() { return 0; }\n\nvar r = main();")], "without a comment"),
    ("hygiene", "a warning in the program", [("src/main.cyr", "# Says what the program", ONE + "# Says what the program"), ("src/main.cyr", "    args_init();", "    args_init();\n    one();")], "warnings in the program"),
    ("hygiene", "a program with another version", [("programs/kiran.cyr", 'cstring { return "', 'cstring { return "9')], "another version than VERSION"),
    ("program", "another word in what the program says", [("programs/kiran.cyr", '" live entity\\n"', '" living entity\\n"')], "says something else on x86_64"),
    ("program", "a name that AGNOS doesn't have", [("src/watch.cyr", "    #ifndef CYRIUS_TARGET_AGNOS\n    to[0]", "    #ifndef CYRIUS_TARGET_WIN\n    to[0]")], "it doesn't compile for AGNOS"),
    ("program", "another exit code", [("programs/kiran.cyr", "return n > 0;", "return 0;")], "says something else on x86_64"),
    ("hygiene", "a link to a file that is not there", [("CONTRIBUTING.md", "## Setup", "[here](docs/nowhere.md)\n\n## Setup")], "there is no docs/nowhere.md"),
    ("hygiene", "a link to a heading that is not there", [("CONTRIBUTING.md", "## Setup", "[here](README.md#nowhere)\n\n## Setup")], "has no heading #nowhere"),
    ("hygiene", "a module that tests do not get", [("cyrius.cyml", '    "src/log.cyr",\n]', "]")], "name other modules"),
    ("hygiene", "a module that is in no bundle", [("src/lost.cyr", None, "# lost.cyr — nothing yet.\n")], "is in no bundle"),
    ("hygiene", "a module that the tests of physics do not get", [("tests/physics/test.cyml", '    "../../src/physics_scene.cyr",\n', "")], "tests/physics/test.cyml and [lib.physics] name other modules"),
    ("hygiene", "a module of 3D that its answers do not get", [("tests/answers_3d.cyr", 'include "src/motion_3d.cyr"\n', "")], "tests/answers_3d.cyr and [lib.physics-3d lib.audio lib.acoustics] name other modules"),
    ("hygiene", "a module that the answers do not get", [("tests/answers.cyr", 'include "src/physics_shapes.cyr"\n', "")], "tests/answers.cyr and [lib.physics lib.fluids lib.navigation lib.audio lib.net] name other modules"),
    ("hygiene", "a module of 3D that what floats does not get", [("tests/fluid_bodies_3d/test.cyml", '    "../../src/motion_3d.cyr",\n', "")], "tests/fluid_bodies_3d/test.cyml and [lib.physics-3d lib.fluids lib.fluid-bodies] name other modules"),
    ("hygiene", "a module for how somebody thinks that its tests do not get", [("tests/behavior/test.cyml", '    "../../src/cognition.cyr",\n', "")], "tests/behavior/test.cyml and [lib.behavior] name other modules"),
    ("hygiene", "a module of what is seen that its tests do not get", [("tests/models/test.cyml", '    "../../src/stage.cyr",\n', "")], "tests/models/test.cyml and [lib.models] name other modules"),
    ("hygiene", "a module of the network that its tests do not get", [("tests/net/test.cyml", '    "../../src/net_line.cyr",\n', "")], "tests/net/test.cyml and [lib.net] name other modules"),
    ("hygiene", "a module of what flies that its tests do not get", [("tests/wings/test.cyml", '    "../../src/wings.cyr",\n', "")], "tests/wings/test.cyml and [lib.physics-3d lib.dynamics lib.wings] name other modules"),
    ("examples", "a raft that leaves without its passenger", [(f, "            to[1] = to[1] + under.linear_velocity.z;\n", "") for f in ("src/motion_3d.cyr", "dist/kiran-physics-3d.cyr")], "the example ebbpost says something else"),
    ("dist", "blows that leave nothing", [(f, "    _kiran_wide_add(damage, damage, &part);\n", "") for f in ("src/wear.cyr", "dist/kiran-wear.cyr")], "consumer_dynamics.cyr goes wrong"),
    ("dist", "bodies that don't warm each other", [(f, "    return kiran_physics_along(w, 0, &_kiran_heat_after, err);\n", "    return Ok(0);\n") for f in ("src/heat_bodies.cyr", "dist/kiran-heat-bodies.cyr")], "consumer_dynamics.cyr goes wrong"),
    ("elf", "a menu behind which the game goes on", [("src/menus.cyr", "    if (m.deep == 0) { m.waited = kiran_game_pause(w, 1); }\n", "")], "menus on elf"),
    ("graphics", "a menu whose lines are too close", [("src/menu_show.cyr", "    dh_widget_set_gap(s.root, _kiran_menu_px(s, 12.0));\n", "    dh_widget_set_gap(s.root, _kiran_menu_px(s, 4.0));\n")], "a menu looks wrong"),
    ("elf", "a game that plays into a muted jack", [("src/sound_card.cyr", "    if (loud == 0) { return _KIRAN_SOUNDCARD_MUTED; }\n", "")], "loudspeaker-card on elf"),
    ("elf", "wings that know nothing of a weight", [("src/wings.cyr", "    right[1] = falls.y * dt;\n", "    right[1] = falls.y * dt * 0.5;\n")], "wings-wings on elf"),
    ("dist", "a figure that is asked and says nothing", [(f, "    if (right == 1) {                                      # all of these are the event's now\n", "    if (right == 1 || 1 == 1) {\n        kiran_events_clear(events);\n") for f in ("src/ask.cyr", "dist/kiran-ai.cyr")], "consumer_ai.cyr goes wrong"),
    ("dist", "a script whose answer is lost", [(f, "    return _kiran_answer_apply(w, e, r.entity, s, _kiran_run_answer(r));\n", "    return 0;\n") for f in ("src/script_run.cyr", "dist/kiran-script.cyr")], "consumer_script.cyr goes wrong"),
    ("elf", "scripts that can have all the memory there is", [("src/script_run.cyr", "    SandboxPolicy_set_memory_limit_mb(rights, (r.memory + 1048575) / 1048576);\n", "    SandboxPolicy_set_memory_limit_mb(rights, 4096);\n")], "scripts-modules on elf"),
    ("dist", "two machines that don't hear each other's losses", [(f, "        if (one.tries > 0 && again == 0 && _kiran_peer_lost(p, one.packet, one.sent, one.tries, now) == 0) { continue; }\n", "        if (one.tries > 0) { continue; }\n") for f in ("src/net_line.cyr", "dist/kiran-net.cyr")], "consumer_net.cyr goes wrong"),
    ("dist", "a bundle that is not current", [("src/error.cyr", "# Fails because an allocation was refused.", "# Fails since an allocation was refused.")], "dist/ is not current"),
    ("dist", "a bundle that says something else", [(f, '"there is no such entity: "', '"no such entity: "') for f in ("src/error.cyr", "dist/kiran.cyr")], "goes wrong"),
    ("dist", "physics that stands still", [(f, "    if (p.world.step() != IM_ERR_NONE) {\n", "    if (1 == 2) {\n") for f in ("src/physics.cyr", "dist/kiran-physics.cyr", "dist/kiran-physics-3d.cyr")], "consumer_physics.cyr goes wrong"),
    ("dist", "a body in 3D that is never turned", [(f, "    s.rotation = _kiran_quat_unit(place.rotation);\n", "") for f in ("src/motion_3d.cyr", "dist/kiran-physics-3d.cyr")], "consumer_physics_3d.cyr goes wrong"),
    ("dist", "water that lifts nothing", [(f, "var lift: f64 = density * pull * volume", "var lift: f64 = 0.0 * density * pull * volume") for f in ("src/fluid_bodies.cyr", "dist/kiran-fluid-bodies.cyr")], "consumer_fluids.cyr goes wrong"),
    ("dist", "bodies that nobody lets walk", [(f, "    t, v = physics.world.set_body_state(b.body, s);\n", "") for f in ("src/walk_bodies.cyr", "dist/kiran-navigation-bodies.cyr")], "consumer_navigation.cyr goes wrong"),
    ("dist", "a file that is read as silence", [(f, "    a.read = &_kiran_sound_read_file;\n", "") for f in ("src/sound_files.cyr", "dist/kiran-audio-files.cyr")], "consumer_audio.cyr goes wrong"),
    ("dist", "a door that lets nothing through", [(f, "    r.area = 4.0 * size * r.open;\n", "    r.area = 0.0 * size * r.open;\n") for f in ("src/rooms.cyr", "dist/kiran-acoustics.cyr")], "consumer_acoustics.cyr goes wrong"),
    ("dist", "a film without its sound", [(f, "    a.makers[_KIRAN_MAKES_FILMS] = &_kiran_films_mix;\n", "    a.makers[_KIRAN_MAKES_FILMS] = 0;\n") for f in ("src/films.cyr", "dist/kiran-media.cyr")], "consumer_media.cyr goes wrong"),
    ("dist", "a guard who says nothing", [(f, "    a.makers[_KIRAN_MAKES_SPEECH] = &_kiran_talk_all;\n", "    a.makers[_KIRAN_MAKES_SPEECH] = 0;\n") for f in ("src/talk.cyr", "dist/kiran-voice.cyr")], "consumer_voice.cyr goes wrong"),
    ("dist", "wolves that nobody fears", [(f, "    if (more.h > 0.0) { *level = *near; }\n", "") for f in ("src/creatures.cyr", "dist/kiran-creatures.cyr")], "consumer_behavior.cyr goes wrong"),
    ("dist", "a ball that nobody shows", [(f, "    _kiran_stage_models(w, s, shelf, r, err)?;\n", "") for f in ("src/stage.cyr", "dist/kiran-models.cyr")], "consumer_models.cyr goes wrong"),
    ("dist", "a window that keeps its keys for itself", [(f, "        return kiran_game_input(w, KiranKeyPressed(key), err);\n", "        return Ok(0);\n") for f in ("src/window.cyr", "dist/kiran-window.cyr")], "consumer_window.cyr goes wrong"),
    ("dist", "filters that nobody applies", [(f, "    kiran_resource_mut<KiranShelf>(w).filter = &_kiran_filters_shown;\n", "") for f in ("src/filters.cyr", "dist/kiran-images.cyr")], "consumer_images.cyr goes wrong"),
    ("dist", "a mistake that only logging compiles", [(f, "return sakshi_debug(t.at, t.len);", "return sakshi_debag(t.at, t.len);") for f in ("src/log.cyr", "dist/kiran.cyr")], "-D KIRAN_LOGGING"),
    ("ledger", "a comment that names no function", [("src/error.cyr", "KiranError, Result", "KiranError, Results")], "has no such item"),
    ("ledger", "a comment that names no test", [("tests/scaffold.tcyr", "# The harness.", "# rust src/world.rs: clock_tock\n# The harness.")], "has no such test"),
    ("ledger", "a test that never runs", [("tests/marked.tcyr", None, MARKED)], "never runs"),
    ("ledger", "a phase that is ticked and not ported", [("tests/lore/lore.bcyr", "# rust benches/science.rs: science/lore/stochastic_uniform, science/lore/stochastic_normal\n", "")], "11.1 is done, and "),
    ("ledger", "a ledger that is not current", [("docs/development/ledger.md", "| 2.4 |", "| 2.5 |")], "is not current"),
    ("ledger", "a test that is no longer asked for", [("scripts/ledger.py", '"smooth_reexport")', '"smooth_export")')], "1.1.0 has nothing like it"),
    ("oracle", "a wrong digit of pi", [("scripts/oracle/exact.py", "_atan_inverse(239, p + 8)", "_atan_inverse(238, p + 8)")], "exact arithmetic"),
    ("oracle", "a mistake in a reference", [("scripts/oracle/refs.py", "r = far / (near - far)", "r = near / (near - far)")], "the two methods differ"),
    ("oracle", "a comparison that sees nothing", [("scripts/oracle/cross.py", "    sys.exit(wrong > 0)", "    sys.exit(0)")], "a fault in the oracle gets past it"),
    ("oracle", "a judge that lets all pass", [("scripts/oracle/sweep.py", "if form.within(got, x):", "if True:")], "the judge"),
    ("truth", "a sum that is rounded the wrong way at a middle", [("src/sum.cyr", "(m & 1) == 1", "(m & 1) == 0")], "past its limit"),
    ("truth", "a product that drops its smallest part", [("src/wide.cyr", "_gcr_td_mul(a.h, a.m, a.l, b.h, b.m, b.l)", "_gcr_td_mul(a.h, a.m, 0.0, b.h, b.m, b.l)")], "past its limit"),
    ("truth", "a body that is turned the wrong way", [("src/body_spot_2d.cyr", "    _kiran_wide_sub(&x, &none, &x);\n", "")], "past its limit"),
    ("truth", "a turn in 3D that is not seen in the mirror", [("src/body_spot_3d.cyr", "if (odd * a.flipped[k] < 0.0)", "if (0.0 > 1.0)")], "past its limit"),
    ("truth", "a thing that is more than all under water", [("src/fluids.cyr", "    if (under > 1.0) { under = 1.0; }\n", "")], "past its limit"),
    ("truth", "a sound that jumps from one ear to the other", [("src/mix.cyr", "        if (y.h > 0.0) {\n            _kiran_wide_mul(&y, &y, &length);\n", "        if (y.h > 1.0) {\n            _kiran_wide_mul(&y, &y, &length);\n")], "past its limit"),
    ("truth", "a room whose walls are taken for the box around them", [("src/acoustics.cyr", "    if (r.whole == 0) { _kiran_wide_set(&volume, _kiran_room_around(r)); }\n", "    _kiran_wide_set(&volume, _kiran_room_around(r));\n")], "past its limit"),
    ("truth", "a place that is reached a hair too early", [("src/nav.cyr", "    if (far - hair > most) { return 0; }", "    if (far * 0.999999 > most) { return 0; }"), ("src/nav.cyr", "    return _kiran_sum_products_sign(&s) <= 0;", "    return 1;")], "past its limit"),
    ("dist", "a tree that never grows", [(f, "    _kiran_plant_grow(p, &c, light);\n", "") for f in ("src/plants.cyr", "dist/kiran-plants.cyr")], "consumer_biology.cyr goes wrong"),
    ("hygiene", "a name that two modules have", [("src/creatures.cyr", "fn kiran_creature_drop(", "fn kiran_voice_drop(")], "more than one module has: kiran_voice_drop"),
    ("hygiene", "a document with a name that there isn't", [("docs/guides/scripts.md", "kiran_scripts_run(", "kiran_scripts_go(")], "there is no kiran_scripts_go in the code"),
    ("hygiene", "a level in a document that is wrong", [("docs/guides/graphics.md", 'light = { of = "sun", intensity = 1', 'light = { of = "son", intensity = 1')], "a level is wrong"),
    ("hygiene", "a reference that is not current", [("docs/reference/kiran-fluids.md", "# kiran-fluids.cyr", "# kiran-fluid.cyr")], "is not current: run scripts/reference.py"),
    ("hygiene", "a long line in a file that stands not alone", [("src/wings.cyr", "# wings.cyr — ", "# wings.cyr — " + "wing " * 30)], "lint of src/wings.cyr"),
    ("examples", "a ball that is larger than it was", [("docs/examples/physics_demo.cyr", "kiran_collider_ball(&c, 0.5)", "kiran_collider_ball(&c, 0.75)")], "the example physics_demo says something else"),
    ("examples", "an example that nobody looks at", [("docs/examples/lost.cyr", None, "fn main(): i64 { return 0; }\n")], "an example that tests/examples.txt doesn't have"),
    ("hygiene", "a module of the weather that its tests do not get", [("tests/weather/test.cyml", '    "../../src/sky.cyr",\n', "")], "tests/weather/test.cyml and [lib.astronomy lib.weather] name other modules"),
    ("dist", "moons that stand still", [(f, "        _kiran_wide_add(turns, turns, &by);\n    }\n    # Whole turns go", "    }\n    # Whole turns go") for f in ("src/orbits.cyr", "dist/kiran-orbits.cyr")], "consumer_astronomy.cyr goes wrong"),
    ("dist", "wind that pushes nothing", [(f, "    return kiran_physics_along(w, &_kiran_weather_before, 0, err);\n", "    return Ok(0);\n") for f in ("src/weather_bodies.cyr", "dist/kiran-weather-bodies.cyr")], "consumer_astronomy.cyr goes wrong"),
    ("dist", "wings that hear of no weather", [(f, "    air.air = &_kiran_weather_carries;\n", "") for f in ("src/weather_wings.cyr", "dist/kiran-weather-wings.cyr")], "consumer_dynamics.cyr goes wrong"),
    ("truth", "a planet that is a hair too early", [("src/orbits.cyr", "    _kiran_wide_set(&by, -b.eccentricity);\n    _kiran_wide_add(&c, &c, &by);\n", "    _kiran_wide_set(&by, -b.eccentricity * 1.000001);\n    _kiran_wide_add(&c, &c, &by);\n")], "past its limit"),
    # Its program is named first: the one for dynamics has the sun as well, and is asked nothing about it.
    ("truth", "a sun that is a day ahead", [("tests/answers_astronomy.cyr", "# The sun. Returns 1", "# The sun. Returns 1"), ("src/sky.cyr", "    _kiran_season_year(days, 10.5, &x);\n", "    _kiran_season_year(days, 11.5, &x);\n")], "past its limit"),
    ("truth", "legs that tire a hair too fast", [("src/runners.cyr", "            _kiran_wide_over(&by, 603.0, 100.0);\n", "            _kiran_wide_over(&by, 603.0000000001, 100.0);\n")], "past its limit"),
    ("truth", "hunger that grows a hair too fast", [("src/creatures.cyr", "_kiran_wide_product_of(&all, 3600.0,", "_kiran_wide_product_of(&all, 3599.999,")], "past its limit"),
    ("truth", "a feeling that goes by what is gone of it", [("src/behavior.cyr", "ganita_f64_pow_cr(2.0, -(dt / p.half_life))", "1.0 - (1.0 - ganita_f64_pow_cr(2.0, -(dt / p.half_life)))")], "past its limit"),
    ("truth", "a figure that is a hair too far on its way", [("src/figures.cyr", "    _kiran_sum_products_add(&s, b, part);\n", "    _kiran_sum_products_add(&s, b, f32_from(f32_to(part) * 1.0000003));\n")], "past its limit"),
    ("truth", "an exposure that cuts off", [("src/tones.cyr", "f64_from(pixel) * gain + 0.5;", "f64_from(pixel) * gain;")], "past its limit"),
    ("truth", "a blow that is felt a hair too hard", [("src/wear.cyr", "    _kiran_wide_over(&stress, 4.0, 3.0);\n", "    _kiran_wide_over(&stress, 4.000000000000002, 3.0);\n")], "past its limit"),
    ("truth", "a wing that carries a hair too well", [("src/wings.cyr", "    _kiran_wide_pi(r, 2.0 * ratio);\n", "    _kiran_wide_pi(r, 2.000000000000001 * ratio);\n")], "past its limit"),
    ("truth", "a program that answers nothing", [("tests/oracle_calls.cyr", "callptr(answer) == 0) { put(", "1 == 1) { put(")], "past its limit"),
    ("truth", "a function that stops answering", [("tests/answers.cyr", "sums() | wides() | scenes()", "sums() | scenes()")], "is not answered"),
    ("truth aarch64", "another answer on aarch64", [("src/wide.cyr", "    return f32_from(odd);", "    #ifdef CYRIUS_ARCH_AARCH64\n    return f32_from(odd * 2.0);\n    #endif\n    return f32_from(odd);")], "other answers on aarch64"),
    ("graphics", "a game whose crates stay in the air", [("programs/kiran_play.cyr", "    kiran_bodies_play(w, err)?;\n", "")], "what is played looks wrong"),
    ("graphics", "a player who goes by the pictures and not by the steps", [("src/game.cyr", "kiran_players_step(w, c.timestep)", "kiran_players_step(w, c.delta)")], "Ebbpost goes another way with pictures"),
    ("graphics", "a program that draws in the dark", [(f, "const _KIRAN_SOORAT_BRIGHT = 0.6;", "const _KIRAN_SOORAT_BRIGHT = 0.0;") for f in ("src/card.cyr", "dist/kiran-rendering.cyr")], "a program that draws goes wrong"),
    ("graphics", "shadows of the last 64 alone", [("src/card.cyr", "c.shadow, c.draws, n, go > 0)", "c.shadow, c.draws, n, 0)")], "what is drawn is wrong"),
    ("graphics", "shadows of the last 64 alone, for a lamp", [("src/card.cyr", "c.atlas, square, c.draws, n, go > 0)", "c.atlas, square, c.draws, n, 0)")], "what is drawn is wrong"),
    ("graphics", "a stop that is no stop", [("src/card.cyr", "return ganita_f64_pow(2.0,", "return ganita_f64_pow(1.9,")], "what is drawn is wrong"),
    ("graphics", "a lamp that is a little too bright", [("src/card.cyr", "{ much = much * 2.0; }", "{ much = much * 2.1; }")], "another one than the oracle's"),
    ("elf", "a check that fails", [("tests/scaffold.tcyr", "0x3F7B993FE00D5376, \"e^", "0x3F7B993FE00D5377, \"e^")], "scaffold on elf"),
    ("elf", "a check that fails in a folder below", [("tests/logging/events.tcyr", "0 is used dt=NaN", "0 is used dt=nan")], "logging-events on elf"),
    ("elf", "a suite that ends early", [("tests/silent.tcyr", None, SILENT)], "silent"),
    ("elf", "a warning in a suite", [("tests/scaffold.tcyr", "# The harness.", ONE + "# The harness."), ("tests/scaffold.tcyr", MAIN, MAIN + "    one();\n")], "warnings in scaffold on elf"),
    ("bounds", "a subscript past the end", [("tests/scaffold.tcyr", CHECK, CHECK + "    var few: i64[2];\n    var k = 2 + load8(\"\");\n    few[k] = 0;\n")], "scaffold on bounds"),
    ("aarch64", "a check that fails on aarch64 alone", [on("CYRIUS_ARCH_AARCH64", '    assert_eq(1, 2, "only here");\n')], "scaffold on aarch64"),
    ("pe", "a check that fails on Windows alone", [on("CYRIUS_TARGET_WIN", '    assert_eq(1, 2, "only here");\n')], "scaffold on pe"),
    ("pe", "a check that fails beside a crash in wine", [("tests/scripts_logging/told.tcyr", "    return assert_summary();\n", '    println("wine: Unhandled page fault");\n    assert_eq(1, 2, "every time");\n    return assert_summary();\n')], "scripts_logging-told on pe"),
    ("elf aarch64", "another line on aarch64, without a failure", [on("CYRIUS_ARCH_AARCH64", '    println("=== other ===");\n')], "=== same on aarch64: FAILED"),
    ("elf pe", "another line on Windows, without a failure", [on("CYRIUS_TARGET_WIN", '    println("=== other ===");\n')], "=== same on pe: FAILED"),
    ("coverage", "functions that no suite enters", [("src/error.cyr", "# Fails because an allocation was refused.", "".join(f"# Idle.\n#must_use\nfn kiran_idle_{k}(): i64 {{ return {k}; }}\n\n" for k in range(IDLE)) + "# Fails because an allocation was refused.")], "less than 80 %"),
    ("bench", "a benchmark that ends with an error", [("tests/foundation.bcyr", "    return 0;\n}\n\nvar exit_code", "    return 3;\n}\n\nvar exit_code")], "benchmark tests/foundation.bcyr"),
    ("fuzz", "nothing, in a harness that stays inside", [("tests/reach.fcyr", None, FUZZER % ("store64(p + 8, 1);\n    assert_eq(load64(p + 8), 1, \"inside\");", "assert_summary()"))], None),
    ("fuzz", "a write past the end", [("tests/reach.fcyr", None, FUZZER % ("store64(p + 16, 1);\n    assert_eq(1, 1, \"one\");", "assert_summary()"))], "fuzzing"),
    ("fuzz", "a read past the end", [("tests/reach.fcyr", None, FUZZER % ("fmt_int(load64(p + 16));\n    println(\"\");\n    assert_eq(1, 1, \"one\");", "assert_summary()"))], "fuzzing"),
    ("fuzz", "a harness that does not look at its last block", [("tests/reach.fcyr", None, FUZZER % ("store64(p + 16, 1);", "0"))], "ends without assert_summary()"),
]
# In a copy: fewer cases, and the oracle's second program as it is built.
QUICK = [("tests/text.fcyr", "ROUNDS = 20000", "ROUNDS = 200"), ("tests/scene.fcyr", "ROUNDS = 6000", "ROUNDS = 300"),
         ("tests/files.fcyr", "ROUNDS = 40000", "ROUNDS = 2000"),
         ("tests/scene_update.fcyr", "ROUNDS = 3000", "ROUNDS = 200"),
         ("tests/input.fcyr", "ROUNDS = 300", "ROUNDS = 30"),
         ("tests/physics/games.cyr", "ROUNDS = 1200", "ROUNDS = 400"),
         ("tests/camera.fcyr", "CAMERAS = 8000", "CAMERAS = 800"),
         ("tests/animation.fcyr", "FIGURES = 4000", "FIGURES = 400"),
         ("tests/assets.fcyr", "FOLDERS = 600", "FOLDERS = 60"),
         ("tests/models/models.fcyr", "ROUNDS = 6000", "ROUNDS = 800"),
         ("tests/images/filters.fcyr", "ROUNDS = 1200", "ROUNDS = 200"),
         ("tests/scripts/answers.fcyr", "ROUNDS = 9000", "ROUNDS = 600"),
         ("tests/ai/answers.fcyr", "ROUNDS = 4000", "ROUNDS = 400"),
         ("tests/scripts/beside.fcyr", "ROUNDS = 500", "ROUNDS = 60"),
         ("scripts/gates.sh", "python3 scripts/oracle/cross.py ||", "python3 scripts/oracle/cross.py 3 ||"),
         ("scripts/gates.sh", "\"$OUT/$p.exe\" > \"$OUT/truth-$p.log\"", "\"$OUT/$p.exe\" 40 > \"$OUT/truth-$p.log\"")]


def edit(where, file, old, new):
    path = os.path.join(where, file)
    if old is None:
        with open(path, "w") as f:
            f.write(new)
        return
    with open(path) as f:
        text = f.read()
    if old not in text:
        raise SystemExit(f"gates_faults.py: {file} has no {old[:60]!r}")
    with open(path, "w") as f:
        f.write(text.replace(old, new, 1))


def placeless():
    """Every planted fault whose place is gone, which is seen before the first one is planted, and by the gate for cleanliness."""
    out = []
    for parts, what, edits, _ in FAULTS:
        texts = {}
        for file, old, new in edits + QUICK:
            path = os.path.join(ROOT, file)
            if old is None:
                texts[file] = new
                continue
            if file not in texts:
                texts[file] = open(path).read() if os.path.exists(path) else ""
            if old not in texts[file]:
                out.append(f"{parts}, {what}: {file} has no {old[:60]!r}")
            texts[file] = texts[file].replace(old, new, 1)
    return out


def answers_of(files):
    """The first of the answering programs that has one of these files in it; what is in the core is in all of them."""
    programs = sorted(glob.glob(os.path.join(ROOT, "tests", "answers*.cyr")), key=len)
    for f in files:
        for p in programs:
            if p.endswith(f) or f'include "{f}"\n' in open(p).read():
                return os.path.basename(p)[:-4]
    return "answers"


def plant(job):
    k, (parts, what, edits, says) = job
    where = os.path.join(COPIES, str(k))
    shutil.copytree(ROOT, where, ignore=lambda d, names: [n for n in names if n in (".git", "build", "__pycache__") or ".cyrtmp." in n or os.path.join(d, n) == os.path.join(ROOT, "rust-old")])
    os.symlink(os.path.join(ROOT, "rust-old"), os.path.join(where, "rust-old"))
    os.makedirs(os.path.join(where, "build"))
    second = os.path.join(ROOT, "build", "second")
    if os.path.exists(second):
        shutil.copy2(second, os.path.join(where, "build", "second"))
    for e in edits + QUICK:
        edit(where, *e)
    env = dict(os.environ, JOBS="2", PLANTED="1")
    env.setdefault("MABDA", os.path.join(os.path.dirname(ROOT), "mabda"))
    env.setdefault("WASMTIME_EXE", os.path.join(ROOT, "build", "tools", "wasmtime.exe"))
    if os.path.isfile(os.path.join(ROOT, "build", "gates", "wine", "system.reg")):
        env["WINEPREFIX"] = os.path.join(ROOT, "build", "gates", "wine")
    if parts.split()[0] == "truth" and says:
        env["TRUTH"] = answers_of(e[0] for e in edits)
    if parts.split()[0] in ("elf", "bounds", "aarch64", "pe") and says:
        # The suite that is to object by what it says, and what else is planted; "=== same on" is about scaffold's.
        named = re.match(r"(?:warnings in )?(\S+) on ", says)
        env["SUITES"] = "scaffold silent " + (named.group(1) if named else "")
    if parts == "fuzz" and edits:
        env["FUZZER"] = os.path.basename(edits[0][0])[:-5]
    if parts == "dist" and says and "not current" not in says:
        named = re.match(r"(consumer\w*)\.cyr", says)
        env["CONSUMER"] = named.group(1) if named else "consumer"
    r = subprocess.run(["bash", "scripts/gates.sh", *parts.split()], cwd=where, env=env, capture_output=True, text=True)
    out = r.stdout + r.stderr
    shutil.rmtree(where)
    if "SKIPPED" in out:
        return parts, what, True, "not looked at: " + next(x for x in out.splitlines() if "SKIPPED" in x).strip()
    if says is None:
        return parts, what, r.returncode == 0, "passes" if r.returncode == 0 else "REFUSED, though nothing is wrong:\n" + out[-900:]
    good = r.returncode != 0 and says in out
    return parts, what, good, "refused" if good else ("GOT PAST THE GATE" if r.returncode == 0 else f"refused, but not by {says!r}:\n{out[-900:]}")


def wine_server(how):
    """Starts a wine server that stays (-p), or ends it (-k). `cyrius test` ends whatever a finished suite leaves behind. If that is
    the server that the copies share, every other suite on it dies with the code 0. gates.sh keeps one for itself, but not when it
    is given a folder, as here."""
    prefix = os.path.join(ROOT, "build", "gates", "wine")
    if not os.path.isfile(os.path.join(prefix, "system.reg")):
        return
    # Without following links, which on a large machine lead round in circles.
    tool = shutil.which("wineserver") or next((os.path.join(d, f) for top in ("lib", "lib64", "libexec") for d, _, files in os.walk("/usr/" + top) for f in files
                                               if f.startswith("wineserver") and os.access(os.path.join(d, f), os.X_OK)), None)
    if tool:
        subprocess.run([tool, how], env=dict(os.environ, WINEPREFIX=prefix, WINEDEBUG="-all"), stderr=subprocess.DEVNULL)


def main():
    asked = sys.argv[1:]
    gone = placeless()
    if gone or asked == ["--check"]:
        print("\n".join(gone) or f"{len(FAULTS)} faults have their places")
        sys.exit(len(gone) > 0)
    jobs = [(k, f) for k, f in enumerate(FAULTS) if not asked or set(f[0].split()) <= set(asked)]
    if not jobs:
        sys.exit(__doc__)
    shutil.rmtree(COPIES, ignore_errors=True)
    missed = 0
    began = time.time()
    wine_server("-p")
    try:
        with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as pool:
            for parts, what, good, how in pool.map(plant, jobs):
                missed += not good
                print(f"{parts:12}{what}: {how}", flush=True)
    finally:
        wine_server("-k")
    shutil.rmtree(COPIES, ignore_errors=True)
    planted = sum(f[3] is not None for _, f in jobs)
    # GitHub shows a notice to everybody, and the log only to who is signed in.
    print(("::notice title=faults::" if os.environ.get("GITHUB_ACTIONS") else "") + f"{planted} faults planted, {missed} wrong, {time.time() - began:.0f} s")
    sys.exit(missed > 0)


if __name__ == "__main__":
    main()
