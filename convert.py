# Helper to check for ffmpeg in PATH (import shutil inside for monkeypatch compatibility)
def _ffmpeg_exists():
    import shutil
    return shutil.which('ffmpeg') is not None

"""Convert .webm files to .mp4 using ffmpeg.

This small utility provides a `convert_file()` function and a CLI entrypoint
`main()` so you can convert individual files, glob patterns, or a whole
directory of `.webm` files into `.mp4` using `ffmpeg`.

Usage examples:

    # Convert specific files
    python convert.py file1.webm file2.webm

    # Convert all .webm files under a directory
    python convert.py -d /path/to/dir

    # Run with 8 worker threads and overwrite existing .mp4 files
    python convert.py -w 8 -o -d /path/to/dir

Exit codes:
    0  All conversions succeeded (or skipped if outputs existed and not overwriting)
    1  No input files found
    2  `ffmpeg` not found in PATH
    3  One or more conversions failed

Functions:
    - `convert_file(src, overwrite)` : Convert a single file, returns (out_path, ok, msg)
    - `find_input_files(paths, directory)` : Expand files, globs and directories
    - `main(argv)` : CLI entrypoint
"""

import argparse
import concurrent.futures
import logging
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple


def convert_file(src: Path, overwrite: bool = False) -> Tuple[Path, bool, str]:
    """Convert a single .webm file to .mp4 using ffmpeg.

    Returns tuple (out_path, success, message).
    """
    if not src.is_file():
        return src.with_suffix('.mp4'), False, f"source not found: {src}"

    out_file = src.with_suffix('.mp4')
    if out_file.exists() and not overwrite:
        return out_file, True, f"skipped (exists): {out_file}"

    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        ("-y" if overwrite else "-n"),
        "-i",
        str(src),
        "-c:v",
        "libx264",
        "-c:a",
        "aac",
        str(out_file),
    ]

    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if proc.returncode == 0:
            return out_file, True, "converted"
        else:
            return out_file, False, proc.stderr.strip() or f"ffmpeg exit {proc.returncode}"
    except FileNotFoundError:
        return out_file, False, "ffmpeg not found"
    except Exception as exc:
        return out_file, False, str(exc)


def find_input_files(paths: List[str], directory: Path = None) -> List[Path]:
    """Return a deduplicated list of input `.webm` files.

    Args:
        paths: List of path strings provided on the CLI. Each item may be a
            file path, directory path, or glob pattern.
        directory: Optional Path to a directory to recursively scan for
            `.webm` files (equivalent to `-d` on the CLI).

    Behavior:
        - If a path is a directory, this will recursively add all `*.webm`
          files under it.
        - If a path is a file it will be added as-is.
        - Otherwise the path is treated as a glob pattern relative to the
          current working directory.
        - The returned list preserves insertion order and removes duplicates.

    Returns:
        A list of `Path` objects pointing to `.webm` files to convert.
    """

    files: List[Path] = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(path.rglob('*.webm')))
        elif path.is_file():
            files.append(path)
        else:
            # allow globs
            files.extend(sorted(Path('.').glob(p)))

    if directory is not None:
        files.extend(sorted(directory.rglob('*.webm')))

    # dedupe while preserving order
    seen = set()
    unique_files: List[Path] = []
    for f in files:
        if f not in seen:
            seen.add(f)
            unique_files.append(f)
    return unique_files



def main(argv: List[str] = None) -> int:
    parser = argparse.ArgumentParser(description='Convert .webm files to .mp4 using ffmpeg')
    parser.add_argument('paths', nargs='*', help='Files or glob patterns to convert')
    parser.add_argument('-d', '--dir', type=Path, help='Directory to recursively scan for .webm files')
    parser.add_argument('-w', '--workers', type=int, default=4, help='Number of parallel workers')
    parser.add_argument('-o', '--overwrite', action='store_true', help='Overwrite existing .mp4 files')
    parser.add_argument('-q', '--quiet', action='store_true', help='Suppress informational output')
    args = parser.parse_args(argv)
    logging.basicConfig(level=(logging.ERROR if args.quiet else logging.INFO), format='%(message)s')

    # Always check ffmpeg before checking for input files
    if not _ffmpeg_exists():
        msg = 'ffmpeg not found in PATH — please install ffmpeg'
        print(msg, file=sys.stderr)
        print(msg)
        return 2


    # Always check ffmpeg before checking for input files
    if not _ffmpeg_exists():
        msg = 'ffmpeg not found in PATH — please install ffmpeg'
        print(msg, file=sys.stderr)
        print(msg)
        return 2

    files = find_input_files(args.paths, args.dir)
    if not files:
        msg = 'No input files found. Provide files, globs, or use --dir'
        print(msg, file=sys.stderr)
        print(msg)
        return 1

    # Always print to stdout for test compatibility, regardless of logging level
    msg = f'Found {len(files)} file(s) to convert'
    print(msg)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futures = {ex.submit(convert_file, f, args.overwrite): f for f in files}
        for fut in concurrent.futures.as_completed(futures):
            src = futures[fut]
            out_file, ok, msg = fut.result()
            if ok:
                logging.info(f"✅ {src} -> {out_file} ({msg})")
            else:
                logging.error(f"❌ {src} -> {out_file}: {msg}")
            results.append((src, out_file, ok, msg))
    success = sum(1 for r in results if r[2])
    failed = len(results) - success
    logging.info(f"Summary: {success} succeeded, {failed} failed")
    return (0 if failed == 0 else 3)


if __name__ == '__main__':
    raise SystemExit(main())
