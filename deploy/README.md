# Q-less Solver delivery

[Approved design](../docs/sprint-4.md) · [Local results](../docs/sprint-4-results.md) · [Decoder notice](../backend/HEIC-NOTICE.md)

## Reproduce locally without OpenAI

Run from the repository root with Docker Desktop Linux containers, recent Compose supporting raw env files and !reset, and the [development prerequisites](../README.md). Verify port 18164 and subnet 172.29.184.0/24 are unused. Local overrides remove the API env file and both service ports. The temporary nginx edge exposes only loopback and substitutes Compose upstream names in the host locations. Use a separate PowerShell session.

~~~powershell
$local = @('compose','-p','qless-s4','-f','deploy/compose.yaml','-f','deploy/local.yaml')
$offline = $local + @('-f','deploy/offline.yaml')
docker @local build
docker @local up -d --wait
$env:VITE_BASE_PATH='/q-less-solver/'
$env:QLESS_LOCAL_COMPOSE='1'
npm.cmd --prefix frontend test
~~~

Open http://127.0.0.1:18164/q-less-solver/ for manual entry. Photo processing should be unavailable. For successful offline reads, use the isolated override below. It mounts only the test provider adapter and returns the same twelve letters for every valid photo. Never install the override on a server.

~~~powershell
# Only for a brand new test volume. Skip if already initialized.
docker @local run --rm --no-deps api python -m backend.recognition.budget init
docker @offline up -d --wait --force-recreate
.\.venv\Scripts\python.exe tools/check_delivery.py
docker @offline exec -T api cat /sys/fs/cgroup/memory.peak /sys/fs/cgroup/memory.events
docker @offline restart api
# Wait for API readiness before submitting five more reads.
docker @offline up -d --wait
$env:QLESS_SAMPLE_DIR="$HOME/OneDrive/ChatGPT/Vibe Coding/q-less-solver"
npm.cmd --prefix frontend test
docker @offline down
~~~

Restart clears the test visitor windows. Each successful fixture reserves two simulated cents. The volume survives shutdown. Use another unique local project name when a fresh test budget is necessary. Avoid simultaneous copies using the same port or subnet.

## Preflight before preparing a deployment

1. Confirm the SSH destination with the owner. Inspect architecture, available memory during normal use, disk, CPU, Docker and Compose support, nginx server block, active routes, TLS termination, additional proxies, free ports, intended project directory and GHCR pull access read-only. Avoid printing environment files, credentials or full container inspection output. Record sanitized facts. Do not infer the live state from the saved configuration.
2. Verify the host can sustain one API CPU, 768 MiB API and 64 MiB web limits alongside existing workloads. Check startup, memory events and latency on target architecture. Stop if capacity is unclear. Keep public photo traffic off HTTP. Resolve missing TLS and any additional trusted proxy hop before enabling the route.
3. Build on the target platform using the approved commit. Verify the exact web and API images with the local procedure. Retain [decoder sources and terms](../backend/HEIC-NOTICE.md), dictionary copyright and dependency notices. Check version and price assumptions for the provider before enabling paid use. Present commits, triggers, test evidence, version, exact target names, proposed visibility and recovery. Obtain separate explicit approval for source, images and host changes.
4. After image approval, push only the verified pair under unused version tags. Record registry digests and verify platform, pull and health before deployment. If one push fails, record the partial result and hold the rollout.

## Manual rollout only after approval

- Prepare the approved host directory with only compose.yaml and protected host configuration. Use a stable project name `qless` so the same volume is selected every time. Set `QLESS_API_IMAGE` and `QLESS_WEB_IMAGE` to the approved GHCR references pinned with @sha256 digests. The s4 defaults are local tags only. Set `QLESS_PROXY_IP` to the single verified host proxy peer as seen by Uvicorn across Docker port forwarding. Never use a wildcard. Use restricted host-only `api.env` (mode 600) containing only OPENAI_API_KEY when enabling photos. No key is needed for manual mode. Do not render populated Compose configuration to logs.
- Back up previous settings, nginx configuration, image references and any consistent ledger. Check existing app routes. Verify the loopback mappings 8002 and 8083 or update both mappings and [locations.conf](locations.conf) together as approved. Run `docker compose config --quiet` and `docker compose pull` in that directory.
- Only for a first installation with no existing reservations, initialize using `docker compose run --rm --no-deps api python -m backend.recognition.budget init`. Preserve the same /data volume and UID 10001. Reconcile any same-month use of the same budget before enabling recognition. Missing or damaged state on an existing deployment requires recovery, never a fresh allowance.
- Run `docker compose up -d --wait`. Check `docker compose ps`, running digests, web root and internal /api/health on their loopback ports. Confirm a real manual solve. Verify the forwarded peer and visitor separation again after recreation. No raw public Docker ports.
- Install only the reviewed locations in the intended HTTPS server block. Test `nginx -t` before reload. Check redirect, assets, hidden health, manual known roll, errors, phone and desktop rendering, reset and neighboring routes. Inspect minimal logs and memory events. Confirm camera fallback on a physical device when available. A real photo test requires prior approval of input and spend. Record exact paths, revisions, digests, date and limitations in the handoff.

## Recovery

If config validation fails, restore the saved configuration without reloading the failed candidate. For first-install failure remove the new route by restoring the previous configuration, validate and reload, then stop only this project. For upgrades restore prior digest references only after confirming ledger compatibility. Preserve the latest reservations even when rolling back. Disable recognition if accounting is uncertain. Never remove volumes during recovery. Recheck adjacent apps, active routes and actual running versions, and report any partial state.
