"""Rebuild offline from the exact GitHub source archive."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path

COMMIT = "7e99edab8e32f9f9ea2b15f249ca8d4d67237410"
ARCHIVE = "770dd3e42d20b47bb2dd87d150db4ee5472841a7f062876592f67840f5a0b902"
OPTIONS = [
    "A", "1", "--regions=US", "--categories=", "--no-word-filter", "--wo-poses=abbr",
    "--wo-pos-classes=person,surname,place,name,demonym,trademark,abbr,upper,name?,upper?,abbr?",
    "--wo-pos-categories=nonword,special,wordpart",
]


def build(source, target):
    words = {}
    for band in (50, 60, 70):
        raw = subprocess.check_output(
            [sys.executable, "-X", "utf8", "-m", "libscowl", "word-list", str(band), *OPTIONS],
            cwd=source, encoding="utf8")
        selected = {s.upper() for s in raw.splitlines() if re.fullmatch("[a-z]{3,12}", s)}
        if not selected or not selected.issuperset(words):
            raise ValueError("Unexpected band membership")
        for word in selected:
            words.setdefault(word, band)
    data = "".join(f"{word}\t{words[word]}\n" for word in sorted(words)).encode()
    manifest = dict(release="2026.02.25", commit=COMMIT, archive_sha256=ARCHIVE,
                    options=OPTIONS, filter="[a-z]{3,12}", exceptions=[],
                    counts=Counter(words.values()), sha256=hashlib.sha256(data).hexdigest())
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source / "Copyright", target / "Copyright")
    (target / "words.tsv").write_bytes(data)
    (target / "manifest.json").write_bytes((json.dumps(manifest, indent=2, sort_keys=True)+"\n").encode())
    print(manifest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE:
        sys.exit("Wrong source archive")
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(args.archive) as archive:
            archive.extractall(tmp, filter="data")
        source = Path(tmp) / f"wordlist-{COMMIT}"
        subprocess.run([sys.executable, "-X", "utf8", "combine.py", "create-db", "scowl.db"],
                       cwd=source, check=True)
        build(source, args.target)


if __name__ == "__main__":
    main()
