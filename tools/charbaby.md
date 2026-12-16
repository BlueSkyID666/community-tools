---
title: charbaby
tagline: Local, headless image-to-3D realistic character creation engine (MIT + CC0 base meshes) targeting Three.js/WebGPU, Blender, Unreal, and Directed Workbench.
kind: tool
category: modeling-cad
platforms:
  - threejs
  - webgpu
  - unreal
  - unity
  - universal
tags:
  - image-to-3d
  - characters
  - blender
  - mcp
  - python
  - rust
  - webgpu
  - gltf
license: MIT
engine_version: Python >=3.12, Blender 5.3, Three.js / WebGPU
repo_url: https://github.com/directed-games/charbaby
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/directed-games/charbaby.git && cd charbaby && python -m venv .venv && pip install -e ".[dev,gpu]"
author:
  github: directed-games
  name: Directed Games
  url: https://github.com/directed-games
verify_note: Reviewed directed-games/charbaby MIT codebase, headless CLI/MCP pipeline, CC0 MPFB2 base mesh adapter, and evaluation harness.
agent_prompt: |
  Set up directed-games/charbaby (https://github.com/directed-games/charbaby) alongside this project for local, headless realistic 3D character generation.

  1. Brief me first on charbaby: MIT-licensed code + CC0 base meshes, active WIP status (see `docs/ROADMAP.md`), prerequisites (Python 3.12+, Blender with MPFB2 extension, NVIDIA CUDA GPU or `--cpu-only`, optional Rust `charbaby_core`), and built-in MCP server (`charbaby-mcp`).
  2. Read `README.md`, `AGENTS.md`, `LICENSE`, and `LICENSES.md` before installing packages or touching project files; highlight any upstream model-weight checks noted in `LICENSES.md`.
  3. Before running a build or writing import code, check our reference photo folder (`front.png`, `three_quarter_left.png`, `profile_left.png`, `back.png`) and run `charbaby doctor` so missing Blender/MPFB2/CUDA dependencies or bad reference views are caught upfront.
  4. Ask before installing PyTorch/diffusers GPU dependencies, compiling `rust/charbaby_core`, or writing into our game's asset folder.
  5. Run a deterministic build (`charbaby init`, `charbaby build --from ingest --to eval --pipe deterministic`, `charbaby deliver`), inspect `05_eval/compare_sheet.png` and `05_eval/metrics.json`, and validate the exported GLB in directedgames.com/viewer/.
capabilities:
  - character-sculpting
  - image-to-3d
  - hair-groom
  - skeletal-rigging
  - skin-shading
search_terms:
  - photo to 3D character
  - realistic human avatar
  - commercial-safe character pipeline
  - CC0 character mesh
technology:
  - Python
  - Blender
  - Rust
  - Three.js
  - WebGPU
  - MCP
threejs_integration: ready
feature_compat:
  glb-export: native
  webgpu-skin-materials: experimental
  mcp-server: native
related:
  - humanoit
  - mesh-2-hair
  - charactergen
  - unirig
---

> Open-source project by **[Directed Games](https://github.com/directed-games)** under the **MIT license** with **CC0 base meshes**.

## What It Does

**charbaby** is a local, headless, commercial-safe image-to-3D realistic character creation engine built for agentic game workflows. Feed it a folder of reference photos (`front`, `three_quarter_left`, `profile_left`, `back`, plus optional eye close-ups and expressions) and it runs deterministic, reproducible stages—`ingest` → `base` → `fit_face` → `skin` → `hair` → `eval`—to produce rigged, textured 3D characters targeting **Three.js / WebGPU**, **Blender / Cycles**, **Unreal Engine**, and **Directed Workbench**.

> **Status note:** charbaby is an active work-in-progress (`docs/ROADMAP.md`). Core pipeline stages are engineered and testable headlessly, while visual polish (eyes, hair grooming, secondary anatomy, and human visual review) is actively being developed in the open.

## Key Capabilities

- **Commercial-Safe by Design**: MIT-licensed Python/Rust codebase paired with CC0 base meshes (`mpfb2_hd_v1`) and an audited `LICENSES.md` provenance table—no CC BY-NC weights or proprietary character lock-in.
- **Headless & Agent-Native**: Scriptable CLI (`charbaby doctor`, `charbaby init`, `charbaby build`, `charbaby deliver`) plus a built-in **MCP server** (`charbaby-mcp`) and frozen quality evaluation thresholds (`eval/thresholds.yaml`, `05_eval/compare_sheet.png`, `05_eval/metrics.json`).
- **Staged Deterministic Pipeline**: Re-run any slice (`--from` / `--to`) with fixed seeds; supports both NVIDIA CUDA acceleration (`--pipe deterministic`) and slower CPU fallback (`--cpu-only`, `CHARBABY_FIT_DEVICE=cpu`), plus an optional Rust acceleration library (`rust/charbaby_core`).
- **Engine-Ready Runtime & Export**: Includes Three.js / WebGPU materials (`web/`), LOD/glTF output, and direct sibling integration with **Directed Workbench** and **Jolteon**.

## Quick Start

```sh
git clone https://github.com/directed-games/charbaby.git
cd charbaby
python -m venv .venv
# Activate .venv, then:
python -m pip install -e ".[dev,gpu]"
charbaby doctor
```

Build a character from a folder of named reference views:

```sh
charbaby init out/demo path/to/refs --name demo
charbaby build out/demo --from ingest --to eval --pipe deterministic
charbaby deliver out/demo
```

## Links

- **Source Repository:** https://github.com/directed-games/charbaby
- **License:** MIT (code) / CC0 (base meshes)
