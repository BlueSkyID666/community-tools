---
title: Ecctrl
tagline: Physics-driven floating-capsule character controller for React Three Fiber and Rapier with spring-damped stairs, slopes, camera, and animations.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - character-controller
  - react-three-fiber
  - rapier
  - threejs
  - physics
  - third-person
  - camera-controller
  - gameplay
license: MIT
repo_url: https://github.com/pmndrs/ecctrl
demo_url: ""
image_url: https://raw.githubusercontent.com/pmndrs/ecctrl/main/docs/images/ecctrl-hero.gif
install_cmd: npm install ecctrl
author:
  github: pmndrs
  name: Poimandres (pmndrs)
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/ecctrl floating-capsule Rapier physics model, EcctrlAnimation state machine, EcctrlJoystick, and camera collision spring.
agent_prompt: |
  You are helping a game developer integrate Ecctrl (https://github.com/pmndrs/ecctrl) into a React Three Fiber (`@react-three/fiber`) + Rapier (`@react-three/rapier`) 3D game.
  1. Read the repository README and MIT LICENSE first, and check installed peer versions of `three`, `@react-three/fiber`, `@react-three/drei`, and `@react-three/rapier` in `package.json`.
  2. Ask the user about their camera & movement requirements: third-person orbit vs. first-person (`camInitDis`), keyboard + mouse pointer lock vs. click-drag, mobile touch joystick (`EcctrlJoystick`), and whether they have a rigged GLB character with idle/walk/run/jump animation clips (`EcctrlAnimation`).
  3. Ask before installing `ecctrl` or its peer dependencies (`@react-three/rapier`, `@react-three/drei`).
  4. Wrap the scene cleanly in `<KeyboardControls map={keyboardMap}>` and `<Physics>`, mount `<Ecctrl>` with properly tuned `capsuleHalfHeight`, `capsuleRadius`, `floatHeight`, `springK`, and `maxVelLimit` matching the character's real-world meter height, and ensure level colliders use `<RigidBody type="fixed" colliders="trimesh">` (or simplified convex hulls).
  5. Wire `EcctrlAnimation` using the exact clip names inspected from the GLTF `animations` array, and connect custom actions (attack, dash, interact) through Ecctrl's Zustand `useGame` store without breaking grounded/falling state transitions.
  6. Verify by walking up stairs and 35° slopes, jumping onto moving platforms, rotating the camera into tight corners (confirming zero wall clipping), and checking smooth animation crossfades on both desktop and mobile viewports.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - weather-precipitation
  - wind-simulation
  - procedural-terrain
  - hydraulic-erosion
  - character-realism
  - skeletal-rigging
search_terms:
  - game physics
  - gameplay systems
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - Three.js
  - WebGL
  - WebGPU
threejs_integration: ready
related:
  - bitecs
  - libtcod
  - newton
  - fantasy-map-generator
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building a great-feeling 3D character controller from scratch is notoriously time-consuming: raw rigid-body capsules snag on floor triangle seams, bounce uncontrollably down stairs, slide off moving platforms, and clip third-person cameras right through dungeon walls.

**Ecctrl** (maintained under Poimandres) gives React Three Fiber + Rapier projects a turnkey, production-proven **floating-capsule character controller** inspired by modern AAA movement systems. Instead of dragging a capsule bottom directly across level geometry, Ecctrl suspends the character's Rapier `RigidBody` on a tunable raycast spring-damper—letting players glide smoothly over steps, uneven terrain, dynamic physics props, and rotating platforms while shipping a built-in collision-aware orbit camera, GLTF animation state bridge, and mobile touch joystick out of the box.

## Key Capabilities & Technical Architecture

- **Floating-Capsule Spring-Damper Physics**: Casts a downward ground ray beneath a Rapier capsule `RigidBody` and applies Hooke's-law spring + damping impulses (`floatHeight`, `springK`, `dampingC`) to absorb stair risers, curbs, and terrain bumps without snagging or micro-bouncing.
- **Slope, Moving-Platform & Dynamic-Prop Handling**: Computes ground surface normals via a dedicated slope raycaster (`slopeMaxAngle`) to prevent wall-climbing, transfers reaction impulses to dynamic platforms under the character's feet, and inherits moving-platform velocity cleanly.
- **Collision-Aware Camera Rig**: Includes a smooth spring-damped third-person (or first-person via `camInitDis`) orbit camera with raycast wall avoidance (`camCollision`), pointer-lock or drag controls, and configurable zoom/pitch clamps.
- **Animation State Machine (`EcctrlAnimation`)**: Bridges movement states (`idle`, `walk`, `run`, `jump`, `jumpIdle`, `jumpLand`, `fall`, plus custom action slots) via an internal Zustand store (`useGame`) directly to Three.js `AnimationMixer` clips on your rigged GLB character.
- **Cross-Device Input (`KeyboardControls` + `EcctrlJoystick`)**: Integrates directly with `@react-three/drei`'s `KeyboardControls` for desktop WASD/Arrow/Sprint/Jump bindings and ships `<EcctrlJoystick />` for multi-touch mobile web games.

## Integration & Implementation Playbook

1. **Install & Verify Peer Dependencies**:
   ```bash
   npm install ecctrl @react-three/rapier @react-three/drei
   ```
   Confirm `@react-three/rapier` and `@react-three/fiber` match your React major version.
2. **Mount `KeyboardControls`, `Physics`, and `Ecctrl`**:
   ```tsx
   import { Canvas } from '@react-three/fiber';
   import { KeyboardControls } from '@react-three/drei';
   import { Physics, RigidBody } from '@react-three/rapier';
   import Ecctrl, { EcctrlAnimation } from 'ecctrl';

   const keyboardMap = [
     { name: 'forward', keys: ['ArrowUp', 'KeyW'] },
     { name: 'backward', keys: ['ArrowDown', 'KeyS'] },
     { name: 'leftward', keys: ['ArrowLeft', 'KeyA'] },
     { name: 'rightward', keys: ['ArrowRight', 'KeyD'] },
     { name: 'jump', keys: ['Space'] },
     { name: 'run', keys: ['Shift'] },
   ];

   const animationSet = {
     idle: 'Idle',
     walk: 'Walk',
     run: 'Run',
     jump: 'Jump_Start',
     jumpIdle: 'Jump_Loop',
     jumpLand: 'Jump_Land',
     fall: 'Fall',
   };

   export function GameScene() {
     return (
       <KeyboardControls map={keyboardMap}>
         <Canvas shadows>
           <Physics>
             <Ecctrl animated capsuleHalfHeight={0.35} capsuleRadius={0.3} floatHeight={0.3}>
               <EcctrlAnimation characterURL="/models/hero.glb" animationSet={animationSet}>
                 <HeroMesh />
               </EcctrlAnimation>
             </Ecctrl>
             <RigidBody type="fixed" colliders="trimesh">
               <LevelGeometry />
             </RigidBody>
           </Physics>
         </Canvas>
       </KeyboardControls>
     );
   }
   ```
3. **Match Character Height & Pivot Offset**:
   Measure your GLB character's height in meters (`Box3`) and position the child mesh vertically so its feet align with the bottom of `capsuleHalfHeight + capsuleRadius + floatHeight`. Enable `<Ecctrl debug>` briefly (with Leva) to tune `floatHeight`, `jumpVel`, `airDragMultiplier`, and `sprintMult` interactively.
4. **Drive Custom Actions**:
   Import `useGame` from `'ecctrl'` to trigger custom animations (`action1`–`action4`) or temporarily pause movement during cutscenes/dialogue without unmounting the physics body.

## Performance Budget, Trade-offs & Verification

- **Rapier WASM & Raycast Cost**: Ecctrl runs on `@react-three/rapier` (WASM) and issues a handful of raycasts per frame (ground, slope, and camera collision)—negligible overhead for single-player or local-player rigs, though remote multiplayer avatars should use lightweight interpolated meshes rather than full `<Ecctrl>` instances.
- **Physics-Driven Feel vs. Pure Kinematic**: Because Ecctrl is force/impulse-driven, characters naturally interact with physics crates, seesaws, and moving bridges—at the cost of needing careful `springK` / `dampingC` / `friction` tuning if you want ultra-snappy, zero-inertia arcade platforming.
- **Layer & Trigger Hygiene**: Put non-solid decorative foliage or trigger volumes on Rapier `sensor` colliders so Ecctrl's ground and camera collision rays don't bounce off invisible hitboxes or bushes.
- **Verification Checklist**:
  - Walk and sprint up stairs, ramps, and narrow doorways at both 60 Hz and 120 Hz refresh rates to verify frame-rate-independent movement and zero seam snagging.
  - Back the character into an interior corner and orbit the camera 360° to confirm `camCollision` pulls the camera forward smoothly without clipping through walls.
  - Test jump-to-fall-to-land animation transitions and verify feet touch the ground plane cleanly (no floating gap or sunken ankles).

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/ecctrl](https://github.com/pmndrs/ecctrl)
- **License**: MIT — permissive for commercial and indie games.
