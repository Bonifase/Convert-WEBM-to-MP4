import os
import sys
import tempfile
import shutil
import subprocess
from pathlib import Path
import pytest

# Path to the script under test
SCRIPT = Path(__file__).parent / "convert.py"




def test_no_input_files(tmp_path):
    """Test exit code 1 if no input files are found."""
    result = subprocess.run([sys.executable, str(SCRIPT), "nonexistent.webm"], capture_output=True, text=True)
    assert result.returncode == 1
    assert "No input files found" in result.stderr or result.stdout


def test_find_input_files(tmp_path):
    """Test that .webm files are found in a directory."""
    # Create dummy .webm files
    (tmp_path / "a.webm").write_bytes(b"fake")
    (tmp_path / "b.webm").write_bytes(b"fake")
    result = subprocess.run([sys.executable, str(SCRIPT), "-d", str(tmp_path)], capture_output=True, text=True)
    # Should not exit with 1 (no input files)
    assert result.returncode != 1
    assert "Found 2 file(s)" in result.stdout


def test_convert_file_mock(monkeypatch, tmp_path):
    """Test convert_file logic with ffmpeg mocked (simulate success and failure)."""
    import convert
    src = tmp_path / "x.webm"
    src.write_bytes(b"fake")
    out = src.with_suffix(".mp4")
    # Simulate ffmpeg success
    def fake_run(cmd, **kwargs):
        class Result:
            returncode = 0
            stderr = ""
        return Result()
    monkeypatch.setattr(subprocess, "run", fake_run)
    out_path, ok, msg = convert.convert_file(src, overwrite=True)
    assert ok and out_path == out and msg == "converted"
    # Simulate ffmpeg failure
    def fail_run(cmd, **kwargs):
        class Result:
            returncode = 1
            stderr = "fail"
        return Result()
    monkeypatch.setattr(subprocess, "run", fail_run)
    out_path, ok, msg = convert.convert_file(src, overwrite=True)
    assert not ok and msg == "fail"

if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__]))
