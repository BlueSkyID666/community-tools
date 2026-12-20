---
title: MarkovJunior
tagline: Probabilistic 2D/3D grid rewrite-rule engine with symmetry compilation, incremental match discovery, and One/All execution nodes.
kind: library
category: worlds-terrain
platforms:
  - universal
tags:
- markovjunior
- procgen
- rewrite-rules
- wfc
- voxel-generation
- csharp
- level-design
license: MIT
repo_url: https://github.com/mxgmn/MarkovJunior
demo_url: ""
image_url: https://raw.githubusercontent.com/mxgmn/MarkovJunior/main/images/top-iso.gif
install_cmd: git clone https://github.com/mxgmn/MarkovJunior.git
author:
  github: mxgmn
  name: Maxim Gumin
  url: https://github.com/mxgmn
agent_prompt: |
  You are helping integrate mxgmn/MarkovJunior or port its incremental stochastic 2D/3D grid rewrite engine into this game's procedural generation pipeline (e.g. TypeScript, Rust, or C#).

  1. Read the upstream README and MIT license at https://github.com/mxgmn/MarkovJunior first.
  2. Inspect these core C# files and symbols:
     - source/Rule.cs (`ishifts`, `Symmetries`, `gin`, `output`)
     - source/RuleNode.cs (`ruleSymmetry`, `lastMatchedTurn`, `ishifts`, `fields`)
     - source/OneNode.cs (`Apply`, `trajectory`, `matchCount`)
     - source/AllNode.cs (`Fit`, `matchMask`)
     - source/Node.cs (`Factory`, `WFCNode`)
  3. Ask the user before adding .NET dependencies or replacing existing procedural level generators.
  4. Preserve the core rewrite contracts: x-fast 3D indexing (`x + y*W + z*W*H`), allowed-symbol bitmask inputs and `255` wildcard output no-ops, strided full-grid scan on rebuild vs. append-only edit-log scan on incremental turns, `One` swap-removal + revalidation logging only changed cells, and `All` shuffled batch execution checking disjoint *explicit output* footprints without rechecking input overlaps.
  5. Verify with a 4x1x1 fixture (`[A,A,A,A]`, rule `[A,A]->[B,B]`): rebuild samples x=1,3 yielding anchors `[1,0,2]`; forcing `One` slot 0 or `All` order `[1,0,2]` yields `[A,B,B,A]`, logs x=1,2, and sets execution count=1; next call returns false. Also verify disjoint-output `[B,255]` yields `[B,B,B,A]` under order `[1,0,2]`, and incremental discovery after editing `[A,B,A]->[A,A,A]` finds anchors 0 and 1 exactly once.
verify_note: Reviewed mxgmn/MarkovJunior Rule, RuleNode, OneNode, AllNode, and Node factory implementations.
capabilities:
  - procedural-terrain
  - worlds-terrain
  - ocean-water
  - fluid-simulation
  - hydraulic-erosion
  - procedural-cities
  - living-cities
  - destruction-fracture
search_terms:
  - open world terrain
  - procedural environments
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
technology:
  - TypeScript
threejs_integration: adaptation
related:
  - webgpu-ocean
  - crest
  - sylves
  - godot-voxel
---

> Open-source project by **[mxgmn](https://github.com/mxgmn)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Wave Function Collapse (WFC) excels at local tile adjacency, yet it struggles with global structure—carving rivers before placing bridges, growing dungeon spines before hollowing rooms, or painting ruins in ordered geological stages. **MarkovJunior** (created by Maxim Gumin, author of WFC) solves multi-stage procedural generation with **probabilistic Markov rewrite rules** executed over 2D or 3D integer grids, using ordered control nodes (`One`, `All`, `Markov`, `Sequence`, plus optional `WFC` nodes) to turn short visual grammars into dungeons, cities, puzzles, and voxel architecture.

Because the engine's incremental edit-log matcher is small, deterministic under seeded RNG, and independent of any graphics API, porting MarkovJunior's rewrite core to TypeScript or Rust unlocks instant browser-side world and level synthesis for Three.js, WebGPU, and **Directed Workbench** pipelines.

## Technical Architecture & Key Source Files

MarkovJunior achieves fast large-grid rewriting by combining symmetry-compiled shift tables with an append-only cell-edit log:

- **Symmetry Compilation & Symbol-Indexed Shifts:** [`Rule.cs`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/Rule.cs#L18-L52) compiles every pattern's rotations/reflections ([`Symmetries`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/Rule.cs#L63-L114)) into deduplicated variants. Each variant stores allowed-symbol bitmask inputs ([`gin`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/Rule.cs#L203-L221)), explicit output byte IDs ([`output`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/Rule.cs#L250-L281), where `255` preserves the existing cell), and [`ishifts`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/Rule.cs#L18-L52)—a per-symbol list of local input offsets where that symbol is permitted.
- **Strided Rebuild vs. Incremental Edit-Log Discovery:** [`RuleNode.cs`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/RuleNode.cs#L105-L146) (`lastMatchedTurn`, [`ruleSymmetry`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/RuleNode.cs#L31-L64), [`ishifts`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/RuleNode.cs#L148-L198)) avoids scanning the entire grid every step. On a cold rebuild, a variant of extent $(a, b, c)$ samples every cell spaced by $(a, b, c)$ starting at $(a-1, b-1, c-1)$, guaranteeing every valid in-bounds placement hits at least one probe. On subsequent ticks, the node walks only cells appended to the interpreter's edit log since `lastMatchedTurn`, subtracting each compatible `ishift` offset to propose candidate anchors and tracking uniqueness via a per-variant membership bitmask. Optional [`fields`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/RuleNode.cs#L200-L217) support heuristic-guided sampling.
- **`OneNode` (Single Revalidated Rewrite):** [`OneNode.cs`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/OneNode.cs#L9-L49) (`Apply`, [`matchCount`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/OneNode.cs#L84-L138), [`trajectory`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/OneNode.cs#L51-L83)) picks a random slot from the active candidate prefix, swap-removes it while clearing membership, and re-runs `Grid.Matches` lazily (discarding stale candidates without eager deletion). On acceptance it applies explicit outputs and logs *only* cells whose symbol actually changed.
- **`AllNode` (Greedy Disjoint Batch Rewrite):** [`AllNode.cs`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/AllNode.cs#L10-L54) (`Fit`, [`matchMask`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/AllNode.cs#L56-L108)) shuffles all active matches and greedily applies every placement whose *explicit output footprint* does not collide with already-claimed cells in `matchMask`—without re-validating input cells against earlier writes in the same batch—and logs every accepted explicit write.
- **Branch Composition & WFC Hooks:** [`Node.cs`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/Node.cs#L16-L46) (`Factory`, [`WFCNode`](https://github.com/mxgmn/MarkovJunior/blob/42aaf24bcf54ae164fba49c0a59348297904a676/source/Node.cs#L57-L109)) wires `Sequence` (resumes from last succeeding child) and `Markov` (always restarts at child `0`) branches alongside optional overlap/tile WFC adapters.

## Integration & Implementation Playbook

1. **Lock Down Grid & Edit-Log Contracts:** Use zero-based integer coordinates with x-fast indexing `x + y * W + z * W * H` (`D = 1` for 2D grids) and no wrap-around. Keep the interpreter's append-only edit log and per-turn start offsets intact for all suspended nodes; invalidate node caches if you ever compact the log.
2. **Start Without Fields or WFC:** Build the core rewrite kernel first with identity symmetry, `steps = 0` (uncapped), `temperature = 0`, and explicit bitmask matching (`(mask & (1 << cell)) != 0`). Add square/cube symmetry deduplication and heuristic scoring ($U^{\exp((h - h_0)/T)}$ for $T > 0$, else $-h + 0.001U$) only after core `One`/`All` tests pass.
3. **Preserve Reset Hygiene Across Nodes:** Note that upstream `OneNode` clears both membership flags and active count on reset, whereas `AllNode` inherits base reset (`lastMatchedTurn = -1`) without blanket-clearing membership. In a standalone port, explicitly clear both membership and active prefix on full invalidation or grid swaps to avoid phantom suppressed matches.
4. **Add an Outer Turn Safety Cap:** Because a rule that writes an identical symbol counts as a successful rewrite (especially under `All`), wrap uncapped `Markov` branches with an outer step budget in production generators so bad grammars cannot spin forever.

## Performance Budget, Trade-offs & Verification

- **Memory & Discovery Cost:** For $N$ cells, $R$ compiled variants, and $K$ candidate slots, membership flags and candidate tuples use roughly **$RN + 16K$ bytes** (before rules and edit logs). Cold rebuilds probe $\lfloor W/a \rfloor \cdot \lfloor H/b \rfloor \cdot \lfloor D/c \rfloor$ cells per variant; incremental scans examine $D_{\log} \cdot R$ logged-cell/variant pairs.
- **Common Pitfalls:**
  - *Missed placements after edits:* Usually a bad `lastMatchedTurn` offset or direct grid mutations bypassing the edit log; cross-check against a brute-force matcher on small grids.
  - *Unexpected `All` batch writes:* Remember `All` tests conflicts only on *explicit output* cells (`!= 255`), not overlapping input cells.
  - *Stuck suppressed anchors:* Happens when a membership bit stays set after a scored or aborted batch removes the candidate from the active prefix.
- **Verification Harness:**
  - *4×1×1 deterministic fixture:* Grid `[A, A, A, A]`, identity rule `[A, A] → [B, B]`. Rebuild probes `x = 1, 3` and discovers anchors `[1, 0, 2]`. Selecting slot `0` in `One` or visiting `[1, 0, 2]` in `All` yields `[A, B, B, A]`, logs `x = 1, 2`, sets count to `1`, and returns `false` on the next call.
  - *Footprint & incremental checks:* Change output to `[B, 255]` with `All` order `[1, 0, 2]` and assert `[B, B, B, A]` (three disjoint explicit writes); start from `[A, B, A]`, scan (0 matches), log changing center to `A` twice, and verify incremental resume discovers anchors `0` and `1` exactly once each.

## Source & Licensing

- **Repository:** [https://github.com/mxgmn/MarkovJunior](https://github.com/mxgmn/MarkovJunior)
- **License:** MIT — permissive for indie and commercial games, custom level editors, and cross-language ports.
