# Q-less Solver

Enter twelve physical dice by hand in the local browser app or use the Python command line. Photo recognition is deferred to Sprint 3. [Requirements](requirements.md) · [Design](docs/design.md) · [Build plan](docs/build-plan.md) · [Resume](docs/workflow/current-work.md)

## Manual web app

Tested with Python 3.13 and Node 24. No OpenAI credentials required. From the project root in PowerShell, install once and start the API.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.api:app --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

In another terminal from the root, install the locked frontend dependencies once and start Vite.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1
```

Open the local address printed by Vite. Paste `CDEHKLLNORST` into the first tile, then select **Solve**. Use **Reset** for another roll. Stop each server with Ctrl+C. On POSIX use `python3.13`, `.venv/bin/python` and `npm` instead of the Windows commands.

Use one API process. It admits one solve at a time and ten solves per minute per direct client IP. Users behind the same proxy share that limit. The local servers are for development only. Configure trusted forwarding before hosting.

## Verify locally

Run from the root after installing both sets of dependencies. The browser suite starts its own loopback servers on ports 18151 and 18152 and uses installed Chrome. Set `BROWSER_CHANNEL` to `msedge` to use Edge instead.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Set-Location frontend
npm.cmd run lint
npm.cmd run build
npm.cmd test
```

For a prefix check, set `$env:VITE_BASE_PATH='/q-less-solver/'` before both build and test in a separate PowerShell session. Rebuild without it for a root preview. The proxy uses `SOLVER_ORIGIN` when set, otherwise http://127.0.0.1:8000.

## Command line

The standalone solver uses the standard library and checked-in dictionary. From the repository root use Python 3.11–3.13. On Windows with the Python launcher, substitute `py` for `python`.

```text
python -m backend.solve CDEHKLLNORST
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
