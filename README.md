# Q-less Solver

Read a physical roll from a photo or enter twelve letters manually. Check every tile and select **Solve** for one validated crossword. [Requirements](requirements.md) · [Design](docs/design.md) · [Build plan](docs/build-plan.md) · [Resume](docs/workflow/current-work.md)

## Production packaging

See the [Compose and nginx runbook](deploy/README.md) for local offline checks, deployment prerequisites and recovery. [Sprint 4 results](docs/sprint-4-results.md) distinguish local verification from deployment. The API uses [pi-heif and bundled LGPLv3 libraries](backend/HEIC-NOTICE.md) for HEIC decoding.

## Local web app

Tested with Python 3.13 and Node 24. Manual entry requires no credentials. From the project root in PowerShell, install once and start the API. For photos, complete the optional setup below before starting the API.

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

Use one API process. It admits one solve at a time and ten solves per minute per direct client IP. Users behind the same address share that limit. The local servers are for development only. Verify the trusted forwarding peer before hosting.

## Optional photo recognition

Provide `OPENAI_API_KEY` in the backend process environment only. Keep it out of frontend configuration, source, logs and shell history. After installing dependencies, initialize the ledger once from the project root with `.\.venv\Scripts\python.exe -m backend.recognition.budget init`. It defaults to ignored `.work/recognition.sqlite3`. For persistent hosting set `QLESS_LEDGER` to a private persistent file path before initialization and use the same setting at runtime. Preserve that file across restarts. Initialization refuses to overwrite it. A missing or broken ledger disables recognition. Restore the existing ledger if lost to avoid forgetting prior reservations.

Choosing a file or taking a photo starts one read. The camera control may open a picker depending on the device. Use a still HEIC, JPEG, PNG or WebP up to 20,000,000 bytes and 50 million pixels. The server creates a metadata-stripped JPEG, at most 1600 pixels per side, and sends it to OpenAI. Images are processed in memory. [Provider retention rules](https://developers.openai.com/api/docs/guides/your-data/) apply. Correct missing letters and remove extras with ×. Even an exact count may contain misreads.

One photo at a time, five admitted attempts per direct client IP per rolling hour. Invalid uploads after admission count. Each outbound attempt reserves two cents against $8 per UTC month, including uncertain outcomes. Actual billed usage may differ. Reset cannot recall an already dispatched request. Use manual entry during outages or limits.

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

The default tests use no live recognition. To run the separate offline browser check, set `QLESS_SAMPLE_DIR` to the absolute directory of IMG_0378.HEIC through IMG_0382.HEIC in a separate terminal and run `npm.cmd test` in frontend after building. This selects only the reference test and starts an isolated local API with a fake provider. Never use its test server for real recognition.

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

On Linux run `python -m tools.benchmark` for fixture timings. For the separate Docker HEIC check, set the PowerShell variable `$folder` to the original reference directory. Bind the five photos and application decoder read-only. The optional `--large` flag adds a synthetic 50 MP PNG.

```powershell
docker build -t q-less-codec:s4 tools/codec
$mounts = foreach ($i in 378..382) {
    '--mount'
    "type=bind,source=$folder\IMG_0$i.HEIC,target=/samples/IMG_0$i.HEIC,readonly"
}
docker run --rm --network none --read-only --cpus=1 --memory=768m @mounts --mount "type=bind,source=$pwd\backend\recognition\decoder.py,target=/check/decoder.py,readonly" q-less-codec:s4 --large
```

Keep the standalone codec probe local. The production API image includes matching decoder sources and notices.
