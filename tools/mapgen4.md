---
title: mapgen4
tagline: TypeScript procedural world-map generator combining painted elevation constraints, mountain-distance shaping, and windward rain-shadow climate sweeps.
kind: library
category: worlds-terrain
platforms:
  - universal
  - webgl
tags:
- map-generation
- procgen
- terrain
- rain-shadow
- delaunay
- dual-mesh
- typescript
- worldbuilding
license: Apache-2.0
repo_url: https://github.com/redblobgames/mapgen4
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/redblobgames/mapgen4.git
author:
  github: redblobgames
  name: Red Blob Games (Amit Patel)
  url: https://github.com/redblobgames
agent_prompt: |
  Integrate or port the procedural world-map elevation and rain-shadow climate generator from https://github.com/redblobgames/mapgen4 into my worldbuilding or game pipeline.
  1. Read the upstream README and Apache-2.0 LICENSE first.
  2. Inspect `mesh.ts` (`makeMesh`, `t_peaks`), `generate-points.ts` (`choosePoints`), and `map.ts` (`calculateMountainDistance`, `precalculateNoise`, `windAngleDeg`, `constraintAt`, `mountain_slope`, `assignRegionElevation`, `assignRainfall`, `assignRivers`, `assignMoisture`).
  3. Ask before adding dependencies or overwriting existing terrain files, and confirm whether I need the full interactive browser app or a headless TypeScript/Rust/C# biome-and-heightmap generator.
  4. Preserve dirty-stage caching (mountain distance on seed/jaggedness change, 6 noise bands on seed change, wind sort on angle change, rainfall after elevation), strictly upwind neighbor averaging for orographic rain shadows, and the coastal negative-incident region rule (`-0.001`).
  5. Verify with exact numeric fixtures: constant paint `0.5`, zero noise, `hillHeight=0.125`, `sharpness=6`, `distance=1` must yield triangle elevation `0.28125`; the 3-region wind path (`x=0,1,2`, `wind=0°`, `elev=-0.5, 0.75, 0`, first boundary, `raininess=evap=shadow=0.5`) must yield exports `(1.25, 0.75, 0.75)` and rainfall `(0, 0.875, 0.375)`.
verify_note: Reviewed redblobgames/mapgen4 dual-mesh loader, mountain-distance BFS, elevation blending, and windward rain-shadow sweep at commit 860a3ae.
capabilities:
  - procedural-terrain
  - worlds-terrain
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - hydraulic-erosion
  - foliage-vegetation
search_terms:
  - open world terrain
  - procedural environments
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - realistic vegetation
  - procedural foliage
technology:
  - WebGL
  - TypeScript
threejs_integration: adaptation
related:
  - godot-voxel
  - scatter
  - solar-system
  - lygia
---

> Open-source project by **[redblobgames](https://github.com/redblobgames)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Pure noise heightmaps are hard to art-direct: you cannot easily sketch "put an inland sea here and a mountain range blocking monsoon rain there" without fighting random seeds. **mapgen4** by Amit Patel (Red Blob Games) solves this with a fast, artist-steerable procedural world generator over a Delaunay/Voronoi dual mesh: designers paint coarse elevation constraints, while the engine synthesizes jagged mountain ridges, multi-octave coastlines, and physically intuitive **windward rainfall + leeward rain shadows** in real time.

For Directed Games creators designing open worlds, strategy maps, or biome layouts—including arid leeward basins for **Directed Desert** or coastal archipelagos for **Directed Ocean**—mapgen4's clean TypeScript pipeline is effortless to port into build-time world editors or browser Three.js terrain generators.

## Technical Architecture & Key Source Files

mapgen4 builds on a closed half-edge triangular mesh paired with dual polygonal regions, caching intermediate stages so painting terrain or spinning the wind compass recomputes only affected passes:

- **Dual Mesh & Seeded Poisson Point Layout:** [`mesh.ts`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/mesh.ts#L17-L62) (`makeMesh`, `t_peaks`) builds Delaunay connectivity with ghost boundary triangles and identifies one seed triangle per mountain region, while [`generate-points.ts`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/generate-points.ts#L39-L72) (`choosePoints`) distributes boundary, mountain, and interior points in a `1000 × 1000` domain via two seeded Poisson passes.
- **Perturbed Mountain Distance & 6-Band Noise Cache:** [`map.ts`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/map.ts#L40-L80) computes `calculateMountainDistance` using a FIFO breadth-first wave adding `spacing * (1 + jaggedness * (U1 - U2))` per hop (note: upstream initializes distances to `-1` without zeroing seeds, creating organic ridge perturbation—do not swap in exact Dijkstra if seeking byte-for-byte parity) and caches six simplex noise octaves (`n0, n1, n2, n4, n5, n6`) in `precalculateNoise`.
- **Paint-Driven Elevation Blending:** [`constraintAt`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/map.ts#L132-L165), [`mountain_slope`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/map.ts#L166-L199), and [`assignRegionElevation`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/map.ts#L201-L240) bilinearly sample the `N × N` paint canvas, perturb coastlines with `(1 - e⁴) * (n4 + n5/2 + n6/4)`, blend hill height `H` and mountain ridge `M = max(0.01, 1 - 16 * dist / 2^sharpness)` by weight `e²` on land (or scale by `oceanDepth + n1` underwater), clamp to `[-1, 1]`, and average incident triangles per region—forcing any coastal region touching a negative triangle to `-0.001` if its average would otherwise be non-negative.
- **Upwind-to-Downwind Rain-Shadow Sweep:** [`windAngleDeg`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/map.ts#L83-L116), [`assignRainfall`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/map.ts#L242-L290), and [`assignMoisture`](https://github.com/redblobgames/mapgen4/blob/860a3ae1c3594abbbf6fc1536ea52500d555119b/map.ts#L349-L384) project regions onto `(cos θ, sin θ)`, sort upwind-to-downwind, average strictly upwind exported humidity, inject ocean evaporation and boundary humidity (`1.0`), and apply orographic rain loss `L = rainShadow * max(0, H - (1 - elev))` so tall mountains wring moisture out on their windward slopes and cast dry deserts downwind.

## Integration & Implementation Playbook

1. **Preserve Closed Dual-Mesh Topology:** Assign integer IDs to triangles, regions, and directed half-edges (3 consecutive sides per triangle) with ghost triangles closing the outer hull so every interior vertex has a closed incident ring.
2. **Wire Dirty-Flag Stage Caching:** Recompute `mountainDistance` only when `seed` or `jaggedness` changes; rebuild the 6 normalized noise bands (`p = (pos - 500) / 500`, sampled at `f*p + b`) only on `seed` change; re-sort wind order only on `windAngleDeg` change; and recompute rainfall whenever elevation or wind updates. In production fallback paths where no mountain seeds exist, use the hill component alone instead of treating `-1` as a valid distance.
3. **Sample Paint Grids Carefully:** Normalize triangle coordinates by `1000`, scale by `N - 1`, and clamp to `[0, N - 2]` before flooring for bilinear interpolation (preserving upstream's continuous clamping behavior, or adjust explicitly if you want the final row/column reached directly).
4. **Feed Climate Into Biomes & Rivers:** Consume per-region `(elevation, rainfall)` directly for biome classification (desert, steppe, forest, alpine), or average corner-region rainfall per triangle to seed river flow—noting that river carving (`assignRivers`) can lower triangle elevations after rainfall is computed.

## Performance Budget, Trade-offs & Verification

- **Memory & Scaling:** Core `float32` / `int32` map arrays occupy roughly `32T + 20R` bytes (`T` triangles, `R` regions), making 20,000-triangle continents fit comfortably under 1 MB of numeric buffers. Noise precomputation runs `6T` evaluations once per seed; mountain FIFO checks 3 neighbors per triangle; elevation and rainfall walks touch `3T` incidences; wind sorting costs `O(R log R)` only when wind direction rotates.
- **Common Pitfalls:**
  - *Reversed rain shadows:* Verify the wind projection sign `(cos θ, sin θ)` and ensure humidity averages only neighbors with *strictly smaller* projected coordinates (preventing tie-order dependence).
  - *Unbounded humidity:* Upstream does not clamp humidity or rainfall—keep `evaporation` and `raininess` within sane parameter bounds (start around `0.5`).
  - *Broken incident rings:* Unmatched opposite half-edges or unclosed ghost boundaries cause infinite loops during region-ring walks; validate topology before generation.
- **Verification Checklist:**
  - *Elevation Formula Check:* With constant paint `0.5`, zero noise, `hillHeight = 0.125`, `sharpness = 6`, and `distance = 1`, assert `H = 0.125`, `M = 0.75`, weight `0.25`, and exact triangle elevation `0.28125`. Also verify incident heights `(-0.25, 0.25, 0.5)` clamp region height to `float32(-0.001)`.
  - *Rain-Shadow Sweep Check:* On a 3-region chain at `x = 0, 1, 2` (`wind = 0°`, `elev = -0.5, 0.75, 0`, first region flagged boundary, `raininess = evaporation = rainShadow = 0.5`), assert exact exported humidities `(1.25, 0.75, 0.75)` and rainfall `(0, 0.875, 0.375)`. Confirm two adjacent regions tied in projected `x` do not leak moisture across the tie.

## Source & Licensing

- **Repository:** [redblobgames/mapgen4](https://github.com/redblobgames/mapgen4)
- **License:** Apache-2.0 — permissive for commercial and indie games; retain upstream copyright, license, and NOTICE attributions.
