# q-less-solver backlog

Date: 2026-12-27

These items are outside version one and are not approved for implementation. Ordering does not establish priority.

## Find another solution

After showing one solution, provide a button to find a different valid arrangement for the same roll. Define what counts as a different solution so rotations or translations do not unnecessarily repeat results.

## Hints

Help users progress without immediately revealing the full solution. Determine hint types and progressive reveal behavior during future requirements work.

## Word definitions

Show definitions for words in a solution, particularly unfamiliar accepted words. Select the definition source and any additional API cost during design.

## Interactive tile rearrangement

Allow users to move tiles and experiment with an arrangement, with interaction suitable for mobile and desktop. Define validation feedback and its relationship to full game play before implementation.

## Full Q-less game play

Expand the solver into a playable digital game with:

- Simulated dice rolls.
- Interactive user arrangement of the rolled tiles.
- Validation of user-created solutions against the agreed dictionary and placement rules.
- Hints.
- Automatic solving or solution reveal.

Obtain the actual six-face letter distribution for each of the 12 physical dice before claiming faithful simulated rolls. Define game state, reset/reroll behavior, and any changes to the solver-only experience during future requirements work. Reuse the hint and tile-interaction capabilities above where appropriate.
