# Q-less Solver

Sprint 1 provides a local Python solver for twelve physical dice. No web app or photo recognition yet. [Requirements](requirements.md) · [Design](docs/design.md) · [Build plan](docs/build-plan.md) · [Sprint evidence](docs/sprint-1-results.md) · [Resume](docs/workflow/current-work.md)

## Run locally

Use Python 3.11 or 3.12 from the repository root. The solver and tests use the standard library and the checked-in dictionary. On Windows with the Python launcher, substitute `py` for `python`.

```text
python -m backend.solve CDEHKLLNORST
python -m unittest discover -s tests -v
```

Enter one twelve-letter argument. Dots in the answer are empty squares. The exit code is 0 for a validated board, 1 for exhaustive failure with this dictionary and rules, 2 for invalid input, 3 for search timeout, 4 for a worker fault and 130 for cancellation. The search has ten seconds after dictionary startup. A timeout leaves solvability unknown.

## Reproduce the vocabulary

The derived US list uses [ESDB 2026.02.25](https://github.com/en-wl/wordlist/releases/tag/rel-2026.02.25). Keep [Kevin Atkinson's copyright and complete terms](backend/data/Copyright) with the list. [Manifest](backend/data/manifest.json) records the revision, checksums, extraction options and ranks.

Download the [pinned source archive](https://codeload.github.com/en-wl/wordlist/tar.gz/7e99edab8e32f9f9ea2b15f249ca8d4d67237410) as `.work/esdb.tar.gz` after creating the ignored directory. Run with Python 3.12 and built-in SQLite. The builder checks the archive digest before extracting and running the pinned upstream scripts offline.

```text
python tools/build_words.py .work/esdb.tar.gz .work/rebuilt
```

Compare all three files against backend/data before replacing any baseline. A changed upstream archive, even at the same revision, needs review. No rebuilding is needed to solve.

## Local measurements

On Linux run `python -m tools.benchmark` for fixture timings. For the separate Docker HEIC check, set the PowerShell variable `$folder` to the original reference directory. Bind only the five files. The optional `--preview` flag emits base64 thumbnails to stdout for inspection only. Avoid redirecting previews to logs.

```powershell
docker build -t q-less-codec:s1 tools/codec
$mounts = foreach ($i in 378..382) {
    '--mount'
    "type=bind,source=$folder\IMG_0$i.HEIC,target=/samples/IMG_0$i.HEIC,readonly"
}
docker run --rm --network none --read-only --cpus=1 --memory=512m @mounts q-less-codec:s1
```

Use the codec image locally only. Inspect the [binary wheel notices](https://github.com/bigcat88/pillow_heif/blob/v1.3.0/LICENSES_bundled.txt) and resolve production packaging before distributing an image.
