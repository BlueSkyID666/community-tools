---
title: SuperSplat
tagline: MIT-licensed browser-based 3D Gaussian Splatting editor with WebGPU/WebGL inspection, floater pruning, timeline authoring, compression, and native WebMCP tools.
kind: tool
category: mesh-processing
platforms:
  - universal
  - threejs
  - webgl
  - webgpu
tags:
  - gaussian-splatting
  - 3dgs
  - editor
  - webgpu
  - webgl
  - webmcp
  - threejs
  - asset-optimization
license: MIT
repo_url: https://github.com/playcanvas/supersplat
demo_url: https://superspl.at/editor
image_url: https://repository-images.githubusercontent.com/707265118/f42dba0a-ced5-43fb-8579-a8e8c6c39b19
install_cmd: git clone https://github.com/playcanvas/supersplat.git && cd supersplat && npm install && npm run develop
author:
  github: playcanvas
  name: PlayCanvas
  url: https://github.com/playcanvas
agent_prompt: |
  Use SuperSplat (playcanvas/supersplat) to inspect, clean, orient, crop, and optimize 3D Gaussian Splatting assets (`.ply`, compressed splats) for this browser/Three.js/WebGPU game—or run it locally for WebMCP-driven agent automation.

  Repository: https://github.com/playcanvas/supersplat
  Live Editor: https://superspl.at/editor
  Agent Guides Index: https://developer.playcanvas.com/user-manual/supersplat/llms.txt

  1. Read the repository README, `docs/webmcp.md`, and MIT LICENSE first.
  2. Decide whether to use the hosted zero-install editor (`https://superspl.at/editor`) for interactive splat cleanup or run SuperSplat locally (`Node.js 20.19+`, `npm install && npm run develop`) to automate selection, cropping, camera keyframes, and export via SuperSplat's native **WebMCP** tools.
  3. Ask me before cloning or installing Node dependencies if we only need a quick manual asset cleanup in the hosted editor.
  4. Verify exported splat files by checking final splat count, coordinate alignment (Y-up / origin grounding), bounding box, and compressed file size—then test runtime loading in our Three.js (Spark) or PlayCanvas scene.
verify_note: Reviewed playcanvas/supersplat README (MIT; TypeScript WebGL/WebGPU 3DGS editor, hosted at superspl.at/editor, native WebMCP tool contract + llms.txt guides index).
capabilities:
  - mesh-processing
  - webgpu-optimization
  - volumetric-clouds
  - cloud-shadows
  - gaussian-splatting
  - photorealistic-environments
search_terms:
  - mesh repair
  - LOD decimation
  - realistic weather
  - moving cloud cover
  - photorealistic 3D scenes
  - Gaussian splatting
  - 3dgs
  - editor
  - webgpu
  - webgl
technology:
  - Three.js
  - WebGL
  - WebGPU
  - TypeScript
threejs_integration: ready
related:
  - draco
  - babylon-js
  - comfyui-3d-pack
  - playcanvas-engine
---

> Open-source project by **[playcanvas](https://github.com/playcanvas)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Raw 3D Gaussian Splatting captures coming out of **[gsplat](/tools/gsplat/)**, **[3DGRUT](/tools/3dgrut/)**, Polycam, or Luma are almost never game-ready: they sit tilted off-axis, carry hundreds of megabytes of uncompressed `.ply` floats, and hide clouds of semi-transparent "floater" artifacts around the camera fringes. **SuperSplat** (MIT, by PlayCanvas) is the de facto **browser-native 3D Gaussian Splatting editor**—requiring zero local install via `superspl.at/editor` (or running locally in TypeScript/Node) to inspect, crop, transform, clean, animate, and export lean, web-ready splat assets.

What makes SuperSplat uniquely exciting for Directed Games developers and AI coding agents:
- **Immediate Three.js / WebGPU Readiness:** Clean raw `.ply` splats directly in the browser, drop unwanted background floaters, re-center the ground plane to `Y=0`, strip excess spherical harmonics, and export compact splat formats ready to load in Three.js via **[Spark](/tools/spark/)** or PlayCanvas.
- **Native Browser WebMCP + `llms.txt`:** SuperSplat exposes native **WebMCP** tools (`docs/webmcp.md`) for programmatic scene inspection, selection, editing, camera control, timeline/keyframe authoring, and import/export—plus a dedicated `llms.txt` documentation index—making it one of the first 3D asset editors natively controllable by AI browser agents.

## Key Capabilities & Technical Architecture

- **Zero-Install WebGL/WebGPU Splat Editor:** Built with TypeScript, PlayCanvas Engine, and PCUI—runs smoothly in desktop browsers with fast GPU splat sorting and interactive selection brushes (box, lasso, sphere, flood/opacity filters).
- **Non-Destructive Cleanup & Transform Pipeline:** Delete stray floaters, crop bounding volumes, straighten horizon tilt, align world origin/scale, and inspect individual Gaussian centers/opacities before exporting.
- **Compact Web-Optimized Publishing & Compression:** Cuts bloated 150–500 MB uncompressed `.ply` captures down by an order of magnitude via compressed PLY / SOGS / self-contained viewer exports suitable for fast HTTP streaming.
- **Camera Timeline & WebMCP Automation:** Author smooth camera keyframe flythroughs for trailers or web showcases, and drive editing/inspection programmatically through SuperSplat's WebMCP contract (`docs/webmcp.md`).

## Integration & Implementation Playbook

1. **Standardize a Splat Asset Conditioning Pass:** After training a scene with **[gsplat](/tools/gsplat/)** or **[3DGRUT](/tools/3dgrut/)**, load the raw `.ply` into `https://superspl.at/editor` (or your local `npm run develop` instance).
2. **Ground, Crop & Prune Floaters:** Align the floor plane cleanly to `Y=0` facing `-Z`/`+Z` to match your Three.js scene conventions, delete invisible low-opacity fog splats and floating edge noise, and crop out unplayable backdrop regions.
3. **Export for Three.js (`Spark`) or PlayCanvas:** Export compressed splats (trimmed SH bands if static lighting suffices) and load them alongside standard `.glb` gameplay meshes and physics colliders in Three.js using **[Spark](/tools/spark/)**.
4. **Automate with Local Dev + WebMCP:** For repeatable studio tooling or agent-driven cleanup workflows, clone the repo (Node.js 20.19+), run `npm install && npm run develop` on `http://localhost:3000` (with browser network cache disabled during dev), and read `docs/webmcp.md` + the `llms.txt` index to wire agent commands.

## Performance Budget, Trade-offs & Verification

- **Editing vs. Retraining Boundary:** SuperSplat edits, transforms, crops, and prunes existing Gaussians—it does not re-optimize splat colors or fill unseen holes behind deleted foreground objects (for hole-filling or view-synthesis fixes, retrain upstream in `gsplat`).
- **Browser Memory Ceiling on Huge Raw PLYs:** Very large multi-million-splat raw `.ply` files (>500 MB) can pressure browser tab RAM; cap training splat budgets upstream (e.g., via `gsplat` MCMC) before importing into SuperSplat.
- **Verification Checklist:**
  - Confirm the exported splat's pivot sits cleanly at `(0, 0, 0)` with consistent metric scale against a reference 1m cube in your Three.js/PlayCanvas scene.
  - Measure compressed download size (target <5–20 MB for web levels) and verify 60 FPS GPU sort/render budget on mid-tier laptops and mobile devices.

## Source & Licensing

- **GitHub Repository:** https://github.com/playcanvas/supersplat
- **Live Web Editor:** https://superspl.at/editor
- **User Guide & AI Docs Index:** https://developer.playcanvas.com/user-manual/supersplat/llms.txt
- **License:** MIT
