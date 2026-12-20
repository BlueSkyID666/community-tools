---
title: Blockbench
tagline: Open-source low-poly 3D model, pixel-texture, and keyframe animation editor exporting clean glTF/GLB assets for Three.js, Godot, Unity, and Unreal.
kind: tool
category: modeling-cad
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - 3d-modeling
  - low-poly
  - pixel-art
  - gltf
  - animation
  - uv-painting
  - asset-pipeline
  - threejs
license: GPL-3.0
repo_url: https://github.com/JannisX11/blockbench
demo_url: https://www.blockbench.net/
image_url: https://web.blockbench.net/content/front_page_app.png
install_cmd: git clone https://github.com/JannisX11/blockbench.git
author:
  github: JannisX11
  name: JannisX11
  url: https://github.com/JannisX11
verify_note: Reviewed JannisX11/blockbench Generic Model workflow, pixel-art UV painting, glTF 2.0/GLB skeletal animation export, plugin system, and GPL-3.0 scope.
agent_prompt: |
  You are helping a game developer integrate Blockbench (https://github.com/JannisX11/blockbench) low-poly 3D assets and glTF/GLB animations into a Three.js, WebGL/WebGPU, Godot, Unity, or Unreal pipeline.
  1. Read the repository README and GPL-3.0 LICENSE first—remember that models, textures, and glTF/GLB files exported by Blockbench belong 100% to the creator under any commercial/proprietary license, whereas modifying or redistributing Blockbench's own GPL-3.0 editor source code or bundling it into an app falls under GPL-3.0.
  2. Ask the user about their asset pipeline: whether they are authoring Generic Models with pixel-art nearest-neighbor textures, exporting rigged glTF/GLB animations into Three.js (`GLTFLoader` + `AnimationMixer`), optimizing exports with `gltf-transform`, or writing a custom JavaScript Blockbench plugin.
  3. Ask before modifying asset loader code, texture filtering defaults, or build scripts.
  4. Enforce pixel-art / low-poly rendering fidelity in Three.js: set `texture.magFilter = THREE.NearestFilter`, `texture.minFilter = THREE.NearestMipmapLinearFilter` (or `THREE.NearestFilter` with `generateMipmaps = false` to eliminate atlas bleeding), `texture.colorSpace = THREE.SRGBColorSpace`, and ensure unit scale (`16 Blockbench units = 1 meter` by default unless configured otherwise) matches physics colliders.
  5. Keep raw `.bbmodel` source files committed alongside exported `.glb` binaries so artists and agents can re-export cleanly without losing outliner pivots, UV layouts, or animation tracks.
  6. Verify by loading an exported `.glb` into the game scene, inspecting `gltf.animations` clip names and bone/group pivot rotations, checking crisp pixel edges with zero texture bleeding, and confirming draw-call count and triangle budget.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - procedural-terrain
  - hydraulic-erosion
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - 3D asset creation
  - parametric modeling
  - procedural terrain
  - erosion landscape
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - AI 3D asset generation
  - GLB pipeline
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Blender
threejs_integration: ready
related:
  - direct3d-v3
  - charactergen
  - hunyuan3d-2
  - pixal3d
---

> Open-source project by **[JannisX11](https://github.com/JannisX11)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Blender is unbeatable for high-poly sculpting and complex node workflows, but for stylized low-poly characters, PS1/retro-3D props, voxel-adjacent architecture, and pixel-textured vehicles, full DCC tools add massive friction—UV unwrapping alone can eat half an afternoon.

**Blockbench** is a fast, purpose-built **low-poly 3D modeler, 3D pixel-texture painter, and keyframe animator** that runs directly in the browser (`web.blockbench.net`) or as a cross-platform desktop app. Its **Generic Model** format pairs intuitive cube/freeform mesh modeling with instant pixel-density UV auto-unwrapping, direct 3D viewport painting, hierarchical pivot animation, and clean **glTF 2.0 / GLB** export—making it one of the fastest paths from blank canvas to a 20 KB animated Three.js / WebGPU character.

## Key Capabilities & Technical Architecture

- **Generic Model & Freeform Low-Poly Mesh Tools**: Author clean, low-triangle game assets using both box-modeling cubes and full vertex/edge/face extrusion, bevels, loop cuts, and mirror modeling—without fighting bloated polygon budgets.
- **Integrated Pixel-Art Texture Painter & Auto-UV**: Automatically packs crisp, texel-density-locked UV islands onto power-of-two sprite sheets (e.g., `64x64`, `128x128`) and lets you paint directly on the 3D surface or 2D UV canvas with layers, palettes, and shading brushes.
- **Timeline Keyframe & Graph Animator**: Animate hierarchical bone/outliner groups (position, rotation, scale) with linear, Catmull-Rom smooth, or stepped (snappy retro) keyframes, plus Molang expression previews and multi-clip export straight into glTF `AnimationClip`s.
- **First-Class glTF 2.0 / GLB & Engine Exports**: Exports standards-compliant `.glb`/`.gltf`, `.obj`, `.fbx`, and `.bbmodel` JSON source files with embedded nearest-neighbor textures, pivot hierarchies, and clean animation tracks ready for Three.js `GLTFLoader`, Godot, Unity, and Unreal.
- **Extensible JavaScript Plugin Ecosystem**: Built on Electron/Web/Three.js with a rich official plugin registry (glTF/LOD utilities, palette generators, mesh optimizers, engine-specific exporters) and straightforward JS plugin authoring.

## Integration & Implementation Playbook

1. **Launch Web App or Install Desktop App**:
   Start instantly in any browser at [https://www.blockbench.net/](https://www.blockbench.net/), install desktop builds via `flatpak install flathub net.blockbench.Blockbench` (Linux), `brew install --cask blockbench` (macOS), or `winget install JannisX11.Blockbench` (Windows), or clone `https://github.com/JannisX11/blockbench.git` to build from source or inspect plugin APIs.
2. **Author with Consistent Engine Scale & Pivots**:
   Use **File → New → Generic Model**. Keep in mind Blockbench's default grid convention (**16 units = 1 meter**; configure export scale in **Settings → Export → Model Export Scale** to `0.0625` if you want 16 Blockbench units to land as exactly `1.0` meter in Three.js/Rapier/Jolt). Place each limb's pivot point precisely at its joint before animating.
3. **Export `.glb` & Preserve Crisp Pixel Textures in Three.js**:
   ```ts
   import * as THREE from 'three';
   import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

   const loader = new GLTFLoader();
   loader.load('/assets/characters/knight.glb', (gltf) => {
     const model = gltf.scene;
     model.traverse((obj) => {
       if ((obj as THREE.Mesh).isMesh) {
         const mesh = obj as THREE.Mesh;
         const mat = mesh.material as THREE.MeshStandardMaterial;
         if (mat.map) {
           mat.map.magFilter = THREE.NearestFilter;
           mat.map.minFilter = THREE.NearestFilter;
           mat.map.generateMipmaps = false;
           mat.map.colorSpace = THREE.SRGBColorSpace;
           mat.map.needsUpdate = true;
         }
         mat.roughness = 0.85;
         mat.metalness = 0.0;
       }
     });

     const mixer = new THREE.AnimationMixer(model);
     const idleClip = THREE.AnimationClip.findByName(gltf.animations, 'idle');
     if (idleClip) mixer.clipAction(idleClip).play();
     scene.add(model);
   });
   ```
4. **Commit Both `.bbmodel` and `.glb`**:
   Store editable `.bbmodel` files in `assets-src/` (plain JSON—git-diffable!) and exported `.glb` files in `public/assets/`, optionally running `gltf-transform optimize` in CI to weld vertices and prune unused nodes.

## Performance Budget, Trade-offs & Verification

- **Draw-Call Consolidation**: By default, each animated group/bone in a Generic Model exports cleanly under a single shared texture atlas, keeping draw calls minimal (often 1–4 draw calls per rigged prop/character) and total file sizes around 10–50 KB uncompressed. For static props, merge cubes into one mesh/material before exporting.
- **Mipmap & UV Bleeding Trap**: Low-resolution pixel-art atlases (`64x64`) bleed adjacent island colors at grazing camera angles when linear filtering or automatic mipmaps are left on. Disable mipmaps (`generateMipmaps = false`) with `THREE.NearestFilter` (or add 1–2 px UV padding) to keep silhouettes razor-sharp.
- **Not a High-Poly / PBR Sculpting Suite**: Blockbench intentionally targets crisp low-poly and stylized workflows; for organic skinning with smooth vertex weights, complex normal-map baking, or photogrammetry cleanup, pair it with Blender.
- **Verification Checklist**:
  - Inspect the imported `.glb` bounding box (`new THREE.Box3().setFromObject(model)`) to confirm world-unit height matches your physics capsule height and feet rest at `y = 0`.
  - Play every exported `AnimationClip` in Three.js `AnimationMixer` and verify joint pivots rotate around the intended shoulders/hips with no inverted axes.
  - Orbit the camera at 1 m and 20 m distances to confirm zero alpha-sorting artifacts, backface holes, or UV seam bleeding.

## Source & Licensing

- **Repository**: [https://github.com/JannisX11/blockbench](https://github.com/JannisX11/blockbench)
- **Web App & Downloads**: [https://www.blockbench.net/](https://www.blockbench.net/)
- **License**: GPL-3.0 — **Important distinction**: every 3D model, texture, animation, and `.glb`/`.obj`/`.bbmodel` asset you create and export with Blockbench is 100% yours to ship under any commercial or proprietary license. GPL-3.0 applies strictly if you modify, fork, or redistribute Blockbench's own editor source code.
