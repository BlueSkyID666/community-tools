---
title: Dungeon Forge (Three.js Procedural Dungeon)
tagline: Deterministic Three.js procedural dungeon generator with Delaunay/MST+loops graph layouts, BFS room semantics, 5 themes, InstancedMesh, and bloom/tilt-shift FX.
kind: tool
category: level-design
platforms:
  - threejs
  - webgl
tags:
  - threejs
  - procedural-generation
  - dungeon-generator
  - instanced-mesh
  - delaunay
  - roguelike
  - level-design
  - post-processing
license: MIT
repo_url: https://github.com/majidmanzarpour/threejs-procedural-dungeon
demo_url: https://procedural-dungeon.netlify.app
image_url: https://raw.githubusercontent.com/majidmanzarpour/threejs-procedural-dungeon/main/docs/preview.jpg
install_cmd: git clone https://github.com/majidmanzarpour/threejs-procedural-dungeon.git && cd threejs-procedural-dungeon && npm install && npm run dev
author:
  github: majidmanzarpour
  name: Majid Manzarpour (@majidmanzarpour)
  url: https://github.com/majidmanzarpour
agent_prompt: |
  Integrate or adapt Dungeon Forge (majidmanzarpour/threejs-procedural-dungeon) as a procedural 3D dungeon baseline in this Three.js game project.

  Repository: https://github.com/majidmanzarpour/threejs-procedural-dungeon
  Live Demo: https://procedural-dungeon.netlify.app

  1. Read the repository's README and MIT LICENSE first, and inspect its modular generation pipeline (seeded mulberry32 PRNG, room scatter/separation, Delaunay triangulation, MST + loop re-insertion, BFS critical-path room semantics, tile carving, InstancedMesh batching, and theme/post-processing layers).
  2. Propose how to extract the deterministic generator cleanly into a headless data module that outputs room graphs, semantic tags (entrance, combat, elite, treasure, shrine, boss), and tile grids before binding them to our Three.js InstancedMesh renderer and collision/navmesh layer.
  3. Ask me before adding dependencies, changing build scripts, or overwriting existing files.
  4. Verify determinism by generating the same seed twice and asserting identical room graphs, tile counts, and critical-path connectivity, then confirm draw calls and frame time stay within budget on an 80-room layout.
verify_note: Reviewed majidmanzarpour/threejs-procedural-dungeon (MIT, active Three.js repository with live demo).
capabilities:
  - level-design
  - procedural-cities
  - lighting-post-processing
  - reflections
  - living-cities
  - webgpu-optimization
  - lod-impostors
search_terms:
  - level design
  - procedural worlds
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - threejs
  - procedural generation
technology:
  - Three.js
  - WebGL
threejs_integration: ready
related:
  - babylon-js
  - bgfx
  - drei
  - niagara
---

> Open-source project by **[majidmanzarpour](https://github.com/majidmanzarpour)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural dungeons are a staple of roguelikes, dungeon crawlers, and action RPGs, yet most web prototypes either generate disconnected boxes or burn thousands of draw calls placing individual stone meshes. **Dungeon Forge** (`majidmanzarpour/threejs-procedural-dungeon`) is a crisp, MIT-licensed **Three.js** reference and visual generator that builds fully connected, semantically structured 3D dungeons from a single deterministic seed—with zero external texture or model downloads required.

For Directed Games creators and AI coding agents, Dungeon Forge is an ideal starting baseline because every stage of level generation is cleanly separated, observable in real time, and rendered via Three.js `InstancedMesh` so even an 80-room dungeon with ~6,000 floor tiles holds smooth browser frame rates.

## Key Capabilities & Technical Architecture

- **Single-Seed Deterministic Pipeline (`mulberry32`):** One PRNG stream drives room scatter, separation, triangulation, corridor wiring, carving, and prop placement—so sharing a seed number reproduces the exact same floor down to every torch.
- **Graph-Based Connectivity (Delaunay → MST + Selective Loops):** Scattered rooms are shoved apart to remove overlaps, Delaunay-triangulated, reduced to a Minimum Spanning Tree to guarantee 100% reachability, and selectively re-looped with a tunable loopiness slider so players get tactical shortcuts and flanking routes instead of linear dead-end corridors.
- **BFS Critical-Path Room Semantics:** Breadth-first search from the entrance computes depth and difficulty gradients, assigning meaningful level roles (`entrance`, `combat`, `elite`, `treasure`, `shrine`, `boss`) rather than generic empty rooms.
- **Zero-Asset Procedural Themes & Instanced Rendering:** Five built-in themes (**Ancient**, **Molten**, **Frost**, **Grim**, **Verdant**) synthesize canvas textures for stone, cracks, runes, and portals at startup, swapping lighting rigs, liquids (lava, water, miasma), particle effects, and `InstancedMesh` geometry batches.
- **Custom Post-Processing & Debug Overlays:** Ships with a toggleable bloom, separable blur, tilt-shift focus band, color grading, vignette, and film-grain pass alongside live world-space **Delaunay/MST graph overlays**, **difficulty heatmaps**, and per-layer visibility toggles (`props`, `torches`, `particles`, `liquids`, `lights`).

## Integration & Implementation Playbook

1. **Decouple the Data Pipeline From Rendering:** Extract the pure JavaScript stages (`seed → rooms → Delaunay/MST+loops → BFS semantics → 2D tile grid`) into a standalone module so gameplay logic, enemy spawners, and collision/navmesh builders consume the exact same dungeon data as Three.js.
2. **Preserve Coordinate & Seed Contracts:** Keep tile dimensions, grid origin, and `mulberry32` call order fixed so saved runs, seeded daily challenges, and multiplayer clients reconstruct identical layouts.
3. **Swap in Custom GLB Props or Directed Packages:** Replace or augment the primitive procedural props with watertight GLBs modeled in **[Sculta](/tools/sculta/)** and conditioned in **[Hullyeah](/tools/hullyeah/)**, or export the generated layout JSON into **[Directed Workbench](/tools/workbench/)** for hand-authored boss rooms.
4. **Wire Navigation & Lighting:** Feed the carved walkable tile grid directly into **[recast-navigation-js](/tools/recast-navigation-js/)** or **[Yuka](/tools/yuka/)** for NPC pathing, and pair with **[Directed Lighting](/packages/directed-lighting/)** or **[postprocessing](/tools/postprocessing/)** if you upgrade to a WebGPU renderer.

## Performance Budget, Trade-offs & Verification

- **Batching Discipline:** Keep floor tiles, walls, pillars, and theme props inside `InstancedMesh` pools; watch dynamic point-light counts (torches) on mobile GPUs and prefer baked/clustered lighting or emissive sprites for distant flames.
- **Verification Checklist:**
  - Confirm two runs with the same numeric seed produce byte-identical room positions, corridor graphs, and tile grids.
  - Verify BFS reachability hits 100% of carved rooms across 50 random seeds and multiple room-count / loopiness settings.
  - Profile an 80-room dungeon with overlays off and verify draw calls, triangle counts, and 60 FPS frame pacing with post-processing toggled both on and off.

## Source & Licensing

- **GitHub Repository:** https://github.com/majidmanzarpour/threejs-procedural-dungeon
- **Live Interactive Demo:** https://procedural-dungeon.netlify.app
- **License:** MIT
