---
title: "Hauberk"
tagline: "Classic Dart roguelike architecture featuring mixed-style dungeon generation, acoustic AI alertness, and speed-energy turn scheduling."
kind: library
category: level-design
platforms:
  - universal
tags:
  - roguelike
  - dungeon-generation
  - ai-perception
  - turn-scheduling
  - dart
  - procgen
  - level-design
license: ""
repo_url: "https://github.com/munificent/hauberk"
demo_url: ""
image_url: https://i.imgur.com/AbaPbvU.png
install_cmd: "git clone https://github.com/munificent/hauberk.git"
author:
  github: "munificent"
  name: "Bob Nystrom (munificent)"
  url: "https://github.com/munificent"
agent_prompt: |
  Before integrating or porting roguelike systems from `munificent/hauberk`, read the upstream `README.md` and check the repository's license file on GitHub.

  Hauberk exposes three reusable roguelike subsystems; inspect only the files needed for your target feature:
  1. **Mixed-layout dungeon generation with shortcuts**:
     - `lib/src/content/stage/architect.dart` (`Region`, `_carve`, `_fillPassages`, `_addShortcuts`, `_tryShortcut`, `_makePassage`, `_claimNeighbors`, `carvedDensity`, `preventPassage`, `_LengthPathfinder`)
     - `lib/src/content/stage/reachability.dart` (`Reachability`, `fill`, `undoFill`, `_process`)
     - `lib/src/content/stage/dungeon.dart`, `cavern.dart`, `catacomb.dart`
  2. **Acoustic sound fields & monster alertness**:
     - `lib/src/engine/stage/sound.dart` (`dirty`, `_heroAuditoryDistance`, `_tileCost`)
     - `lib/src/engine/stage/flow.dart` (`includeDiagonals`, `costAt`, `_processNext`)
     - `lib/src/engine/monster/monster.dart` (`_alertness`, `onGetAction`, `_awakenPercent`, `_seeHero`, `hear`, `ChangeMonsterStateAction`)
     - `lib/src/engine/stage/fov.dart` (`refresh`, `_projection`, `_addShadow`)
  3. **Energy-based turn scheduling with reactions**:
     - `lib/src/engine/core/energy.dart` (`gains`)
     - `lib/src/engine/core/actor.dart` (`energy`, `speed`, `getAction`, `finishTurn`)
     - `lib/src/engine/core/game.dart` (`_substanceUpdateOrder`, `update`, `_makeResult`, `_updateSubstances`, `ProgressUpdateResult`)
     - `lib/src/engine/action/action.dart` (`ActionResult`)

  When porting to TypeScript, Rust, C#, or Godot:
  - Ask the user before altering existing game-loop, level-gen, or AI modules.
  - Keep unitless energy credits (`>= 240` readiness), FIFO primary actions vs. LIFO immediate reactions, reachability-preserving deletion carving, and lazy hero-centered sound flow caches decoupled from rendering.
  - Verify with deterministic unit fixtures for shortcut excavation (`7x9` stage), acoustic alertness (`7x7` closed-door volume `49/256` + wake chance `16`), and the `[hero, NPC]` action/replacement/reaction trace.
verify_note: "Reviewed munificent/hauberk dungeon architect, sound/alertness perception, FOV, and energy turn scheduler at commit 6c5c684."
capabilities:
  - level-design
  - procedural-cities
  - living-cities
  - spatial-audio
  - procedural-audio
search_terms:
  - level design
  - procedural worlds
  - procedural cities
  - urban environments
  - spatial audio
  - procedural SFX
  - roguelike
  - dungeon generation
  - ai perception
  - turn scheduling
technology:
  - TypeScript
threejs_integration: adaptation
related:
  - proceduraltoolkit
  - howler-js
  - kira
  - littlejs
---

> Open-source project by **[munificent](https://github.com/munificent)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Most roguelikes suffer from at least one of three architectural headaches: monotonous single-algorithm dungeons, omniscient monsters that either instantly aggro across walls or ignore combat next door, or tangled turn loops that break whenever knockbacks, counterattacks, or speed buffs trigger mid-action. **Hauberk** (by Bob Nystrom, author of *Game Programming Patterns*) solves all three with extraordinary clarity in pure Dart.

For Directed Games studios and coding agents crafting turn-based RPGs, tactical crawlers, or procedural web dungeons in TypeScript, Rust, Godot, or Unity, Hauberk is a goldmine of three cleanly decoupled systems: a **multi-style level architect** that blends rooms, caverns, and catacombs while guaranteeing connectivity and smart loops; a **lazy acoustic sound-field & alertness perception model**; and a **speed-credit energy turn scheduler** with inline action replacements and LIFO immediate reactions.

## Technical Architecture & Key Source Files

### 1. Mixed-Layout Dungeon Generation with Reachability-Safe Passages & Shortcuts

Hauberk composes heterogeneous architectural styles on one integer tile grid backed by a parallel architecture-ownership map, carving passages via connectivity-preserving deletion rather than blind maze corridors.

- **Multi-style layout placement**: [`architect.dart#L11-L27`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/architect.dart#L11-L27) (`Region`) and [`architect.dart#L101-L148`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/architect.dart#L101-L148) (`_carve`) assign whole-map or directional regions to successive styles—rectangular rooms ([`dungeon.dart#L20-L97`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/dungeon.dart#L20-L97)), organic cellular-automata caves with directional density ramps across 4 synchronous smoothing rounds ([`cavern.dart#L14-L88`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/cavern.dart#L14-L88)), and grown chamber masks ([`catacomb.dart#L19-L107`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/catacomb.dart#L19-L107))—tracking shared carve density via [`architect.dart#L420-L433`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/architect.dart#L420-L433).
- **Deletion-based passage carving & incremental reachability**: After sealing the perimeter, [`architect.dart#L152-L209`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/architect.dart#L152-L209) (`_fillPassages`) shuffles remaining dry/wet placeholder tiles and attempts to turn each into solid wall. [`reachability.dart#L13-L183`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/reachability.dart#L13-L183) (`Reachability`, `fill`, `undoFill`, `_process`) incrementally checks whether closing that tile reduces the count of reachable open tiles; if so, it rolls back the distance labels and converts the tile into a permanent passage.
- **Route-length-gated shortcuts & owner propagation**: [`architect.dart#L215-L389`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/architect.dart#L215-L389) (`_addShortcuts`, `_tryShortcut`, `_makePassage`, `_claimNeighbors`) and [`architect.dart#L465-L508`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/content/stage/architect.dart#L465-L508) (`preventPassage`, `_LengthPathfinder`) probe straight cardinal wall bores and punch through up to `rng.range(5, 40)` shortcuts only when the existing walkable detour meets or exceeds `2*L + rng.range(8, 16)`. Newly created passages inherit nearby architecture IDs so downstream painters theme every corridor seamlessly.

### 2. Acoustic Sound Fields, Monster Alertness & Shadowcasting FOV

Instead of tracing a separate sound path per monster, Hauberk maintains a single lazy Dijkstra cost field centered on the hero and feeds both hearing and illumination-scaled sight into a continuous alertness state machine.

- **Lazy hero-centered sound flow**: [`sound.dart#L11-L143`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/stage/sound.dart#L11-L143) (`dirty`, `_heroAuditoryDistance`, `_tileCost`) and [`flow.dart#L24-L262`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/stage/flow.dart#L24-L262) (`includeDiagonals`, `costAt`, `_processNext`) expand an 8-neighbor minimum-cost frontier from the hero on demand (entry costs: `1` open, `8` closed door, `10` solid wall), fast-rejecting listeners beyond king distance `16` and converting accumulated cost to volume `((16 - cost) / 16)^2`. The flow stays cached across all monster queries until the hero moves or acoustic terrain calls `dirty()`.
- **Decaying alertness & cubic wake probability**: [`monster.dart#L49-L319`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/monster/monster.dart#L49-L319) (`_alertness`, `onGetAction`, `_awakenPercent`, `_seeHero`, `hear`) combines sight `(illumination / 64) * (1 - kingDist / vision)` and hearing `heroVolume * lastNoise * (hearing / 10)` into awareness `W`, decays alertness via `A = clamp(0.75 * A + 0.2 * W, 0, 1)`, and takes `N = max(W, A)`. Sleeping monsters roll a smooth cubic wake percentage (`0%` below `0.1`, `100%` above `0.8`, else `round(5 + 95 * ((N - 0.1) / 0.7)^3)`), transitioning through scheduled [`ChangeMonsterStateAction`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/monster/monster.dart#L477-L511); awake monsters drift back to sleep when `N < 0.01`.
- **Hero octant shadowcasting FOV**: Kept intentionally separate from monster line-of-sight, [`fov.dart#L9-L203`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/stage/fov.dart#L9-L203) (`refresh`, `_projection`, `_addShadow`) sweeps 8 octants projecting tiles to `[c/(r+2), (c+1)/(r+1)]`, merging strictly overlapping shadow intervals and emitting quadratic lighting falloff `trunc(255 * (d/24)^2)`.

### 3. Speed-Credit Energy Turn Scheduler with Inline Replacements & LIFO Reactions

Hauberk avoids float drift and nested callback spaghetti by pairing integer energy accrual with a dual-queue action engine.

- **Integer speed accrual table**: [`energy.dart#L4-L43`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/core/energy.dart#L4-L43) (`gains`) maps speed indices `0..12` to integer energy gains `[15, 20, 24, 30, 40, 50, 60, 80, 100, 120, 150, 180, 240]` (normal speed `6` grants `60`, reaching readiness `>= 240` in 4 visits). [`actor.dart#L13-L262`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/core/actor.dart#L13-L262) (`energy`, `speed`, `getAction`, `finishTurn`) preserves surplus energy (`balance -= 240`) so fast actors never lose partial credit.
- **FIFO actions, replacement chains, LIFO reactions & passive tiles**: [`game.dart#L19-L264`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/core/game.dart#L19-L264) (`_substanceUpdateOrder`, `update`, `_makeResult`, `_updateSubstances`, `ProgressUpdateResult`) and [`action.dart#L144-L179`](https://github.com/munificent/hauberk/blob/6c5c684c91082742857972f5c93607d52c189929/lib/src/engine/action/action.dart#L144-L179) (`ActionResult`) step the FIFO head, follow any action-replacement chain immediately, drain newly pushed LIFO reactions newest-first (following reaction replacements inline without charging energy), refresh visibility, and only charge 240 energy and advance the actor cursor once a charged head action succeeds and completes. A separate shuffled-tile passive energy counter (`speed 6`) amortizes environmental tile updates (fire, water, poison) across hero turns.

## Integration & Implementation Playbook

Key contracts to uphold when porting any of these subsystems to TypeScript, Rust, or Godot:

- **Dungeon grid contract**: Separate tile geometry (`unformedDry`, `unformedWet`, `solidDry`, `solidWet`, `passageDry`, `passageWet`, `open`) from the nullable `architectureId` ownership grid. Guard owner propagation with a no-progress break and regenerate stages that produce zero initial open seeds or disconnected opens.
- **Perception contract**: Keep sound-flow coordinates shifted by `(-1, -1)` inside the 1-tile solid border, invalidate the sound cache via `dirty()` on *every* door/wall change, and note that upstream's unclamped `((16 - cost)/16)^2` produces nonzero volume when `cost > 16`—explicitly clamp `max(0, 16 - cost)` if you want strict acoustic silence beyond cost 16.
- **Scheduler contract**: Always clamp effective speed indices (`base + haste - cold`) inside `0..12`, reject actorless replacements, and yield `Waiting` (without crediting passive tile energy) whenever a ready hero awaits UI input; yield `Progress(eventsCopy)` whenever an unfinished action, hero turn, or emitted event needs rendering.

Porting roadmap:

1. **Start with the energy scheduler**: Implement the integer gain table, circular actor roster, `ActionResult` variants (success, failure, continue, replace), FIFO queue, and LIFO reaction stack with no-op view/condition hooks before layering combat and passive tile scans.
2. **Add the mixed-style dungeon architect**: Implement room, cavern, and catacomb mask placement, seal the perimeter, use cardinal BFS (or incremental `Reachability` verified against BFS) during deletion-based passage filling, excavate route-gated shortcuts, and propagate owner IDs for theming.
3. **Wire acoustic perception and FOV**: Publish hero position, action noise (`0.05` rest, `0.20` move, `1.0` attack), and door/wall `dirty()` calls prior to monster action selection; keep hero shadowcasting strictly for rendering and visibility queries.

## Performance Budget, Trade-offs & Verification

- **Dungeon generation**: For an `N = W * H` map (`I = (W - 2)(H - 2)` interior), naive BFS per fill trial bounds at `4 * I * N` neighbor checks (`O(N)` scratch), cavern smoothing adds `32 * N` checks, and up to `4 * I` shortcut probes scan straight lines plus bounded pathfinding. Incremental `Reachability` cuts fill time dramatically—always verify rollbacks against full BFS during development.
- **Acoustic flow**: Because propagating parents have `cost <= 15`, a single sound field pops at most `min(interiorCells, 33^2)` tiles (~`8,712` neighbor visits worst case), costing `4 B` per interior cell plus ~`8.7 KB` for a binary-heap frontier, amortized across every monster on the level.
- **Turn scheduler**: A full roster sweep costs `N` actor visits (`<= 16` sweeps from zero energy at speed `0`); the default `100 x 80` map's `7,644` interior passive positions occupy ~`61 KB` as 32-bit coordinate pairs. Guard against infinite self-replacing action loops or unbounded reaction chains with a depth cap.
- **Verification checks**:
  - *Shortcut & rollback fixtures*: On a `7 x 9` stage with open columns `x = 2, 4` (`y = 1..7`) connected at `(3, 1)`, probe `(2, 6)` east with cutoff draw `8` (`L = 1`, cutoff `10`, detour `12`): assert `(3, 6)` excavates into a dry passage; add connector `(3, 5)` (detour `4`) and confirm no cut. On a `5 x 3` grid with interior `[open, unformedWet, open]`, verify closing the middle drops reachable opens from `2` to `1` and rolls back to `passageWet`.
  - *Acoustic wake fixture*: On a `7 x 7` grid with hero at `(2, 3)`, closed door at `(3, 3)`, monster at `(4, 3)` surrounded by walls, `noise = 1, hearing = 10, vision = 4, illumination = 32, canView = true`, assert cheapest cost `9`, volume `49/256`, awareness `113/256`, pre-transition alertness `113/1280`, and wake roll threshold `16`. Verify an awake monster at `alertness = 1` with zero stimulus sleeps on update `17`.
  - *Scheduler trace fixture*: With `[hero (bal=180, spd=6), NPC (bal=200, spd=7)]`, hero queues `A` (pushes `R1`, `R2`, replaces with `B`; `B` initially unfinished; `R2` pushes `R3`). Assert Update 1 runs `[A, B, R2, R3, R1, refresh]` leaving hero at `240` with `B` at head; Update 2 completes `B`, charges hero to `0`, advances cursor to NPC; Update 3 credits NPC to `280`, completes action, pays down to `40`, and advances back to hero.

## Source & Licensing

- **Repository**: [https://github.com/munificent/hauberk](https://github.com/munificent/hauberk)
- **License**: Not specified in registry metadata — verify the upstream repository's license file on GitHub before commercial or game redistribution.
