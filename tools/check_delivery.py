"""Offline against the local Compose fixture only. Start with fresh visitor limits."""
import io
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
from PIL import Image

ROOT = "http://127.0.0.1:18164/q-less-solver/"
ROLL = list("CDEHKLLNORST")


def picture(fmt, size=(120, 80)):
    with io.BytesIO() as data, Image.new("RGBA", size, (50, 125, 140, 150)) as image:
        if fmt == "JPEG":
            image = image.convert("RGB")
        image.save(data, fmt)
        return data.getvalue()


def check():
    with httpx.Client(base_url=ROOT, timeout=76, trust_env=False) as client:
        assert client.get(ROOT[:-1]).headers["location"] == "/q-less-solver/"
        assert client.get("api/health").status_code == 404
        assert client.get("api/unknown").status_code == 404
        assert client.get("missing.js").status_code == 404
        assert client.post("api/solve", content=b"x"*2049).status_code == 413
        big = picture("PNG", (10000, 5000))
        jpeg = picture("JPEG").ljust(20_000_000, b"\0")
        photo = "api/recognize"
        solve = "api/solve"
        too_big = client.post(photo, content=jpeg+b"x")
        assert too_big.status_code == 413 and too_big.json()["error"]["code"] == "size"
        assert too_big.headers["cache-control"] == "no-store"
        with ThreadPoolExecutor(2) as pool:
            start = time.monotonic()
            reading = pool.submit(client.post, photo, content=big)
            searching = pool.submit(client.post, solve, json={"letters": list("AEILRSTXXXXX")})
            time.sleep(0.25)
            assert client.post(photo, content=b"x").json()["error"]["code"] == "busy"
            assert client.post(solve, json={"letters": ROLL}).json()["error"]["code"] == "busy"
            assert reading.result().json()["candidates"] == ROLL
            print("50 MP decode with solve", round(time.monotonic()-start, 2))
            outcome = searching.result().json()["status"]
            assert outcome in ("solved", "timeout")
            print("search", outcome, round(time.monotonic()-start, 2))
        assert client.post(photo, content=jpeg).json()["candidates"] == ROLL
        chunks = (jpeg[n:n+65536] for n in range(0, len(jpeg), 65536))
        assert client.post(photo, content=chunks).json()["candidates"] == ROLL
        assert client.post(photo, content=picture("WEBP")).json()["candidates"] == ROLL
        assert client.post(photo, content=b"\xff\xd8broken").status_code == 422
        spoof = {"X-Forwarded-For": "192.0.2.99", "X-Real-IP": "192.0.2.99"}
        for _ in range(9):
            assert client.post(solve, json={"letters": ROLL}).json()["status"] == "solved"
        for path, args in [(photo, dict(content=b"x")), (solve, dict(json={"letters": ROLL}))]:
            res = client.post(path, headers=spoof, **args)
            assert res.status_code == 429 and int(res.headers["Retry-After"]) > 0
        print("Routing, contention, sizes, formats and forwarded limits passed")


if __name__ == "__main__":
    check()
