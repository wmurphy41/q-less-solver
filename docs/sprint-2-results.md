# Sprint 2 results · 2026-12-28

[Approved scope](sprint-2.md) · [Run and test commands](../README.md) · Implementation e65239b on main. Local verification passed. Owner acceptance pending.

## Delivered

- Manual entry with twelve editable tiles, lowercase normalization, contiguous paste, count, explicit Solve and Reset. Each edit invalidates old results. A thirteenth keystroke is rejected without replacing tile twelve. The solution uses the Python coordinates, dimensions and word order, including repeats and gaps.
- Same-origin React and FastAPI integration. A fresh solver child serves each admitted request. One slot covers startup through cleanup. The existing solver and dictionary are unchanged. Ten seconds of search, five seconds of startup allowance, thirteen seconds of worker watchdog and a 22-second browser deadline have distinct roles. Only the solver reports exhaustion or timeout.
- Strict JSON and a 2 KiB streamed body limit. Limit of ten admitted solves per rolling minute per direct IP, bounded to 1,024 entries. No response caching, saved history, user accounts, photos, OpenAI calls or keys. See [design](sprint-2.md) for error behavior.

## Evidence

Windows ARM64, Python 3.13.7, Node 24.22.1 and npm 12.2.1. Ran the [documented checks](../README.md#verify-locally). Python package consistency, TypeScript, Vite production build, ESLint and Git whitespace checks passed. npm warned that the esbuild install script was blocked. The installed native binary built both targets successfully.

| Check | Observed result |
|---|---|
| Python unittest discovery | 17 passed, including all 12 Sprint 1 tests. Real worker solution and twelve-Z exhaustion, rejected media and malformed or oversized requests, mocked deadline and worker faults, overlapping requests during cleanup, expiry, capacity and spoofed forwarding header. CLI smoke also passed. |
| Chrome via Playwright | 8 passed at root and the same 8 passed under /q-less-solver/ against separately compiled builds. Tests use isolated local servers. Real solve took about 696 and 718 ms respectively from keyboard activation through response parsing, including process startup. Each search took 27 ms. These are individual local observations. |
| Board and entry | CDEHKLLNORST returned CHORTLED, SON and ELK. Compared all twelve DOM cells and ordered words to the API. Exercised tab and Enter, corrections, backspace, invalid tiles and paste, double activation, reset and edit while pending. Controlled fixtures covered the photographed board, a twelve-wide word, a tall word and repeated words at 320, 390 and 1200 CSS pixels. Verified square cells, no horizontal overflow, accessible word positions and inspected screenshots. |
| Failure and privacy | Verified qualified exhaustion, timeout, busy, rate limit, failed service, corrupt result, network loss, browser abort and retry. Confirmed no request on entry, one same-origin POST on Solve, no-store response, empty browser storage and cookies, cleared reload and no roll contents in observed server logs. |

## Limits and acceptance

The responsive checks used Chrome viewport sizes. Physical phone keyboards, Safari, screen-reader speech, production reverse proxy and live capacity remain unverified. Local proxy clients share a rate bucket. A cancelled browser request can leave a solve running briefly. The local preview uses the compiled root build. No deployment, release, tag, push or image publication.

For owner review, try the reference roll, edit one letter, then reset and enter twelve Zs. Expect an exact board and word list, clearing on edit, then dictionary-qualified exhaustion. Record acceptance or requested corrections before publication preparation.
