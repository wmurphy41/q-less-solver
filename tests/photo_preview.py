"""Opt-in offline browser integration. Never connect this test app to OpenAI."""
import io
import os
import tempfile
from pathlib import Path

from PIL import Image

from backend.api import app
from backend.recognition import budget, provider


async def offline(jpeg, key):
    with Image.open(io.BytesIO(jpeg)) as check:
        check.load()
        assert check.format == "JPEG" and max(check.size) <= 1600
        assert not check.getexif() and "icc_profile" not in check.info
    return provider.Reading(list("CDEHKLLNORST"), [], {})


# This module is only imported by the isolated integration test server.
provider.read = offline
temp = tempfile.TemporaryDirectory()
os.environ["QLESS_LEDGER"] = str(Path(temp.name) / "budget.sqlite3")
os.environ["OPENAI_API_KEY"] = "offline"
budget.initialize(budget.ledger())
