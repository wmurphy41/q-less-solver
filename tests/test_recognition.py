import asyncio
import io
import json
import os
import sqlite3
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from threading import Event
from unittest.mock import patch

import httpx
from PIL import Image

from backend import api
from backend.recognition import budget, decoder, provider, service


def picture(fmt="PNG"):
    image = Image.new("RGB", (32, 16), "red")
    meta = Image.Exif()
    meta[274] = 6
    meta[270] = "private"
    buf = io.BytesIO()
    image.save(buf, fmt, exif=meta)
    return buf.getvalue()


def response(items):
    part = {"type": "output_text", "text": json.dumps({"candidates": items})}
    return {"status": "completed", "output": [{"type": "message", "content": [part]}]}


class LocalTests(unittest.TestCase):
    def test_image_types(self):
        for fmt in ("PNG", "JPEG", "WEBP"):
            with self.subTest(fmt=fmt):
                jpeg = service.decode(picture(fmt))
                with Image.open(io.BytesIO(jpeg)) as check:
                    self.assertEqual(check.format, "JPEG")
                    self.assertEqual(check.size, (16, 32))
                    self.assertFalse(check.getexif())
        self.assertEqual(decoder.convert(b"GIF89a")[0], "format")
        self.assertEqual(decoder.convert(b"\xff\xd8bad")[0], "unreadable")
        with patch.object(decoder, "MAX_PIXELS", 511), self.assertWarns(Image.DecompressionBombWarning):
            self.assertEqual(decoder.convert(picture())[0], "pixels")

    def test_outputs(self):
        result = provider.parse(response(["a", "A", None, "AA", 4, "ſ"]))
        self.assertEqual(result.candidates, ["A", "A", None, None, None, None])
        self.assertEqual(result.warnings, ["uncertain", "short"])
        self.assertEqual(provider.parse(response(["A"]*13)).warnings, ["extra"])
        self.assertEqual(provider.parse(response(["T"]*12)).warnings, [])
        self.assertEqual(provider.parse(response([])).warnings, ["short"])
        for body in ({}, {"status": "incomplete"}, response("bad"),
                     {"status":"completed","output":[{"type":"message","content":[{"type":"refusal"}]}]}):
            with self.assertRaises(provider.ReadFailure):
                provider.parse(body)

    def test_last_reservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.db"
            budget.initialize(path)
            december = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("INSERT INTO budget VALUES ('2026-12',798)")
            with ThreadPoolExecutor(2) as pool:
                results = list(pool.map(lambda _: budget.reserve(path, december), range(2)))
            self.assertEqual(sorted(results), [False, True])
            with self.assertRaises(FileExistsError):
                budget.initialize(path)
            self.assertFalse(budget.reserve(path, december))
            self.assertTrue(budget.reserve(path, datetime(2027, 1, 1, tzinfo=timezone.utc)))


class PhotoAPI(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "guard.sqlite3"
        budget.initialize(self.path)
        self.enterContext(patch.dict(os.environ, OPENAI_API_KEY="offline", QLESS_LEDGER=str(self.path)))
        self.read = self.enterContext(patch.object(provider, "read"))
        self.read.return_value = provider.parse(response(list("CDEHKLLNORST")))
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=api.app),
                                        base_url="http://test")
        self.addAsyncCleanup(self.client.aclose)
        api.photo_visitors.entries.clear()
        api.visitors.entries.clear()

    async def send(self, data):
        result = await self.client.post("/api/recognize", content=data)
        self.assertEqual(result.headers.get("cache-control"), "no-store")
        return result

    async def test_size_and_format(self):
        image = picture()
        limit = image.ljust(20_000_000, b" ")
        self.assertEqual((await self.send(limit)).status_code, 200)
        self.assertEqual((await self.send(limit+b"!")).status_code, 413)

        async def chunks():
            yield limit
            yield b"!"

        self.assertEqual((await self.send(chunks())).status_code, 413)
        self.assertEqual((await self.send(b"not an image")).status_code, 415)
        self.assertEqual((await self.send(image[:10])).status_code, 422)
        self.read.assert_awaited_once()

    async def test_rate_and_busy(self):
        with service.slot:
            self.assertEqual((await self.send(b"")).json()["error"]["code"], "busy")
        with patch.object(service, "decode", return_value=b"test"), patch.object(service, "time") as clock:
            clock.monotonic.return_value = 1
            for _ in range(5):
                self.assertEqual((await self.send(b"test")).status_code, 200)
            self.assertEqual((await self.send(b"test")).status_code, 429)
            self.assertEqual(self.read.await_count, 5)
            clock.monotonic.return_value += 3600
            self.assertEqual((await self.send(b"test")).status_code, 200)

    async def test_failure_paths(self):
        with patch.object(service, "decode", side_effect=subprocess.TimeoutExpired("decoder",12)):
            self.assertEqual((await self.send(b"test")).status_code, 504)
        self.read.assert_not_awaited()
        with patch.object(service, "decode", return_value=b"test"):
            self.read.side_effect = [provider.ReadFailure(), httpx.ReadTimeout("private"),
                                     RuntimeError("private")]
            for status in (502, 504, 503):
                result = await self.send(b"test")
                self.assertEqual(result.status_code, status)
                self.assertNotIn("private", result.text)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT SUM(cents) FROM budget").fetchone()[0], 6)
        self.assertFalse(service.slot.locked())

    async def test_unavailable(self):
        async def blocked(code):
            self.assertEqual((await self.send(b"test")).json()["error"]["code"], code)
            self.read.assert_not_awaited()
            result = await self.client.post("/api/solve", json={"letters":list("CDEHKLLNORST")})
            self.assertEqual(result.json()["status"], "solved")
        with patch.object(service, "decode", return_value=b"test"):
            with patch.dict(os.environ, OPENAI_API_KEY=""):
                await blocked("unavailable")
            budget.reserve(self.path)
            with closing(sqlite3.connect(self.path)) as db, db:
                db.execute("UPDATE budget SET cents=800")
            await blocked("budget")
            self.path.write_bytes(b"bad")
            await blocked("unavailable")
            self.path.unlink()
            await blocked("unavailable")

    async def test_cancelled_provider(self):
        started = asyncio.Event()

        async def stalled(*args):
            started.set()
            await asyncio.sleep(30)

        self.read.side_effect = stalled
        with patch.object(service, "decode", return_value=b"test"):
            task = asyncio.create_task(self.send(b"test"))
            await asyncio.wait_for(started.wait(), 3)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
        self.assertFalse(service.slot.locked())

    async def test_cancelled_decode_keeps_slot(self):
        started, finish = Event(), Event()

        def delayed(data):
            started.set()
            finish.wait(3)
            return b"jpeg"

        with patch.object(service, "decode", delayed):
            task = asyncio.create_task(self.send(b"test"))
            try:
                self.assertTrue(await asyncio.to_thread(started.wait, 2))
                task.cancel()
                await asyncio.sleep(0)
                self.assertTrue(service.slot.locked())
            finally:
                finish.set()
            with self.assertRaises(asyncio.CancelledError):
                await task
        self.read.assert_not_awaited()
        self.assertFalse(service.slot.locked())
