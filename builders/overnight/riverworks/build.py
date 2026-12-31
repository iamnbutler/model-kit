#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
"""Build the two Riverworks originals, with optional native Godot playback and renders."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import buoy
import pike


def studio(models, args):
    with tempfile.TemporaryDirectory(prefix="riverworks-") as tmp:
        project = Path(tmp)
        home = project / "home"
        home.mkdir()
        env = dict(os.environ, HOME=str(home))
        (project / "project.godot").write_text("""config_version=5
[application]
config/name="Riverworks"
[display]
window/size/viewport_width=64
window/size/viewport_height=64
[rendering]
renderer/rendering_method="mobile"
rendering_device/driver.macos="metal"
""")
        shutil.copyfile(Path(__file__).with_name("preview.gd"), project / "preview.gd")
        for key, (glb, _) in models.items():
            shutil.copyfile(glb, project / (key + ".glb"))

        def godot(*options):
            subprocess.run([args.godot, "--path", str(project), *options],
                           cwd=project, env=env, check=True)

        godot("--headless", "--import")
        options = ["--audio-driver", "Dummy", "--script", "res://preview.gd", "--"]
        if args.live:
            godot("--resolution", "900x720", *options, "--live")
        if args.previews or args.inspect:
            godot(*options, *(["--inspect"] if args.inspect else []))
        if args.previews:
            for key, (_, webp) in models.items():
                png = project / (key + ".png")
                subprocess.run(["cwebp", "-quiet", "-lossless", "-m", "6",
                                str(png), "-o", str(webp)], check=True)
        if args.inspect:
            args.inspect.mkdir(parents=True, exist_ok=True)
            for image in project.glob("*.png"):
                shutil.copyfile(image, args.inspect / image.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="parent for the two model directories")
    parser.add_argument("--previews", action="store_true", help="also write 500x400 WebPs")
    parser.add_argument("--live", action="store_true", help="play one pass of all the clips")
    parser.add_argument("--inspect", type=Path, help="save studio and waterline PNGs here")
    parser.add_argument("--godot", default="godot", help="Godot executable name or absolute path")
    args = parser.parse_args()
    fish = args.output / "overnight-clockwork-pike"
    bell = args.output / "overnight-bell-buoy"
    pike.build(fish)
    buoy.build(bell)
    buoy.build(bell, lit=True)
    if args.previews or args.live or args.inspect:
        studio({"pike": (fish / "model.glb", fish / "preview.webp"),
                "buoy": (bell / "model.glb", bell / "preview.webp"),
                "lit": (bell / "states/lit.glb", bell / "states/lit.webp")}, args)


if __name__ == "__main__":
    main()
