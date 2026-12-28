#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Render a still or one 24-frame beat from the local train mesh and 3-D sets."""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "Promo/Prism/Island"
SCENES = ("port", "clock", "cliffs", "balloons", "skyline", "lake")


def fleet():
    with (STAGE / "逐拍表.tsv").open(encoding="utf-8-sig") as fh:
        speeds = {row[-1]: float(row[5]) for row in list(csv.reader(fh, delimiter="\t"))[1:]}
    for group in ("Rail", "Metro", "Urban"):
        base = ROOT / "Fine" / group
        table = base / "gallery/catalog.js"
        if not table.is_file():
            raise SystemExit("缺少模型与图鉴清单。请先在仓库根目录执行 python3 -B build.py")
        data = table.read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";")
        for card in json.loads(data):
            # This viaduct has two running rails. Other beam systems need other sets.
            if group == "Urban" and "槽轨" not in card["track"]:
                continue
            key = card["key"]
            yield key, (base, card, speeds[key])


def encoder(path):
    return subprocess.Popen([
        "ffmpeg", "-v", "error", "-nostdin", "-n", "-f", "rawvideo",
        "-pixel_format", "rgb24", "-video_size", "1920x1080", "-framerate", "60",
        "-i", "-", "-an", "-filter_threads", "1",
        "-vf", "vflip,scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-threads", "1", "-preset", "veryfast", "-g", "24",
        "-video_track_timescale", "60000", "-crf", "12", "-movflags", "+faststart",
        str(path),
    ], stdin=subprocess.PIPE)


def render(args, base, card, speed, tmp):
    # The original driver initializes the GL pipeline on import. Point its
    # scratch path at our private directory before importing it, even for stills.
    os.environ["COAST_TMP"] = str(tmp)
    os.environ["COAST_FINE"] = str(ROOT / "Fine")
    sys.path.insert(0, str(STAGE / "source/coast"))
    from PIL import Image
    import trainshot as stage

    key = card["key"]
    choice = args.scene or (SCENES[stage.keys.index(key)] if key in stage.keys else "cliffs")
    index = SCENES.index(choice)
    print(f"{card['label']} / {choice} / {speed:g} km/h")
    # The three series share the same OBJ conventions and pack layout.
    stage.preview.ASSETS = base / "pack/assets"
    source = stage.preview.resource("mtr:mtr_custom_resources.json")
    stage.vehicles = {car["id"]: car for car in json.loads(source.read_text("utf-8"))["vehicles"]}
    stage.catalog[key] = card

    # Retain the original orbit, lens, and roll. Re-time only the shared
    # longitudinal motion of the camera, its target and the train.
    original_camera = stage.camera

    def tracking(i, frame):
        eye, target, fov, roll, old_z, _ = original_camera(i, frame)
        z = (frame - 11.5) * speed / (3.6 * 60)
        eye[2] += z - old_z
        target[2] += z - old_z
        return eye, target, fov, roll, z, speed

    stage.camera = tracking
    land = stage.set_dress(index)
    model = stage.stock(key)
    result = tmp / ("shot" + args.output.suffix.lower())
    if result.suffix == ".mp4":
        with encoder(result) as proc:
            with proc.stdin:
                for i in range(24):
                    proc.stdin.write(stage.render(index, i, model, land))
        if proc.returncode:
            raise SystemExit(f"FFmpeg failed ({proc.returncode})")
    else:
        raw = stage.render(index, args.frame, model, land)
        frame = Image.frombytes("RGB", (stage.w, stage.h), raw)
        frame.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(result, quality=96, subsampling=0)
    # Render to a temporary file first. Never truncate someone else's take.
    with result.open("rb") as src, args.output.open("xb") as dst:
        shutil.copyfileobj(src, dst)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", nargs="?", help="图鉴编号，例如 cr400af")
    parser.add_argument("--list", action="store_true", help="列出当前布景可用的车型")
    parser.add_argument("--scene", choices=SCENES)
    parser.add_argument("--speed", type=float, help="速度（km/h），默认按逐拍表取值")
    parser.add_argument("--frame", type=int, choices=range(24), help="静帧序号，默认 11")
    parser.add_argument("-o", "--output", type=Path, help="新文件 .png / .jpg / .mp4")
    args = parser.parse_args()
    catalog = dict(fleet())
    if args.list:
        for key, (base, card, speed) in catalog.items():
            print(f"{key}\t{base.name}\t{card['label']}\t{speed:g}")
        return
    if args.key not in catalog or args.output is None:
        parser.error("请选择 --list 中的图鉴编号和 -o 输出文件")
    base, card, speed = catalog[args.key]
    if args.speed is not None:
        speed = args.speed
    if not 0 <= speed <= 500:
        parser.error("--speed 须在 0 至 500 之间")
    ext = args.output.suffix.lower()
    if ext not in (".mp4", ".png", ".jpg", ".jpeg"):
        parser.error("输出文件扩展名必须是 .png、.jpg、.jpeg 或 .mp4")
    if ext == ".mp4":
        if args.frame is not None:
            parser.error("--frame 只能用于静帧")
        if not shutil.which("ffmpeg"):
            parser.error("请安装带 libx264 的 FFmpeg")
    if args.frame is None:
        args.frame = 11
    if args.output.exists():
        parser.error("输出文件已存在，请更换文件名")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=args.output.parent, prefix="shot-") as tmp:
        render(args, base, card, speed, Path(tmp).resolve())
    print(args.output)


if __name__ == "__main__":
    main()
