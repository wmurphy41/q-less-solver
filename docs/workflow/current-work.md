# Current work · 2026-12-28

**Sprint 3 implemented and verified locally. Owner acceptance pending.** [Results](../sprint-3-results.md) · [Plan](../build-plan.md) · [Run and verify](../../README.md)

- Owner approved design 1e8dff3 and five live reference calls. Implementation 699e4f7 on main. This checkpoint records wrap-up. Inspect actual status and commits on resume. Sprint 2 source was last verified at public GitHub main 76534f3. Sprint 3 is local only. No release, tag, GHCR image or Lightsail deployment.
- Photo selection, camera hint, correction and retake UI, disposable decoder, server-only Responses client, rate limits and SQLite budget guard implemented. Manual solver unchanged. 26 Python tests, 14 Chrome checks at each base path and one additional offline browser test with all five original HEICs passed.
- Live approval used in full. Do not resend samples or make further live test calls without approval. Five reads cost an estimated $0.0101 with $0.10 reserved. Only one of four complete photos was exact. Correction is essential. Rules photo yielded seven candidates. Physical camera, host memory and production codec licensing remain open.
- Temporary preview on loopback ports 18161 (API) and 18162 (web). Verify availability before relying on it. User photo selection makes a billable call. Keep the ignored .work/recognition.sqlite3 ledger across restarts. Do not commit it, source images, test scratch files or credentials.
- Shared workflow lives in `C:\Users\William_Murphy\OneDrive\ChatGPT\Vibe Coding` (AGENTS.md, SDLC.md, PROMPTS.md). Repository requirements and backlog are authoritative. No backlog features approved. Original photos remain in the shared q-less-solver subfolder.
- **Next** — Obtain owner acceptance or requested corrections. Prepare publication separately with exact actions and triggers. Wait for explicit approval before any push, tag, image publication or deployment. Sprint 4 requires its own design and approval.
