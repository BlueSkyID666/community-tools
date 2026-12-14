---
title: BrogueCE
tagline: Open-source roguelike featuring chokepoint-guided dungeon analysis, pocket scoring, and transactional lock-and-key vault fitting.
kind: library
category: level-design
tags:
- dungeon-generation
- procgen
- level-design
- roguelike
- chokepoints
- c
- lock-and-key
license: AGPL-3.0
repo_url: https://github.com/BrogueCE/BrogueCE
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/BrogueCE/BrogueCE.git
author:
  github: BrogueCE
  name: Brogue Community Edition
  url: https://github.com/BrogueCE
agent_prompt: |
  You are helping study or port BrogueCE's chokepoint analysis and blueprint vault/puzzle fitting algorithm into this game's procedural level generator.

  1. IMPORTANT LICENSING CHECK: Inspect the README and AGPL-3.0 license at https://github.com/BrogueCE/BrogueCE first. Warn the user clearly that AGPL-3.0 has strong copyleft obligations (including over network/web play) if code is copied directly rather than reimplemented cleanly from general algorithmic concepts.
  2. Review these core files and symbols in the repository to understand the design:
     - src/brogue/Architect.c (`checkLoopiness`, `floodFillCount`, `analyzeMap`, `IS_CHOKEPOINT`, `chokeMap`, `passableArcCount`, `addTileToMachineInteriorAndIterate`, `blueprintQualifies`, `cellIsFeatureCandidate`, `distanceBound`, `expandMachineInterior`, `BP_OPEN_INTERIOR`, `gateCandidates`, `addMachines`, `failsafe`)
     - src/brogue/Rogue.h (`pcell`, `minimumInstanceCount`, `blueprint`)
  3. Ask the user before creating new procgen modules or modifying existing map generation passes.
  4. In any port, preserve integer tile coordinates, explicit entry-side pocket verification (to avoid score-tie leaks), staged transactional edits with full rollback on feature minimum failure, and pre-commit key/lock reachability checks.
  5. Verify on a 7x6 two-room test map joined at gate (3,2): assert exact weighted scores (4 on open cells, 30000 on walls), exact 4-tile pocket selection, key/lock/trap/reward coordinates, closed vs. open reachability counts, failure on a 3-tile pocket or bypass corridor, and bit-exact rollback on injected placement failure.
verify_note: Reviewed BrogueCE/BrogueCE Architect.c chokepoint analysis, pocket scoring, and machine blueprint fitting.
---

> Open-source project by **[BrogueCE](https://github.com/BrogueCE)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Purely random dungeon carvers generate plenty of rooms and corridors, but they rarely produce *authored* gameplay moments—locked treasure vaults, ambush chambers, or key-and-gate puzzles that actually respect level topology without softlocking the player. **BrogueCE** (Brogue Community Edition) contains one of the most celebrated procedural level-design architectures in roguelike history: a post-carve **chokepoint analyzer and blueprint fitter** that scans an already-carved map, isolates narrow gates and the sealed pockets behind them, and transactionally installs vaults, traps, and key–lock pairs only where playability holds.

For indie builders and coding agents constructing procedural 2D or 3D levels in browser or native engines, studying BrogueCE's `Architect.c` demonstrates how to layer high-craft narrative and puzzle structures ("machines") onto any grid-based dungeon generator with mathematical reachability guarantees.

## Technical Architecture & Key Source Files

BrogueCE separates topological discovery from transactional blueprint placement inside `src/brogue/Architect.c` and `src/brogue/Rogue.h`:

- **Loop Peeling & Chokepoint Detection:** [`checkLoopiness`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L57-L115) provisionally marks open tiles (including secret tiles) as loop members, then iteratively peels tiles whose clockwise 8-neighbor ring contains a single contiguous marked run of length $\le 4$, followed by an 8-neighbor unmarked audit from `(0,0)`. Inside [`analyzeMap`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L192-L244), an interior open non-loop tile is flagged as a [`IS_CHOKEPOINT`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L246-L290) candidate if its 8-neighbor ring has more than two open/closed transitions and either both horizontal or both vertical neighbors are blocked. Hallway checks use a separate door-aware helper, [`passableArcCount`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L164-L189).
- **Weighted Pocket Scoring:** [`chokeMap`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L294-L335) initializes every cell to `30000` and excludes tiles already claimed by room machines. For each chokepoint, it temporarily seals the gate and runs cardinal [`floodFillCount`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L121-L162) from each non-chokepoint open neighbor, weighting normal tiles by `1` and area-machine tiles by `10000` (saturated at `10000`, discarding totals `< 4`). Strict decreases update tile scores and mark or clear the gate-site bit.
- **Blueprint Qualification & Interior Fitting:** Blueprint definitions ([`blueprint`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Rogue.h#L2641-L2668), [`minimumInstanceCount`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Rogue.h#L2608-L2631), and multi-layer [`pcell`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Rogue.h#L1304-L1329)) are filtered by depth, flags, and size via [`blueprintQualifies`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L455-L489). From selected [`gateCandidates`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L1097-L1120), [`addTileToMachineInteriorAndIterate`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L400-L429) and [`expandMachineInterior`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L591-L646) ([`BP_OPEN_INTERIOR`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L856-L879)) grow the pocket while avoiding existing items and machines.
- **Distance-Bounded Feature Staging & Rollback:** [`cellIsFeatureCandidate`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L492-L535) and [`distanceBound`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L537-L588) place origin locks, keys, traps, and rewards within inclusive shortest-path distance bands from the gate. Inside [`addMachines`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L1744-L1750), [`machineNumberBeforeReserving`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L1586-L1596) and [`failsafe`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L1769-L1788) snapshot level state ([`level`](https://github.com/BrogueCE/BrogueCE/blob/66231522a04d5fc71f91e338582e295b1c680ab7/src/brogue/Architect.c#L2905-L2957)) so failed attempts revert cleanly across a 50-attempt reward-machine budget.

## Integration & Implementation Playbook

When implementing a clean-room version of chokepoint-guided blueprints in your game engine:

1. **Work Strictly in Integer Grid Space:** Run all analysis on `(0,0)`-origin tile coordinates, never world/screen floats, and exclude perimeter tiles from gate nomination. Keep level terrain/entity state separate from ephemeral generator masks and attempt staging buffers.
2. **Replace Recursive Floods With Explicit Worklists:** Compute loop peeling and chokepoint scores iteratively, clearing all derived gate flags before every topology rebuild so demolished gates cannot persist.
3. **Verify Pockets Explicitly From the Level Entry:** Because minimum-score gradients can tie across equal-sized sides of a gate, harden your port by sealing each candidate gate, flooding from the player's entry tile, and then flooding each open cardinal gate neighbor outside the entry component. Accept a pocket only if it was reachable with the gate open, fits the blueprint's exact inclusive size bounds, and holds no existing items or owned tiles.
4. **Stage Features Transactionally & Verify Reachability:** Place the lock at the gate origin, key on an unoccupied entry-side tile, and traps/rewards inside the pocket using cardinal shortest-path distances from the gate. Before committing, run two reachability checks: (a) key reachable with lock closed, and (b) reward and mandatory level exits reachable once unlocked. Roll back every cell, entity, and machine ID on any failure.
5. **Re-Analyze After Topology Commits:** Run the analyzer after base terrain carving, secondary loop addition, and diagonal-opening removal—and rebuild analysis after each committed vault before fitting another.

## Performance Budget, Trade-offs & Verification

- **Time & Memory Scaling:** For $N$ map tiles and $F$ tested gate-neighbor floods, scoring runs in $O(N + FN)$ time (~$6FN$ primitive visits/probes) and $O(N)$ scratch memory—roughly $8N$ bytes for two byte-mask grids, a 16-bit score array, and a 32-bit worklist before staging buffers.
- **Common Pitfalls:**
  - *Vault swallowing both sides of a gate:* Caused by score ties or a non-separating chokepoint heuristic; always validate against the explicit entry-component flood.
  - *Softlocks:* Caused by passability rules diverging between generator flood fills and runtime movement/collision. Share one navigation predicate.
  - *Orphaned props after failed attempts:* Caused by writing entities directly into the live level instead of a staged transaction buffer.
- **Verification Harness:**
  - *7×6 deterministic fixture:* Carve walls except two 2×2 floor rooms at `x=1..2` and `x=4..5` (`y=2..3`) linked by gate `(3,2)` with entry `(1,3)`. Verify all 9 floor tiles score `4`, walls stay `30000`, entry-side verification picks the 4 right-hand tiles, and a `[4,4]` blueprint places key `(1,2)`, lock `(3,2)`, trap `(4,2)` (dist 1), and reward `(5,3)` (dist 3)—with 5 tiles reachable closed and 9 open.
  - *Negative & rollback checks:* Remove `(5,3)` (right flood drops to 3, skipped, fit fails); add a bypass corridor around `(3,2)` (verified fit must fail); inject a post-lock staging failure and confirm byte-identical pre/post level state, entity registry, and next machine ID.

## Source & Licensing

- **Repository:** [https://github.com/BrogueCE/BrogueCE](https://github.com/BrogueCE/BrogueCE)
- **License:** **AGPL-3.0** — strong network copyleft! If you directly incorporate BrogueCE source code into a game (including browser-hosted or server-backed games), AGPL-3.0 obligations apply. Study its algorithmic patterns and perform a clean-room implementation if you need permissive licensing for a commercial title.
