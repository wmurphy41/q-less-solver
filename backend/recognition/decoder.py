"""Disposable decoder. Binary stdin/stdout, never write images to disk."""
import io
import sys

MAX_BYTES = 20_000_000
MAX_PIXELS = 50_000_000
LIMIT = 1600


def kind(data):
    if data.startswith(b"\xff\xd8"):
        return "JPEG"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "WEBP"
    if data[4:8] == b"ftyp":
        end = min(int.from_bytes(data[:4], "big"), len(data), 4096)
        brands = [data[8:12]] + [data[i:i+4] for i in range(16, end-3, 4)]
        if any(b in (b"heic", b"heix") for b in brands) and b"avif" not in brands:
            return "HEIF"
    return None


def convert(data):
    from PIL import Image, ImageOps

    if len(data) > MAX_BYTES:
        return "size", None
    fmt = kind(data)
    if fmt is None:
        return "format", None
    if fmt == "HEIF":
        import pillow_heif
        pillow_heif.register_heif_opener(thumbnails=False, depth_images=False, decode_threads=1)
    Image.MAX_IMAGE_PIXELS = MAX_PIXELS
    try:
        with Image.open(io.BytesIO(data), formats=[fmt]) as original:
            if original.width * original.height > MAX_PIXELS:
                return "pixels", None
            if getattr(original, "is_animated", False):
                return "format", None
            original.thumbnail((LIMIT, LIMIT))
            image = ImageOps.exif_transpose(original)
            if "A" in image.getbands() or "transparency" in image.info:
                rgba = image.convert("RGBA")
                rgb = Image.new("RGB", rgba.size, "white")
                rgb.paste(rgba, mask=rgba.getchannel("A"))
            else:
                rgb = image.convert("RGB")
            rgb.info.clear()
            with io.BytesIO() as out:
                rgb.save(out, format="JPEG", quality=88)
                return "ok", out.getvalue()
    except Image.DecompressionBombError:
        return "pixels", None
    except (OSError, ValueError, SyntaxError, EOFError):
        return "unreadable", None


if __name__ == "__main__":
    try:
        status, jpeg = convert(sys.stdin.buffer.read(MAX_BYTES + 1))
        sys.stdout.buffer.write(jpeg or status.encode("ascii"))
    except Exception:
        sys.exit(1)
