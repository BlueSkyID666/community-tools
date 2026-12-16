---
title: gltfjsx
tagline: CLI and asset pipeline tool that transforms GLTF/GLB models into typed React Three Fiber JSX components with automatic mesh and texture compression.
kind: tool
category: cli-pipeline
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - gltf
  - glb
  - react-three-fiber
  - threejs
  - cli
  - asset-pipeline
  - optimization
  - instancing
license: MIT
repo_url: https://github.com/pmndrs/gltfjsx
demo_url: https://gltf.pmnd.rs/
image_url: ""
install_cmd: npx gltfjsx model.glb --transform --types
author:
  github: pmndrs
  name: Poimandres
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/gltfjsx CLI flags (--transform, --types, --instance, --shadows), gltf-transform optimization pipeline, and R3F JSX output.
agent_prompt: |
  You are helping a game developer integrate gltfjsx (https://github.com/pmndrs/gltfjsx) into a React Three Fiber / Three.js asset pipeline.
  1. Read the repository README and MIT LICENSE first, and inspect the project's existing asset directory (e.g., `public/models`), TypeScript setup, and `@react-three/drei` version.
  2. Ask the user which CLI options match their workflow: `--transform` (Draco/Meshopt + WebP optimization), `--types` (TypeScript `GLTFResult`), `--instance` / `--instanceall` (automatic `<Merged>` instancing), `--shadows`, or `--keepgroups` / `--keepnames` for animation rigs.
  3. Ask before running `npx gltfjsx` on source `.glb` assets, writing generated `.tsx`/`.jsx` components, or overwriting existing transformed `-transformed.glb` files.
  4. Keep raw source `.glb` files in an unbundled authoring folder (e.g., `assets/raw/`) and output compressed `-transformed.glb` files into `public/models/` while fixing the generated `useGLTF('/models/...')` and `useGLTF.preload(...)` paths to match the app's public base URL.
  5. Avoid editing generated files manually without documenting re-generation scripts in `package.json`, or wrap generated components with thin gameplay wrappers so re-exporting from Blender remains painless.
  6. Verify by inspecting the generated component's TypeScript compilation, checking before/after `.glb` file sizes, and confirming textures, shadows, and animations render cleanly in the browser.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
  - lod-impostors
  - image-to-3d
  - 3d-modeling
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - AI 3D asset generation
  - GLB pipeline
  - gltf
  - glb
technology:
  - Three.js
  - WebGL
  - WebGPU
  - Blender
threejs_integration: ready
related:
  - comfyui-hunyuan3dwrapper
  - imguizmo
  - offsetallocator
  - webgpu-inspector
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Loading a `.glb` as an opaque `<primitive object={scene} />` makes it painful to swap materials conditionally, wire click/hover hitboxes to a specific cockpit switch, hide damaged armor plates, toggle emissive headlights, or instance repeated bolts and props—usually forcing ugly runtime `.traverse()` loops that silently break whenever an artist renames a node in Blender.

**gltfjsx** converts any `.gltf` or `.glb` scene graph into a clean, declarative, strongly-typed React Three Fiber component where every mesh, group, bone, and material is directly addressable in JSX. Paired with its built-in `--transform` pipeline (powered by `gltf-transform`), a single CLI command compresses geometry, resizes and converts textures to WebP, deduplicates shared buffers, and outputs a drop-in R3F component—regularly shrinking web game asset payloads by 70%–90%.

## Key Capabilities & Technical Architecture

- **Declarative Scene-Graph Codegen**: Walks the glTF hierarchy and emits readable `<group>` / `<mesh>` / `<skinnedMesh>` JSX backed by `@react-three/drei`'s `useGLTF` hook and `useGLTF.preload()`, giving instant per-node access to pointer events, custom shaders, and conditional rendering without runtime traversal.
- **Built-In `--transform` Asset Optimization**: Automatically runs `gltf-transform` passes—geometry quantization and Draco/Meshopt compression, WebP texture encoding and resolution clamping (`--resolution`), deduplication, pruning, and mesh joining—producing a compact `*-transformed.glb` ready for web delivery.
- **Strict TypeScript Interfaces (`--types`)**: Generates an exact `GLTFResult` interface mapping every named `nodes.*` and `materials.*` property (plus `GLTFAction` animation clip names), catching missing or renamed Blender meshes at compile time.
- **Automatic Instancing (`--instance` / `--instanceall`)**: Detects duplicate geometries across a scene and emits `@react-three/drei` `<Merged>` instanced meshes so repeated pillars, trees, and furniture render in single draw calls.
- **Animation & Rig Preservation**: Automatically wires `useAnimations(animations, group)` for rigged/animated GLBs and preserves hierarchy/naming via `--keepgroups`, `--keepnames`, and `--bones` for runtime bone sockets.

## Integration & Implementation Playbook

1. **Run `gltfjsx` via CLI to Optimize & Generate a Typed Component**:
   ```bash
   npx gltfjsx assets/raw/mecha.glb \
     --transform \
     --types \
     --shadows \
     --resolution 1024 \
     --output src/components/models/Mecha.tsx
   ```
2. **Review & Wire the Generated R3F Component**:
   ```tsx
   import * as THREE from 'three';
   import React, { useRef } from 'react';
   import { useGLTF } from '@react-three/drei';
   import type { GLTF } from 'three-stdlib';

   type GLTFResult = GLTF & {
     nodes: {
       Chassis: THREE.Mesh;
       Visor: THREE.Mesh;
     };
     materials: {
       ArmorMat: THREE.MeshStandardMaterial;
       VisorMat: THREE.MeshPhysicalMaterial;
     };
   };

   export function Mecha({ visorColor = '#38bdf8', ...props }: JSX.IntrinsicElements['group'] & { visorColor?: string }) {
     const { nodes, materials } = useGLTF('/models/mecha-transformed.glb') as GLTFResult;
     return (
       <group {...props} dispose={null}>
         <mesh castShadow receiveShadow geometry={nodes.Chassis.geometry} material={materials.ArmorMat} />
         <mesh geometry={nodes.Visor.geometry}>
           <meshStandardMaterial {...materials.VisorMat} emissive={visorColor} emissiveIntensity={2} />
         </mesh>
       </group>
     );
   }

   useGLTF.preload('/models/mecha-transformed.glb');
   ```
3. **Separate Raw Assets from Generated Outputs**: Keep lossless Blender exports in `assets/raw/` (outside `public/`) and add an npm script (e.g., `"build:models"`) that outputs compressed `*-transformed.glb` files into `public/models/` so artists never commit bloated 4K PNG textures to production bundles.
4. **Preserve Specific Nodes During `--transform`**: Because `--transform` aggressively simplifies and merges static meshes, pass `--keepmeshes`, `--keepmaterials`, or `--keepgroups` whenever gameplay code animates sub-parts (doors, turrets, wheels) independently.
5. **Self-Host Draco/KTX2 Decoders for Offline/Reliable Builds**: By default `useGLTF` fetches Draco decoders from a CDN; configure `useGLTF.setDecoderPath('/draco/')` to serve decoders from your own origin with deterministic caching.

## Performance Budget, Trade-offs & Verification

- **Over-Aggressive `--transform` Merging**: Joining meshes with `--transform` saves draw calls, but it can collapse separate interactive sub-meshes if `--keepmeshes` or `--keepgroups` is omitted. Always audit animated doors, weapon hardpoints, and clickable props after transforming.
- **Draco Decode Startup Cost**: Draco shrinks download bytes dramatically, but decoding large meshes takes CPU/WASM time on first load. For latency-sensitive or high-vertex props, test `--simplify` or Meshopt alternatives (`gltf-transform`) and call `useGLTF.preload()` during loading screens.
- **Shared Material Mutations**: `useGLTF` caches materials globally by URL. Mutating `materials.ArmorMat.color` directly affects every instance of that model in the scene—clone the material or pass a fresh `<meshStandardMaterial>` when tinting individual units.
- **Verification Checklist**:
  - Compare original `.glb` vs. `-transformed.glb` byte sizes and inspect normal/roughness maps visually to confirm WebP compression introduced no banding.
  - Run `tsc --noEmit` to verify generated `GLTFResult` typings compile cleanly against your installed `@types/three` and `@react-three/fiber` versions.
  - Check browser Network tab to confirm `useGLTF` loads the `/models/*-transformed.glb` path (and local Draco decoder if configured) with zero 404s.

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/gltfjsx](https://github.com/pmndrs/gltfjsx)
- **Web Converter & Docs**: [https://gltf.pmnd.rs/](https://gltf.pmnd.rs/)
- **License**: MIT — permissive for commercial and indie games.
