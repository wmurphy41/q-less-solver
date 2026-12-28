import asyncio
import unittest
from contextlib import contextmanager
from threading import Event
from unittest.mock import patch

import httpx

from backend import api
from backend.solver.lexicon import load
from backend.solver.search import Result
from backend.solver.validation import validate
from backend.solver.worker import WorkerError

ROLL = "cdehkllnorst"
DATA = {"letters": list(ROLL)}
TIMEOUT = Result("timeout", "test", 10, 4, 3, 7)


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        api.visitors.entries.clear()
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=api.app),
                                        base_url="http://test")
        self.addAsyncCleanup(self.client.aclose)

    async def post(self, **kwargs):
        response = await self.client.post("/api/solve", **kwargs)
        self.assertEqual(response.headers.get("cache-control"), "no-store")
        return response

    async def test_health(self):
        with patch.object(api, "worker") as worker:
            response = await self.client.get("/api/health")
            self.assertEqual(response.json(), {"status": "ok"})
            with patch.object(api, "DATA", api.DATA / "absent"):
                response = await self.client.get("/api/health")
                self.assertEqual(response.status_code, 503)
            worker.assert_not_called()
            self.assertFalse(api.visitors.entries)

    async def test_real_worker(self):
        data = (await self.post(json=DATA)).json()
        self.assertEqual(data["status"], "solved")
        board = data["board"]
        validated = validate(ROLL, board["cells"], load().ranks)
        self.assertEqual(board["words"], [vars(w) for w in validated.words])
        self.assertEqual(set(data), {"status", "seconds", "dictionary", "board"})
        data = (await self.post(json={"letters": ["Z"]*12})).json()
        self.assertEqual(data["status"], "exhausted")
        self.assertNotIn("board", data)

    async def test_reject_before_start(self):
        with patch.object(api, "worker") as worker:
            for letters in (ROLL, list(ROLL[:-1]), list(ROLL+"a"), *(
                    [*ROLL[:-1], x] for x in (7, "ſ", "AA", "!", ""))):
                res = await self.post(json={"letters": letters})
                self.assertEqual(res.status_code, 422)
                self.assertNotIn("input", res.text)
            self.assertEqual((await self.post(json={**DATA, "extra": 1})).status_code, 422)
            self.assertEqual((await self.post(content="bad")).status_code, 415)
            headers = {"Content-Type": "application/json"}
            self.assertEqual((await self.post(content="{", headers=headers)).status_code, 422)

            async def chunks():
                yield b" "*2048
                yield b"x"

            self.assertEqual((await self.post(content=chunks(), headers=headers)).status_code, 413)
            worker.assert_not_called()

    async def test_outcomes(self):
        with patch.object(api, "worker") as worker:
            solve = worker.return_value.__enter__.return_value
            solve.return_value = TIMEOUT
            self.assertEqual((await self.post(json=DATA)).json()["status"], "timeout")
            solve.return_value = Result("solved", "test", 1, 1, 0, 5)
            self.assertEqual((await self.post(json=DATA)).status_code, 503)
            solve.side_effect = WorkerError("private details")
            failure = await self.post(json=DATA)
            self.assertEqual(failure.json()["error"]["code"], "unavailable")
            self.assertNotIn("private", failure.text)

    async def test_busy_and_recovery(self):
        started, finish = Event(), Event()

        @contextmanager
        def blocked(startup):
            self.assertEqual(startup, 5)
            yield lambda _: TIMEOUT
            started.set()
            finish.wait(4)

        with patch.object(api, "worker", blocked):
            first = asyncio.create_task(self.post(json=DATA))
            try:
                self.assertTrue(await asyncio.to_thread(started.wait, 2))
                busy = await self.post(json=DATA)
                self.assertEqual(busy.status_code, 503)
                self.assertEqual(busy.json()["error"]["code"], "busy")
                self.assertEqual(busy.headers["retry-after"], "2")
            finally:
                finish.set()
            await first
            self.assertEqual((await self.post(json=DATA)).status_code, 200)

    async def test_rate_and_expiry(self):
        with patch.object(api, "worker") as worker, patch.object(api, "time") as clock:
            worker.return_value.__enter__.return_value.return_value = TIMEOUT
            clock.monotonic.return_value = 1
            for _ in range(10):
                self.assertEqual((await self.post(json=DATA)).status_code, 200)
            limited = await self.post(json=DATA, headers={"X-Forwarded-For": "192.0.2.1"})
            self.assertEqual(limited.status_code, 429)
            self.assertEqual(limited.headers["retry-after"], "60")
            self.assertEqual(worker.call_count, 10)
            clock.monotonic.return_value = 61
            self.assertEqual((await self.post(json=DATA)).status_code, 200)
        visitors = api.Visitors(1)
        self.assertEqual(visitors.admit("a", 0), 0)
        self.assertEqual(visitors.admit("b", 1), 60)
        self.assertEqual(visitors.admit("b", 60), 0)
