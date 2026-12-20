---
title: Drei (@react-three/drei)
tagline: Battle-tested library of cameras, controls, loaders, lighting rigs, gizmos, BVH, instancing, and shader helpers for React Three Fiber games.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - react-three-fiber
  - threejs
  - helpers
  - controls
  - gltf
  - lighting
  - instancing
  - camera
license: MIT
repo_url: https://github.com/pmndrs/drei
demo_url: https://docs.pmnd.rs/drei
image_url: https://raw.githubusercontent.com/pmndrs/drei/master/docs/logo.jpg
install_cmd: npm install @react-three/drei
author:
  github: pmndrs
  name: Poimandres (pmndrs)
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/drei helper catalog, three-stdlib foundation, web vs native entrypoints, and R3F pairing.
agent_prompt: |
  You are helping a game developer integrate `@react-three/drei` (https://github.com/pmndrs/drei) into a React Three Fiber game or 3D editor.
  1. Read the repository README and MIT LICENSE first, and verify `@react-three/fiber`, `react`, and `three` versions in `package.json` match the installed `@react-three/drei` release.
  2. Ask which helpers the project actually needs (e.g., `useGLTF` + `useAnimations`, `Environment` + `Lightformer`, `KeyboardControls`, `CameraControls`/`PointerLockControls`, `Bvh`, `Instances`/`Merged`, `Html`/`Text`, `PivotControls`/`Grid`, or `PerformanceMonitor`).
  3. Ask before adding npm packages or replacing existing camera/input controllers.
  4. Avoid shipping external CDN dependencies unexpectedly: configure local HDRI files for `<Environment files="/hdri/studio.hdr" />` and self-hosted Draco/Meshopt/KTX2 decoders for `useGLTF` rather than relying on remote presets in production games.
  5. Keep tree-shaking clean via named imports (`import { useGLTF, Environment } from '@react-three/drei'`) and call `useGLTF.preload(url)` for critical assets.
  6. Verify via production bundle build (inspecting bundle size for unexpected chunks), confirming offline asset loading without third-party CDN calls, and testing interactive controls and animations at 60 fps.
capabilities:
  - lighting-post-processing
  - global-illumination
  - foliage-vegetation
  - wind-simulation
  - reflections
  - procedural-cities
  - living-cities
  - webgpu-optimization
search_terms:
  - photorealistic lighting
  - real-time rendering
  - realistic vegetation
  - procedural foliage
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
technology:
  - Three.js
  - WebGPU
  - WebGL
  - TypeScript
threejs_integration: ready
related:
  - bgfx
  - singularity
  - babylon-js
  - brush
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building a React Three Fiber game from scratch means repeatedly rewriting the same boilerplate: GLTF + animation clip hooks, keyboard input maps, camera rigs, HDRI environment lighting, contact shadows, spatial audio wrappers, instanced prop batches, editor transform gizmos, and 3D-to-screen floating nameplates.

**Drei (`@react-three/drei`)** is the official companion helper library for React Three Fiber, built on `three-stdlib` with tree-shakeable TypeScript components and hooks. It lets Directed Games indie teams and AI coding agents stand up polished camera rigs, PBR lighting stages, BVH-accelerated picking, and level-editor gizmos in minutes—while staying composable with raw Three.js objects underneath.

## Key Capabilities & Technical Architecture

Drei organizes dozens of focused, tree-shakeable abstractions across core 3D game-dev domains:

- **Asset & Animation Hooks**: `useGLTF` (with automatic caching, `.preload()`, Draco/Meshopt decoder wiring), `useTexture`, `useKTX2`, and `useAnimations` (maps glTF clips directly to Three.js `AnimationMixer` actions).
- **Cameras, Controls & Input**: `PerspectiveCamera`, `OrthographicCamera`, `CameraControls`, `OrbitControls`, `PointerLockControls`, `FlyControls`, `MapControls`, and `KeyboardControls` (declarative WASD/jump input binding without React re-renders).
- **Lighting, Staging & Materials**: `Environment` + `Lightformer` (procedural studio reflections without downloading big HDRIs), `ContactShadows`, `AccumulativeShadows`, `Sky`, `Stars`, `Sparkles`, `MeshReflectorMaterial`, `MeshTransmissionMaterial`, and `Outlines`.
- **Performance & Spatial Helpers**: `Bvh` (wraps `three-mesh-bvh` around an entire subtree for instant raycast speedup), `Instances` / `Merged` (declarative `InstancedMesh` batching), `Detailed` (LOD switcher), `BakeShadows`, `AdaptiveDpr`, and `PerformanceMonitor`.
- **Editor Gizmos, Text & HUD**: `TransformControls`, `PivotControls`, `Grid`, `GizmoHelper`, `Text` (crisp SDF Troika text in 3D space), `Billboard`, `Html`, and `PositionalAudio`. Also exposes `@react-three/drei/native` for React Native without DOM-only exports.

## Integration & Implementation Playbook

1. **Preload & Animate GLBs Cleanly**:
   ```tsx
   import { useEffect, useRef } from 'react';
   import { useGLTF, useAnimations } from '@react-three/drei';
   import * as THREE from 'three';

   export function Hero({ clip = 'Idle' }: { clip?: string }) {
     const group = useRef<THREE.Group>(null!);
     const { scene, animations } = useGLTF('/models/hero.glb');
     const { actions } = useAnimations(animations, group);

     useEffect(() => {
       const action = actions[clip];
       action?.reset().fadeIn(0.2).play();
       return () => { action?.fadeOut(0.2); };
     }, [actions, clip]);

     return <primitive ref={group} object={scene} />;
   }
   useGLTF.preload('/models/hero.glb');
   ```
2. **Self-Host Assets Instead of Remote Presets**: Avoid `<Environment preset="sunset" />` in production games (which fetches HDRIs from external CDNs at runtime). Instead, either ship a tiny local `.hdr` / `.exr` (`<Environment files="/env/sky.hdr" />`) or author zero-download procedural lighting with `<Environment resolution={256}><Lightformer ... /></Environment>`.
3. **Wrap Static Levels in `<Bvh>`**: Drop `<Bvh firstHitOnly>` around static environment meshes so R3F pointer events and gameplay raycasts automatically leverage `three-mesh-bvh`.
4. **Use `KeyboardControls` with Imperative Reads**: Pass `useKeyboardControls` a selector (`const [, getKeys] = useKeyboardControls()`) and read `getKeys()` inside `useFrame` instead of subscribing to state changes in render—keeping movement latency at zero frames.
5. **Check WebGPU Compatibility Per Helper**: Core staging, controls, `useGLTF`, `Bvh`, and `Instances` work smoothly across renderers, while custom GLSL shader materials (such as `MeshReflectorMaterial` or `MeshTransmissionMaterial`) rely on WebGL shader hooks—verify compatibility before dropping them into a `THREE.WebGPURenderer` canvas.

## Performance Budget, Trade-offs & Verification

- **Bundle Hygiene**: Always use named imports (`import { Environment, useGLTF } from '@react-three/drei'`) so Vite/Rollup tree-shakes unused components (like `Text` font parsers or `Physics`/`Gizmo` helpers) out of your production bundle.
- **Hidden Heavy Components**: `<Html>` overlays force DOM layout syncing on every camera move (prefer SDF `<Text>` + `<Billboard>` for hundreds of floating damage numbers or world labels), and `<ContactShadows>` renders an extra shadow pass every frame unless you set `frames={1}` to bake static shadows once.
- **Dual `three-stdlib` Footprint**: Drei imports helpers from `three-stdlib` rather than `three/examples/jsm`; avoid importing duplicate loaders/controls from both packages in the same app.
- **Verification Checklist**:
  - Open the Network tab with external hosts blocked (offline mode) and confirm zero failed CDN requests for HDRIs, Draco decoders, or fonts.
  - Inspect `vite build` chunk report to ensure no unintended heavy Drei modules entered the entry bundle.
  - Verify `<Bvh>`, `<Instances>`, and `<PerformanceMonitor>` reduce draw calls (`gl.info.render.calls`) and maintain 60 fps on integrated graphics.

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/drei](https://github.com/pmndrs/drei)
- **Documentation**: [https://docs.pmnd.rs/drei](https://docs.pmnd.rs/drei)
- **License**: MIT — permissive for commercial and indie games.
