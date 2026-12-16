---
title: Humanoit
tagline: Browser-based Three.js 3D character editor uniting body and face sculpting, strand hair grooming, 2D garment patterns, MCP control, and GLB/OBJ export.
kind: tool
category: modeling-cad
platforms:
  - threejs
  - webgl
  - universal
  - godot
  - unity
  - unreal
tags:
  - characters
  - threejs
  - sculpting
  - hair-groom
  - clothing
  - glb
  - mcp
  - animation
license: MIT
engine_version: Node.js 22.12+, Three.js 0.181, Chrome / Edge
repo_url: https://github.com/azakhary/humanoit
demo_url: https://humanoit.dev
image_url: https://raw.githubusercontent.com/azakhary/humanoit/main/docs/images/editor.webp
install_cmd: git clone https://github.com/azakhary/humanoit.git && cd humanoit && npm ci && npm run dev
author:
  github: azakhary
  name: Avetis Zakharyan
  url: https://github.com/azakhary
verify_note: Reviewed azakhary/humanoit MIT codebase (Three.js 0.181 + React 19 + Vite 7), local Companion service, bundled stdio MCP server, GLB/OBJ/CSV exporters, and LICENSES.md asset-pack boundaries.
agent_prompt: |
  Set up azakhary/humanoit (https://github.com/azakhary/humanoit) alongside this project for local browser-based 3D character sculpting, strand hair grooming, pattern-based garment design, and rigged GLB/OBJ export.

  1. Brief me first on Humanoit's prerequisites (Node.js 22.12+, desktop Chrome or Edge, required local Companion process on 127.0.0.1:5868, ~440 MB initial package download) and licensing split: original code, docs, and Soft Porcelain v1 skin maps are MIT, while separately downloaded character packs, rigs, and optional solvers (Epic/OpenRigLogic terms, Apache-2.0 Momentum Human Rig & AnyHair, GPL-3.0-or-later NeDO Blender cloth integration, noncommercial research-only SAFE-Hair) carry their own terms in `LICENSES.md`.
  2. Read `README.md`, `LICENSES.md`, `docs/companion.md`, and `docs/browser-and-mcp.md` before installing dependencies, starting Companion, or exporting assets for commercial use.
  3. Ask before running `npm ci`, starting Companion, downloading the ~440 MB character packages, installing optional native cloth/hair solvers, or registering Humanoit's local stdio MCP server (`mcp/server.mjs`).
  4. Verify the checkout first with `npm run test:public` (no character packs required), then launch `npm run dev` at `http://localhost:5848/editor` (or connect to `https://humanoit.dev`) and walk me through Companion pairing and Projects folder selection.
  5. When exporting a character (`Rigged model` GLB, `Animation rig` neutral GLB, or `Surface model` OBJ), check `LICENSES.md` for embedded asset terms and validate the `.glb` in directedgames.com/viewer/ before importing it into our game.
capabilities:
  - character-sculpting
  - hair-groom
  - cloth-simulation
  - skeletal-rigging
  - animation-export
search_terms:
  - 3D character creator
  - realistic characters
  - strand hair grooming
  - 2D garment patterns
  - MetaHuman alternative
  - Marvelous Designer open source
technology:
  - Three.js
  - WebGL
  - React
  - Node.js
  - MCP
threejs_integration: ready
feature_compat:
  glb-export: native
  character-sculpting: native
  cloth-simulation: experimental
  mcp-control: native
related:
  - charbaby
  - mesh-2-hair
  - meshtailor
  - nedo
benchmarks: "Browser Three.js 0.181 editor exporting rigged GLB, neutral animation-rig GLB, OBJ, and CSV measurements."
---

> Open-source 3D character editor by **[Avetis Zakharyan](https://github.com/azakhary)** under the **MIT license** (original code, docs, and Soft Porcelain v1 texture maps; separately downloaded character packs and optional solvers carry their own upstream licenses in [`LICENSES.md`](https://github.com/azakhary/humanoit/blob/main/LICENSES.md)).

## What It Does

**Humanoit** brings three character-art pipelines—parametric body and face sculpting, strand-based hair grooming, and 2D pattern-based garment design & draping—into a single browser-based **Three.js** editor (`React 19` + `Vite 7` + `three 0.181`), paired with a local **Humanoit Companion** service.

Instead of bouncing meshes across separate sculpting, grooming, and cloth apps, you can sculpt facial landmarks and hands, comb and tint individual hair locks, edit 2D clothing panels with pleats and fabric simulation, preview animations, and adjust body proportions while re-checking garment fit in one `.humanoit` project.

## Key Capabilities

- **Parametric Body, Face & Hand Sculpting**: Pin body measurements (such as Height) while editing proportions, sculpt facial landmarks with symmetry and depth dragging, preview expressions, switch between Studio / Clay / Wire viewport modes, and measure hand proportions and raised fingernails with overlap checks.
- **Strand-Based Hair Studio (`src/hair-studio/`)**: Choose built-in hairstyles, groom and tint individual locks, and optionally enable local portrait-to-3D hair generation via Companion (noncommercial research terms apply to SAFE-Hair).
- **2D Pattern Garment Editor & Cloth Simulation (`src/clothing/`)**: Pick starter outfits, edit 2D front/back pattern panels and pleats alongside the live 3D fit, dye garment materials, and optionally run local GPU/CPU cloth settling (Metal/MLX on Apple Silicon, Warp CUDA/CPU on Windows x64) via Companion.
- **Game-Ready Exports**:
  - **Editable project (`.humanoit`)** preserving wardrobe and character settings
  - **Rigged model (`.glb`)** in the current pose with visible wardrobe
  - **Animation rig (`.glb`)** in neutral pose with selected animation clips
  - **Surface model (`.obj`)**, **Measurements (`.csv`)**, and **Viewport render (`.png`)**
- **Local Companion & Opt-In MCP Server (`companion/`, `mcp/`)**: Companion runs on `127.0.0.1:5868` to prepare character packages and native solvers while projects stay in a user-selected local folder. An opt-in stdio MCP bridge (`mcp/server.mjs`) lets local AI coding assistants inspect outfit/hair state and control panels or dyes after explicit one-time pairing.

## Quick Start

Requires **Node.js 22.12+** and desktop **Chrome** or **Edge**.

```sh
git clone https://github.com/azakhary/humanoit.git
cd humanoit
npm ci
npm run test:public   # Runs unit tests without downloading character packs
npm run dev           # Starts the local editor at http://localhost:5848/editor
```

On first launch, follow the in-editor **Companion** prompt in a second terminal to connect on loopback, approve the editor origin, download the initial editor packages (~440 MB), and pick a local Projects folder. You can also try the hosted web editor at **[humanoit.dev](https://humanoit.dev)** with Companion running locally.

## Licensing & Provenance Note

Humanoit's own source code, documentation, and the three **Soft Porcelain v1** skin texture maps (`color.png`, `gray.png`, `normal.png`) are licensed under **MIT**. Separately downloaded character packs, rigs, and optional solvers—such as the Apache-2.0 Momentum Human Rig & AnyHair solver, Unreal Engine / OpenRigLogic character pack components, GPL-3.0-or-later NeDO Blender cloth integration, and noncommercial-research SAFE-Hair weights—retain their own terms. Review **[LICENSES.md](https://github.com/azakhary/humanoit/blob/main/LICENSES.md)** before redistributing projects or exported meshes.

## Links

- **Hosted Editor:** https://humanoit.dev
- **Source Repository:** https://github.com/azakhary/humanoit
- **Editor Guide:** https://github.com/azakhary/humanoit/blob/main/docs/editor.md
- **Browser & MCP Guide:** https://github.com/azakhary/humanoit/blob/main/docs/browser-and-mcp.md
- **License & Asset Terms:** https://github.com/azakhary/humanoit/blob/main/LICENSES.md
