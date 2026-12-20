---
title: React Three XR
tagline: Full-featured WebXR VR, AR, and Mixed Reality toolkit for React Three Fiber with hand tracking, spatial planes, locomotion, and layers.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - webxr
  - vr
  - ar
  - mixed-reality
  - react-three-fiber
  - threejs
  - hand-tracking
  - spatial-computing
license: MIT
repo_url: https://github.com/pmndrs/xr
demo_url: https://pmndrs.github.io/xr/docs/getting-started/introduction
image_url: https://raw.githubusercontent.com/pmndrs/xr/main/docs/getting-started/basic-example.gif
install_cmd: npm install @react-three/xr
author:
  github: pmndrs
  name: Poimandres
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/xr v6 createXRStore, XROrigin locomotion, controller/hand input state, MR planes/meshes, XRLayer, and emulator setup.
agent_prompt: |
  You are helping a game developer integrate @react-three/xr (https://github.com/pmndrs/xr) into a React Three Fiber / Three.js WebXR game.
  1. Read the repository README, v6 docs, and MIT LICENSE first, and verify compatibility across `three`, `@react-three/fiber`, and `@react-three/xr` versions in `package.json`.
  2. Ask the user which XR mode and mechanics they are targeting: immersive VR (`enterVR`), AR/Mixed Reality passthrough (`enterAR` + `useXRPlanes`/`useXRMeshes`), locomotion (`XROrigin` teleportation or thumbstick smooth move), controller/hand tracking, or stereo compositor HUDs (`XRLayer`).
  3. Ask before installing `@react-three/xr` (or dev emulator tools like `@iwer/devui`) or modifying the root `<Canvas>` and lighting/post-processing stack.
  4. Create a module-level `createXRStore()`, wrap scene children inside `<XR store={store}>`, expose user-gesture-triggered `store.enterVR()` / `store.enterAR()` buttons outside `<Canvas>`, and mount `<XROrigin>` to control player rig position and snap/smooth turning cleanly.
  5. Read controller axes/buttons inside `useFrame` via `useXRInputSourceState('controller', 'right')` (never triggering React re-renders per frame) and enforce headset-safe frame budgets (72–90+ Hz, low draw calls, MSAA over heavy post-processing).
  6. Verify in both a desktop WebXR emulator (IWER) and on target headset hardware (Quest / VisionOS / Pico) over HTTPS, checking pointer ray/grab interactions, floor height calibration, and session entry/exit recovery.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - webxr
  - mixed reality
  - react three fiber
  - threejs
  - hand tracking
  - spatial computing
technology:
  - Three.js
  - WebGL
  - WebGPU
threejs_integration: ready
related:
  - behaviortree-cpp
  - bevy-replicon
  - bitecs
  - box2d
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Shipping a VR or Mixed Reality game on the web with raw WebXR APIs means wrestling with session negotiation, stereo reference spaces, tracked controller/hand joint poses, ray vs. poke pointer interactions, teleportation rigs, passthrough room meshes, and emulator tooling before you write a single line of gameplay.

**React Three XR** (`@react-three/xr`, backed by the framework-agnostic `@pmndrs/xr` core) brings the entire WebXR specification natively into React Three Fiber. Its v6 architecture unifies controllers, articulated hand tracking, gaze/touch pointers, Mixed Reality plane/mesh detection, `<XROrigin>` locomotion, and WebXR compositor `<XRLayer>` panels behind clean React primitives—so the same R3F `onClick`, `onPointerOver`, and `useFrame` patterns seamlessly power desktop, VR headsets, and AR passthrough experiences.

## Key Capabilities & Technical Architecture

- **Store-Driven Session Control (`createXRStore`)**: Manages immersive VR/AR session lifecycles, optional/required WebXR features (`hand-tracking`, `plane-detection`, `mesh-detection`, `layers`), foveation, and framebuffer scaling from a single store usable inside and outside `<Canvas>`.
- **Unified Spatial Pointer Events**: Powered by `@pmndrs/pointer-events`, standard R3F mesh handlers (`onClick`, `onPointerDown`, `onPointerMove`) respond automatically to controller rays, hand pinch-rays, direct finger poke/touch, and grab interactions without rewriting UI or prop logic.
- **Controllers, Articulated Hands & Emulation**: Automatically renders tracked controller/hand models (`useXRInputSourceState`) with full gamepad button/thumbstick state, wrist/finger joint transforms, and first-class integration with the Immersive Web Emulation Runtime (`emulate`) for instant desktop testing.
- **Mixed Reality Scene Understanding**: Reactive hooks (`useXRPlanes`, `useXRMeshes`, `useXRAnchor`) expose real-world tables, walls, floors, and room occlusion meshes for Meta Quest 3 and spatial headsets, paired with `<XRPlaneModel>` and `<XRMeshModel>`.
- **Locomotion & Compositor Layers**: Move, rotate, and teleport players cleanly with `<XROrigin>` and `<TeleportTarget>`, and render razor-sharp text/video/HUD quads via WebXR `<XRLayer>` compositor layers that bypass double-resampling blur.

## Integration & Implementation Playbook

1. **Create an XR Store & Wire Entry Buttons**:
   ```tsx
   import { Canvas, useFrame } from '@react-three/fiber';
   import { XR, createXRStore, XROrigin, useXRInputSourceState } from '@react-three/xr';
   import { useRef } from 'react';
   import * as THREE from 'three';

   const store = createXRStore({
     foveation: 1,
     hand: { rayPointer: true, touchPointer: true },
     controller: { rayPointer: true, grabPointer: true },
   });

   function PlayerRig() {
     const originRef = useRef<THREE.Group>(null);
     const rightCtrl = useXRInputSourceState('controller', 'right');

     useFrame((_, delta) => {
       const thumbstick = rightCtrl?.gamepad?.['xr-standard-thumbstick'];
       if (originRef.current && thumbstick) {
         originRef.current.position.x += (thumbstick.xAxis ?? 0) * delta * 2.5;
         originRef.current.position.z += (thumbstick.yAxis ?? 0) * delta * 2.5;
       }
     });

     return <XROrigin ref={originRef} position={[0, 0, 3]} />;
   }

   export function App() {
     return (
       <>
         <button onClick={() => store.enterVR()}>Enter VR</button>
         <button onClick={() => store.enterAR()}>Enter AR</button>
         <Canvas>
           <XR store={store}>
             <PlayerRig />
             <ambientLight intensity={0.8} />
             <mesh position={[0, 1.4, -1.5]} onClick={() => console.log('Activated!')}>
               <boxGeometry args={[0.3, 0.3, 0.3]} />
               <meshStandardMaterial color="#38bdf8" />
             </mesh>
           </XR>
         </Canvas>
       </>
     );
   }
   ```
2. **Require User Gesture & HTTPS**: Browsers strictly require `store.enterVR()` / `store.enterAR()` to run inside a click/tap handler on a secure HTTPS origin (or `localhost` during local dev; use Vite HTTPS plugins when testing over LAN on a Quest headset).
3. **Pair with `@react-three/uikit` for Spatial Menus**: Combine `<XR>` pointer events with `uikit` 3D Flexbox panels (or `<XRLayer>`) for readable, ray- and finger-poke-friendly VR pause menus, inventories, and settings screens.
4. **Adapt Scene Content per Session Mode**: Use `<IfInSessionMode allow="immersive-ar">` and `<IfInSessionMode deny="immersive-ar">` to automatically hide opaque skyboxes and enable real-world passthrough when players switch into Mixed Reality.
5. **Handle Motion Comfort**: Prefer teleportation (`<TeleportTarget>`) or snap turning with optional vignette masks over unassisted smooth rotation to prevent VR motion sickness.

## Performance Budget, Trade-offs & Verification

- **Strict Stereo 72–90 Hz Budget**: Standalone headsets (Quest 2/3, Pico) render two high-resolution eyes per frame on mobile GPUs. Keep draw calls under ~100, prefer native MSAA over heavy screen-space post-processing (`EffectComposer` often breaks or cripples stereo performance), enable `foveation: 1`, and bake lighting where possible.
- **Avoid React State Updates in `useFrame`**: Always mutate `XROrigin` transforms, weapon poses, and physics targets imperatively via refs inside `useFrame`—calling `setState` at 90 Hz causes immediate stereo judder.
- **WebGPU WebXR Maturity**: WebXR support on `WebGLRenderer` is production-proven across Quest, VisionOS, and desktop headsets; verify current browser WebXR-WebGPU binding status before relying solely on `WebGPURenderer` for headset builds.
- **Verification Checklist**:
  - Test entering and exiting both VR and AR sessions multiple times to confirm camera matrices, canvas sizing, and desktop fallback controls restore cleanly.
  - Validate real-world floor height (`local-floor` reference space) and scale (`1 Three.js unit = 1 meter`) so props feel physically accurate in hand.
  - Profile frame timing directly on headset hardware (Meta Quest Developer Hub / OVR Metrics Tool) to confirm sustained 72+ fps with zero dropped frames during interactions.

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/xr](https://github.com/pmndrs/xr)
- **Live Docs & Examples**: [https://pmndrs.github.io/xr/docs/getting-started/introduction](https://pmndrs.github.io/xr/docs/getting-started/introduction)
- **License**: MIT — permissive for commercial and indie games.
