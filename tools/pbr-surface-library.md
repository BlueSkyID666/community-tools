---
title: PBR Surface Library
tagline: 667 free MIT-licensed tileable PBR materials with a 3D editor, static JSON API, Python search CLI, and Unreal/Blender/glTF/Three.js exports.
kind: library
category: textures-materials
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
  - unreal
  - godot
  - unity
tags:
  - pbr-materials
  - pbr-textures
  - surface-library
  - tileable-textures
  - height-maps
  - gltf
  - unreal
  - threejs
license: MIT
engine_version: Three.js 0.187.0 (WebGL 2 viewer), Node 22.19+, Python 3.9+
repo_url: https://github.com/corysimmons/pbr
demo_url: https://pbr.corysimmons.com/
image_url: https://raw.githubusercontent.com/corysimmons/pbr/main/og-image.jpg
install_cmd: git clone https://github.com/corysimmons/pbr.git && cd pbr && npm ci
author:
  github: corysimmons
  name: Cory Simmons
  url: https://corysimmons.com/
verify_note: "Reviewed corysimmons/pbr (v1.0.0): MIT license, NOTICE.md provenance (Z-Image Turbo imagery, Comfy Tatami maps, CC0 Poly Haven HDRIs), static JSON API (/api/v1/index.json, llms.txt), api/pbr.py search CLI, tools/download.py SHA-256 pack installer, export.js / tools/export.mjs batch exporter, and Three.js 0.187.0 WebGL 2 viewer (stage.js)."
agent_prompt: |
  Help me browse, select, download, or integrate materials from Cory Simmons' PBR Surface Library (https://pbr.corysimmons.com/ · https://github.com/corysimmons/pbr) for this game project.

  1. Brief me first on licensing and provenance: read `https://pbr.corysimmons.com/llms.txt`, `LICENSE` (MIT for original materials, viewer, and tools — keep `LICENSE.txt` when redistributing), and `NOTICE.md` (source imagery generated with Z-Image Turbo, surface maps estimated with Comfy Tatami, and eight studio HDRIs from Poly Haven under CC0).
  2. Use the keyless static JSON API (`https://pbr.corysimmons.com/api/v1/index.json`, `catalog.json`, curated collection shortlists/contact sheets under `/api/v1/collections/<key>.json` and `/api/v1/sheets/<key>.jpg`, or `api/pbr.py` locally) to find candidate finishes for my scene. Return each candidate's display name, stable `id`, estimated `tileMeters`, short rationale, and viewer link (`https://pbr.corysimmons.com/?m=<id>&preset=1`) so I can inspect them before pulling textures.
  3. Respect map color-space and channel conventions when wiring materials into Three.js, WebGPU, Godot, Unity, Blender, or Unreal Engine:
     - `albedo.png` is sRGB; `normal.png`, `arm.png` (R=AO, G=Roughness, B=Metallic), and 16-bit grayscale `height.png` are linear data.
     - Check each material's `input.normal` (`OpenGL +Y` vs `DirectX -Y`) and `input.flipX` if using untouched source maps, or export baked engine-specific ZIPs (`gl` for Three.js/glTF/Blender, `unreal` for Unreal packed ARM + DirectX normals, `dx` for DirectX separate maps).
     - Note that raw source maps do not include viewer slider presets (`adjustmentsBaked: false`); use `tools/export.mjs` or the browser exporter when you want presets baked (and do not apply slider offsets twice).
  4. Ask me before downloading large release packs (all 24 packs total ~7.28 GB; prefer single materials or `python3 tools/download.py --kind <category>`), modifying build configs, changing UV tiling, or overwriting existing game assets.
capabilities:
  - textures-materials
  - pbr-materials
  - surface-library
  - photorealistic-environments
  - worlds-terrain
  - level-design
search_terms:
  - free PBR materials
  - tileable PBR textures
  - surface library
  - 16-bit height maps
  - packed ARM textures
  - Three.js PBR materials
  - Unreal Engine PBR textures
  - Blender glTF materials
  - MIT licensed textures
  - JSON API material catalog
technology:
  - Three.js
  - WebGL
  - JavaScript
  - Python
  - Node.js
  - glTF
  - Unreal Engine
  - Blender
threejs_integration: ready
feature_compat:
  threejs-pbr: native
  webgpu-tsl: native
  gltf-export: native
  unreal-arm: native
  json-api: native
related:
  - material-maker
  - ktx-software
  - gltf-transform
  - directed-lighting
benchmarks: "667 tileable 1024/1536px PBR materials (10 kinds, 13 scene collections) with 16-bit height maps; 24 SHA-256 verified release packs (~7.28 GB total) + keyless static JSON API."
---

> Open-source PBR surface library by **[Cory Simmons](https://corysimmons.com/)** ([github.com/corysimmons/pbr](https://github.com/corysimmons/pbr)). Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Sourcing consistent, tileable, permissively licensed PBR surfaces—painted armor, weathered concrete, forged steel, vulcanized rubber, carbon weave, natural stone, wood, leather, and fabric—is one of the fastest bottlenecks when building 3D worlds in Three.js, WebGPU, Blender, Godot, Unity, or Unreal Engine. **PBR Surface Library** ships **667 tileable PBR materials** across **10 surface kinds** (`carbon`, `cloth`, `concrete`, `leather`, `metal`, `paint`, `polymer`, `rubber`, `stone`, `wood`) and **13 curated scene collections** (`armor`, `weapons`, `vehicles`, `bunkers`, `walls`, `floors`, `machinery`, `spacecraft`, `fabric`, `arctic`, `desert`, `temperate`, `volcanic`), all available free under the **MIT License**.

What makes it especially useful for AI-assisted and browser-first game pipelines is its **agent-friendly static architecture**: an interactive Three.js 3D viewer with live tint/roughness/metallic/displacement controls and browser-side ZIP export, a keyless static JSON API with `llms.txt` guidance and labeled contact sheets, a standard-library Python search CLI (`api/pbr.py`), a SHA-256 verified bulk downloader (`tools/download.py`), and a Node.js batch exporter (`tools/export.mjs`) that bakes surface overrides into engine-ready texture packs.

## Technical Architecture & Key Source Files

- **Interactive 3D Surface Viewer & Lighting Stage:** [`stage.js`](https://github.com/corysimmons/pbr/blob/main/stage.js), [`app.js`](https://github.com/corysimmons/pbr/blob/main/app.js), and [`reference.js`](https://github.com/corysimmons/pbr/blob/main/reference.js) render each material in **Three.js 0.187.0** (WebGL 2, ACES Filmic tone mapping, PMREM environment maps) with 8 CC0 Poly Haven HDRIs, 4 light rigs, a six-foot scale silhouette, and URL-shareable material presets (`?m=<id>&preset=1`).
- **Browser & CLI Engine-Format Exporter:** [`export.js`](https://github.com/corysimmons/pbr/blob/main/export.js) (using `fast-png` and `fflate`) and [`tools/export.mjs`](https://github.com/corysimmons/pbr/blob/main/tools/export.mjs) bake tint, roughness/metallic offsets, normal strength, occlusion, and 16-bit height midpoint adjustments into per-material ZIP archives with `settings.json`, `README.txt`, and `LICENSE.txt`:
  - `gl` — OpenGL (`+Y`) tangent normals + separate AO/roughness/metallic masks (Blender, glTF, Three.js, Godot).
  - `unreal` — DirectX (`-Y`) tangent normals + packed `ARM` texture (R=AO, G=Roughness, B=Metallic).
  - `dx` — DirectX (`-Y`) tangent normals + separate masks.
  - `original` — Untouched five source maps (`raw_basecolor`, `normal`, `raw_ao`, `raw_roughness`, `height`).
- **Keyless Static JSON API & Agent Discovery:** [`api/llms.txt`](https://github.com/corysimmons/pbr/blob/main/api/llms.txt), [`api/build.mjs`](https://github.com/corysimmons/pbr/blob/main/api/build.mjs), and [`api/pbr.py`](https://github.com/corysimmons/pbr/blob/main/api/pbr.py) expose `/api/v1/index.json`, `/api/v1/catalog.json`, `/api/v1/materials/<id>.json`, `/api/v1/kinds/<kind>.json`, `/api/v1/collections/<key>.json`, and contact sheets under `/api/v1/sheets/<key>.jpg`. The Python CLI ranks keywords locally, supports similarity matching (`--like cryogen`), scene use filtering (`--use floors`), physical scale filters (`--min-m 1`), JSON output (`--json`), and optional Pillow contact sheets (`--sheet picks.jpg`).
- **SHA-256 Verified Bulk Installer & Self-Hosting:** [`tools/download.py`](https://github.com/corysimmons/pbr/blob/main/tools/download.py) and [`packs.json`](https://github.com/corysimmons/pbr/blob/main/packs.json) fetch any subset (`--kind wood --kind paint`) or all 24 release packs from GitHub Releases with SHA-256 verification and optional full static site mirroring (`--site`).

## Quick Start & Integration Playbook

1. **Browse & Export a Single Material in the Browser:** Open [pbr.corysimmons.com](https://pbr.corysimmons.com/), inspect a material in 3D (drag to orbit, Shift-drag to rotate light, toggle the 6-foot figure for physical scale), tweak surface sliders, and click **Export** → pick `Blender / glTF` (for Three.js/glTF), `Unreal Engine`, `DirectX`, or `Original maps`.
2. **Search from the Terminal or an AI Coding Agent:** Point your agent at [`https://pbr.corysimmons.com/llms.txt`](https://pbr.corysimmons.com/llms.txt) or run the zero-dependency Python 3.9+ CLI:
   ```sh
   python3 api/pbr.py "worn blue painted armor" --limit 5 --json
   python3 api/pbr.py --like cryogen --kind paint --sheet picks.jpg
   python3 api/pbr.py --use walls --min-m 1 --limit 6
   ```
3. **Download Selected Categories & Batch-Export for Your Engine:**
   ```sh
   git clone https://github.com/corysimmons/pbr.git
   cd pbr
   npm ci
   python3 tools/download.py --kind wood --kind paint
   node tools/export.mjs --format gl --kind wood
   node tools/export.mjs --format unreal cryogen oiled
   ```
4. **Wire Maps Cleanly into Three.js / WebGPU / glTF:** Load `albedo.png` as `SRGBColorSpace` and keep `normal.png`, `arm.png` (or separate AO/roughness/metalness PNGs from `--format gl`), and 16-bit `height.png` in linear space. Scale UV repeat from each material's `tileMeters` estimate (e.g., `0.6 m` for `cryogen`), and pair with **KTX-Software** or **glTF-Transform** to transcode exported PNGs into GPU-compressed KTX2 textures for web builds.

## Performance Budget, Trade-offs & Verification

- **Texture Footprint & Disk Space:** Textures are `1024×1024` or `1536×1536` PNGs with 16-bit grayscale height maps. Downloading all 24 release packs transfers ~7.28 GB (allow ~9 GB extracted, or ~16 GB with `--cache archives`); prefer `--kind` filtering or single-material exports when you only need a handful of surfaces.
- **Provenance & Physical Estimates:** Source imagery was generated with [Z-Image Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) and surface maps estimated with [Comfy Tatami](https://huggingface.co/Comfy-Org/Comfy-Tatami). Metallic masks, colors, roughness averages, and `tileMeters` widths are art-directed estimates—always inspect in the 3D viewer before shipping.
- **Built-in QA Suite:** Run `node qa-api.mjs` after `npm run build` to verify API schemas, or start `npm run preview` and run `npm test` + `node qa-saved.mjs` with Playwright Chromium.

## Source & Licensing

- **Live 3D Viewer & Catalog:** https://pbr.corysimmons.com/
- **Agent API Guide (`llms.txt`) & JSON Index:** https://pbr.corysimmons.com/llms.txt · https://pbr.corysimmons.com/api/v1/index.json
- **Repository & Bulk Releases (v1.0.0):** https://github.com/corysimmons/pbr · https://github.com/corysimmons/pbr/releases/latest
- **License & Provenance:** [MIT License](https://github.com/corysimmons/pbr/blob/main/LICENSE) for original materials, viewer, and tools (include `LICENSE.txt` when redistributing); eight studio HDRI panoramas from Poly Haven under CC0 — see [`NOTICE.md`](https://github.com/corysimmons/pbr/blob/main/NOTICE.md).
