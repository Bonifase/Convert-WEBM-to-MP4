# Convert WEBM to MP4

Convert .webm files to .mp4 using ffmpeg, with a small, parallel Python utility.

This repository contains `convert.py`, a lightweight CLI that discovers `.webm`
files (files, globs, or a directory) and converts them to `.mp4` using
`ffmpeg` and `libx264`/`aac` codecs.

**Key features**
- Fast parallel conversions using a thread pool
- Accepts files, glob patterns, or a directory scan
- Optional overwrite of existing `.mp4` outputs
- Simple, dependency-free Python script (requires `ffmpeg` binary)

## Requirements

- Python 3.8+ (or any modern Python 3)
- `ffmpeg` in your PATH (install via your OS package manager or from https://ffmpeg.org)

## Files

- [convert.py](convert.py) — main script and CLI entrypoint



## Installation

1. Clone or download this repository.
2. Ensure you have Python and `ffmpeg` installed and available on `PATH`.

Optional: create a virtualenv for other tooling, though `convert.py` does not
require extra Python packages.



## Usage

Basic examples (run from repository root):

Convert specific files:

```bash
python3 convert.py file1.webm file2.webm
```

Recursively convert all `.webm` files under a directory:

```bash
python3 convert.py -d /path/to/videos
```

Run with 8 worker threads and overwrite existing `.mp4` files:

```bash
python3 convert.py -w 8 -o -d /path/to/videos
```

Suppress informational output (show only errors):

```bash
python3 convert.py -q file.webm
```

### CLI options
- `paths` — Files or glob patterns to convert (positional)
- `-d`, `--dir` — Directory to recursively scan for `.webm` files
- `-w`, `--workers` — Number of parallel worker threads (default: 4)
- `-o`, `--overwrite` — Overwrite existing `.mp4` files
- `-q`, `--quiet` — Suppress informational logging (only show errors)

### Exit codes
- `0` — All conversions succeeded (or were skipped because outputs existed and not overwriting)
- `1` — No input files found
- `2` — `ffmpeg` not found in `PATH`
- `3` — One or more conversions failed

## How it works (implementation notes)

- `find_input_files(paths, directory)` expands files, globs, and recursively
  scans directories for `*.webm` files. It preserves order and removes duplicates.
- `convert_file(src, overwrite)` runs `ffmpeg` via `subprocess.run` with
  `libx264` (video) and `aac` (audio) encoders. It returns a tuple
  `(out_path, success, message)` describing the result for each file.
- `main()` wires up `argparse`, checks for `ffmpeg` with `shutil.which`,
  and runs conversions in a `ThreadPoolExecutor`.

## Troubleshooting

- `ffmpeg not found` — Install ffmpeg and ensure it is on your `PATH`.
- `No input files found` — Check your paths, globs, or use `-d` for directories.
- Conversion failures — `ffmpeg` errors are printed; try running the `ffmpeg`
  command manually for the failing file to see details.

## Example: test a single conversion step-by-step

1. Run a single conversion and inspect ffmpeg output:

```bash
python3 -m pip install --upgrade pip
python3 convert.py some_video.webm
```

2. If a conversion fails, run `ffmpeg` manually to see the full error:

```bash
ffmpeg -hide_banner -i some_video.webm -c:v libx264 -c:a aac out.mp4
```

## Contributing & Next steps

- Add a small test harness (sample .webm files, CI) if you plan to maintain
  conversions across platforms.
- Optionally add a `requirements.txt` or `pyproject.toml` if you extend the
  project with third-party packages.

If you'd like, I can:
- Add a `requirements.txt` or `pyproject.toml`
- Add a small test script or CI configuration
- Package the script as a pip-installable tool

## License

This repository does not include a license file by default. Add a `LICENSE`
file if you want to set explicit reuse terms (e.g., MIT, Apache-2.0).

## Author

Provided by repository owner.
