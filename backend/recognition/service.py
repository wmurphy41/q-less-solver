"""Admission and cleanup for photo recognition, independent of solving."""
import asyncio
import os
import subprocess
import sys
import time
from pathlib import Path
from threading import Lock

import httpx
from starlette.concurrency import run_in_threadpool
from starlette.requests import ClientDisconnect

from . import budget, provider
from .decoder import MAX_BYTES

slot = Lock()
FAILURES = {
    "size": (413, "Choose a file of 20 MB or less."),
    "pixels": (413, "Use a smaller photo, up to 50 megapixels."),
    "format": (415, "Choose a still HEIC, JPEG, PNG or WebP photo."),
    "unreadable": (422, "Cannot read the photo. Retake it or export a JPEG."),
    "unavailable": (503, "Photo reading unavailable. Enter letters manually."),
    "budget": (503, "Photo reading paused for this month. Enter letters manually."),
    "failed": (502, "Could not read the dice. Retake the photo or type the letters."),
    "deadline": (504, "Reading took too long. Try again or type the letters."),
}


class Failure(Exception):
    def __init__(self, code):
        self.code = code


def decode(data):
    # No key, shell, temporary files or diagnostic output in the child.
    env = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "WINDIR", "PATH")}
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(Path(__file__).with_name("decoder.py"))],
        input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=12, env=env,
    )
    if result.returncode:
        raise Failure("unavailable")
    if result.stdout.startswith(b"\xff\xd8"):
        return result.stdout
    code = result.stdout.decode("ascii", errors="ignore")
    raise Failure(code if code in FAILURES else "unreadable")


async def process(request, key):
    data = bytearray()
    try:
        async with asyncio.timeout(30):
            async for chunk in request.stream():
                if len(data) + len(chunk) > MAX_BYTES:
                    raise Failure("size")
                data.extend(chunk)
        if await request.is_disconnected():
            raise ClientDisconnect
        # A cancelled HTTP task cannot stop a thread. Wait for child cleanup
        # before clearing its input or releasing the one decoder slot.
        task = asyncio.create_task(run_in_threadpool(decode, data))
        try:
            jpeg = await asyncio.shield(task)
        except asyncio.CancelledError:
            await asyncio.gather(task, return_exceptions=True)
            raise
    finally:
        data.clear()
    if await request.is_disconnected():
        raise ClientDisconnect
    if not await run_in_threadpool(budget.reserve, budget.ledger()):
        raise Failure("budget")
    if await request.is_disconnected():
        raise ClientDisconnect
    async with asyncio.timeout(25):
        reading = await provider.read(jpeg, key)
    return {"candidates": reading.candidates, "warnings": reading.warnings}


async def recognize(request, visitors, reply, error):
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key or not budget.ledger().is_file():
        return error(503, "unavailable", FAILURES["unavailable"][1])
    if not slot.acquire(blocking=False):
        return error(503, "busy", "Photo reader busy. Try again shortly.", 2)
    try:
        retry = visitors.admit(request.client.host if request.client else "local", time.monotonic())
        if retry:
            return error(429, "limited", "Photo limit reached. Enter letters manually.", retry)
        length = request.headers.get("content-length")
        if length and int(length) > MAX_BYTES:
            raise Failure("size")
        return reply(await process(request, key))
    except Failure as exc:
        code = exc.code
    except (TimeoutError, subprocess.TimeoutExpired, httpx.TimeoutException):
        code = "deadline"
    except (provider.ReadFailure, ValueError):
        code = "failed"
    except Exception:
        # Never send exception details, upstream response bodies or request bytes.
        code = "unavailable"
    finally:
        slot.release()
    status, message = FAILURES[code]
    return error(status, code, message)
