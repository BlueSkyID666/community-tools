---
title: React Three Fiber
tagline: Declarative React renderer for Three.js with zero render-loop overhead, automatic disposal, pointer events, and full WebGL/WebGPU ecosystem support.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - react
  - threejs
  - r3f
  - webgl
  - webgpu
  - declarative-3d
  - typescript
  - game-ui
license: MIT
repo_url: https://github.com/pmndrs/react-three-fiber
demo_url: https://docs.pmnd.rs/react-three-fiber
image_url: ""
install_cmd: npm install three @types/three @react-three/fiber
author:
  github: pmndrs
  name: Poimandres (pmndrs)
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/react-three-fiber React version pairing (@8/React 18, @9/React 19), useFrame architecture, and Three.js parity.
agent_prompt: |
  You are helping a game developer set up or optimize React Three Fiber (https://github.com/pmndrs/react-three-fiber) in a React + Three.js game or 3D editor.
  1. Read the repository README and MIT LICENSE first, and check the project's installed `react` major version in `package.json`: pair `@react-three/fiber@8` with `react@18` and `@react-three/fiber@9` with `react@19`.
  2. Ask whether the project targets standard WebGL or `THREE.WebGPURenderer` (via async `gl` factory in `<Canvas>`), and whether it needs Zustand/ref-based transient game state.
  3. Ask before installing dependencies, upgrading React, or overwriting existing app entry points.
  4. Enforce 60+ fps game-loop discipline: mutate transforms, uniforms, and physics directly on refs inside `useFrame((state, delta) => ...)` rather than calling React `setState` every frame; wrap async GLB/texture loaders in `<Suspense>`.
  5. Keep Three.js disposal clean by letting R3F manage declarative geometries/materials and explicitly disposing any imperatively created resources in `useEffect` cleanup.
  6. Verify with a TypeScript typecheck (`tsc --noEmit`), production build, and interactive render test confirming pointer events, `useFrame` animation, and zero React re-renders during steady-state gameplay frames.
capabilities:
  - lighting-post-processing
  - global-illumination
  - procedural-cities
  - living-cities
  - netcode-multiplayer
  - gameplay-physics
search_terms:
  - photorealistic lighting
  - real-time rendering
  - procedural cities
  - urban environments
  - multiplayer netcode
  - rollback sync
  - react
  - threejs
  - r3f
  - webgl
technology:
  - Three.js
  - WebGPU
  - WebGL
  - TSL
  - TypeScript
threejs_integration: ready
related:
  - babylon-js
  - bgfx
  - brush
  - drei
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Modern browser games are rarely just a naked `<canvas>`—they combine rich 3D worlds with inventory HUDs, dialogue boxes, level editors, multiplayer lobbies, settings panels, and responsive mobile controls. Wiring imperative Three.js scene lifecycles, resize handlers, raycast picking, and resource disposal alongside a web UI framework quickly devolves into memory leaks and desynced state.

**React Three Fiber (R3F)** is a first-class React reconciler for Three.js—just like `react-dom` targets the DOM, R3F targets Three.js scene graphs directly (`<mesh />` instantiates `new THREE.Mesh()`). Because R3F dynamically binds to Three.js rather than wrapping a fixed subset of APIs, every new Three.js feature (including `THREE.WebGPURenderer` and TSL node materials) works immediately with zero lag, automatic resource disposal on unmount, built-in pointer raycasting, and zero React reconciliation overhead inside the `useFrame` game loop.

## Key Capabilities & Technical Architecture

- **Zero-Wrapper Three.js Parity**: Expresses any Three.js class in JSX (`<mesh>`, `<instancedMesh>`, `<directionalLight>`, `<primitive object={gltf.scene} />`), supporting custom extensions via `extend({ CustomClass })` so third-party shaders, controls, or WebGPU node materials plug straight into JSX.
- **Imperative `useFrame` Loop Outside React**: Components subscribe to the shared `requestAnimationFrame` loop with priority ordering (`useFrame((state, delta) => ...)`) and mutate `ref.current` directly—delivering native Three.js frame rates while keeping React strictly for structural scene changes and UI.
- **Automatic Lifecycle & Memory Disposal**: Unmounting a level or entity component automatically detaches objects from the scene graph and calls `.dispose()` on declaratively created geometries, materials, and textures, preventing GPU memory leaks across level transitions.
- **Built-In Pointer Event System & Suspense Asset Loading**: Supports DOM-like bubbling 3D pointer events (`onClick`, `onPointerOver`, `onPointerMove`, `e.stopPropagation()`) plus React `<Suspense>` integration via `useLoader` for clean loading screens and streaming GLBs.
- **Rich Poimandres Ecosystem**: Pairs directly with `@react-three/drei`, `@react-three/rapier`, `@react-three/postprocessing`, `zustand`, and `three-mesh-bvh`.

## Integration & Implementation Playbook

1. **Match React & R3F Major Versions**: Verify `package.json` first—use `@react-three/fiber@8` with React 18, and `@react-three/fiber@9` with React 19. Install `three` and `@types/three` alongside it.
2. **Structure High-Frequency Game State Outside React**:
   ```tsx
   import { useRef } from 'react';
   import { Canvas, useFrame } from '@react-three/fiber';
   import * as THREE from 'three';

   function Player({ velocityRef }: { velocityRef: React.MutableRefObject<THREE.Vector3> }) {
     const meshRef = useRef<THREE.Mesh>(null!);
     useFrame((_, delta) => {
       const dt = Math.min(delta, 0.05);
       meshRef.current.position.addScaledVector(velocityRef.current, dt);
     });
     return (
       <mesh ref={meshRef} castShadow>
         <capsuleGeometry args={[0.4, 1.0, 4, 8]} />
         <meshStandardMaterial color="#f97316" />
       </mesh>
     );
   }
   ```
   Store fast-changing telemetry (player coordinates, physics velocities, enemy transforms) in mutable refs or `zustand` `getState()` / transient subscriptions; trigger React renders only on discrete events (item picked up, health integer changed, modal opened).
3. **Wire WebGPU Cleanly When Needed**: Pass an async `gl` factory to `<Canvas gl={async (props) => { const r = new WebGPURenderer(props); await r.init(); return r; }} />` to opt into Three.js's WebGPU backend without changing component structure.
4. **Use On-Demand Rendering for Tools & Editors**: For 3D asset viewers, map editors, or turn-based games, set `<Canvas frameloop="demand" />` and call `invalidate()` only when camera or state changes—cutting idle laptop/mobile GPU battery drain to near zero.

## Performance Budget, Trade-offs & Verification

- **The #1 R3F Anti-Pattern**: Calling `setState` inside `useFrame` or creating `new THREE.Vector3()` / `new THREE.Color()` inside render loops causes React reconciliation churn and GC pauses. Keep `useFrame` 100% ref-driven and pre-allocate scratch math objects outside components.
- **Pointer Raycast Cost**: R3F raycasts only against meshes that have pointer event handlers attached. For high-poly clickable meshes, enable `three-mesh-bvh` (`<Bvh>` in `@react-three/drei`) or attach pointer handlers to invisible low-poly hitboxes.
- **Instancing for Crowds/Foliage**: Don't mount 5,000 individual `<mesh>` React components for grass or bullets—use a single `<instancedMesh>` (or Drei `<Instances>`) updated via matrix buffers in `useFrame`.
- **Verification Checklist**:
  - Open React DevTools Profiler during 10 seconds of active gameplay and confirm **0 component commits** occur on steady-state frames.
  - Mount and unmount a level component repeatedly while checking `gl.info.memory` (`geometries`, `textures`) in `useThree()` to confirm zero GPU resource leaks.
  - Confirm `tsc --noEmit` and production bundle build succeed cleanly with strict React/R3F version alignment.

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber)
- **Documentation**: [https://docs.pmnd.rs/react-three-fiber](https://docs.pmnd.rs/react-three-fiber)
- **License**: MIT — permissive for commercial and indie games.
