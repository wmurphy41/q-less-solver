# q-less-solver requirements

Date: 2026-12-27
Status: Requirements captured for design; implementation has not been authorized.

## Objective

Provide a public web app that accepts a photograph or manually entered Q-less roll and returns one valid solution using all 12 letters. Distinguish a proven absence of solutions from an incomplete search.

## Audience and scope

- Anyone visiting the website may use the app without an account or password.
- Expected total usage is approximately 10–20 games per month across all users.
- Version one solves a physical roll; it does not implement full game play.
- Target desktop and mobile browsers, with a simple mobile-first layout.

## User flow

1. Upload an existing photo, take a photo using the device camera, or manually enter a roll.
2. For a photo, use the OpenAI API to identify exactly one upward-facing letter per die. Ignore letters on side faces and other text in the image.
3. Show the recognized letters as editable tiles. Allow users to correct, add, or remove letters and replace or retake the photo.
4. Require explicit confirmation through a Solve action. Enable solving only when there are exactly 12 valid single-letter entries, A–Z. Normalize lowercase input to uppercase.
5. Run the Python solver and show its outcome.
6. Allow the user to reset and enter another roll. Do not provide saved history.

Manual entry must work without an OpenAI request, including when recognition is unavailable.

## Photo input

- Accept HEIC, JPEG, PNG, and WebP files, one image per roll, up to 20 MB.
- Support existing-file selection and camera capture where the browser/device permits; preserve file upload as an alternative.
- Explain that all 12 dice should be visible with their top faces readable.
- If recognition is incomplete or fails to identify exactly 12 letters, show any usable recognized letters and an actionable correction or retake message. Never silently invent missing letters.
- Reject unsupported, oversized, or unreadable files with a clear message.
- Discard uploaded photos after recognition processing, including failure paths. Do not retain photos in history or application logs. Explain any relevant external API retention implications during design rather than promising deletion from the API provider.

## Game rules

- Use every one of the 12 dice exactly once as an occupied grid cell, preserving repeated-letter counts.
- Produce a single connected crossword arrangement. Words connect through shared letter cells; a crossing consumes one die, not two.
- Read horizontal words left to right and vertical words top to bottom.
- Words must contain at least three letters.
- Every maximal horizontal or vertical run of two or more adjoining occupied cells must be an accepted word of at least three letters. Two-letter runs are forbidden.
- Every tile must belong to at least one accepted word. Isolated single-letter words are forbidden.
- Diagonal contact is permitted but does not establish connectivity.
- Proper nouns and abbreviations are forbidden. Ordinary plurals and verb forms are permitted when present in the selected dictionary.
- Use American English vocabulary and spellings. Do not add British-only variants.
- Working default: the same word may appear more than once if the dice permit it. This follows the proposed default; the owner's final vocabulary answer explicitly selected American English but did not separately answer repetition.

## Dictionary and solution quality

- Use a broad American English word-game dictionary, with familiar words preferred when choosing among solutions.
- The dictionary is authoritative for acceptance. AI must not invent or independently approve vocabulary.
- Select and document the dictionary source, licensing, version, and filtering approach during design.
- A claim of no solution must be qualified by the selected dictionary and rules.
- Familiar-word preference must not prevent searching the broader accepted vocabulary or invalidate an otherwise exhaustive search. Do not require finding the globally best solution.

## Solver outcomes and performance

- Python performs the search and independently validates every solution before display.
- Return one valid solution; alternate-solution browsing is deferred to backlog.md.
- Initial search time limit: 10 seconds, subject to feasibility measurements and owner review if a material change is needed. This limit applies to solver search, not image upload or recognition time.
- Show a clear working state while recognition or solving is in progress.
- Distinguish these outcomes:
  - **Solution found:** all rules and letter counts passed validation.
  - **No solution exists in this dictionary:** the search exhaustively covered all permitted arrangements without finding a solution.
  - **No solution found within the time limit:** the search stopped before proving impossibility.
- Never report a timeout, interrupted search, or internal error as proof of unsolvability.
- Handle recognition/API failure and solver failure with clear messages and a path to retry or use manual entry.
- Actual search performance, especially for unsolvable rolls, remains to be established during implementation.

## Solution presentation

- Display a clear, exact tile layout and a list of its words.
- Use a simple visual appearance inspired by the physical game: cream tiles and dark red lettering.
- Keep the board legible on a phone; avoid losing tiles outside the usable display.
- Render from deterministic solver output using ordinary application rendering. Do not use generative AI to draw the solution.
- The agreed foundation is AI for reading and Python for searching, validating, and supplying the display representation. Codex may propose React grid/SVG rendering from Python coordinates as part of the detailed design.

## Hosting, cost, and safeguards

- Target the existing AWS Lightsail server, using React/Python and a Docker deployment pattern similar to AI Flashcards.
- Inspect the relevant repository and server documentation before assuming implementation or deployment details. Do not infer current live configuration from historical notes.
- Keep OpenAI credentials exclusively on the server and out of source control, browser bundles, logs, and these documents.
- Apply practical upload limits and simple per-visitor request limits appropriate to a low-usage public prototype.
- Desired OpenAI API spending is less than $10 per month across all users.
- Add a monthly recognition budget guard only if it can be implemented without significant complexity. If enabled, use a threshold below $10 with a margin for cost uncertainty; disable recognition when reached and retain manual entry and solving.
- Budget enforcement is conditional, not a reason to introduce substantial infrastructure. During design, explain the proposed simple approach, whether it is approximate, and any limits on guaranteeing the spending ceiling. Seek an owner decision if meaningful complexity is required.
- Do not retain user roll history or uploaded photos. Keep operational diagnostics minimal and avoid logging image contents or secrets.

## Acceptance examples

1. Each supported image format under the limit can reach the editable confirmation step, including the supplied HEIC examples.
2. A misread or missing letter can be corrected before solving. Eleven or thirteen entries cannot be submitted as a valid roll.
3. Manual entry can solve a roll without invoking OpenAI, including when recognition is unavailable.
4. For the letters in IMG_0380.HEIC (C, D, E, H, K, L, L, N, O, R, S, T), accept the supplied arrangement in IMG_0382.HEIC: SHOCKER horizontally, TOLL vertically crossing at O, and DEN vertically crossing at E. Any other valid complete solution also satisfies solving this roll.
5. Reject layouts with incorrect letter multiplicities, unused dice, disconnected words, invalid words, or two-letter runs.
6. An exhaustive unsuccessful search reports no solution under the selected dictionary; an unfinished search reports the time-limit outcome instead.
7. A successful result displays the exact validated arrangement and its word list on both phone and desktop layouts.
8. Reset clears the current roll. Photos are discarded after processing and no roll-history feature is provided.
9. If a simple budget guard is included, reaching it prevents further recognition calls while preserving manual solving.

## Reference material

- IMG_0378.HEIC, IMG_0379.HEIC, IMG_0380.HEIC: sample physical rolls.
- IMG_0381.HEIC: container rules and example arrangement.
- IMG_0382.HEIC: known solution for IMG_0380.HEIC.

## Deferred scope and next step

See backlog.md for requested future capabilities. Accounts, saved history, and solution downloads are also excluded from version one, without commitment to implement them later.

Codex will perform detailed design and implementation in a later session, following the shared SDLC and obtaining owner approval of the material design before implementation. This requirements session creates documentation only. Do not prepare the Codex kickoff prompt until the owner requests it.
