"""Offline Linux measurement of the application decoder in fresh children."""
import io
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image
import pillow_heif


def measure(data, expected):
    start = time.perf_counter()
    result = subprocess.run([sys.executable, "-I", "-B", "/check/decoder.py"],
                            input=data, capture_output=True, check=True, timeout=12)
    with Image.open(io.BytesIO(result.stdout)) as check:
        check.load()
        assert check.format == "JPEG" and check.size == expected
        assert not check.getexif() and "icc_profile" not in check.info
    print(json.dumps(dict(bytes=len(result.stdout), seconds=round(time.perf_counter()-start, 3),
                          peak_child_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)))


def main():
    print(pillow_heif.libheif_info())
    for i in range(378, 383):
        data = Path(f"/samples/IMG_{i:04}.HEIC").read_bytes()
        measure(data, (1200, 1600))
    bad = subprocess.run([sys.executable, "-I", "/check/decoder.py"],
                         input=data[:128], capture_output=True, check=True, timeout=12)
    assert bad.stdout in (b"unreadable", b"format")
    print("Truncated input rejected")
    if "--large" in sys.argv:
        print("Synthetic 50 MP RGBA PNG")
        with io.BytesIO() as buf:
            with Image.new("RGBA", (10000, 5000), (50, 125, 140, 150)) as image:
                image.save(buf, format="PNG")
            measure(buf.getvalue(), (1600, 800))


if __name__ == "__main__":
    main()
