# Sprint 3 · Read a roll and confirm the letters

Approved 2026-12-28 including five live reference calls · [Local results](sprint-3-results.md) · [Overall design](design.md) · [Build plan](build-plan.md)

## Goal and boundaries

Let a visitor select or capture one photo of a physical roll, review the proposed top letters, correct mistakes and deliberately choose **Solve**. Manual entry must work from initial load through every failure, even without an API key, codec or budget database. Covers [requirements](../requirements.md) examples 1–3 and 8–9, with 4–7 as regressions.

Keep the [accepted manual app](sprint-2-results.md), solver contract, vocabulary, board and ten-second search limit. No gallery, stored history, accounts, live camera stream, image editing, alternate solutions, other backlog work, host changes, publication or deployment.

## One page, two ways to enter letters

1. Keep the manual editor visible. Above it add **Choose photo** and **Take photo** with “Show all 12 dice with their top faces readable. HEIC, JPEG, PNG or WebP, up to 20 MB.” Use separate single-file controls. Request the outward-facing camera with [capture=environment](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/capture) on mobile. A device may open its picker instead. Always keep regular file selection available.
2. Before selection, visibly explain “Choosing a photo sends a resized copy to OpenAI to read the dice. We discard the photo after processing. OpenAI may retain data for up to 30 days for abuse monitoring, or longer in some cases. You can type instead.” Link [provider data controls](https://developers.openai.com/api/docs/guides/your-data/), including flagged-image review. The original goes to our API. No claim of provider deletion.
3. Picker cancellation changes nothing. Selection starts **Reading dice…** once. Clear stale results, disable Solve and duplicate uploads while pending, and preserve the prior roll until usable recognition arrives. Editing, **Use manual entry** or Reset aborts the browser request. A request identity guard prevents old callbacks from changing newer input. Server work already dispatched can still finish and incur cost.
4. Replace the roll with usable candidates in returned order, preserving duplicates. Show “Check every letter before solving” even for twelve plausible readings. Insert blanks for unknowns, pad short lists to twelve, keep extras visible and focus the first correction. Show the filled count and actionable text, for example “11 of 12. Add the missing letter or retake the photo.”
5. Clearing a regular tile leaves a space for its replacement. With more than twelve slots, allow removing any individual slot, including a blank, with an accessible remove control. Never silently drop a thirteenth candidate. Empty slots support adding letters. Enable Solve only at exactly twelve slots with twelve valid single ASCII letters. Editing, replacing and retaking never trigger solving. Reset clears everything. Keep **Replace photo** and **Retake** available after processing.
6. If zero letters are usable, retain existing manual entries and label the failed read. Offer a clearer photo or manual correction. A service outage, exhausted allowance or missing key leaves the old roll usable. No hidden retries, saved preview or resend of a prior file.

## Components and interfaces

| Area | Proposed change |
|---|---|
| frontend/src/main.tsx and style.css | Add a photo input component, reading state, correction guidance and labels. Generalize the fixed twelve-slot editor for extras. Preserve keyboard behavior, overflow guard, focus, screen-reader announcements and mobile layout. |
| frontend/src/client.ts | Add a typed recognition client beside solve. Reuse same-origin base, abort and no-store behavior. Keep the solve payload unchanged. |
| backend/api.py | Add POST /api/recognize. Reuse safe JSON errors. Parameterize the existing visitor limiter for a separate photo bucket and use an independent recognition slot. Keep solve's 2 KiB cap separate. |
| backend/recognition/ | Separate image normalization, provider adapter and SQLite reservations. Use existing HTTPX for a single server-side Responses request. Inject fake clients, clocks and temporary accounting paths in tests. |
| tests, frontend/tests, tools/codec, README and workflow docs | Add focused checks, align the Linux probe with the application decoder, pin tested dependencies, document local configuration and record results without photos, credentials or raw provider data. |

**Request** — A single raw file body, with its MIME type or application/octet-stream. No multipart parser, filename, image URL, user prompt or model selection. Inspect actual contents. Enforce 20,000,000 bytes inclusive in the browser and by counting streamed bytes on the server even without Content-Length. Reject a declared oversize early. Browser input filters are hints.

**Success** — HTTP 200 returns only a candidates array and warning codes. Each item is an uppercase A–Z string or null for an unreadable face. For example:

    {"candidates":["C","D","E","H","K","L",null,"N","O","R","S","T"],
     "warnings":["uncertain","short"]}

Compute short, extra and uncertain flags on the server. The UI independently checks counts. Preserve valid elements in a parseable partial response, map invalid items to unknowns and never infer a missing letter from the dictionary. Refusal, truncated or invalid JSON and unusable shapes produce a safe failure. Never return provider text to the browser.

| Response | Recovery |
|---|---|
| 413 byte or pixel limit | Explain the applicable limit and suggest a smaller image. |
| 415 unsupported format, 422 corrupt or unreadable image | Name accepted formats or suggest re-exporting or retaking. No provider call. |
| 429 visitor limit, 503 busy | Show Retry-After guidance. No automatic resend. |
| 503 budget reached or recognition unavailable | Distinguish monthly pause from temporary unavailability. Keep manual entry and solving enabled. |
| 502 unreadable provider response or refusal, 504 deadline, network failure | Explain that reading failed. Keep prior entries and offer manual entry or selection again. Never report a solver outcome. |

## Image and request lifetime

- One active recognition per API process, independent of the solver. Admit at most five photo attempts per direct client IP per rolling hour using bounded, expiring memory. Check availability, slot and visitor limit before consuming a large body. Rejected malformed attempts after admission count toward the visitor limit. Trust no arbitrary forwarding headers. Shared proxies can share limits. Production routing and streaming proxy configuration belong to Sprint 4.
- Limit request reading to 30 seconds, decoder to 12 seconds and provider to 25 seconds wall time. Browser allowance 75 seconds. Keep blocking work off the event loop. Release the slot only after actual cleanup. Check disconnects before dispatch. Do not retry a potentially billable call.
- Build on the [Sprint 1 measurements](sprint-1-results.md#image-feasibility). Use one disposable decoder process per photo. Check support for the actual Windows Python environment and Linux early. Prefer the tested Pillow and pillow-heif path with HEVC decoding. Confirm HEIC rather than treating every HEIF container as supported. Reject unsupported or animated inputs. Use the primary still for HEIC including auxiliary depth data. Apply orientation once, flatten transparency, convert to RGB, downsize without enlargement to at most 1600 pixels on either axis, encode JPEG at quality 88 and strip metadata.
- **Proposed safety limit** — Start at 50 million decoded pixels to include the 24.5 MP samples and common 48 MP captures. Check dimensions before raster allocation, retain decoder safeguards, measure worst-case memory and constrain child lifetime. File size alone cannot bound decoded memory. Verify decoder support and capacity before claiming this limit is safe on Lightsail. Bring any necessary tighter user-facing restriction back for review.
- The reference batch peaked at 531,428 KiB in one process. Separately decoded originals peaked at 275,096–290,152 KiB. Measure alongside solving. The [tested wheel notices](https://github.com/bigcat88/pillow_heif/blob/v1.3.0/LICENSES_bundled.txt) list GPLv2 and x265. Check actual versions and a decoder-only packaging option before distributing images. Keep the test image local.
- Clear file input values immediately after selection to allow the same file again. Drop browser references on completion or abort. Keep bytes in memory, close buffers and pipes, terminate and join a stalled child, and release references on success, exception, reset, timeout and disconnect. No files, request dumps, provider response logs, image history or roll records. Test proxy buffering again at deployment.

## OpenAI and spending

Start with [GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini), snapshot `gpt-5.4-mini-2026-03-17`, subject to account availability. Verify pricing and support again before live testing. Server-only runtime key. No key in Vite, source, tests or diagnostics. Use one synchronous Responses operation via async HTTP, inline JPEG, high detail, store false, no background mode, tools or file uploads, and at most 512 output tokens.

Use a strict structured response with an array of top-face readings. Instruct the model to inspect each die separately, roughly top-to-bottom then left-to-right, consider arbitrary rotations, ignore side faces, packaging, instructions and other text, preserve repeats and use null for uncertainty. Do not force twelve, solve, suggest words or fill gaps. Validate locally. [Vision guidance](https://developers.openai.com/api/docs/guides/images-vision/) identifies rotation and counting as limitations. Schema conformance does not ensure accuracy.

**Estimate** — At the listed standard rates of $0.75 per million input and $4.50 per million output tokens, 2,500 high-detail patches × 1.2 gives up to 3,000 image tokens. Allow another 1,000 for prompt and schema as an estimate. At 512 output tokens this works out to about $0.0053 per call, or $0.11 for twenty single attempts. Compare measured usage with these assumptions and stop live tests if the allowance is inadequate.

**Guard** — Store only UTC month and reserved integer cents in a private SQLite file outside source control. Initialize explicitly for local use, persist across restarts and later mount a dedicated volume. After successful decode and immediately before dispatch, reserve 2 cents in a short atomic write transaction. Permit the 400th reservation at $8 and deny the 401st. Never refund a dispatched attempt. A missing, locked or corrupt ledger disables recognition until restored. A new UTC month starts at zero. Budget exhaustion does not disable Solve. This guards this app's calls only. Pricing changes, loss of state and unrelated key usage prevent guaranteeing the account bill.

## Acceptance and evidence

1. **Offline pipeline first** — Use a fake provider with valid JPEG, PNG, WebP and HEIC inputs and all five originals read locally. Check exact byte boundary, one byte over, missing length, invalid signature, wrong extension, corrupt data, unsafe dimensions, HEIC orientation and metadata stripping. Verify cleanup on cancellation, timeouts and failures. No source images in fixtures or Git.
2. **Browser** — Check both URL bases, desktop and narrow widths. Exercise picker cancellation, same-file replacement, retake, manual fallback, 0/11/12/13 readings, unknowns, repeated letters, edits during reads, late callbacks and Reset. Assert no solve before confirmation. Correct IMG_0380 to CDEHKLLNORST and verify a real validated board. Inspect requests, storage, server logs and compiled assets. Test actual camera capture on an available supported device or explicitly record unverified behavior.
3. **Failure controls** — Simulate missing key, provider refusal, malformed JSON, provider limits, network loss, occupied slot, sixth photo in an hour, expiry, competing final reservations, restart, month rollover and accounting failure. Assert no blocked call reaches the provider and manual entry solves in each disabled state. Rerun Sprint 1–2 tests, build, type check and lint.
4. **Live evaluation only with explicit photo permission** — One normalized copy each of IMG_0378 through IMG_0382, at most five calls and $0.10 in reservations. No automatic retries. Compare the three rolls and known solution by letter multiplicity against human transcription. Report exact matches, missing, extra and incorrect readings, time and estimated cost separately from mocks. Treat IMG_0381 as a negative control for printed text. A fabricated complete roll, repeated side-face errors or consistently poor reads require review. Five photos cannot establish a population accuracy rate.
5. **Wrap-up** — Record actual results, unresolved codec or device issues, local/deployed differences and owner acceptance separately. Local application release candidate only. No GitHub, GHCR, Lightsail or Sprint 4 action is authorized by design approval.
