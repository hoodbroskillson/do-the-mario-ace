"""Offline build entry point. All private outputs are confined to build/."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "build"
MOVIE = "Do-the-Mario.rnm"


def check_inputs(rom, video):
    for path in (rom, video):
        if not path.is_file():
            raise SystemExit(f"File not found: {path}")
    image = rom.read_bytes()
    if (len(image) != 40976 or image[:4] != b"NES\x1a" or
            hashlib.md5(image[16:], usedforsecurity=False).hexdigest() !=
            "8e3630186e35d477231bf8fd50e54cdd"):
        raise SystemExit("Expected a matching World iNES dump. See README.md.")
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        raise SystemExit("Install FFmpeg with ffprobe and libsoxr on PATH.")
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video]))
    if not {"audio", "video"} <= {s["codec_type"] for s in info["streams"]}:
        raise SystemExit("The local credits clip must include picture and sound.")
    if not 45 <= float(info["format"]["duration"]) <= 45.3:
        raise SystemExit("Expected the 45.14 second closing credits edit.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--verify", action="store_true", help="Compile RatNES and compare two runs")
    parser.add_argument("--render", action="store_true", help="Verify and export videos")
    args = parser.parse_args()
    rom, video = args.rom.resolve(), args.video.resolve()
    check_inputs(rom, video)
    if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
        raise SystemExit("Run with Python assertions enabled.")
    OUT.mkdir(exist_ok=True)
    env = dict(os.environ, LOCAL_ROM=str(rom), LOCAL_VIDEO=str(video))

    def run(*cmd):
        subprocess.run(cmd, cwd=OUT, env=env, check=True)

    def script(name):
        run(sys.executable, "-B", ROOT / "src" / (name + ".py"))

    script("motion")
    script("compile_movie")
    if args.verify or args.render:
        script("host")
        host = OUT / ("capture.exe" if os.name == "nt" else "capture")
        run(host, rom, MOVIE, "final")
        run(host, rom, MOVIE, "pads", "7869", "Do-the-Mario.pads")
        script("validate")
    if args.render:
        script("preview")
        script("reel")
        script("verify_reel")
    print("Local results:", OUT)


if __name__ == "__main__":
    main()
