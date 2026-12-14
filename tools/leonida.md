---
title: Leonida
tagline: TypeScript procedural city-block generator and witness-driven GTA-style wanted-level state machine for open-world games.
kind: library
category: level-design
tags:
  - procedural-city
  - road-graph
  - lot-subdivision
  - wanted-level
  - ai-dispatch
  - typescript
  - open-world
license: MIT
repo_url: https://github.com/bridge-mind/leonida
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/bridge-mind/leonida.git
author:
  github: bridge-mind
  name: bridge-mind
  url: https://github.com/bridge-mind
agent_prompt: |
  Start by reading the README and MIT license in bridge-mind/leonida.
  This repository contains two reusable TypeScript open-world game systems—inspect the relevant files based on the user's goal:
  1. Procedural City & Lot Filling: `src/world/CityGenerator.ts` (`generateCity`), `src/world/RoadGraphBuilder.ts` (`elevationAt`), `src/world/city/RoadMeshes.ts` (`buildEdge`, `buildNode`), `src/world/city/Blocks.ts` (`findBlocks`, `fillBlocks`, `fillPerimeter`, `fillTowers`, `stackContainers`), and `src/gfx/BuildingBuilder.ts` (`addBuilding`, `footprint`, `highRise`, `industrial`).
  2. Wanted-Level & Police Dispatch State Machine: `src/systems/wanted/crimes.ts` (`subscribeCrimes`, `witnessesOf`), `src/systems/wanted/vision.ts` (`markSeen`, `canSee`), `src/systems/wanted/machine.ts` (`tick`, `reportCrime`, `reportedByPhone`, `clear`, `updateHotScenes`), and `src/systems/police/dispatch.ts` (`findSpawnPoint`, `spawnCruiser`).
  Port either or both systems cleanly into the user's Three.js/WebGPU or TypeScript game architecture, injecting the game's own RNG, district table, crime table, raycast/frustum adapters, and mesh/collider sinks. Ask before adding dependencies or overwriting existing world or AI code.
  Verify city generation with a deterministic 80x60 four-street fixture (checking slab count, landmark 3-unit buffer rejection, 64 vs 65 tower split threshold, and fixed-seed determinism) and verify the wanted machine with fake-clock tests for witness vertical gaps, sight grace windows, search radius growth, evasion clearing, hot-scene outside-to-inside re-entry, and out-of-frustum cruiser spawning.
verify_note: Reviewed bridge-mind/leonida TypeScript city generation, road graph lot filling, and witness-driven wanted-level state machine sources.
---

> Open-source project by **[bridge-mind](https://github.com/bridge-mind)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building a playable browser-based open-world city requires two tightly coupled layers: a deterministic urban layout pipeline that turns authored streets into navigable blocks, parking pads, and collidable massing, and a reactive systemic simulation that makes the city push back when the player breaks the law. **Leonida** demonstrates both systems in clean, readable TypeScript.

For Directed Games creators prototyping urban sandboxes, driving sims, or systemic crime/stealth games in Three.js or WebGPU, Leonida offers two modular blueprints you can adopt independently: an axis-aligned road-graph and lot-filling city builder, and a pure simulation-time wanted-level state machine with witness filtering, hot crime scenes, and frustum-culled police cruiser dispatch.

## Technical Architecture & Key Source Files

### 1. Road-Graph City & Lot-Filling Generator

Leonida feeds an authored list of axis-aligned road lines through two distinct passes: a **graph builder** that splits lines at endpoints, elevation profile keys, and perpendicular crossings (quantizing shared XZ nodes to `0.01`-unit keys), and a **block finder** that enumerates adjacent unique X and Z grid coordinates directly from the raw road lines.

- **Orchestration & Road Geometry:** [`generateCity`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/CityGenerator.ts#L56-L99) coordinates seeding, ground/water setup, road building, block filling, landmarks, and batch flushing. [`elevationAt`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/RoadGraphBuilder.ts#L77-L116) interpolates and clamps elevation profiles, while [`buildEdge`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/city/RoadMeshes.ts#L71-L102) and [`buildNode`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/city/RoadMeshes.ts#L202-L213) trim street strips back by perpendicular intersection half-widths and patch rectangular junctions.
- **Block Discovery & Lot Subdivision:** [`findBlocks`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/city/Blocks.ts#L43-L100) checks that all four sides of each grid cell are continuously covered by a single road line within `0.01` units, resolves the district at the uninset midpoint, and insets each edge by half the road width plus sidewalk width (or `+2` without sidewalks), discarding swamp cells or interiors narrower than `8` units. [`fillBlocks`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/city/Blocks.ts#L106-L149), [`fillPerimeter`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/city/Blocks.ts#L197-L240), [`fillTowers`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/city/Blocks.ts#L255-L276), and [`stackContainers`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/world/city/Blocks.ts#L152-L195) partition perimeter lots across N/S/W/E frontages (excluding highway/dirt edges), split high-rise cells exceeding `64` units per axis with a `1.5`-unit subcell inset, reject lots touching any landmark footprint expanded by `3` units per side, and populate vacant lots with trees, industrial containers (`13.5 × 3.6` pitch), or parking pads (`3.2` stall spacing).
- **Procedural Massing & Colliders:** [`addBuilding`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/gfx/BuildingBuilder.ts#L42-L100), [`footprint`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/gfx/BuildingBuilder.ts#L101-L148), [`highRise`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/gfx/BuildingBuilder.ts#L182-L224), and [`industrial`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/gfx/BuildingBuilder.ts#L271-L292) apply street/side setbacks, compute distance-weighted skyscraper floor counts atop two-floor podiums, and emit static box colliders for primary structural volumes while leaving trim visual-only.

### 2. Witness-Driven Wanted-Level & Police Dispatch System

Leonida's wanted system decouples **incident witnessing** (proximity plus vertical height check at the crime site) from **pursuit line-of-sight** (bounded round-robin raycasts from nearby officers) and **hot crime scenes** (timed XZ circles that can reopen a search if the player wanders back in after clearing heat).

- **Crime Intake & Witness Checks:** [`subscribeCrimes`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/crimes.ts#L19-L47) and [`witnessesOf`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/crimes.ts#L50-L72) evaluate loud vs. quiet detection radii with an inclusive vertical gap filter—checking living cops first and falling back to civilian witnesses only if no cop is present.
- **Pursuit Vision Sweep:** [`markSeen`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/vision.ts#L27-L65) and [`canSee`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/vision.ts#L67-L90) test a fixed round-robin slice of nearby officers per sweep interval using 3D range, a near-distance shortcut, and occlusion raycasts against static and vehicle geometry (accepting no hit, target hit, or the officer's own vehicle).
- **State Machine & Hot Scenes:** [`evasionSeconds`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/machine.ts#L43-L71), [`tick`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/machine.ts#L75-L112), [`reportCrime`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/machine.ts#L140-L173), [`reportedByPhone`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/machine.ts#L176-L219), [`clear`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/machine.ts#L221-L237), [`updateHotScenes`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/machine.ts#L241-L291), and [`distance2`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/wanted/machine.ts#L295-L313) drive transitions among `none`, `responding`, `active`, and `searching`. Evasion ticks faster outside the expanding search circle than inside it, heat decays continuously per simulation second, and clearing resamples hot-scene occupancy so the player must exit before re-entry can trigger a 1-star search.
- **Off-Camera Police Spawning:** [`findSpawnPoint`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/police/dispatch.ts#L53-L77) and [`spawnCruiser`](https://github.com/bridge-mind/leonida/blob/c09af18f0a19145930cfb7654498c3ae5e9cba91/src/systems/police/dispatch.ts#L79-L134) build the camera frustum from `projection * view`, sample non-dirt road lanes inside a spawn ring, reject candidates inside the frustum or too close to existing vehicles, and seat driver/crew cleanly (despawning failed seat occupants).

## Integration & Implementation Playbook

1. **Standardize World Coordinates:** Use Y-up world space with XZ footprints (`-Z` north, `+X` east) across both systems. Keep city generation as a static build with a dedicated RNG fork for block filling, and keep the wanted machine strictly on simulation time (`dt` in seconds).
2. **Wire the City Pipeline:**
   - Supply your own road-line definitions, district configs (lot width/depth, vacancy rate, floor bounds, palettes), and landmark footprints.
   - Build road nodes and trimmed strips first, then enumerate and inset grid cells, keeping ground slabs intact even inside reserved landmark zones where regular buildings are suppressed.
   - Start with simple flat-shaded box massing and one static collider per structural volume before adding decorative facades, annexes, or street props.
3. **Wire the Wanted & Dispatch Loop:**
   - Define a data-driven crime table (initial stars, wanted-state stars, witness requirement, per-type cooldown, and hot-scene flag) and emit derived events (vehicle-cop collisions, surviving bullet/melee hits, police vehicle theft) without double-counting lethal hits.
   - Each fixed tick: run the bounded vision sweep on the upcoming timestamp, tick the wanted machine (heat decay → scene expiration/re-entry → sight/grace/search/evasion), then process queued crimes and completed phone reports so they observe the current cached player pose.
   - Reconcile police cruiser count periodically (e.g., once per second) using out-of-frustum lane sampling, retasking existing units on state transitions and releasing them upon returning to `none`.

## Performance Budget, Trade-offs & Verification

- **City Gen Cost & Risks:** Direct scans over $R$ road lines, $C$ grid cells, $P$ candidate lots, and $L$ landmarks take $O(R^2 + 4CR + PL)$ geometric checks; each 6-face indexed box with split normals costs 24 vertices and 36 indices (~912 bytes before engine overhead). Watch out for two subtle quirks: a short road segment elsewhere on the map can inject a global X/Z coordinate that splits a candidate block, and sloped road strips advance horizontally by 3D edge length (verify endpoints on elevated roads before adopting).
- **Wanted Loop Cost & Risks:** With a 4-scene cap, a 0.2 s vision sweep of 4 rays (≤20 raycasts/sec at 60 Hz), and an 8-attempt spawn ring, per-frame overhead is tiny and allocation-free when query buffers are reused. Common bugs include missing Y-height checks causing wrong-floor witnesses, resetting instead of resampling scene occupancy on clear (causing instant re-trigger), and mismatched clocks between vision timestamps and machine time.
- **Verification Checklist:**
  - *City Fixture:* Build four flat streets forming `[0, 80] × [0, 60]` (width 10, sidewalk 2) → assert `[7, 73] × [7, 53]` interior, test an expanded 3-unit landmark buffer at `(37, 13)` vs `(31, 13)` (edge contact must reject), verify tower subdivision triggers at width `65` but not `64`, and confirm identical outputs across repeated fixed-seed runs.
  - *Wanted Fixture:* Trigger a phone report at `(0, 0)` at `t = 0`, verify search radius expansion and slower inside-circle evasion vs outside-circle evasion, confirm clearing at exact evasion threshold, verify standing strictly on the hot-scene rim (`X = 8` for radius `8`) does not re-raise, and confirm stepping inside (`X = 7`) emits one re-raise search event without adding heat.

## Source & Licensing

- **Repository:** [https://github.com/bridge-mind/leonida](https://github.com/bridge-mind/leonida)
- **License:** MIT
