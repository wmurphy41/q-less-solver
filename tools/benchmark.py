"""Linux fixture-only measurements, one fresh index per case."""
import resource
import time

from backend.solver.lexicon import load
from backend.solver.search import solve

CASES = {
    "378": "GUMCTIPBPADH",
    "379": "OTFFSHMSDUTI",
    "380": "CDEHKLLNORST",
    "duplicates": "AAABBBCCTTSS",
    "vowel-poor": "BCDFGHJKLMST",
    "dense": "AEIOULNRSTED",
    "stress": "AEILNORSTXXX",
    "impossible": "ZZZZZZZZZZZZ",
}


def measure(case):
    start = time.perf_counter()
    dictionary = load()
    print(case, "load", round(time.perf_counter()-start, 4), dictionary.identity, flush=True)
    for run in range(4):
        result = solve(CASES[case], dictionary)
        print(case, run, result.status, round(result.seconds, 5), result.nodes, result.cached,
              result.candidates, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              [w.text for w in result.board.words] if result.board else [], flush=True)


if __name__ == "__main__":
    import subprocess
    import sys
    if len(sys.argv) == 2:
        measure(sys.argv[1])
    else:
        for name in CASES:
            subprocess.run([sys.executable, "-m", "tools.benchmark", name], check=True)
