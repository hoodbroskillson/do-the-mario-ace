"""Compile the vendored RatNES compatibility sources without Cargo or network access."""
import os
from pathlib import Path
import shutil
import subprocess

src = Path(__file__).resolve().parents[1] / "vendor"
rustc = shutil.which("rustc")
if not rustc:
    raise SystemExit("Optional verification needs rustc and a native linker.")
# Compatibility sources use portable_simd. Restrict feature access to those crates.
env = dict(os.environ, RUSTC_BOOTSTRAP="ppu,nes,movie")
version = subprocess.check_output([rustc, "-vV"], text=True)
flags = ["--edition=2021", "-Awarnings", "-Copt-level=3", "-L", "."]


def compile_rs(path, deps, *options):
    args = [rustc, path, *flags, *options]
    for dep in deps.split():
        args.extend(["--extern", f"{dep}=lib{dep}.rlib"])
    subprocess.run(args, check=True, env=env)


for name, deps in [("cpu",""), ("apu",""), ("cart",""), ("ppu","cart"),
                   ("nes","cart cpu ppu apu"), ("movie","")]:
    compile_rs(src/name/"lib.rs", deps, "--crate-name", name,
               "--crate-type=rlib", "-o", f"lib{name}.rlib")
link = []
if "windows-gnu" in version:
    link = ["-Clink-self-contained=yes", "-Clink-arg=-Wl,--stack,33554432"]
elif "windows-msvc" in version:
    link = ["-Clink-arg=/STACK:33554432"]
compile_rs(src/"host.rs", "cart nes movie", *link, "-o",
           "capture.exe" if os.name == "nt" else "capture")
