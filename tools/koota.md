---
title: Koota
tagline: ECS-based real-time state management for React, React Three Fiber, and TypeScript combining fast SoA simulation loops with granular UI reactivity.
kind: library
category: gameplay-physics
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
tags:
  - ecs
  - state-management
  - react-three-fiber
  - typescript
  - threejs
  - simulation
  - gameplay
  - reactivity
license: ISC
repo_url: https://github.com/pmndrs/koota
demo_url: ""
image_url: ""
install_cmd: npm install koota
author:
  github: pmndrs
  name: Poimandres (pmndrs)
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/koota world/trait/relation API, SoA vs AoS trait schemas, query modifiers, and koota/react hooks.
agent_prompt: |
  You are helping a game developer structure real-time game simulation and UI state with Koota (https://github.com/pmndrs/koota) in a React Three Fiber (R3F), Three.js, or TypeScript game.
  1. Read the repository README and ISC LICENSE first, and verify React / `@react-three/fiber` versions in `package.json`.
  2. Ask the user how their game separates high-frequency simulation (60–120 Hz physics, movement, projectiles inside `useFrame`) from reactive React UI/scene mounting (HUD health bars, inventory, spawning/despawning entity views).
  3. Ask before installing `koota` or migrating existing Zustand/Redux/React Context stores.
  4. Define typed `trait()` schemas cleanly—using plain primitive/object defaults for fast Structure-of-Arrays (SoA) traits (like `Position`, `Velocity`, `Health`) and callback factories for Array-of-Structures (AoS) traits holding Three.js `Object3D` refs or class instances—and use `relation()` for hierarchies, targeting, or ownership.
  5. Run hot-path simulation systems via `world.query(...).updateEach(...)` inside a single central `useFrame` loop (zero React re-renders), and restrict `useQuery` / `useTrait` hooks from `koota/react` strictly to scene composition and HUD components that genuinely need reactive updates.
  6. Verify with React DevTools Profiler that per-frame movement ticks trigger zero unnecessary React renders, while spawning/destroying entities or mutating HUD traits updates the UI accurately and cleans up subscriptions on unmount.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - dynamic-sky
  - atmospheric-scattering
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - photorealistic sky
  - atmospheric scattering
  - procedural cities
  - urban environments
  - ecs
  - state management
  - react three fiber
  - typescript
technology:
  - Three.js
  - WebGPU
  - WebGL
  - TypeScript
threejs_integration: ready
related:
  - colyseus
  - entt
  - behaviortree-cpp
  - bevy-replicon
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

React Three Fiber (R3F) developers constantly hit an architectural split: React state and standard stores like Zustand shine for menus, HUDs, and declarative scene composition, but updating 500 moving enemies, bullets, or particle transforms through React re-renders destroys frame pacing. Conversely, dropping in a raw C-style ECS often creates painful boilerplate just to render a health bar or mount a React component when an enemy spawns.

**Koota** (built by Poimandres, the collective behind R3F and Drei) bridges both worlds in a single TypeScript ECS state library. It gives you cache-friendly **Structure-of-Arrays (SoA) traits**, entity relations, and zero-re-render `updateEach()` hot loops for 60–120 Hz Three.js / WebGPU gameplay systems, while exposing ergonomic `koota/react` hooks (`useQuery`, `useTrait`, `useWorld`) so your R3F scene graph and HUD stay cleanly reactive without glue code.

## Key Capabilities & Technical Architecture

- **Hybrid SoA & AoS Traits**: Plain-object schemas like `trait({ x: 0, y: 0, z: 0 })` automatically compile into Structure-of-Arrays storage for fast iteration, while callback-factory traits like `trait(() => new THREE.Vector3())` or `trait(() => null as THREE.Mesh | null)` store rich class instances and Three.js object references as Array-of-Structures (AoS).
- **Composable Queries & Modifiers**: Query entities with `world.query(Position, Velocity, Not(Frozen))`, track reactive mutations with `Changed(...)` and `Added(...)` modifiers, and batch-mutate values via `updateEach(([pos, vel]) => ...)` with automatic change notifications only when required.
- **First-Class Entity Relations**: Model parent-child hierarchies, squad membership, target locks, and inventory containment using `relation({ exclusive: true, autoRemoveTarget: true })`—letting queries traverse gameplay graphs cleanly without ad-hoc ID maps.
- **Granular React & R3F Bindings (`koota/react`)**: Wrap your app or canvas in `<WorldProvider world={world}>`, render entity lists via `useQuery(Enemy, MeshAsset)`, and subscribe individual HUD widgets to exact traits via `useTrait(player, Health)` without causing parent trees to re-render.
- **World-Level Singletons**: Attach global game state (clock, score, wave number, input state, camera reference) directly onto the `world` instance itself (`world.add(Time, GameState)`) so global and entity state share one unified API.

## Integration & Implementation Playbook

1. **Install Koota**:
   Run `npm install koota`. Core ECS APIs import from `'koota'` (usable in vanilla Three.js, WebGPU, or Node.js), and React hooks import from `'koota/react'`.
2. **Define Traits, Relations & World**:
   ```ts
   import { createWorld, trait, relation } from 'koota';
   import * as THREE from 'three';

   export const Position = trait({ x: 0, y: 0, z: 0 });
   export const Velocity = trait({ x: 0, y: 0, z: 0 });
   export const Health = trait({ current: 100, max: 100 });
   export const MeshRef = trait(() => null as THREE.Object3D | null);
   export const TargetOf = relation({ exclusive: true });

   export const world = createWorld();
   ```
3. **Run Simulation Systems Inside `useFrame` (Zero React Renders)**:
   ```ts
   import { useFrame } from '@react-three/fiber';
   import { world, Position, Velocity, MeshRef } from './ecs';

   export function SimulationLoop() {
     useFrame((_, delta) => {
       const dt = Math.min(delta, 0.05);
       world.query(Position, Velocity).updateEach(([pos, vel]) => {
         pos.x += vel.x * dt;
         pos.y += vel.y * dt;
         pos.z += vel.z * dt;
       });

       world.query(Position, MeshRef).readEach(([pos, mesh]) => {
         if (mesh) mesh.position.set(pos.x, pos.y, pos.z);
       });
     });
     return null;
   }
   ```
4. **Bind Declarative Views & HUD Selectively**:
   Use `const enemies = useQuery(Position, Health)` only in your spawner component (which re-renders solely when entities enter/leave the query, never when `Position` changes) and `useTrait(playerEntity, Health)` in your HUD bar so React only repaints when health actually changes.

## Performance Budget, Trade-offs & Verification

- **Avoid Subscribing React to Per-Frame Traits**: Never call `useTrait(entity, Position)` inside a component that updates 60 times per second—sync continuous transforms imperatively to `THREE.Object3D` or `InstancedMesh` inside `useFrame`, and reserve `useTrait` for discrete gameplay events (HP, ammo, status effects, inventory).
- **SoA vs. AoS Ergonomics**: SoA traits give Koota high iteration throughput, while `updateEach` adds convenience wrappers and change tracking. For extreme 100,000+ particle simulations where every nanosecond counts, use raw TypedArray stores or GPU compute shaders; for 500–20,000 rich gameplay entities in an R3F/Three.js title, Koota hits a strong sweet spot between speed and maintainability.
- **Lifecycle Hygiene**: Always destroy entities via `entity.destroy()` when scenes reset or levels unload, and call `world.reset()` between matches so stale relations and trait stores never leak across sessions.
- **Verification Checklist**:
  - Open React DevTools Profiler ("Highlight updates") while running the main `useFrame` loop and verify moving entities cause zero React component flashes.
  - Spawn and destroy 1,000 entities dynamically and confirm `useQuery` mounts/unmounts visual components cleanly and frees `MeshRef` entries.
  - Mutate a `Health` trait inside a simulation system and confirm the subscribed HUD component updates immediately with the exact new value.

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/koota](https://github.com/pmndrs/koota)
- **License**: ISC — permissive open-source license suitable for commercial and indie games.
