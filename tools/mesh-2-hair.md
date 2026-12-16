---
title: mesh-2-hair
tagline: Convert single-mesh GLB busts into 5-zone 3D hair and facial hair grooms on WebGPU with real-time sculpting, XPBD physics, and UE5/Blender/GLB export.
kind: tool
category: hair-groom
platforms:
  - threejs
  - webgpu
  - unreal
  - godot
  - unity
  - universal
tags:
  - hair
  - groom
  - webgpu
  - threejs
  - glb
  - alembic
  - metahuman
  - characters
license: MIT
engine_version: Three.js ^0.187.0, WebGPU, UE 5.1+
repo_url: https://github.com/vibegameengine/mesh-2-hair
demo_url: ""
image_url: https://raw.githubusercontent.com/vibegameengine/mesh-2-hair/main/src/assets/images/pipeline_step3_strands_groom_1797258586833.jpg
install_cmd: git clone https://github.com/vibegameengine/mesh-2-hair.git && cd mesh-2-hair && npm install && npm run dev
author:
  github: vibegameengine
  name: vibegameengine
  url: https://github.com/vibegameengine
verify_note: Reviewed vibegameengine/mesh-2-hair MIT repository, Three.js WebGPU + TSL hair pipeline, 5-zone anatomical groom generator, Chaos/Niagara FTL-XPBD physics, and native Ogawa Alembic (.abc) / GLB / OBJ exporters.
agent_prompt: |
  Set up vibegameengine/mesh-2-hair (https://github.com/vibegameengine/mesh-2-hair) alongside this project or integrate its headless `@vibegameengine/plugin-mesh2hair` SDK into our character pipeline.

  1. Read the repository README and MIT LICENSE first and briefly explain its capabilities, prerequisites (Node.js >= 20 or Bun >= 1.1, Three.js ^0.187.0 WebGPU/TSL), and export targets (`.abc` UE5/MetaHuman, `.obj` Blender 4.x, `.json` Curves v3, `.glb` Three.js/Unity/Godot).
  2. Before modifying or writing pipeline/scene code, inspect our target character `.glb` bust (check watertightness, Y-up meter scale, UV textures, and chroma-key skin masking) so broken or unmasked meshes are caught upfront.
  3. Ask whether I want to run the interactive browser studio (`npm run dev` on port 3000) for sculpting with Comb/Cut/Delete/Smooth/Pinch/Grow/Puff brushes, or wire the headless TypeScript API (`convertMeshToHair`, `serializeToAlembicOgawa`) into an automated asset script.
  4. Ask before adding dependencies, modifying build configs, or overwriting existing character assets.
  5. Verify the exported `.glb` (in directedgames.com/viewer/) or `.abc`/`.obj` groom loads cleanly with expected zone groups (`head_hair`, `mustache`, `beard`, `stubble`, `eyebrows`) and triangle/strand budgets.
capabilities:
  - hair-groom
  - cloth-simulation
  - strand-hair
  - xpbd-physics
search_terms:
  - realistic hair
  - 3D hair grooming
  - facial hair beard
  - WebGPU hair strands
  - UE5 Alembic groom
technology:
  - Three.js
  - WebGPU
  - TSL
  - TypeScript
threejs_integration: ready
feature_compat:
  webgpu-strands: native
  xpbd-hair-physics: native
  glb-export: native
  alembic-export: native
related:
  - frostbitten-hair-webgpu
  - humanoit
  - charbaby
  - rtxcr
benchmarks: "120 Hz grooming brushes + 60 Hz GPU FTL-XPBD guide solver skinned via RGBA32F DataTexture."
---

> Open-source project by **[vibegameengine](https://github.com/vibegameengine)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## What It Solves

AI 3D generators (Tripo, Meshy, Rodin, TRELLIS) and fast character sculpts usually output busts as a **single fused mesh** where scalp hair, eyebrows, mustaches, and beards are baked directly into the skull and face. Baked hair shells cannot run strand physics, lack anisotropic hair highlights, and leave holes in the head or upper lip if deleted manually.

**mesh-2-hair** converts single-mesh `.GLB` character busts (with chroma-keyed skin) into a watertight reconstructed head mannequin plus a multi-zone 3D strand groom directly in the browser on **Three.js WebGPU + TSL**—with both an interactive grooming studio and a headless TypeScript SDK (`@vibegameengine/plugin-mesh2hair`).

## Core Capabilities

- **Chroma-Key GLB Ingestion & Green-Spill Removal**: Separates hair from masked skin/clothing, strips green bounce light from hair edges via multi-ring UV lookahead and linear alpha-spill unmixing, closes the cranium with a smooth scalp dome, and reconstructs dermal upper-lip and jaw contours under facial hair.
- **5-Zone Anatomical Strand Generation**: Segments and generates distinct **Head Hair**, **Mustache**, **Beard**, **Stubble**, and **Eyebrow** curve groups using geodesic macro-lock decomposition and biometric follicle flow.
- **120 Hz Interactive 3D Hair Curves Sculpt Mode**: Blender 4.3+-style grooming brushes (`Comb`, `Cut`, `Delete`, `Smooth`, `Pinch`, `Grow/Shrink`, `Puff`) with arc-length preservation, skull/skin collision pushout, X-axis symmetry, and undo/redo.
- **WebGPU TSL Anisotropic Shading & 60 Hz XPBD Physics**: Dual-lobe Kajiya-Kay highlights + Marschner TT backlight transmission, driven by a fixed-timestep 60 Hz FTL-XPBD guide solver (`ChaosHairSimulator.ts`) skinned entirely on the GPU via an `RGBA32F` DataTexture with zero per-frame CPU geometry rebuilds.
- **Production Game & DCC Exports**:
  - **Binary Ogawa Alembic (`.abc`)** compliant with **Unreal Engine 5.1–5.5+ Groom Import Spec v1.5** (`groom_group_id`, `groom_guide`, `groom_width`, `groom_root_uv`, `groom_color`) plus UE5 MetaHuman Python import scripts (`.py`).
  - **Wavefront Polylines (`.obj`)** grouped by zone for Blender 4.x (`Convert to Curves → Hair Curves`), Houdini, and Maya.
  - **Polygonal `.GLB` Meshes** (`V-Locks`, `Ribbons`, or `3D Tubes`) paired with the despilled, watertight head mannequin for **Three.js**, **Godot**, and **Unity**.
  - **Curves JSON v3 (`.json`)** with full 3D control points, root UVs, widths, melanin colors, and zone indices.

## Quick Start

```bash
git clone https://github.com/vibegameengine/mesh-2-hair.git
cd mesh-2-hair
npm install
npm run dev
```

Requires **Node.js >= 20** (or **Bun >= 1.1**) and a WebGPU-capable browser (falls back to Three.js WebGL2 NodeMaterial automatically if hardware WebGPU is unavailable).

## Links

- **Source repository:** https://github.com/vibegameengine/mesh-2-hair
- **License:** MIT
