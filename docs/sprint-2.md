# Sprint 2 · Solve manually in the browser

Approved 2026-12-28 · [Local verification](sprint-2-results.md) · [Build plan](build-plan.md) · [Overall design](design.md)

## Goal and boundaries

An anonymous visitor can type a physical roll, confirm it, read one validated solution or a precise failure message, and start over on a phone or desktop. Deliver a locally runnable React and FastAPI application using the accepted [Sprint 1 solver](sprint-1-results.md). Covers the manual portions of [requirements](../requirements.md) examples 2–8.

No photos, upload controls, OpenAI dependencies, keys, budget counter, accounts, saved rolls or backlog features. Keep the dictionary, game rules, search order, ten-second deadline and CLI unchanged. Production images, host configuration and deployment remain later work.

## Screen and interactions

One responsive page with a short instruction, editable roll, count, Solve and Reset, then a status or result. Example after solving the reference roll, using the actual Sprint 1 output:

    Q-less Solver
    Enter the 12 letters on top of your dice.

    [C] [D] [E] [H] [K] [L]
    [L] [N] [O] [R] [S] [T]     12 of 12
    [ Solve ]    Reset

    Solution
        S
    C H O R T L E D
        N       L
                K

    Across   CHORTLED
    Down     SON, ELK

- Start with twelve blank fields. Show six per row on phones, twelve across when space permits. Use visible focus, numbered accessible labels and large touch targets. Keep natural keyboard order. Disable autocorrect and spellcheck. Typing replaces the focused tile and advances. Backspace clears a tile or moves to and clears the previous tile when already blank. Tapping any tile allows correction.
- Count filled entries. Normalize ASCII lowercase before display. Treat a contiguous paste as a sequence of individual letters starting at the focused tile. Reject nonletters, multi-character single-field edits and overflow with a nearby explanation. Never truncate a thirteenth letter. Preserve the prior roll on rejected input and block submission until corrected or reset. Clearing and refilling fields supports removal and addition. Sprint 3 will extend the editor for extra photo candidates.
- Enable Solve only for twelve valid tiles and no pending request or blocking error. Only deliberate Solve activation sends a request. Completing the last tile never submits. Announce **Solving…** in a live region, disable duplicate submissions and keep Reset available.
- Any edit clears the previous result. Reset clears input, status and board and returns focus to tile one. On edit or reset, abort any pending fetch and invalidate its request ID. Ignore late success, failure and cleanup callbacks. Server work may continue until its bound. A new request may briefly receive a busy response.
- Render a CSS grid with one square per position in the returned bounding box. Use cream tiles, dark red lettering, transparent gaps and a size capped by available width. Preserve orientation, internal gaps and repeated words. Display Across and Down in response order with empty directions omitted. Provide a text alternative describing word positions and starts. Announce results without requiring color or animation.

## Components and API

| Proposed component | Responsibility |
|---|---|
| frontend/ | React, TypeScript and Vite. Page owns transient state, tile editor, status and board are small components. A typed client submits the roll and checks response shape. No router or state library. |
| backend/api.py | FastAPI route, strict request/response models, safe error mapping, one solve slot and expiring visitor counts. |
| backend/solver/ | Reuse normalize, worker context and validated Result/Board/Word records. Keep game decisions in Python. |
| tests/ and frontend tests | Real solver integration, controlled worker outcomes, input transitions and rendering fixtures. |
| README and workflow docs | Local setup, pinned dependencies and lockfile, checks, measured results and handoff. |

Use one local Uvicorn process and a Vite development proxy. Browser requests are same-origin. Configure the application base once so root works locally and a future /q-less-solver/ prefix also works. The backend receives `POST /api/solve` with JSON only. No cross-origin wildcard.

    {"letters":["c","d","e","h","k","l","l","n","o","r","s","t"]}

Require exactly that field with an array of twelve strict one-character ASCII letters. Validate before starting a worker. Reject extra fields, strings in place of arrays, numeric coercion and Unicode lookalikes. Cap request bytes at 2 KiB including streamed bodies. Never echo inputs in validation errors.

| HTTP | Contract and behavior |
|---|---|
| 200 solved | Return status, dictionary, seconds and board. Show the exact layout and words. |
| 200 exhausted | Return status, dictionary and seconds only. Show “No solution exists in this dictionary” with its ID and Q-less v1 rules qualifier. |
| 200 timeout | Same fields as exhausted. Show “No solution found within 10 seconds. Try again or edit the letters.” |
| 413 / 415 / 422 | Respectively oversized request, unsupported media type, malformed or invalid roll. Explain how to correct the input. |
| 429 | Visitor limit reached. Include Retry-After in seconds and indicate when to retry. |
| 503 | Distinguish a busy solver from worker failure. Busy returns a short Retry-After. Keep the roll and permit retry. |
| Other failure | For transport loss, malformed success, unexpected server fault or client deadline, say the result could not be obtained. Keep the roll and offer retry. |

Use stable error codes and safe messages in an error object. Only solved includes a board. Board fields are integer rows and columns, row-major cells as zero-based [row, column, letter] triples and words as objects with direction, row, column and text. For CHORTLED, cell [1,2,"O"] is shared with SON. Reject malformed bounds, missing or duplicate cells and inconsistent outcome fields before rendering. Do not return search internals or implement a second dictionary in React.

## Execution, recovery and privacy

- Run one request at a time with a nonblocking process-local slot. Run the synchronous worker context off the event loop. Acquire and release the slot around actual execution, including cleanup, so client cancellation cannot free it early. No waiting queue. Use a fresh child for each admitted request and close it on all paths. This avoids reusing a damaged pipe. Sprint 1 measured about 0.12–0.15 s for index loading alone. Measure total request latency including spawn separately.
- Use a five-second worker readiness allowance and the existing thirteen-second response watchdog. The ten-second search timer starts inside the child after startup. Allow 22 seconds for the browser request. Only the solver can declare timeout or exhaustion. Startup and watchdog failures are service errors.
- Allow ten admitted solves per client IP in a rolling minute. Expire idle entries, bound the map and reject excess load without evicting active limits. Use the direct connection address, ignoring arbitrary forwarding headers. Local proxy traffic may share a bucket. Trusted production proxy handling remains a deployment check. Restart clears counters. Rate limiting is a prototype safeguard.
- Keep roll data in memory only. Use POST bodies, no-store responses, no body or validation payload logs, no browser persistence and no analytics. Clear restored form state on reload or page history restoration. No OpenAI key or external request is required.

## Acceptance and verification

1. **Entry and confirmation** — Type or paste cdehkllnorst. Verify uppercase, both Ls and zero requests until Solve. Test eleven entries, a thirteen-letter paste, punctuation, Unicode lookalikes, a multi-letter tile, backspace and correction. Send invalid payloads directly and confirm no worker runs.
2. **Real integration** — Start without provider credentials. Solve the reference roll through the UI and compare every occupied cell and word to the response. Accept any independently validated complete solution. Use twelve Zs for real dictionary-qualified exhaustion. Rerun Sprint 1 tests and CLI smoke check.
3. **Display** — Use controlled fixtures for the [photographed 4×7 board](sprint-1.md#acceptance-and-evidence), a 12-wide word, a tall board and repeated words. Inspect at 320 and 390 CSS pixels and desktop width. Check all tiles remain visible without horizontal scrolling, reading order, keyboard navigation and status announcements. Record emulation separately from physical-device checks.
4. **Recovery** — Inject timeout, worker death, watchdog expiry, malformed response and connection loss with test doubles only. Verify distinct messages and preserved letters. Double-activate Solve, reset or edit during a delayed response, then complete a new request. No stale result or leaked slot. Confirm concurrent requests get busy, the eleventh admitted attempt is limited and recovery occurs after expiry.
5. **Delivery** — Check compiled production frontend, type checking, lint, targeted UI and API tests and browser smoke under root and a simulated prefix. Inspect network, logs, reload and browser storage for privacy. Record commands, failures, unavailable checks and owner acceptance separately.

Wrap up with reviewed local commits and updated plan and handoff. Publication class is a manual-entry application release candidate. Propose version and exact actions separately after verification. No publication, deployment or Sprint 3 implementation follows from design approval.
