# Version-one build plan

Approved 2026-12-28. [Sprint 1 design](sprint-1.md) approved. Implementation bf4a2b3 and local verification complete. Owner accepted Sprint 1 on 2026-12-28. [Sprint 2 design](sprint-2.md) approved. Local verification complete. Owner accepted Sprint 2 on 2026-12-28. [Sprint 3 design](sprint-3.md) approved. Local verification complete. Owner accepted Sprint 3 on 2026-12-28. [Sprint 4 design](sprint-4.md) approved 2026-12-28. Replacement HTTPS verified. Native load check passed. Owner acceptance and publication pending. Numbers below reference the [baseline acceptance examples](../requirements.md). [Overall design](design.md) supplies shared contracts and exclusions. All backlog items stay excluded.

## Setup complete

Rechecked the five documents, initialized local Git on main and checkpointed the original baseline and proposal in 132b76c. The initial checkpoint was local only.

## 1 · Prove the solver and check photo feasibility

**Result** — Local Python demonstration from twelve letters to a printed board and word list or a precise outcome. Covers game rules, dictionary, search and validation, examples 4–6 and the decoding part of 1.

**Depends on** setup and approved sprint design. Build the pinned US list, independent validator, deterministic search and timed worker. Check HEIC decoding in the intended Linux environment early. Exclude web UI, live recognition and hosting. **Publication class** — source-only.

**Local outcome** — [Results](sprint-1-results.md) record 12 passing tests, three solved reference rolls and five successful HEIC decodes. Retain the ten-second limit. Confirm production codec distribution terms and memory capacity before release. Owner approved source-only publication. Public GitHub main verified at f537423 on 2026-12-28.

**Exit checks**

- Review notices, list counts, common vs rare ordering, US vs UK spellings, abbreviations, names and inflections. Review sampled solutions for familiarity. Pause for material dictionary changes.
- For CDEHKLLNORST validate SHOCKER at (1,0) across, TOLL at (0,2) down and DEN at (0,5) down. Solve that roll within the initial limit with any valid answer. Reject wrong counts, duplicate coordinates, unused or isolated tiles, diagonal-only connections, unknown and two-letter runs. Include repeat words, multiple crossings and temporary short side runs.
- Compare search with independent small-grid enumeration on reduced fixtures. Review each prune against the completeness argument. Force deadline and interruption. Prove exhaustion on a controlled impossible case. Never turn a fault into exhaustion.
- Record environment, cold/warm timings, nodes, peak memory and outcomes on reference, repeated, vowel-poor, candidate-heavy and impossible rolls. Report timeout frequency separately. Small tests cannot prove production speed.
- Decode all five originals, inspect orientation and readable top faces, measure peak memory and check codec packaging. No external photo calls. Resolve failures before relying on the decoder.

## 2 · Solve manually in the browser

**Result** — Anonymous mobile-first React app with editable tiles, explicit Solve, responsive exact board, word list and reset. Covers audience, manual flow, solver errors, presentation and privacy, examples 2–8 as applicable to manual use.

**Depends on** sprint 1 contract and reviewed vocabulary. Add FastAPI solve endpoint, bounded execution, visitor limits and React state. Exclude upload and provider calls. **Publication class** — application release candidate for manual use only, no deployment.

**Exit checks** — Build and lint. Test API and browser with no key and no provider requests. Eleven, thirteen, nonletters and multi-character tiles fail. Lowercase normalizes. Exercise the known roll, exhaustion, timeout, busy and worker failure with controlled fixtures. Confirm working state, correction, retry, reset during a request and no history. Compare exact coordinates and word order on phone and desktop including a 12-wide fixture. Check limits and recovery.

**Local outcome** — Implementation e65239b. [Verification results](sprint-2-results.md) record 17 passing Python tests, 8 passing browser checks at both base paths, build and lint success. Physical device checks remain open. GitHub source published and verified at 76534f3 on 2026-12-28. No tag, release, image or deployment.

## 3 · Read a roll and confirm it

**Result** — Choose a file or take a photo, correct the proposed letters and solve. Covers complete photo flow, recovery, privacy, cost and controls, examples 1–3 and 8–9 plus photo-to-board regression.

**Depends on** sprints 1–2, verified codec, model pricing and approved test inputs for external processing. Integrate recognition, upload bounds, cleanup, provider notice, limits and persistent monthly reservations. Exclude shared hosting changes. **Publication class** — application release, pending device and provider checks. Camera support varies. Recognition can misread twelve plausible letters.

**Exit checks** — Exercise all formats and supplied HEICs through confirmation, including partial results on the rules photo. Check top vs side letters on the three rolls, rotated dice, repeats, missing and extra candidates. Record live accuracy, latency and cost separately from mocks. Test camera and file fallback, replace, retake, edit and explicit Solve. Check exactly 20 MB, one byte over, mislabeled unsupported data, corrupt files, refusal, cancellation and provider timeout. Inspect temporary storage, logs and browser bundle. Simulate concurrent reservations, restart, rollover, exhausted budget and accounting failure. Confirm no blocked calls reach OpenAI and manual solving still works.

**Local outcome** — Implementation 699e4f7. [Verification results](sprint-3-results.md) cover offline checks and all five authorized live reads. One of four complete images matched exactly. Keep editable confirmation. Physical camera, combined host memory and codec redistribution review remain open. GitHub source published and verified at 17b637d on 2026-12-28. No tag, release, image or deployment.

## 4 · Prepare and verify Lightsail delivery

**Result** — Locally verified production package and, only after deployment approval, a public URL. Covers hosting, public safeguards and end-to-end regression of examples 1–9.

**Depends on** prior increments and read-only verification of actual host configuration and capacity. Package two images, Compose, health checks, isolated volume and proposed proxy changes. Exclude unrelated infrastructure, landing page changes and automated deployment. **Publication class** — deployment with separately authorized source and image actions. Local success leaves live status unknown.

**Exit checks** — Run local production builds and Compose smoke checks under the intended prefix. Verify asset and API routing, upload size, cleanup, timeouts, resource contention, limits, secret isolation and counter persistence. Prepare versioned references and recovery steps. After authorized deployment verify exact digests, health, phone and desktop flows, manual fallback, photo processing, logs and neighboring routes. Record any unavailable checks and partial publication state.

**Local outcome** — Implementation 1ebe48c. [Results](sprint-4-results.md) cover both ARM64 images, offline Compose, all formats, simultaneous load, visitor limits and budget persistence. [Runbook](../deploy/README.md) covers verification and recovery. Replacement identity and HTTPS verified. One-CPU emulated AMD64 concurrent checks failed. The approved [native check](sprint-4-results.md) passed at one CPU with 754 MiB minimum available. Temporary resources removed. Verify registry access, capacity and the actual forwarding peer before rollout. Physical device checks and owner acceptance remain open. No Sprint 4 publication or deployment.

## Gates for every sprint

1. Follow shared PROMPTS.md. Define goal, behavior and errors, examples, exclusions, constraints, interfaces, components and verification against the approved design. Obtain separate owner approval before implementation.
2. Implement only that scope. Check behavior, failure and regression, inspect diff, preserve unrelated work and checkpoint explicit paths locally. Pause on material changes.
3. Update this plan and [current work](workflow/current-work.md) with decisions, checks, limitations, blockers, local/live differences and next action. Track implementation, verification and owner acceptance separately.
4. Finish local preparation and inspect publication triggers. Present branch, commits, behavior, checks, limits, version and exact actions. Obtain explicit approval separately scoped to GitHub, GHCR and Lightsail. Verify and record actual results or partial state and recovery. Never assume approval of the next sprint.
