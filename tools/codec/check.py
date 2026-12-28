"""Local-only HEIC feasibility check. Never writes full images."""
import base64
import io
import json
import resource
import sys
import time
from pathlib import Path

from PIL import Image, ImageOps


def convert(source):
    with Image.open(source, formats=["HEIF"]) as image:
        size = image.size
        image.thumbnail((1600, 1600))
        oriented = ImageOps.exif_transpose(image).convert("RGB")
        oriented.info.clear()
        result = io.BytesIO()
        oriented.save(result, "JPEG", quality=88)
        result.seek(0)
        with Image.open(result) as check:
            check.load()
            assert not check.getexif() and "icc_profile" not in check.info
            return size, check.size, result.getbuffer().nbytes, oriented


def main():
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
    except (ImportError, OSError):
        sys.exit("HEIC decoder unavailable")
    print(pillow_heif.libheif_info(), file=sys.stderr)
    for i in range(378, 383):
        path = Path(f"/samples/IMG_{i:04}.HEIC")
        start = time.perf_counter()
        with path.open("rb") as file:
            size, output, length, image = convert(file)
        print(json.dumps(dict(sample=i, size=size, output=output, bytes=length,
                              seconds=round(time.perf_counter()-start, 3),
                              peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
        if "--preview" in sys.argv:
            image.thumbnail((240, 320))
            preview = io.BytesIO()
            image.save(preview, "JPEG")
            print(base64.b64encode(preview.getvalue()).decode())
        image.close()
    with path.open("rb") as file:
        try:
            convert(io.BytesIO(file.read(128)))
        except (OSError, ValueError):
            print("Truncated input rejected")
        else:
            sys.exit("Unexpected success on truncated input")


if __name__ == "__main__":
    main()
