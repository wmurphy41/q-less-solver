# Sprint 1 results · 2026-12-28

Implementation bf4a2b3 on main. Local verification complete. Owner accepted Sprint 1 on 2026-12-28. [Approved scope](sprint-1.md) · [Reproduction commands](../README.md)

## Correctness

All 12 tests passed on Windows Python 3.12.14 and Linux ARM64 Python 3.11.14. The read-only Linux suite needed a small writable tmpfs for the corrupt-file fixture. CLI checks included success, exhaustion, invalid input and a real ten-second timeout. Worker failures and simulated cancellation by loss of the child process produce errors. A separate forced deadline on the same CAT + nine Zs fixture that exhausts normally produced timeout.

The validator accepted the exact photographed SHOCKER / TOLL / DEN layout. The solver returned CHORTLED / SON / ELK for the same inventory and reproduced its normalized cells for reversed lowercase input. Tests cover invalid counts, coordinates, adjacency, connectivity, repeated words and incidental runs, plus missing data, watchdog, worker exit and inconsistent solutions.

The independent connected-shape oracle agreed on all 264 comparisons (22 binary inventories of 3–6 tiles × 3 vocabularies × cache on/off × pruning on/off). The CAT / ARE / TEN square checks a repeated-word layout. Small cases support the [completeness argument](design.md#search-and-proof-boundary) without proving every production search.

- Exact multiset filtering retains each possible final word. Starting from either axis and adding any intersecting word reaches every connected arrangement. Overlaps agree and consume no additional dice. Each move adds a cell, so traversal is finite.
- Only contiguous fragments absent from every feasible word are pruned. They cannot disappear in an extension. Review caught and removed a stronger length shortcut because a gap can close onto existing letters. A regression covers CA.T. Pruning reduced nodes on the three rolls from 5/10/7 to 4/6/7.
- Cached failures use translation only and the roll fixes remaining counts. The cache stops growing at 20,000 entries. Neither deadline nor interrupted recursion can turn an unfinished state into a cached failure. Solver results are checked again before return.

## Dictionary

Two clean source extractions produced identical list, notice and manifest hashes. [ESDB 2026.02.25](https://github.com/en-wl/wordlist/releases/tag/rel-2026.02.25) generated 113,051 distinct entries in ESDB-US-2026.02.25-344cfaa83eb6. The 50/60/70 bands contain 57,871 / 15,451 / 39,729 entries respectively. Full [manifest](../backend/data/manifest.json) and [upstream terms](../backend/data/Copyright) travel with the list. Only the generated US list ships here. No Australian or size-above-80 selection. Upstream emitted 26 nonfatal unmatched compound-adjustment warnings, including dropkick and flatfoot. No hand additions.

Early output included XOR and FTP through specialist computing entries despite POS filtering. The general category filter removes that path and specialist-only DIFF, while allowing ordinary senses. Confirmed COLOR, MAY, DOGS, RAN, WALKED and all fixture words. Rejected COLOUR, CENTRE, LONDON, PARIS, NASA, FBI, ETC, INC, VAR, XOR and FTP. Sampled ranks included BRIGHTENED (50), HARDIHOOD (60) and NICTATE (70). XEROX is listed lowercase as a noun/verb and ABB as a noun. Both appear in synthetic results. Familiarity is approximate and upstream classifications can still leak or omit words. Retain the broad list and review specific disputed entries with the owner.

## Measurements

Docker Desktop on Snapdragon X X1E80100, Linux aarch64, Python 3.11.14-slim, one CPU, 512 MiB, no network, read-only mounts. Ran `python -B -m tools.benchmark`. Each row starts a fresh process. Load is index initialization, cold is its first search and warm is the range of three subsequent searches. Times exclude process launch. RSS is peak per process in KiB. Nodes and cached states were stable across repeats.

| Fixture | Load ms | Cold ms | Warm ms | Candidates | Nodes / cached | RSS | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| 0378 GUMCTIPBPADH | 148 | 5.96 | 5.67–7.40 | 229 | 4 / 0 | 55756 | MATCHUP, PAID, BUG |
| 0379 OTFFSHMSDUTI | 145 | 10.66 | 9.18–12.77 | 249 | 6 / 2 | 55756 | OFF, ISTHMUS, DOTS |
| 0380 CDEHKLLNORST | 140 | 24.88 | 24.46–27.36 | 688 | 7 / 3 | 56244 | CHORTLED, SON, ELK |
| AAABBBCCTTSS | 119 | 2.72 | 1.77–2.14 | 50 | 5 / 0 | 56008 | BAA, CASTS, ACTS, ABB |
| BCDFGHJKLMST | 124 | 4.08 | 3.92–12.12 | 1 | 3 / 3 | 56144 | exhausted |
| AEIOULNRSTED | 134 | 22.85 | 20.75–32.06 | 2064 | 3 / 0 | 59056 | ADULTERIES, DON |
| AEILNORSTXXX | 152 | 5856.82 | 5416–6044 | 726 | 1310 / 1051 | 59040 | ALIENS, TAX, XEROX |
| ZZZZZZZZZZZZ | 144 | 0.07 | 0.01–0.02 | 0 | 0 / 0 | 56148 | exhausted |

All 32 runs finished with 24 solutions, 8 exhaustive failures and 0 timeouts. Only the first three inputs are manual photo transcriptions. Synthetic fixtures make no claim about physical dice. The three-X case previously timed out. Profiling identified repeated Counter allocation during placement. Using cheap copies of fixed-key dictionaries improved traversal. Separate Windows checks solved AEILNRSTXXXX in 9.101 s and timed out on AEILRSTXXXXX in 10.000 s (exit 3, solvability unknown). Keep the ten-second deadline. This sample cannot predict live timeout rates.

## Image feasibility

The local-only [codec check](../tools/codec/check.py) used Pillow 12.2.0, pillow-heif 1.3.0, libheif 1.21.2 and libde265 1.0.16. All five 4284 × 5712 originals decoded into upright, readable 1200 × 1600 JPEGs. Verified metadata removal and inspected previews including the container text and known solution. Truncated data was rejected. A simulated missing package reported decoder unavailable. Read-only originals, memory-only outputs, disposable containers and no network or recognition calls.

In photo order 0378–0382 the sequential check took 3.165 / 1.650 / 1.882 / 1.356 / 1.456 s per file. Process peak RSS reached 531,428 KiB across the batch. Separate one-CPU 384 MiB containers peaked at 290,152 / 281,416 / 282,400 / 275,096 / 277,416 KiB. Process RSS and container memory accounting differ. Recommend one disposable decoder process per image with one concurrent decode and a pixel bound. Verify combined service capacity on the target host before release.

The [wheel notices](https://github.com/bigcat88/pillow_heif/blob/v1.3.0/LICENSES_bundled.txt) label the binary wheel GPLv2 and include x265 even for this decode-only use. Listed upstream versions differ from the measured native runtime. Keep this test image local. Resolve decoder packaging, current notices and distribution obligations before any GHCR publication. No production image, live host or OpenAI behavior verified.
