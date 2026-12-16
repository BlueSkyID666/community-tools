---
title: Clipen
tagline: 750 KB pure-Rust/WASM headless 2D NURBS CAD, SVG, .ai, and PNG-to-Bezier vector engine for AI agents—CLI, Browser Studio, and MCP.
kind: tool
category: vector-2d
platforms:
  - universal
  - threejs
  - godot
  - unity
  - rust
tags:
- 2d
- vector
- svg
- cad
- ui-assets
- rust
- wasm
- mcp
license: MIT OR Apache-2.0
repo_url: https://github.com/wrong-nebula/clipen
demo_url: https://wrong.systems/clipen/
image_url: https://raw.githubusercontent.com/wrong-nebula/clipen/main/assets/readme_hero.png
install_cmd: brew install wrong-nebula/tap/clipen
author:
  github: wrong-nebula
  name: wrong-nebula (wrong.systems)
  url: https://wrong.systems/
verify_note: Reviewed wrong-nebula/clipen repository and wrong.systems documentation.
capabilities:
  - vector-2d
  - 2d-graphics
  - character-realism
  - skeletal-rigging
  - crowd-npcs
  - navmesh-pathfinding
  - living-cities
search_terms:
  - 2D vector graphics
  - SVG CAD
  - realistic characters
  - 3D avatars
  - ambient NPCs
  - crowd simulation
  - vector
  - svg
  - cad
  - ui assets
technology:
  - Three.js
  - Godot
  - Unity
  - Rust
  - WebAssembly
threejs_integration: ready
related:
  - recastnavigation
  - tracery
  - ink
  - pixijs
---

> Created by **[wrong-nebula](https://github.com/wrong-nebula)** · **[wrong.systems](https://wrong.systems/)**. Community tool listed on Directed Games with full attribution to wrong.systems.

## What it is for (and when you need it)

Games need sharp 2D art everywhere—**HUD icons, faction emblems, minimap symbols, decals, signage, title logos, and clean 2D cross-sections** to extrude into 3D shapes. Asking an AI agent to hand-write raw SVG path math burns huge numbers of tokens and frequently produces crooked curves or self-intersecting shapes, while automating Adobe Illustrator requires a multi-gigabyte desktop suite.

**Clipen** is a **~750 KB** pure-Rust/WASM headless 2D vector CAD and illustration engine that replaces both raw SVG hacking and heavyweight desktop vector apps. It uses **~13× fewer LLM tokens** than raw SVG, traces raster PNG logos into clean Bezier vectors locally, and exports 11 production formats identically across native CLI, WebAssembly, and browser.

## How it is used (step by step)

1. **Try in the browser or install locally:** Open the **Browser Studio** (`https://wrong-nebula.github.io/clipen/`) to edit live examples or drag-and-drop `.png`/`.svg`/`.ai` files with zero install—or install via Homebrew (`brew install wrong-nebula/tap/clipen`) and wire `clipen mcp` into your coding agent.
2. **Draw with `Clipen-Pipe` or trace a PNG:** Describe precision shapes (NURBS curves, arcs, gears, fillets, 10-mode Pathfinder booleans, 15 Illustrator envelope warps, grids, symmetry, gradients, and `.ttf` typography) or run `clipen trace` to convert an AI-generated PNG icon/logo into clean vector curves.
3. **Inspect with automatic audit sheets:** Run `--strict` (or `clipen repair --fix`) to catch self-intersections and render a 4-panel visual audit PNG with zero GPU needed.
4. **Export for 2D UI or extrude straight into 3D:** Export compact/CSS-deduped `.svg`, modern or classic `.ai`, print `.pdf`, CAD `.dxf`, antialiased `.png`, or a **Sculta/Forma 2D→3D CAD extrusion script** (`extrude2d`) to turn flat emblems and brackets straight into 3D game props.

## Quick start & links

- **Try live in Browser Studio (WASM, no install):** https://wrong-nebula.github.io/clipen/
- **Docs & benchmarks:** https://wrong.systems/clipen/
- **GitHub:** https://github.com/wrong-nebula/clipen
