"""One sequential solver process. Parent watchdog never infers exhaustion."""
from contextlib import contextmanager
from multiprocessing import get_context

from .lexicon import load
from .search import LIMIT, Result, solve
from .validation import normalize


class WorkerError(Exception):
    pass


def _run(pipe):
    try:
        dictionary = load()
        pipe.send("ready")
        while (letters := pipe.recv()) is not None:
            pipe.send(solve(letters, dictionary))
    except Exception:
        # Do not send roll data or internal exception text to clients.
        return
    finally:
        pipe.close()


@contextmanager
def worker(target=_run, startup=30, watchdog=LIMIT+3):
    ctx = get_context("spawn")
    parent, child = ctx.Pipe()
    process = ctx.Process(target=target, args=(child,))

    def receive(seconds):
        if not parent.poll(seconds):
            raise WorkerError("Worker watchdog expired")
        return parent.recv()

    def request(entries):
        parent.send(normalize(entries))
        answer = receive(watchdog)
        if not isinstance(answer, Result):
            raise WorkerError("Invalid worker response")
        return answer

    try:
        process.start()
        child.close()
        if receive(startup) != "ready":
            raise WorkerError("Startup failure")
        yield request
    except (EOFError, OSError) as exc:
        raise WorkerError("Worker unavailable") from exc
    finally:
        child.close()
        parent.close()
        if process.pid is not None:
            process.join(0.2)
            if process.is_alive():
                process.terminate()
                process.join()
        process.close()
