"""Only mounted on the local Compose test API. Keep the real ledger and decoder."""
import io
import os

from PIL import Image

from backend.api import app
from backend.recognition import provider


async def offline(jpeg, key):
    with Image.open(io.BytesIO(jpeg)) as image:
        image.load()
        assert image.format == "JPEG" and max(image.size) <= 1600
        assert not image.getexif() and "icc_profile" not in image.info
    return provider.Reading(list("CDEHKLLNORST"), [], {})


provider.read = offline
os.environ["OPENAI_API_KEY"] = "offline"
