#!/usr/bin/env python3
"""Use Sculta (pure-Rust/WASM polyhedral modeler) to sculpt watertight hero props for Blender."""
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
SCULTA = str(ROOT.parents[1] / "sculta/bin/sculta.mjs")

BADGE_SC = """
shield = extrude2d([(-0.022, 0.024), (0.0, 0.029), (0.022, 0.024), (0.025, 0.004), (0.017, -0.018), (0.0, -0.030), (-0.017, -0.018), (-0.025, 0.004)], -0.004, 0.004) | rot(90, 0, 0) | bevel(all, 0.0012, 2) | smooth(35)
boss = cyl(0.010, 0.005, 20) | rot(90, 0, 0) | move(0, -0.005, 0.002)
badge = shield | add(boss) | smooth(35)
"""

STOPWATCH_SC = """
case_body = cyl(0.145, 0.056, 48) | rot(90, 0, 0) | bevel(all, 0.010, 3) | smooth(40)
bezel = torus(0.140, 0.012, 48, rings=16) | rot(90, 0, 0) | move(0, -0.026, 0) | smooth(40)
neck = cyl(0.018, 0.032, 20) | move(0, 0, 0.156) | smooth(35)
crown = cyl(0.028, 0.018, 24) | move(0, 0, 0.175) | bevel(all, 0.004, 2) | smooth(35)
loop = torus(0.032, 0.006, 28, rings=12) | move(0, 0, 0.205) | smooth(35)
pusher = cyl(0.011, 0.026, 16) | rot(0, 42, 0) | move(0.105, 0, 0.115) | bevel(all, 0.003, 2)
watch = case_body | add(bezel) | add(neck) | add(crown) | add(loop) | add(pusher) | smooth(38)
"""

CREST_2027_SC = """
numerals = text3d("2027", height=0.58, depth=0.14) | rot(90, 0, 0) | bevel(all, 0.008, 2) | smooth(35)
"""


def build_prop(src: str, name: str):
    sc_file = ASSETS / f"{name}.sculta"
    obj_file = ASSETS / f"{name}.obj"
    sc_file.write_text(src.strip() + "\n")
    res = subprocess.run(
        ["node", SCULTA, "eval", "--strict", "--json", "--out", str(obj_file), str(sc_file)],
        capture_output=True,
        text=True,
    )
    print(f"[{name}] rc={res.returncode} stdout={res.stdout.strip()}")
    if res.returncode != 0:
        print("stderr:", res.stderr.strip())
        raise RuntimeError(f"Sculta strict check failed for {name}")


if __name__ == "__main__":
    build_prop(BADGE_SC, "badge")
    build_prop(STOPWATCH_SC, "stopwatch")
    build_prop(CREST_2027_SC, "crest2027")
