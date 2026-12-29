# Do the Mario! on NES

Build the Super Show closing dance as a two-controller replay for an unmodified Super Mario Bros. (World) cartridge. The replay supplies the music, vocals, credits and animation. The highlight reel edits only emulator footage and captured audio. No physical console test has been performed.

## Bring two local files

* A 40,976-byte iNES World dump. The expected PRG + CHR MD5 is 8e3630186e35d477231bf8fd50e54cdd.
* The 45.14-second Super Mario Brothers Super Show "Do the Mario!" credits with the closing logo, audio and the original frame timing. The reference is 320x240, 30000/1001 fps. Re-encodes are scaled to that grid. A different cut or lead-in will misalign the dance even if the duration matches.

Keep both files outside this checkout. No network access is needed once tools are installed.

## Build

Use Python 3.12, NumPy, Pillow and FFmpeg including ffprobe and libsoxr. For MP4 export, FFmpeg also needs libx264 and AAC. Run from the repository root.

    python -m pip install -r requirements.txt
    python build.py --rom "path/to/game.nes" --video "path/to/credits.mp4"

Find the RatNES movie in build/Do-the-Mario.rnm, raw two-port latch pairs in build/Do-the-Mario.pads and bit-reversed TAStm32 data in build/Do-the-Mario.r08. The raw order is port 1 then port 2, A in the low bit. The NTSC replay needs independent clocks, opposing directions and gaps down to 60 CPU cycles. Compatibility with any particular playback device is unverified.

## Verify and watch

Optional verification compiles the included RatNES sources with rustc and a native linker, without Cargo downloads. Allow about 1.5 GB of disk space. On Windows the tested compiler is Rust 1.101.0 x86_64-pc-windows-gnu. Put rustc and its MinGW linker tools on PATH. Other toolchains and platforms are untested. See NOTICE.md for compatibility details.

    python build.py --rom "path/to/game.nes" --video "path/to/credits.mp4" --render

Use --verify instead for the checks alone. Both modes compare the movie and raw input runs across 7,869 frames, inspect the 1,065,388 planned DAC writes, check the tile page changes and sample waveform timing. Results go to build/Checks.txt. With --render, open build/Do-the-Mario-Reel.mp4, Do-the-Mario.mp4 or Do-the-Mario-full.mp4. The reel starts with highlights and speeds up gameplay. The full movie preserves the original power-on sequence. Credits.png collects the cards.

## What reproduces the show

The compiler uses a fixed recording of the gameplay route, setup and return to the game. None of the 785,114 show events are included. The timing pattern in data/cadence.txt contains only frame lengths. The compiler regenerates the display and audio streams locally. No older replay, emulator checkout, prebuilt executable or external creative assets are required.

The renderer measures positions from the supplied video and combines them with hand-keyed wrist movements, step accents, small cartridge sprites and a transcription of the credits. Tile bandwidth limits the number of poses. Credits use the cartridge font with simplified punctuation and reflowed lines. Some spellings may be uncertain. This targets one specific edit.

The reference environment uses Python 3.12, NumPy 2.5.4, Pillow 13.0.0 and FFmpeg 9.0.2. Its RNM SHA-256 is 3d9dc54a44581a4a7d6b90d04c9099d2b1a1d340b9be4c853a2b1bc4912e1d82. Different media or tool versions can change the output.

## Keep generated files private

The movie, controller exports and DAC samples encode the soundtrack. Never commit or attach them, the ROM, videos, or build folder to a release. The Git allowlist excludes generated outputs by default. Run the following checks in a Git checkout without private inputs.

    python -m unittest discover -s tests -v
    git ls-files

## License

The project code is available under the [MIT License](LICENSE.txt). See [credits and licensing](NOTICE.md) for RatNES attribution and third-party rights.
