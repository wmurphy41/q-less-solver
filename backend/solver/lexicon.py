import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path


class Lexicon:
    def __init__(self, ranks, identity="fixture"):
        self.ranks = ranks
        self.identity = identity
        self.by_tiles = defaultdict(list)
        for word in ranks:
            self.by_tiles["".join(sorted(word))].append(word)

    def candidates(self, counts, poll):
        groups = [[letter*i for i in range(count+1)] for letter, count in sorted(counts.items())]
        for parts in product(*groups):
            poll()
            yield from self.by_tiles.get("".join(parts), ())


def load(directory=Path(__file__).parents[1] / "data"):
    manifest = json.loads((directory / "manifest.json").read_bytes())
    raw = (directory / "words.tsv").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if not raw or digest != manifest["sha256"]:
        raise ValueError("Bad vocabulary digest")
    ranks = {}
    for line in raw.decode("ascii").splitlines():
        word, band = line.split("\t")
        if not (word.isalpha() and word.isupper() and 3 <= len(word) <= 12
                and band in ("50", "60", "70") and word not in ranks):
            raise ValueError("Bad vocabulary record")
        ranks[word] = int(band)
    if Counter(ranks.values()) != {int(k): v for k, v in manifest["counts"].items()}:
        raise ValueError("Bad vocabulary counts")
    return Lexicon(ranks, f"ESDB-US-{manifest['release']}-{digest[:12]}")
