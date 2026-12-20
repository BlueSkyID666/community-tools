---
title: libtcod
tagline: Symmetric grid shadowcasting field-of-view and procedural hydrology, climate, and biome world-map generator in C/C++.
kind: library
category: gameplay-physics
platforms:
  - universal
  - cpp
tags:
  - shadowcasting
  - field-of-view
  - ai-perception
  - worldgen
  - erosion
  - biomes
  - roguelike
license: BSD-3-Clause
repo_url: https://github.com/libtcod/libtcod
demo_url: ""
image_url: https://repository-images.githubusercontent.com/70093479/ad970780-83a9-11eb-9d5b-534e5a029dee
install_cmd: git clone https://github.com/libtcod/libtcod.git
author:
  github: libtcod
  name: libtcod
  url: https://github.com/libtcod
agent_prompt: |
  First read the README and BSD-3-Clause license in libtcod/libtcod.
  This repository provides two distinct, widely reusable game-dev techniques—inspect the files matching the user's goal:
  1. Symmetric Grid Shadowcasting FOV (AI sight): `src/libtcod/fov_symmetric_shadowcast.c` (`quadrant_table`, `scan`, `TCOD_map_compute_fov_symmetric_shadowcast`).
  2. Procedural World Map (heightfield, wind rainfall, erosion, coastal rivers, climate/biomes): `samples/worldgen/util_worldgen.cpp` (`biomeDiagram`, `setLandMass`, `buildBaseMap`, `smoothMap`, `erodeMap`, `MUDSLIDE_COEF`, `generateRivers`, `computePrecipitations`, `smoothPrecipitations`, `computeTemperaturesAndBiomes`, `generate`).
  Either integrate libtcod directly in C/C++/Python or port the chosen algorithm cleanly into the user's stack (e.g. TypeScript/WebGPU, Rust, or Godot). When porting FOV, clear output masks explicitly before scanning and use an explicit stack on deep grids; when porting worldgen, avoid the upstream `getPrecipitations` accessor bug (which samples altitude instead of precipitation) and bound the coastal river search to `W*H` probes.
  Ask before adding dependencies or modifying existing map or AI perception structures.
  Verify FOV with a 5x1 wall fixture (`[1,0,0,0,0]` with R=3, wall lighting off), 5x5 open/radius-2 strict cutoff checks, and symmetry around an axial wall; verify worldgen with the 5-height shoreline histogram remap (`[0,0.2,0.4,0.6,0.8]` -> `q=52/255`), equator biome classification (tropical evergreen forest at 30°C), and isolated 3-cell wind sweep checks.
verify_note: Reviewed libtcod/libtcod symmetric shadowcasting C implementation and C++ heightfield hydrology/climate world generator.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - weather-precipitation
  - wind-simulation
  - procedural-terrain
  - hydraulic-erosion
  - foliage-vegetation
  - lighting-post-processing
search_terms:
  - game physics
  - gameplay systems
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - realistic vegetation
  - procedural foliage
  - cinematic lighting
  - post-processing
technology:
  - C++
  - TypeScript
threejs_integration: reference
related:
  - ecctrl
  - tiny-cuda-nn
  - godot-voxel
  - lygia
---

> Open-source project by **[libtcod](https://github.com/libtcod)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Grid-based tactical stealth, roguelikes, strategy games, and procedural overworlds rely on two classic systems: **symmetric line-of-sight** (so if an enemy can see the player, the player can always see the enemy back) and **climate-driven continent generation** (so mountains cast rain shadows and biomes feel earned rather than random). **libtcod** is the gold-standard BSD-licensed C/C++ roguelike toolkit housing reference implementations of both.

Whether you use libtcod directly or have a coding agent port its clean C/C++ algorithms into TypeScript, Rust, or **Directed Desert** / **Directed Workbench** world-building pipelines, both modules are compact, dependency-light, and straightforward to verify mathematically.

## Technical Architecture & Key Source Files

### 1. Symmetric Grid Shadowcasting (AI Sight & Fog-of-War)

Unlike asymmetric raycasting or older octant shadowcasters where an enemy in a doorway can see a player who cannot see them back, libtcod's symmetric shadowcaster guarantees mutual visibility for transparent tiles by enforcing a stricter center-within-cone rule on floors while clipping occlusion cleanly at tile edges.

- **Quadrant Transforms & Slope Splitting:** [`quadrant_table`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/src/libtcod/fov_symmetric_shadowcast.c#L47-L87), [`scan`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/src/libtcod/fov_symmetric_shadowcast.c#L93-L137), and [`TCOD_map_compute_fov_symmetric_shadowcast`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/src/libtcod/fov_symmetric_shadowcast.c#L139-L178) launch four independent quadrants at depth `1` with slope bounds `[-1, +1]`, mapping `(d, c)` to `(d, c)`, `(c, d)`, `(-c, -d)`, and `(-d, -c)`. Each row tests candidate columns from $\lfloor d \cdot \text{low} + 0.5 \rfloor$ through $\lceil d \cdot \text{high} - 0.5 \rceil$. Opaque tiles are always marked when reached; transparent tiles are marked only when $d \cdot \text{low} \le c \le d \cdot \text{high}$. Transitions between floor and wall split the sector at edge slope $(c - 0.5)/d$, spawning a child row at $d + 1$ on floor-to-wall transitions and raising `low` on wall-to-floor transitions.
- **Post-Scan Radius & Wall Filtering:** Distance and wall visibility are applied as a whole-grid post-pass after all four quadrants complete: positive radius $R$ clears tiles with $dx^2 + dy^2 \ge R^2$ (strictly excluding exact distance $R$), and disabling wall lighting clears opaque entries. Note that the upstream function does *not* pre-clear the output buffer—callers must zero the mask first for fresh visibility.

### 2. Heightfield Hydrology, Wind Rainfall & Biome World Generator

libtcod's `worldgen` sample demonstrates a complete multi-stage planetary map pipeline that turns random hills and fBm noise into eroded continents with rain shadows, coastal rivers, and Whittaker-style climate biomes:

- **Terrain Shaping & Land-Fraction Histogram Remap:** [`buildBaseMap`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L300-L331), [`setLandMass`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L260-L298), [`smoothMap`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L354-L383), and [`generate`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L1192-L1251) sum 600 random hills and 10-octave 2D fBm, build a 256-bin histogram to locate the 40% water / 60% land quantile $q$, remap sea level to `0.12`, and cube land elevation above sea level to carve coastal plains and dramatic mountain ranges.
- **Four-Wind Orographic Rainfall:** [`computePrecipitations`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L854-L913), [`lowResMap`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L923-L964), and [`smoothPrecipitations`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L966-L1020) sweep moisture across all four cardinal wind directions—replenishing `+0.03` over water and dumping $M(0.01 + 2d)$ onto flat or rising slopes ($d \ge 0$) to form realistic leeward rain shadows—before injecting an equatorial wet band and smoothing via 8×8 block upsampling.
- **Hydraulic Erosion, Mudslides & Branching Rivers:** [`erodeMap`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L385-L444) and [`MUDSLIDE_COEF`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L451-L490) run five passes of rainfall-weighted downhill carving and simultaneous thermal/mudslide relaxation. Separately, [`generateRivers`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L676-L724), [`newNode`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L725-L749), and [`riverId`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L1154-L1164) grow coastal branching river trees that raise adjacent soil moisture.
- **Latitude-Altitude Temperature & Biome Table:** [`biomeDiagram`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L45-L91), [`getClimateFromTemp`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L823-L846), [`computeTemperaturesAndBiomes`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L1022-L1054), [`computeColors`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L1105-L1119), and [`getPrecipitations`](https://github.com/libtcod/libtcod/blob/6168f3f432ca449f98ef7217460200fa0086a82e/samples/worldgen/util_worldgen.cpp#L227-L258) map latitude + elevation-lapse temperature (`-5, 5, 15, 20 °C` cutoffs) and 5 normalized moisture columns onto 11 biomes from tundra and cold desert to savanna, temperate forest, and tropical evergreen forest.

## Integration & Implementation Playbook

1. **Porting Symmetric FOV:**
   - Validate grid bounds (`0 <= x < W, 0 <= y < H`) and observer coordinates before writing anything; zero the visibility mask before every fresh scan.
   - Replace deep recursion with an explicit row-frame stack on large maps, saving the parent's loop column and slope bounds across floor-to-wall splits.
   - Use wide integer arithmetic for $dx^2 + dy^2 \ge R^2$, keep AI hearing/sound propagation in a separate system, and refresh affected observers whenever doors open or units move before running AI target queries.
2. **Porting World Map Generation:**
   - Own fresh per-run rasters (`elevation`, `secondary_height`, `rainfall`, `temperature`, `biome`, `river_id`) indexed `x + y * W` with a borrowed seeded RNG (avoiding function-static river ID counters).
   - Follow the stage sequence: hills + fBm → shoreline quantile remap (`h < 0.12` = water) → four-wind rainfall & equatorial band → 5× erosion + mudslide → 3×3 smoothing & re-remap → bounded coastal river search (cap probes at `W * H` so all-land maps terminate cleanly) → precipitation polish → temperature & biome lookup.
   - Do **not** copy the upstream `getPrecipitations` accessor bug (which accidentally reads altitude instead of precipitation); feed normalized rainfall directly into biome classification, and mask water cells (`h < 0.12`) at render time.

## Performance Budget, Trade-offs & Verification

- **FOV Cost & Pitfalls:** Two unpacked byte masks use $2WH$ bytes, explicit stack depth is $O(\max(W, H))$, and an open $(2D+1)^2$ map performs $4D(D+2)$ candidate visits plus a $WH$ clear and post-filter. Watch for stale visibility bits leaking behind walls if the caller forgets to clear the mask, and remember that tiles at *exact* radius $R$ are excluded by design.
- **Worldgen Cost & Pitfalls:** For $N = WH$ cells, storing rasters takes ~31$N$ bytes; four wind sweeps touch $4N$ cells and five erosion passes inspect up to $80N$ neighbor slots plus walk lengths; each river attempt runs up to 20,100 tree-node distance comparisons. Note that coastal rivers grow heuristically toward random targets rather than following downhill erosion valleys, so inspect river marks separately from drainage arrows.
- **Verification Checklist:**
  - *FOV:* On a cleared `5×1` grid with observer `(0,0)`, opaque wall `(1,0)`, `R = 3`, wall lighting off, assert exact output `[1,0,0,0,0]` (and confirm a deliberately un-cleared bit at `(2,0)` survives only when bypassing the fresh-mask wrapper). On a cleared `5×5` open grid from `(2,2)`, confirm `R = 0` lights all 25 tiles while `R = 2` lights only the central `3×3`. Place wall `(2,2)` with observer `(1,2)` and wall lighting on: confirm `(3,1)` and `(3,3)` are visible while `(3,2)` is shadowed.
  - *Worldgen:* Remap `[0, 0.2, 0.4, 0.6, 0.8]` and assert `q = 52/255` with exactly 3 land cells; verify an equator cell at `h = 0.12` and moisture `1.0` yields `30 °C` and tropical evergreen forest; test a 3-cell wind sweep `[0.10, 0.20, 0.30]` (initial `M = 1`) for exact rainfall `[0, 0.2163, 0.170877]`; run on an all-land map to verify guarded river search exits cleanly with zero marks.

## Source & Licensing

- **Repository:** [https://github.com/libtcod/libtcod](https://github.com/libtcod/libtcod)
- **License:** BSD-3-Clause
