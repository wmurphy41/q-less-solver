# Sprint 4 · Local delivery results · 2026-12-28

Owner approved [design 7720362](sprint-4.md). Implementation 1ebe48c on main. [Reproduction and recovery](../deploy/README.md). Local verification complete for Linux ARM64. Read-only target inspection complete. Representative native test passed. Owner acceptance and publication pending. Nothing published or deployed in this sprint.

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

## Historical pre-migration Lightsail preflight · 2026-12-28

- Confirmed the owner-supplied domain using strict SSH verification against an existing trusted key. The hostname matched the supplied private address. Dynamic public IPs should not be embedded in deployment files. No server or SSH configuration changed.
- Linux x86-64, two logical CPUs, 412 MiB usable RAM, 158–168 MiB available across two snapshots and about 235 MiB swap already used. Root disk had 7.2 GiB free. The ARM64 test API peak alone exceeded this host’s total RAM. The sample is not an x86 benchmark. Do not rely on swap or a container limit to supply missing physical memory.
- Docker 29.10.2 and Compose 5.8.1. Existing Flashcards and Sudoku stacks have separate Compose directories and loopback ports matching the saved pattern. Proposed ports 8002 and 8083 were free at inspection. GHCR configuration was present, pull authorization untested. The new app directory and forwarded peer remain unverified.
- Existing nginx serves both path prefixes over port 80. Public HTTP returned 200, HTTPS timed out and there was no 443 listener. Hold public delivery. Recommend evaluating 2 GiB RAM and a valid, renewable certificate for the domain with the owner. Recheck memory under representative load, DNS, inbound HTTPS, neighboring routes and proxy trust before deployment. No resize, DNS, certificate, firewall or nginx change authorized.
- Both images also built locally for linux/amd64 under emulation. The API solved CDEHKLLNORST and web nginx passed its configuration test. No native performance or full x86-64 regression claim.

## Replacement preflight · 2026-12-28 Eastern

[Infrastructure handoff](../../Personal-Web-Infrastructure/docs/workflow/current-work.md) · [Inventory and strict access](../../Personal-Web-Infrastructure/docs/server-inventory.md) · [Review and bounded test](sprint-4-publication.md). Infrastructure links are local sibling-repository references.

- DNS matched the documented static address. The full ED25519 fingerprint matched the replacement using temporary pinned trust and the regional identity. No persistent SSH change. Two x86-64 logical CPUs, 1,905 MiB total, 1,276–1,289 MiB available, zero of 2,047 MiB swap used, 46 GiB free on root. Docker 29.10.2 and Compose 5.8.1. These are idle snapshots. See the subsequent native measurements below.
- TLS 1.3 verified with hostname and chain, certificate expires March 28, 2027 UTC. HTTP redirected with 308. Active renewal timer, matching HTTPS site hash and both application proxy routes present. Root, both apps, JS/CSS, both health routes and nine decks passed external GET checks. Known unhealthy Flashcards frontend probe unchanged. Sudoku solving was recorded during migration and was not repeated here. No OCR or live photo call.
- Q-less returned 404. Ports 8002/8083 free at inspection. Proposed directory, snippet, test directory, project network and volume absent. Host registry entry present. Pull rights, actual trusted Docker peer and visitor separation on the host remain open. This preflight was read-only.

## Local Linux AMD64 candidates under ARM64 emulation

The runtime diff since 1ebe48c was empty. The existing AMD64 images passed 14 no-key Chrome checks in a separate local Compose project. Confirmed both decoder versions, no x265 encoder, matching source hashes and no API key. All new photo checks used the offline adapter. Local production-style test stacks stopped. The real development ledger was inspected read-only and remains intact. Reconcile it before enabling a production key.

**One-CPU combined checks failed.** A 50 MP decode and difficult solve returned 503 unavailable around 12.07 and 5.26 seconds respectively, consistent with the configured decoder and worker startup deadlines. A following known solve passed. No cgroup OOM or limit events. The five-photo Chrome check failed on the concurrent solve at 0380. Sequential replay through the API returned 200 for 0379, 0381 and 0382, and 503 around twelve seconds for 0378 and 0380. Earlier ARM64 success still stands. Emulation overhead is plausible but unproven.

The staged isolated synthetic check passed on one emulated CPU, including both image types, a validated solve, exhaustion and recovery. A diagnostic run on two emulated CPUs passed the combined probe including a normal difficult-roll search timeout. Production remains limited to one CPU. No deadline changes. The native run below used the original one-CPU limit. The synthetic fixtures do not replace full photo or physical phone acceptance.

## Native verification · 2026-12-28 around 21:00 Eastern

Owner approved the [bounded test](sprint-4-publication.md) at 5c14869 only. The first read-only inventory stopped before transfer because Redis lacks a health field. Handling that optional field allowed preflight to finish. Strict fingerprint verification and all five file hashes matched. The one authorized window used the exact AMD64 configs from the local archive, network-disabled containers, one API CPU, 768 MiB API and 64 MiB web limits, temporary in-memory ledger and offline provider. Startup health, nginx syntax and both prefixed assets passed.

| Workload | Native result |
|---|---|
| Isolated | Known roll solved in 0.59 s. Twelve Zs exhausted in 0.46 s. Synthetic HEIC and PNG reads took 0.53 and 1.64 s. Recovery solve took 0.48 s. |
| 12 MP HEIC plus known solve | Read in 1.56 s and solved in 1.46 s. |
| 50 MP PNG plus AEILRSTXXXXX | Read in 4.70 s. Normal search timeout in 11.30 s end to end including worker startup. No false exhaustion. Next known roll solved in 0.71 s. |

- All calls returned HTTP 200. Minimum sampled available memory 754 MiB against the 400 MiB floor. Peak API 563,851,264 bytes (537.7 MiB) and web 7,753,728 bytes (7.4 MiB). Peak sampled host CPU busy 75%. One burst of 15 pages swapped out, zero pages in, no sustained swapping, OOM or restarts.
- All 52 HTTPS GETs across both neighboring apps and their health endpoints returned 200 (three baseline rounds, seven during, three after). Maximum observed round-trip per request during the window was 38 ms. Known Flashcards frontend probe unchanged.
- About 40 seconds from first upload through checks and cleanup. Removed both test containers, both newly loaded image tags, five temporary files and test directory. Image inventory, existing container IDs, health and restart counts matched baseline. Available memory recovered to 1,259 MiB. No public port, nginx change, real key, paid read, user image, production volume or deployment.
- The approved representative workload passed on this host with the original limits. Keep those limits. This is a short sample with synthetic fixtures. No native test of the five private originals, provider latency, public Q-less proxy, camera or sustained traffic.

## Outstanding

Owner acceptance, authenticated package availability, remaining integration checks and all publication actions are pending. See the [publication review](sprint-4-publication.md). Verify proxy peer, visitor separation and protected accounting before enabling photos. Physical phone and browser acceptance remain open. No Sprint 4 release, push, deployment or paid tests.
