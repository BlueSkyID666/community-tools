---
title: LDtk (Level Designer Toolkit)
tagline: Modern 2D level editor with a fast, deterministic IntGrid autotiling rule engine supporting flips, stamps, Perlin gates, and opaque pruning.
kind: tool
category: level-design
platforms:
  - universal
  - godot
  - unity
  - threejs
tags:
  - level-editor
  - 2d
  - autotiling
  - tilemap
  - intgrid
  - haxe
  - level-design
license: MIT
repo_url: https://github.com/deepnight/ldtk
demo_url: ""
image_url: https://raw.githubusercontent.com/deepnight/ldtk/master/app/assets/img/githubBanner.png
install_cmd: git clone https://github.com/deepnight/ldtk.git
author:
  github: deepnight
  name: Sebastien Benard (deepnight)
  url: https://github.com/deepnight
agent_prompt: |
  Study `deepnight/ldtk` before changing any files in the user's project.
  1. Read the repository README and verify the MIT license terms.
  2. Inspect the IntGrid autotiling rule evaluator and cache pipeline:
     - `src/electron.renderer/data/def/AutoLayerRuleDef.hx` (`get__perlin`, `initPattern`, `breakOnMatch`, `isRelevantInLayerAt`, `matches`, `getRandomTileRectIdsForCoord`)
     - `src/electron.renderer/data/inst/LayerInstance.hx` (`autoTilesCache`, `hasIntGridValueInArea`, `iterateActiveRulesInDisplayOrder`, `getRuleStampRenderInfos`, `addRuleTilesAt`, `applyRuleAt`, `applyBreakOnMatchesArea`, `applyAllRulesAt`)
  3. Ask the user whether they are integrating exported `.ldtk` JSON maps into their game or porting LDtk's runtime IntGrid autotiler into TypeScript/Rust/C#, and confirm before creating files or installing packages.
  4. Implement exact rule semantics: odd square row-major signed patterns (0 skip, literal ±value, ±ANYTHING sentinel, ±group UID encoded above 999), out-of-bounds nullable substitution, modulo/checker/chance/Perlin anchor gates, 4-way flip precedence (none, X, Y, XY), stamp pivot truncation before flipping, and anchor-level break-on-match / opaque pruning.
  5. Verify with deterministic tests: test edge substitution (null fails vs. 0 passes on `-ANYTHING`), group UID `+3000`/`-3000` matching, blocked anchors preventing locks, and exact pixel output on a 3×3 X-flipped stamp fixture.
verify_note: Reviewed deepnight/ldtk AutoLayerRuleDef.hx and LayerInstance.hx autotiling rule matcher and pruning logic.
capabilities:
  - level-design
  - procedural-cities
  - ocean-water
  - fluid-simulation
  - foliage-vegetation
  - wind-simulation
  - living-cities
search_terms:
  - level design
  - procedural worlds
  - realistic water
  - ocean waves
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
  - level editor
  - autotiling
technology:
  - Godot
  - Unity
  - Three.js
threejs_integration: ready
related:
  - debroglie
  - material-maker
  - tone-js
  - tiled
---

> Open-source project by **[deepnight](https://github.com/deepnight)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Hand-painting tile edges, wall corners, moss decals, and floor variations across dozens of 2D rooms kills iteration speed—especially when a coding agent or designer wants to tweak level geometry procedurally.

**LDtk** (Level Designer Toolkit) pairs a clean JSON level format with one of the strongest **IntGrid neighborhood autotilers** in indie games. Designers or procedural generators paint simple integer tags (`1 = solid`, `2 = grass`, `3 = water`), and ordered pattern rules automatically expand those integers into flipped tiles, multi-tile stamps, noise-gated props, and pruned overdraw. For Directed Games builders crafting 2D platformers, roguelikes, or hybrid 2.5D tile worlds, you can either author levels in LDtk directly or port its compact rule evaluator into your browser/native runtime for live procedural map dressing.

## Technical Architecture & Key Source Files

LDtk cleanly separates rule definitions (`AutoLayerRuleDef`) from per-layer evaluation caches (`LayerInstance`):

- **Signed pattern & group matching** ([`initPattern`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/def/AutoLayerRuleDef.hx#L125-L137), [`matches`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/def/AutoLayerRuleDef.hx#L340-L394)): Every odd square row-major pattern cell encodes a constraint: `0` skips sampling, positive/negative literals require/forbid an exact IntGrid value, the signed `ANYTHING` sentinel requires nonzero/zero, and magnitudes above `999` decode group UIDs via `floor(abs(v) / 1000) - 1`. The sentinel is tested before group decoding.
- **Anchor pre-gates & deterministic variation** ([`get__perlin`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/def/AutoLayerRuleDef.hx#L71-L93), [`getRandomTileRectIdsForCoord`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/def/AutoLayerRuleDef.hx#L440-L461)): Before scanning neighbors, each anchor passes modulo/checkerboard spacing, seeded probability (`destinationSeed + ruleID`), and optional 2-octave Perlin noise (`>= 0` passes). Matching anchors then deterministically pick a tile or multi-tile stamp and inclusive pixel jitter.
- **Coarse spatial relevance accelerator** ([`isRelevantInLayerAt`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/def/AutoLayerRuleDef.hx#L317-L338), [`hasIntGridValueInArea`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/inst/LayerInstance.hx#L77-L125)): Tracks distinct positive literal requirements in 10-cell spatial buckets to skip dead regions rapidly (note: this shortcut ignores synthetic out-of-bounds values, so disable it when verifying edge parity).
- **Orientation sweeps, stamps & opaque pruning** ([`autoTilesCache`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/inst/LayerInstance.hx#L22-L60), [`getRuleStampRenderInfos`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/inst/LayerInstance.hx#L307-L331), [`addRuleTilesAt`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/inst/LayerInstance.hx#L889-L919), [`applyRuleAt`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/inst/LayerInstance.hx#L943-L984), [`applyBreakOnMatchesArea`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/inst/LayerInstance.hx#L1042-L1075), [`applyAllRulesAt`](https://github.com/deepnight/ldtk/blob/2b7b5512f2f88fa281cb6492debbb26ead7838d4/src/electron.renderer/data/inst/LayerInstance.hx#L1079-L1122)): Evaluates unflipped, X, Y, and XY orientations in order, places stamps relative to rule/destination pivots, and prunes lower-priority entries whenever an anchor locks via `breakOnMatch` or a zero-offset opaque tile at `alpha >= 1`.

## Integration & Implementation Playbook

1. **Validate inputs and reserve explicit sentinels:** Store the IntGrid in row-major order (`id = x + y * W`, defaulting unstored in-bounds cells to `0`). Reject even pattern sizes, non-positive moduli, inverted jitter bounds, and unknown atlas tile IDs. Define your own explicit `ANYTHING` constant and maximum pattern size when porting standalone.
2. **Sample neighbors with exact flip & boundary rules:** For anchor `(cx, cy)` and flip signs `(dx, dy)` in `{+1, -1}`, sample each constrained pattern slot `(px, py)` at `(cx + dx * (px - floor(size / 2)), cy + dy * (py - floor(size / 2)))`. On out-of-bounds reads, substitute the rule's nullable `outOfBoundsValue` (`null` immediately rejects a constrained slot; numeric `0` is a valid substitute).
3. **Preserve orientation & blocker semantics:** Test unflipped → X → Y → XY (only testing XY when both X and Y flips are enabled). Stop on the first matching orientation if `breakOnMatch` is set; otherwise emit all matching orientations. If an optional blocker tile occupies the anchor, suppress tile emission *and* do not lock lower-priority rules at that anchor.
4. **Match LDtk's exact stamp math:** For each tile in a stamp, compute `(tileCoord - minCoord - rulePivot * (maxCoord - minCoord) + destPivot) * gridSize`, **truncate toward zero first**, then multiply by the axis flip sign. Combine fixed pixel offset plus inclusive jitter, apply the flip sign, and add to anchor pixels and stamp displacement. Keep cache coordinates layer-local; apply layer translation during rendering.
5. **Run anchor pruning & incremental halo rebuilds:** After evaluating all active rules, walk each anchor in rule-priority order and delete everything after the first locking entry (`breakOnMatch == true`, or `alpha >= 1` with zero fixed/random offsets and at least one opaque tile). On grid edits, clear and rebuild an edit halo of `floor(maxPatternSize / 2)` cells around modified anchors.

## Performance Budget, Trade-offs & Verification

- **Compute & memory profile:** For `C` rebuilt anchors and `R` rules, worst-case pattern probes scale as `C × Σ(orientations × size²)` plus `O(C·R + T)` pruning over `T` emitted records. A 64×64 map with 20 size-3 rules and 4 orientations caps at ~2.95M pattern checks before early exits—fast enough for interactive editing or procedural chunk generation in JS/WASM when halo-scoped.
- **Common pitfalls:** Missing border tiles caused by leaving `outOfBoundsValue = null` or by an overly eager bucket prefilter; shifted multi-tile stamps caused by using `span + 1`, calling `floor()` on negative offsets instead of truncating toward zero, or flipping before truncation; and mysterious missing under-layers caused by opaque auto-locking even when `breakOnMatch` is false.
- **Verification checks:**
  - *3×3 X-flipped stamp fixture:* On rows `[0,0,0], [0,0,7], [0,0,0]` at anchor `(1,1)`, test a rule with `+7` mid-left, `-ANYTHING` mid-right, X-flip only, `breakOnMatch=true`, `alpha=0.75`, fixed X offset `+3`, stamp `[10, 11]` (8-col 16px atlas), rule pivot `(0.5, 0)`. Assert emitted records at anchor ID 4 are tile `10` at `(21, 16)` and tile `11` at `(5, 16)` (flip mask `1`, alpha `0.75`), with lower-priority rules pruned.
  - *Boundary & group tests:* Confirm `-ANYTHING` out-of-bounds fails when substitute is `null` and passes when `0`; confirm group UID 2 (`+3000`/`-3000`) accepts/rejects mapped and undefined values accurately.
  - *Gates & blockers:* Inject deterministic chance draws (`24` passes, `25` fails at `0.25`) and noise samples (`-0.01` fails, `0.0` passes); verify a blocked anchor emits nothing and creates no pruning lock.

## Source & Licensing

- **Repository:** [deepnight/ldtk](https://github.com/deepnight/ldtk)
- **License:** MIT — permissive for both commercial and open-source tools and game runtimes.
