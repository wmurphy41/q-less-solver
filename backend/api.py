"""Single-process HTTP adapter for the Sprint 1 solver."""
import math
import time
from collections import deque
from pathlib import Path
from threading import Lock
from typing import Annotated, Literal

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from .recognition import service
from .solver.validation import Board, normalize
from .solver.worker import worker

MAX_BYTES = 2048
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
slot = Lock()


class Roll(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    letters: list[Annotated[str, Field(pattern="^[A-Za-z]$")]] = Field(min_length=12, max_length=12)


class Outcome(BaseModel):
    model_config = ConfigDict(strict=True, allow_inf_nan=False)
    status: Literal["solved", "timeout", "exhausted"]
    dictionary: str
    seconds: float = Field(ge=0)
    board: Board | None


class Visitors:
    """Access only while holding the corresponding service slot. Never store rolls."""

    def __init__(self, capacity=1024, limit=10, window=60):
        self.limit = limit
        self.window = window
        self.capacity = capacity
        self.entries = {}

    def admit(self, address, now):
        for key, times in list(self.entries.items()):
            while times and times[0] <= now - self.window:
                times.popleft()
            if not times:
                del self.entries[key]
        if address not in self.entries and len(self.entries) >= self.capacity:
            return self.window
        times = self.entries.setdefault(address, deque())
        if len(times) >= self.limit:
            return math.ceil(times[0] + self.window - now)
        times.append(now)
        return 0


visitors = Visitors()
photo_visitors = Visitors(limit=5, window=3600)


def reply(body, status=200, retry=None):
    headers = {"Cache-Control": "no-store"}
    if retry:
        headers["Retry-After"] = str(retry)
    return JSONResponse(body, status_code=status, headers=headers)


def error(status, code, message, retry=None):
    return reply({"error": {"code": code, "message": message}}, status, retry)


def execute(address, letters):
    # Thread owns the slot until child cleanup, even if the HTTP task is cancelled.
    if not slot.acquire(blocking=False):
        return error(503, "busy", "Solver busy. Try again shortly.", 2)
    try:
        retry = visitors.admit(address, time.monotonic())
        if retry:
            return error(429, "limited", "Too many solves. Please wait.", retry)
        with worker(startup=5) as solve:
            result = solve(letters)
        outcome = Outcome(status=result.status, dictionary=result.dictionary,
                          seconds=result.seconds, board=result.board)
        if (outcome.status == "solved") != (outcome.board is not None):
            raise ValueError("Inconsistent worker response")
        return reply(outcome.model_dump(mode="json", exclude_none=True))
    except Exception:
        # No exception payloads, request letters or internal diagnostics in responses.
        return error(503, "unavailable", "Solver unavailable. Try again.")
    finally:
        slot.release()


DATA = Path(__file__).parent / "data"


@app.get("/api/health")
def health():
    try:
        for name in ("manifest.json", "words.tsv"):
            with (DATA / name).open("rb") as source:
                if not source.read(1):
                    return reply({"status": "unavailable"}, 503)
    except OSError:
        return reply({"status": "unavailable"}, 503)
    return reply({"status": "ok"})


@app.post("/api/solve")
async def solve_roll(request: Request):
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        return error(415, "media", "Send JSON.")
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > MAX_BYTES:
            return error(413, "size", "Send only the twelve letters.")
        data.extend(chunk)
    try:
        letters = normalize(Roll.model_validate_json(data).letters)
    except (ValidationError, ValueError):
        return error(422, "roll", "Enter exactly twelve letters A-Z.")
    address = request.client.host if request.client else "local"
    return await run_in_threadpool(execute, address, letters)


@app.post("/api/recognize")
async def recognize_roll(request: Request):
    return await service.recognize(request, photo_visitors, reply, error)
