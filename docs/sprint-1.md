# Sprint 1 · Local solver and image feasibility

Approved design · [Verification results](sprint-1-results.md) · 2026-12-28 · [Approved design](design.md) · [Plan](build-plan.md)

## Goal and boundaries

Demonstrate one validated solution from a local twelve-letter input and make the distinction between exhaustion and timeout testable. Establish whether the chosen vocabulary, search and HEIC decoder are practical before building the web interface. Covers [requirements](../requirements.md) examples 4–6 and local decoding only for example 1.

Deliver a Python command, reusable solver modules, reproducible dictionary preparation, focused tests, a local Linux container check and a short results record. No HTTP, React, camera, upload service, OpenAI calls, operational counters, hosting, deployment or backlog features. No user roll logging. Use only documented test fixtures for recorded measurements.

## Local demonstration and interface

Proposed invocation from the repository root is `python -m backend.solve CDEHKLLNORST`. Accept one contiguous string, normalize ASCII lowercase and reject spaces, digits, invalid characters and wrong length before search. The reusable boundary accepts a sequence of twelve single letters. Input ordering never affects candidate order.

| Outcome | Observable behavior | Exit |
|---|---|---|
| solved | Print normalized grid, across/down words, dictionary ID and elapsed search time | 0 |
| exhausted | Explain no solution exists under this dictionary and rules, identify both | 1 |
| invalid input | Explain twelve A–Z letters required, show usage | 2 |
| timeout | Explain ten seconds elapsed without a proof, suggest retry | 3 |
| error | Safe diagnostic for missing/corrupt dictionary, failed worker or inconsistent solution | 4 |

Show working status on stderr. User cancellation stops work without a puzzle verdict. The API in sprint 2 can reuse the typed result directly. Only solved results carry a board. Errors never carry speculative cells.

## Components and decisions

| Proposed location | Responsibility |
|---|---|
| backend/solve.py | Thin CLI, input validation and presentation |
| backend/solver/ | Result types, dictionary loader, search, independent validator and process boundary in separate modules |
| tools/ and backend/data/ | Offline word-list builder, source manifest, notices and approved generated vocabulary |
| tests/ | Rule fixtures, independent small-case enumeration and deadline controls |
| tools/ and local container recipe | Repeatable timing and decode checks with external read-only inputs |
| docs/sprint-1-results.md | Actual commands, environment, findings, unresolved risks and owner acceptance state |

Prefer Python standard library for the solver and tests. Isolate Pillow and pillow-heif in the image check. Pin the tested Python and codec versions. Keep downloaded upstream work files, environments, local images and scratch outputs out of Git.

### Vocabulary gate

1. Verify the [pinned ESDB release](https://github.com/en-wl/wordlist/releases/tag/rel-2026.02.25), full revision, archive checksum, tool prerequisites and license files. Build offline from that input using the approved US, variant and exclusion rules. Preserve notices before distributing derived data.
2. Generate nested size 50, 60 and 70 selections under identical filters. Membership comes from 70 alone. Rank accepted entries by earliest matching band. Store sorted uppercase word and rank, manifest and hashes. Require identical output from two clean builds. Reject missing, empty or mismatched artifacts at load.
3. Check SHOCKER, TOLL, DEN, common inflections, COLOR vs COLOUR, proper-only names, abbreviations and a common homograph such as MAY. Inspect a sample across bands and record exceptions with reasons. Investigate leakage or missing common words before relying on exhaustion. Seek review for a material vocabulary change.

### Search and validation

Load the verified index once per worker. Start with a single local process for CPU work, one request at a time. The parent distinguishes process failure from a normal result. Keep a separate startup allowance and watchdog for a stalled worker. Start the ten-second monotonic deadline inside the worker before roll filtering. Include candidate generation, traversal and terminal checks. Poll during expensive loops and before final verdicts. A watchdog kill without a worker verdict is an error. No automatic retries.

Use a sparse coordinate map, counted letters and a position index. Visit feasible seeds in both orientations. At each state enumerate every alignment through an occupied matching letter in either direction. Discard duplicate placements, conflicts, zero growth and overdraws. Prefer lower familiarity band number, then more new cells, lexical spelling, direction and start coordinates. Try the full vocabulary even when familiar branches fail. Avoid materializing a huge move list at once.

Use the [overall completeness argument](design.md#search-and-proof-boundary). Every legal final board can be built by adding intersecting final words. A fully covered word can be skipped because every occupied cell remains available as an anchor. Never insist that an intermediate side run is finished. Translation-only cache keys are sorted shifted cells within this roll. Cache failed states only after all successors finish. Bound memory by dropping cache entries. Deadline and error signals propagate to the root without caching a failure.

The validator receives only original letters, proposed cell triples and dictionary membership. Rebuild and scan independently of placements and search indexes. Verify counts, connectivity, participation and every maximal run. Derive canonical cells, bounds and ordered word records per the overall contract. Reject malformed terminal candidates and continue. Revalidate the returned representation at the boundary and treat disagreement as an error.

## Acceptance and evidence

**Known board.** The reference validator must accept this exact arrangement from IMG_0382 for IMG_0380. Dots are empty. Search may find another valid arrangement within ten seconds.

    ..T..D.
    SHOCKER
    ..L..N.
    ..L....

Expect 4 rows, 7 columns, 12 occupied cells, one O and one E each shared once. Validate SHOCKER across (1,0), TOLL down (0,2), DEN down (0,5). Compare lowercase and shuffled inputs under the same completed traversal. Reject eleven or thirteen letters, non-ASCII input, duplicate coordinates, wrong multiplicities, isolated cells, disconnected or diagonal-only groups, invalid incidental words and any maximal pair.

**Completeness checks.** With test-only smaller inventories, independently grow connected shapes one adjacent cell at a time and enumerate distinct letter assignments. Scan runs with a separate test oracle. Compare existence against unlimited traversal with and without caching for all binary multisets of 3–6 cells on several fixed tiny dictionaries. Include the 3×3 CAT / ARE / TEN square read both ways to exercise repeated words, multiple overlaps and temporary pairs. Test a rare-only route after familiar dead ends. These checks complement the argument and do not prove full-scale performance.

**Negative outcomes.** With only CAT allowed and the twelve letters CAT plus nine Zs, exhaust after attempting seeds. Inject a clock expiry mid-branch on the same case and expect timeout. Simulate startup failure, interrupted worker, corrupt data and inconsistent success. None may produce an exhaustion message.

**Measurements.** Run the three reference rolls after manual transcription, plus fixed duplicate-heavy, vowel-poor, high-candidate and known impossible cases. Record hardware and limits, dictionary identity, startup, one cold and three warm runs per case, search time, outcomes, nodes, cache size and peak memory. Report solved, exhausted and timed-out counts separately. Inspect returned vocabulary. Investigate frequent timeouts before proceeding. Keep ten seconds unless the owner approves a change.

**Image check.** In a local Linux container matching the proposed backend base, mount only the five originals read-only or supply them individually. Decode the primary still, orient once, resize and re-encode without metadata in memory. Inspect readability, rotated faces, color and orientation against the originals. Record dimensions, elapsed time, peak memory and native HEVC support. Check truncated input and missing codec errors, cleanup and bundled licensing. Never commit photos or send them externally. Local success leaves Lightsail capacity and recognition accuracy open.

**Finish.** Report evidence against each check, including unavailable tests. Stop for material corrections if coverage, dictionary rights or suitability, decoder support or resource needs threaten the approved approach. Update plan and handoff, inspect explicit diffs and checkpoint locally. Source-only publication requires separate approval. Sprint 2 is a separate design decision.
