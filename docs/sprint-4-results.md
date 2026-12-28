# Sprint 4 · Local delivery results · 2026-12-28

Owner approved [design 7720362](sprint-4.md). Implementation 1ebe48c on main. [Reproduction and recovery](../deploy/README.md). Local verification complete for Linux ARM64. Read-only target inspection complete. Deployment blocked and owner acceptance pending. Nothing published or deployed in this sprint.

## Package

- Docker Desktop Linux ARM64, Compose 5.8.1. Built qless-api:s4 (local ID 02de9896cc5f) and qless-web:s4 (f5041508d692) with pinned base digests. These are local identifiers, not GHCR digests. Static web, one non-root read-only API process, separate writable /data volume, no credentials. Checked production Compose syntax. Exercised both images with a local proxy using the proposed locations and internal service addresses. Host loopback forwarding remains to be verified.
- Switched to pi-heif 1.3.0. Linux wheel inspection showed libheif 1.21.2 and libde265 1.0.16 without x265. The upstream notice links older versions. Matched runtime versions to the [build recipe](https://github.com/bigcat88/pillow_heif/blob/v1.3.0/libheif/build_libs.py), retained the original notice and added [corrected source details](../backend/HEIC-NOTICE.md). Shipped matching archives including build scripts inside the local image and checked all three hashes and non-root readability. Kept replaceable shared libraries and full license texts for the [LGPLv3 combined work](https://spdx.org/licenses/LGPL-3.0-only.html) and [GPLv3 source distribution](https://spdx.org/licenses/GPL-3.0-only.html) provisions. Recheck actual target wheel before distribution. This packaging review gives no patent or legal clearance.
- Inspected build inputs, API tree, image history, web assets and service logs. Dictionary notices present. No keys, user images or populated ledger included. No provider endpoint in the browser bundle. Test provider mounted only during offline checks. No billable calls.

## Checks against the baseline

| Examples | Observed locally |
|---|---|
| 2–7 | Dependency check, 27 Python tests, lint and both Vite builds passed. 14 Chrome checks passed at root, 14 at the prefix and 14 through the no-key Compose stack. Includes manual solve, validation, exact board and words, responsive widths, error, timeout and exhaustion handling. Some responses use fixtures. Health returns 503 on missing data in tests. The proxy hides health, returns 404 for missing assets and preserves the port via a relative redirect. |
| 1–3, 8 | One additional Chrome test passed with all five original HEICs through Compose, real decoding and fixed fake readings. Network-disabled read-only probe verified 1200 × 1600 metadata-stripped JPEGs in 1.27–1.68 s each and rejected truncation. JPEG, PNG, WebP, fixed and chunked 20,000,000-byte bodies passed. One extra byte returned JSON 413. Broken JPEG returned 422. During a 9 MB interrupted upload the proxy cache had no files. A subsequent photo succeeded. Missing key returned 503 while solving worked. |
| 3, 6, 9 | Second concurrent requests returned busy. Sixth photo and eleventh solve returned 429 with Retry-After despite spoofed addresses. A separate container through the same proxy could still solve. A separate test volume initialized to 798 cents admitted one read, then blocked reads before and after force-recreation at 800 cents with manual solving available. Unit tests cover accounting faults and provider failures. |

With one API CPU and 768 MiB, a synthetic 50 MP RGBA PNG reached the fake provider in 2.70 s during AEILRSTXXXXX. The real search returned timeout after 10.44 s end to end. Peak API cgroup memory was 542,257,152 bytes (517 MiB) and web 8,052,736 bytes (7.7 MiB). No API memory limit events or kills. These are sample peaks. Production CPU, upload timing, HEIC worst case and memory competition with other apps remain unknown.

## Lightsail preflight · 2026-12-28

- Confirmed the owner-supplied domain using strict SSH verification against an existing trusted key. The hostname matched the supplied private address. Dynamic public IPs should not be embedded in deployment files. No server or SSH configuration changed.
- Linux x86-64, two logical CPUs, 412 MiB usable RAM, 158–168 MiB available across two snapshots and about 235 MiB swap already used. Root disk had 7.2 GiB free. The ARM64 test API peak alone exceeded this host’s total RAM. The sample is not an x86 benchmark. Do not rely on swap or a container limit to supply missing physical memory.
- Docker 29.10.2 and Compose 5.8.1. Existing Flashcards and Sudoku stacks have separate Compose directories and loopback ports matching the saved pattern. Proposed ports 8002 and 8083 were free at inspection. GHCR configuration was present, pull authorization untested. The new app directory and forwarded peer remain unverified.
- Existing nginx serves both path prefixes over port 80. Public HTTP returned 200, HTTPS timed out and there was no 443 listener. Hold public delivery. Recommend evaluating 2 GiB RAM and a valid, renewable certificate for the domain with the owner. Recheck memory under representative load, DNS, inbound HTTPS, neighboring routes and proxy trust before deployment. No resize, DNS, certificate, firewall or nginx change authorized.
- Both images also built locally for linux/amd64 under emulation. The API solved CDEHKLLNORST and web nginx passed its configuration test. No native performance or full x86-64 regression claim.

## Outstanding

- Resolve capacity and HTTPS first. Repeat the full delivery suite on the chosen target architecture. Verify device camera, mobile Safari, neighboring routes and actual running digests only when possible. Existing Sprint 3 accuracy limitations remain. No new live provider evaluation authorized.
- Proposed v1.0.0. GitHub main verified at 17b637d. No tracked workflows, active local Git hooks or public GitHub Actions workflows found. External integrations remain unknown. Recheck before publication. Source action would be a fast-forward of main only. Proposed image names are ghcr.io/wmurphy41/q-less-solver-api:v1.0.0 and ghcr.io/wmurphy41/q-less-solver-web:v1.0.0. Hold image publication and deployment until host blockers are resolved and exact actions approved separately.
