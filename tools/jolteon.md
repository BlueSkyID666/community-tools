---
title: Jolteon
tagline: 1.0 MB zero-dependency pure-Rust/WASM headless 3D OpenPBR renderer & path tracer with optional Apple Metal 3 and Vulkan GPU backends.
kind: tool
category: rendering-lighting
platforms:
  - universal
  - rust
tags:
- 3d
- renderer
- path-tracing
- openpbr
- rust
- wasm
- metal
- vulkan
license: MIT
repo_url: https://github.com/wrong-nebula/jolteon
demo_url: https://wrong.systems/jolteon/
image_url: https://raw.githubusercontent.com/wrong-nebula/jolteon/main/assets/01_hero.png
install_cmd: git clone https://github.com/wrong-nebula/jolteon.git && cd jolteon && cargo build --release --bin jolteon --bin jolteon-mcp
author:
  github: wrong-nebula
  name: wrong-nebula (wrong.systems)
  url: https://wrong.systems/
verify_note: Reviewed wrong-nebula/jolteon repository and wrong.systems documentation.
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
  - image-to-3d
  - 3d-modeling
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - AI 3D asset generation
  - GLB pipeline
  - renderer
  - path tracing
  - openpbr
  - rust
  - wasm
technology:
  - Rust
  - WebAssembly
  - Blender
  - Vulkan
threejs_integration: ready
related:
  - 3dgrut
  - falcor
  - kajiya
  - nrd
---

> Created by **[wrong-nebula](https://github.com/wrong-nebula)** · **[wrong.systems](https://wrong.systems/)**. Community tool listed on Directed Games with full attribution to wrong.systems.

## What it is for (and when you need it)

When you or an AI agent build 3D models, items, icons, or environments, you constantly need **fast, clean renders**—to check whether lighting and materials actually look right, generate store/inventory thumbnails, inspect multi-view turnarounds, or render high-quality path-traced shots. Firing up full Blender Cycles (nearly 1 GB) or headless Chrome + Three.js (~1.5 GB) just to take a picture of a `.glb` is slow and brittle.

**Jolteon** is a **~1.0 MB** zero-dependency headless 3D renderer and OpenPBR path tracer built for automated pipelines and AI agents. It works deterministically on plain CPU out of the box (even on servers with no GPU) and supports optional **Apple Metal 3** and **Vulkan 1.2** hardware ray tracing when you want blazing-fast path-traced beauty renders.

## How it is used (step by step)

1. **Build the CLI & MCP server:** Compile the pure-Rust binary (`cargo build --release --bin jolteon --bin jolteon-mcp`)—add `--features gpu` for Metal 3 on macOS or Vulkan 1.2 on Windows/Linux.
2. **Pipe any 3D model straight in:** Feed `.glb`, `.obj`, `.stl`, or a 6-line `Jolteon-Pipe` lighting script directly over stdin or CLI:
   ```
   cat part.glb | jolteon render - --format glb --mode pt --spp 32 --backend gpu --out beauty.png
   ```
3. **Pick your speed/quality tier:** Choose `realtime`, `fast`, or `pt` (full OpenPBR v1.1.2 path tracing with a 7 KB neural ray reconstructor).
4. **Let AI agents verify renders mathematically:** With `--strict`, Jolteon runs a 9-invariant render oracle (~95 tokens) so coding agents catch clipping, black frames, or broken lighting automatically rather than guessing from pixels.

## How it fits with other tools

Jolteon is the lookdev & rendering stage for the wrong.systems stack (and Directed Workbench's multi-view visual review): pipe finished assets directly from **[Sculta](https://directedgames.com/tools/sculta/)**, **[Hullyeah](https://directedgames.com/tools/hullyeah/)**, **[BoneDry](https://directedgames.com/tools/bonedry/)**, or **[Rootcause](https://directedgames.com/tools/rootcause/)**.

## Quick start & links

- **Docs & benchmarks:** https://wrong.systems/jolteon/
- **GitHub:** https://github.com/wrong-nebula/jolteon
