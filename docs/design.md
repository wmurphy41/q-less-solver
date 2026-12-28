# Q-less Solver v1

Approved 2026-12-28, including recommended defaults. Sprint designs require separate approval. [Build plan](build-plan.md) · [Handoff](workflow/current-work.md)

## Baseline and goal

The authoritative development copies of [requirements.md](../requirements.md) and [backlog.md](../backlog.md) came unchanged on 2026-12-28 from `C:\Users\William_Murphy\OneDrive\ChatGPT\Vibe Coding\q-less-solver`. Only requirements define v1. The five HEIC originals remain there. Copying the backlog approves none of it.

Anyone on a phone or desktop can turn a physical roll into one checked crossword, or learn whether the search finished. Expect 10–20 games per month. No login, history, downloads, alternate solutions, hints, definitions, draggable board, simulated dice or game play.

## One screen, two independent requests

React with TypeScript and Vite owns transient screen state. FastAPI owns input checks, recognition, vocabulary, search and validation. Use same-origin requests with a configurable base path, no persistent browser storage and no cached API responses.

1. Start with manual tiles, file selection and a camera option where supported. Keep upload available. Ask for all 12 readable top faces and explain external processing before upload.
2. Photo selection starts **Reading dice…**. POST one image to `/api/recognize`. Return usable letters and a warning for uncertainty, missing or extra entries. Show all candidates, including duplicates. Never fill gaps or truncate to twelve. Allow replacement, retake, add, remove and edit. Manual entry works even with no API key.
3. Normalize ASCII lowercase, require exactly twelve single A–Z entries on both sides. Show the count and enable **Solve** only then. Even twelve recognized letters require that click. POST only the letter array to `/api/solve`. Show **Solving…** and suppress duplicate submissions. Edits invalidate old results. Reset clears everything and late responses cannot restore a previous roll.
4. On success show the board and words below the input. On exhaustion show **No solution exists in this dictionary** with dictionary version and rules. On deadline show **No solution found within the time limit** with 10 seconds and retry. Keep entries editable in every case.

Return distinct normal results `solved`, `exhausted`, `timeout`. Reject bad input with a field-specific 4xx, busy/rate limits with retry guidance, and provider or solver faults with a safe unavailable/error message. A disconnect, worker death, invalid result or gateway timeout cannot prove failure. Keep manual entry available after photo errors and retry available after solver errors.

## Dictionary decision

Build a game list offline from [English Speller Database, SCOWL successor, release 2026.02.25](https://github.com/en-wl/wordlist/releases/tag/rel-2026.02.25) (7e99eda). It is a spelling resource, so the filtered list needs review for game use. [Upstream](https://github.com/en-wl/wordlist) describes the combined license as MIT-like. Retain the [complete notices and terms](https://github.com/en-wl/wordlist/blob/rel-2026.02.25/Copyright) with derived data in source and images. Verify the pinned archive, constituent terms and distribution before shipping.

Use size 70, US spelling A including shared entries, variant level 1. Exclude abbreviation tags including unmarked abbreviations, proper-name entries and capitalized-only forms before case conversion. Keep lowercase ASCII letters only, lengths 3–12, without stripping punctuation or accents. Keep listed inflections and common-word senses of names. Audit British-only leakage and ambiguous tags, record reviewed exclusions. Uppercase and deduplicate. Record input hash, settings, exception list, counts and output hash as dictionary identity. No runtime word service or AI judgment.

Order by smaller SCOWL size bands first as a proxy for familiarity, then stable tie breaks. Test the quality of that proxy. All accepted words remain eligible. Allow repeated words within die counts per the working default. No global quality optimization.

## Search and proof boundary

Index by length and letter position. Filter by roll counts. In a bounded Python worker, start a monotonic 10-second search clock before roll-specific work. Try every feasible seed word at the origin in both directions. Depth-first, try every matching alignment of a crossing word through occupied cells in reading order. Permit several overlaps. Charge only new cells, require agreement at overlaps and at least one new cell. Stable ordering favors familiar words. No beam width or candidate cutoff.

Completeness argument to check in sprint 1 — the maximal words of a valid connected board form a connected graph through crossings. Starting from any one, a traversal can add each intersecting final word. A fully covered word needs no placement. Every intermediate board is a subset of the final one. Temporary two-letter or unknown side runs may grow, so rejecting them early is unsafe. At twelve cells check **all** maximal runs, including those formed incidentally. Translation is harmless. Memoize only fully explored translated letter grids when future moves depend solely on those cells and remaining counts. Evict entries if needed. Never merge reflections or rotations that change reading order.

An independent validator reconstructs the grid from unique coordinates, compares all 12 letters as a multiset, checks orthogonal reachability, scans maximal rows left to right and columns top to bottom, rejects every two-letter run and nonmember, and verifies every tile participates. Diagonal contact is legal but cannot connect groups. Invalid terminal boards are skipped. A disagreement on an asserted success is an internal error. Only complete traversal of every branch permits exhaustion. Check the deadline inside loops and before claiming exhaustion. Propagate interruption separately. Measure worst cases before adding pruning or changing the limit.

Return validated cells as zero-based (row, column, letter) sorted row-major after subtracting minimum row and column. Include bounds and validator-derived words with start and direction, across then down in reading order, retaining repeats. React renders a tight CSS grid with blank gaps, cream squares and dark red letters. Scale to available width including a 12-wide board. No AI drawing.

## Photo handling and cost

Send the file as a single raw body. Check actual bytes up to 20 MB (20,000,000 bytes proposed), format signature and decoding, independent of filename. Bound pixel allocation and concurrency against measured host memory. Reject corrupt, unsupported or unsafe images with specific guidance. Use Pillow with [pillow-heif](https://github.com/bigcat88/pillow_heif) and [libheif](https://github.com/strukturag/libheif) for HEIC. Verify actual HEVC decoding and native redistribution terms in the target Linux image. Read the primary still, apply orientation once, resize to a measured readable bound, remove metadata and encode JPEG for [vision input](https://developers.openai.com/api/docs/guides/images-vision/).

Keep buffers request-scoped. Disable proxy disk buffering for uploads, avoid file spooling, close and release buffers on success, failure, cancellation and timeout. Clear browser file references and revoke preview URLs. Never log bodies, filenames, letters, secrets or provider payloads. Keep only operational status, timing and aggregate costs.

One server-side OpenAI Responses call with inline image, no tools, no automatic retries, bounded output and request timeout, `store=false`. Ask for one top letter per visible die, unknowns explicitly marked, ignoring side faces and text. Validate structured output locally. Salvage valid entries, flag uncertainty and offer correction or retake. A refusal or unusable response leaves manual solving intact. [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data/) describe default abuse monitoring retention up to 30 days, possible longer exceptions and manual review retention for flagged images. Explain this before submission. Local cleanup cannot guarantee provider deletion.

Proposed single API instance with one solve slot and one recognition slot, subject to memory checks. Start with in-memory limits per trusted client IP of 5 photos/hour and 10 solves/minute. Trust forwarding only from the configured proxy. Shared IPs may share limits and restarts reset them. Keep the API key in server runtime secrets only.

Use one persistent SQLite aggregate counter per UTC month. Atomically reserve a conservative per-call allowance before sending. Refuse calls that would exceed $8, retain reservations on ambiguous failure and fail closed for recognition if accounting fails. No roll records. Select a low-cost vision model after checking accuracy and [current prices](https://openai.com/api/pricing/). Derive allowance from capped image, prompt and output, round up and compare against measured usage. At 20 single attempts, $8 allows $0.40 each. Retakes also count. Price drift, lost state or other project traffic preclude a guaranteed $10 ceiling. No separate metering service.

## Deployment evidence and proposal

Read-only inspection of sibling AI_Flashcards covered its README, workflow deployment notes, Compose files, FastAPI entry, production Dockerfiles and nginx examples. They show Vite base paths, FastAPI/Uvicorn and separate nginx and Python images. The production template uses GHCR tags, loopback ports and health checks. The saved `OneDrive\Tech Projects\Vibe Coding\AWS Server Config Files\nginx-config.txt` strips /flashcards/ and rewrites its API prefix to /api/. The index snapshot links Flashcards and Sudoku. These are local references. Live routes, TLS, resources, ports, versions and Compose paths remain unknown.

Propose isolated manual Compose, two versioned GHCR images, private network, loopback bindings on verified free ports and a dedicated budget volume. Host nginx would serve /q-less-solver/ and its /api/ subpath following the saved rewrite pattern. Check body limits, streaming, trusted headers, deadlines above app limits, health, RAM and CPU before deployment. No changes to neighboring apps. Present exact host edits and recovery steps for approval.
