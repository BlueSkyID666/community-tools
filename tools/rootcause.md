---
title: Rootcause
tagline: '2.23 MB pure-Rust/WASM procedural worlds engine: 15 botanical species, 14 WWF biomes, stream-power terrain erosion, water, and impostors.'
kind: tool
category: worlds-terrain
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
- 3d
- procedural-worlds
- terrain
- flora
- biomes
- rust
- wasm
- mcp
license: MIT OR Apache-2.0
repo_url: https://github.com/wrong-nebula/sculta/blob/main/examples/goal-planner/README.md
demo_url: https://wrong.systems/rootcause/
image_url: https://wrong.systems/og/rootcause.png
install_cmd: ''
author:
  github: wrong-nebula
  name: wrong-nebula (wrong.systems)
  url: https://wrong.systems/
verify_note: Reviewed wrong.systems/rootcause documentation and sculta goal-planner integration.
capabilities:
  - procedural-terrain
  - hydraulic-erosion
  - worlds-terrain
  - biome-generation
search_terms:
  - realistic terrain
  - tectonic erosion
  - procedural landscapes
  - heightmap generator
technology:
  - Rust
  - WebAssembly
  - Three.js
threejs_integration: ready
related:
  - hydraulic-erosion
  - directed-desert
  - terrain3d-scatter
---

> Created by **[wrong-nebula](https://github.com/wrong-nebula)** · **[wrong.systems](https://wrong.systems/)**. Community tool listed on Directed Games with full attribution to wrong.systems.

## What it is for (and when you need it)

Building believable outdoor game worlds—mountains carved by real river erosion, cliffs without cracks, forests of distinct tree species that sway in the wind, plus distant low-cost impostor trees so your frame rate doesn't tank—usually requires three separate expensive GUI tools (**SpeedTree** for trees + **Gaea / World Machine** for terrain + engine scatter glue).

**Rootcause** combines procedural **trees/flora, eroded terrain, river/lake water networks, biomes, weather, and distant impostors** into a single **2.23 MB** native / **1.85 MB** WASM headless engine that AI agents and game devs can drive from short declarative scripts (`Rootcause-Pipe`).

## How it is used (step by step)

1. **Author a world or species in `Rootcause-Pipe`:** Pick a seed, target game engine (UE5, Godot, Unity, Blender/glTF), and chain readable operations—for example growing one of **15 botanical species** (`tree("scots_pine", height=13.5) | auto_rig()`), carving ridges with analytical stream-power erosion (`uplift_ridge | erode_analytical`), or populating any of the **14 WWF biomes** (`ecosystem()`).
2. **Automatic physics, wind & ground snapping:** Trees are checked for structural buckling, rigged with **Pivot Painter 2.0** wind data, and scattered across 4 vegetation layers snapped tightly to the terrain surface so nothing floats.
3. **Bake impostors & export engine kits:** Generates PBR `.glb` assets with 2048×2048 texture maps, depth-parallax impostors for distant forests, drop-in shader kits, and a 6-frame lookdev sheet—or streams `.glb` straight into **[Jolteon](https://directedgames.com/tools/jolteon/)** for path-traced previews.
4. **Use via remote MCP or Goal Planner:** Connect AI agents via the remote Streamable HTTP MCP server (`https://wrong.systems/mcp`, compact 359-token schema) or compose multi-engine scenes via Sculta's cross-engine Goal Planner.

> **Source availability note:** Rootcause's standalone source repository is currently private; full documentation, interactive 3D terrain/flora previews, `rootcause.md`, and remote MCP details live at https://wrong.systems/rootcause/.

## Quick start & links

- **Docs, examples & interactive 3D preview:** https://wrong.systems/rootcause/
- **Cross-engine goal-planner guide:** https://github.com/wrong-nebula/sculta/blob/main/examples/goal-planner/README.md
