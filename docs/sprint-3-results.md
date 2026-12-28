# Sprint 3 results · 2026-12-28

Implementation 699e4f7 on main. [Approved scope](sprint-3.md) · [Reproduction](../README.md). Local implementation and verification complete. Owner accepted Sprint 3 on 2026-12-28. No release or deployment.

## Live evaluation

Owner authorized one resized copy per reference and $0.10 maximum reservations. Five calls completed, no retries. No further live evaluation authorized. Each input was a 1200 × 1600 JPEG checked for orientation, size and absent EXIF/ICC before dispatch. Used the application route and actual provider via local ASGI, independent of browser fixtures. Timing includes reading, decoding and provider time. Compared multisets to the three manual transcriptions and known board. Only aggregate measurements retained.

| Image | Returned | Matched | Missing | Extra | Seconds | Output tokens |
|---|---:|---:|---:|---:|---:|---:|
| 0378 roll | 12 | 12 | 0 | 0 | 3.49 | 36 |
| 0379 roll | 11 | 11 | 1 | 0 | 3.46 | 34 |
| 0380 roll | 13 | 12 | 0 | 1 | 5.45 | 44 |
| 0381 printed rules and partial dice | 7 | — | — | — | 3.49 | 26 |
| 0382 known solution | 11 | 11 | 1 | 0 | 3.49 | 34 |

**Only one of four complete images was exact.** Across those four, 46 of 48 expected letters matched, with two omissions and one extra. All three errors changed the count, which blocks Solve until correction. The rules photo produced a partial result. These counts cannot distinguish a side-face error from a duplicate or prove all printed text was ignored. No claim of general accuracy. Keep explicit review even at twelve. Further model comparisons require separate approval and new evidence.

Each response reported 2,477 input tokens. Totals were 12,385 input and 174 output tokens. Using [GPT-5.4 mini standard rates](https://developers.openai.com/api/docs/models/gpt-5.4-mini) of $0.75 and $4.50 per million respectively gives $0.010072 estimated usage for the five calls. This is not a billing statement. Verified the local SQLite aggregate held 10 reserved cents for December 2026. The deliberately conservative guard disables recognition after 400 reservations in a UTC month. Other key use, price changes and lost state remain outside its control.

## Offline verification

- Windows ARM64, Python 3.13.7, Node 24. TypeScript, Vite production builds, ESLint and Python dependency consistency passed. 26 Python tests passed, including solver regressions and the CLI smoke check run separately. Checked JPEG, PNG, WebP, orientation, metadata, corrupt inputs, exact 20 MB and one byte over including a streamed upload. Verified rejected inputs do not reach the provider, slot cleanup on cancellation, safe timeout and refusal handling, visitor expiry, racing reservations at the cap, persistence across database reopen, rollover and manual solving with missing key, missing or damaged ledger and exhausted budget.
- 14 Chrome checks passed at root and again at /q-less-solver/ with live recognition disabled. Checked manual flow, photo chooser and capture control, replacements, 0/11/12/13 readings, nulls, repeated letters, removal, correction, explicit real Solve, oversize rejection before upload, simulated deadlines, errors, late reads, cancellation, reset and responsive layouts. Inspected desktop and narrow screenshots. Browser storage and input values cleared. No provider credential or API endpoint found in compiled assets. No image body or provider response appeared in observed service logs.
- One separate browser integration test passed with all five external HEIC originals, real local proxy and decoder and a fixed fake response. A real solve succeeded during decoding. Each HEIC also passed the offline API checks. No originals, generated photos or populated ledger in Git. The local preview served the updated UI and manual solve. No extra provider calls for preview verification.
- Linux ARM64, Python 3.11.14, one CPU, 768 MiB read-only offline container. Used the existing test image with the updated probe and decoder mounted read-only. Both Windows and Linux reported libheif 1.21.2 and libde265 1.0.16. Five originals decoded in 1.24–1.59 s each. Peak child RSS across those runs was 273,380 KiB. Truncated input rejected. A synthetic 10,000 × 5,000 RGBA PNG decoded in 1.20 s and reached 443,320 KiB. These are individual child measurements, not a combined host sizing guarantee.

## Open checks

Physical camera capture, mobile Safari, assistive technology and Lightsail memory under combined load remain unverified. Confirm trusted proxy configuration, upload streaming, timeouts, body sizes, persistent ledger and host capacity in Sprint 4. The tested [binary wheel notices](https://github.com/bigcat88/pillow_heif/blob/v1.3.0/LICENSES_bundled.txt) include x265 and label the wheel GPLv2. Evaluate the [decoder-only pi-heif variant](https://pypi.org/project/pi-heif/) and verify the chosen binary's actual licenses, notices and redistribution obligations before distributing an image. No codec change made here.
