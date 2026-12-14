---
title: "Tidemark (Reversible Turn State)"
tagline: "Lightweight JavaScript pattern for transactional single-step undo of moves and builds in turn-based tactics games."
kind: library
category: gameplay-physics
tags:
  - turn-based
  - undo-system
  - tactics
  - game-state
  - javascript
  - deterministic
  - web-games
license: ""
repo_url: "https://github.com/CocoSgt/dsh-game-tidemark"
demo_url: "https://dsh-game-store.com/games/tidemark/"
image_url: ""
install_cmd: "git clone https://github.com/CocoSgt/dsh-game-tidemark.git"
author:
  github: "CocoSgt"
  name: "CocoSgt"
  url: "https://github.com/CocoSgt"
agent_prompt: |
  Before integrating or adapting the reversible state pattern from `CocoSgt/dsh-game-tidemark`, read the upstream `README.md` and verify the repository's license terms on GitHub.

  Inspect these key source locations in the reference codebase:
  - `game/core.js#L3770-L3791` (`undoBuild`)
  - `game/core.js#L3792-L3814` (`undoMove`)

  Then design and implement a clean reversible turn-action subsystem in the target game repository:
  1. Ask the user before altering existing turn-loop or board-state files.
  2. Store a single pending inverse record keyed by world identity (unit ID + generation, owner, origin/destination coords, optional cell capture progress, and a sparse before-image distinguishing absent properties from `0`, `false`, and `null`).
  3. Wrap every mutating command entry point so any subsequent action, turn change, or match end invalidates the pending undo, and suppress recording during AI/automated turns using a `try/finally` guard.
  4. Reject undo under fog-of-war when an action reveals irreversible scouting information, and recompute derived visibility/selection strictly after restoration commits.
  5. Verify with tests comparing full serialized board state and visibility before and after undoing a move (restoring `0` capture progress and deleting previously absent flags) and confirming second undo, intervening actions, or occupied-origin checks fail safely.
verify_note: "Reviewed CocoSgt/dsh-game-tidemark undoBuild and undoMove state-reversal logic at commit 8acb91e."
---

> Open-source project by **[CocoSgt](https://github.com/CocoSgt)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

In turn-based strategy and tactics games, a single misclick—sliding an infantry unit onto the wrong hex or constructing the wrong unit at a factory—can sour an entire match. Yet full-board deep snapshots bloat memory and break object identity across UI bindings, while sloppy undo code leaves behind ghost flags, corrupted capture counters, or stale fog-of-war tiles. **Tidemark** demonstrates a tight, zero-bloat JavaScript architecture for **reversible turn state**: recording a single authoritative inverse operation for the latest eligible move or build, validating strict preconditions before reversing it, and keeping board occupancy and visibility perfectly synchronized.

For Directed Games developers shipping browser-based tactics, wargames, or puzzle-strategy titles, this pattern drops cleanly into any JavaScript/TypeScript simulation loop without dragging in heavy immutable-state frameworks.

## Technical Architecture & Key Source Files

Tidemark's undo design centers on maintaining at most one pending inverse command per authoritative match state and executing mutations strictly on the simulation layer before notifying presentation.

- **Construction reversal (`undoBuild`)**: [`game/core.js#L3770-L3791`](https://github.com/CocoSgt/dsh-game-tidemark/blob/8acb91e27f2720ac3f68126cc779b949564db268/game/core.js#L3770-L3791) checks that the match is still active and the newly built unit is alive and owned by the active turn player. When executed, it consumes the pending undo record, deletes the constructed unit from the board, and restores exact pre-build economy balances, production quotas, and unit-ID allocation counters.
- **Movement reversal (`undoMove`)**: [`game/core.js#L3792-L3814`](https://github.com/CocoSgt/dsh-game-tidemark/blob/8acb91e27f2720ac3f68126cc779b949564db268/game/core.js#L3792-L3814) verifies match activity, unit liveness, turn ownership, that the unit still sits on its recorded destination tile, and that its original tile is completely unoccupied. It then clears the pending record, returns the exact same unit object instance back to its origin coordinates, replays a sparse before-image of modified fields (explicitly `delete`-ing keys that did not exist before the move rather than setting them to `undefined` or `null`), restores tile capture progress if touched, and invalidates cached visibility.

## Integration & Implementation Playbook

Data contracts to maintain when porting reversible actions into your own tactics engine:

- **Explicit tagged inverse record**: Key the record by stable unit identity (`unitId` + generational handle to prevent recycled-ID aliasing), turn owner, origin/destination tile coordinates, optional pre-move cell capture progress, and a sparse field-delta map.
- **Presence vs. falsy values**: Your sparse before-image must explicitly distinguish an absent property (using a sentinel symbol or `hasOwnProperty` boolean) from `false`, `0`, or `null` so serialization and rule checks match bit-for-bit after undo.
- **Pre-mutation construction capture**: Before spawning a unit, snapshot all affected currency balances, factory production quotas, and `nextUnitId` counters so reversing a build leaves no leaked IDs or drifting quotas.

Integration sequence:

1. **Centralize command routing and invalidation**: Funnel *every* gameplay command—including hotkeys, AI scripts, and debug triggers—through a single simulation dispatcher. Invalidate any existing pending undo whenever a new command begins, a turn ends, or the match concludes.
2. **Validate before capturing, publish only on success**: Run all legality checks prior to constructing the inverse record, mutate board state independently of the renderer, and publish the new undo record only after an eligible move or build commits cleanly.
3. **Guard automated turns**: Suppress undo recording while AI or replay drivers execute actions, restoring the suppression flag in a `finally` block so exceptions never silently disable player undo.
4. **Enforce fog-of-war fairness**: In hidden-information matches, refuse to arm undo (or clear it immediately) whenever a move uncovers new tiles or enemy units that the player cannot unlearn.
5. **Recompute derived state before redrawing**: Only after restoration commits to authoritative state should you rebuild visibility maps, occupancy indices, selection state, and UI button enablement (leaving Undo disabled until the next eligible action succeeds).

## Performance Budget, Trade-offs & Verification

- **Memory & lookup complexity**: Undo storage is minimal—proportional only to the handful of fields touched by a single move or build. While Tidemark's reference checks unit membership and tile occupancy by scanning the unit array, larger maps (100+ units) should maintain an `O(1)` unit-ID map and 2D occupancy grid, updating and reversing both inside the same transaction.
- **Common pitfalls**:
  - *Shared mutable references*: Shallow-cloning nested objects (such as inventory arrays or status-effect tables) inside the before-image allows later edits to corrupt the undo backup; deep-copy mutable values.
  - *RNG desync*: If an eligible action consumes pseudo-random state (or triggers random side effects), either disallow undo for stochastic actions or snapshot and restore the PRNG seed state alongside the inverse record.
- **Verification checks**:
  - *Absent-flag & zero-progress fixture*: Move a unit off a partially captured tile whose progress is `0` while an optional unit flag is absent (and gets set during the move). Invoke `undoMove`, then assert capture progress equals `0`, the optional flag is completely deleted (`!(flag in unit)`), and full serialized board state plus recomputed visibility match the pre-move snapshot identically.
  - *Revocation & precondition checks*: Verify a second consecutive undo fails, an intervening command or turn switch permanently invalidates undo, match completion blocks undo, and placing another unit on the origin tile causes `undoMove` to reject cleanly without partial mutations.

## Source & Licensing

- **Repository**: [https://github.com/CocoSgt/dsh-game-tidemark](https://github.com/CocoSgt/dsh-game-tidemark)
- **Live Demo**: [https://dsh-game-store.com/games/tidemark/](https://dsh-game-store.com/games/tidemark/)
- **License**: Not specified in registry metadata — verify the upstream repository's license terms directly on GitHub before reusing code in commercial projects.
