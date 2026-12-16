---
title: Colyseus
tagline: Authoritative Node.js/TypeScript multiplayer game server framework with binary delta state sync, room matchmaking, reconnection, and cross-engine SDKs.
kind: library
category: gameplay-physics
platforms:
  - universal
  - threejs
  - unity
  - godot
tags:
  - multiplayer
  - netcode
  - websockets
  - authoritative-server
  - nodejs
  - typescript
  - state-sync
  - threejs
license: MIT
repo_url: https://github.com/colyseus/colyseus
demo_url: https://colyseus.io
image_url: ""
install_cmd: npm install colyseus @colyseus/sdk
author:
  github: colyseus
  name: Endel Dreyer (Colyseus)
  url: https://github.com/colyseus
verify_note: Reviewed colyseus/colyseus authoritative room model, binary Schema delta sync, Redis scaling, and client SDK matrix.
agent_prompt: |
  You are helping a game developer add authoritative multiplayer to a Three.js, React Three Fiber, Godot, or Unity game using Colyseus (https://github.com/colyseus/colyseus).
  1. Read the repository README, docs (https://docs.colyseus.io/), and MIT LICENSE first.
  2. Ask the user about their game genre and tick model: realtime action (e.g., 20 Hz server patch rate + client-side interpolation/prediction), lobby/party game, or turn-based strategy—and whether the server lives in a separate `server/` package inside a monorepo.
  3. Ask before creating new server directories, installing `colyseus` / `@colyseus/schema` / `@colyseus/sdk`, or modifying bundler/proxy configs.
  4. Design clean `@colyseus/schema` state classes (only syncing authoritative fields needed by clients, keeping inputs minimal), handle `onJoin` / `onLeave` (with `allowReconnection` grace window) / `onMessage` input validation on the server, and wire `@colyseus/sdk` (or `@colyseus/react`) cleanly on the client with smooth `lerp`/`slerp` interpolation into Three.js meshes.
  5. Keep server tick loops (`setSimulationInterval`) fixed-timestep and validate every client input server-side to prevent speed/teleport exploits.
  6. Verify by booting the local Colyseus server, connecting two concurrent browser clients to the same room, testing movement/action synchronization, disconnecting and reconnecting one client, and verifying clean room disposal when empty.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - dynamic-sky
  - atmospheric-scattering
  - procedural-cities
  - living-cities
  - netcode-multiplayer
search_terms:
  - game physics
  - gameplay systems
  - photorealistic sky
  - atmospheric scattering
  - procedural cities
  - urban environments
  - multiplayer netcode
  - rollback sync
  - multiplayer
  - netcode
technology:
  - Three.js
  - Unity
  - Godot
  - TypeScript
threejs_integration: ready
related:
  - entt
  - koota
  - bevy-replicon
  - box2d
---

> Open-source project by **[colyseus](https://github.com/colyseus)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Rolling raw WebSockets for a multiplayer browser game starts simple and ends in pain: custom JSON serialization eats bandwidth, matchmaking lobbies race-condition under load, dropped mobile connections wipe player progress, and trusting client-sent coordinates turns competitive matches into cheat-fests within a day.

**Colyseus** is the premier open-source **Authoritative Multiplayer Framework for Node.js & TypeScript**, trusted by web and cross-platform indie studios to power everything from 2-player turn-based card games to 10,000+ CCU real-time arenas. You write authoritative room logic and typed `@colyseus/schema` state once in TypeScript, and Colyseus automatically streams **binary, delta-compressed state patches** to official clients across **Three.js / TypeScript (`@colyseus/sdk`), React (`@colyseus/react`), Unity, Godot, Construct, Defold, and C/raylib**.

## Key Capabilities & Technical Architecture

- **Binary Delta-Compressed State Sync (`@colyseus/schema`)**: Annotate server-side state classes (`MapSchema`, `ArraySchema`, primitive floats/ints/strings) and mutate them naturally in your simulation loop; Colyseus computes exact diffs at your configured `patchRate` (default 20 Hz / 50 ms) and broadcasts compact binary patches automatically.
- **Authoritative Room Lifecycle & Matchmaking**: Built-in `Room` abstractions with `onCreate`, `onAuth`, `onJoin`, `onLeave`, `onDispose`, filterable room discovery (`joinOrCreate`, `create`, `joinById`), seat reservations, and `allowReconnection()` for surviving brief Wi-Fi drops.
- **Fixed-Timestep Server Simulation**: `this.setSimulationInterval((dt) => ...)` runs deterministic physics/AI ticks (compatible with headless `Yuka`, `Rapier`, or `recast-navigation-js` in Node.js) completely separated from network patch rate.
- **Horizontal Scaling & Monitoring**: Scales smoothly from a single Node process to multi-process/multi-node clusters via Redis presence and drivers, with a built-in web monitor and load-testing tooling.

## Integration & Implementation Playbook

1. **Separate Client & Server Cleanly (Shared Schema Types)**: Place your Colyseus server in `server/` (with `colyseus` + `@colyseus/schema`) and your Three.js / R3F game in `client/` (with `@colyseus/sdk` or `@colyseus/react`). Share message type constants and schema interfaces so TypeScript catches protocol drift at compile time.
2. **Send Intents, Not Positions**:
   - Have the Three.js client send lightweight input intents (`room.send('input', { moveX, moveZ, yaw, fire })`).
   - Run movement, speed clamping, cooldowns, and hit validation inside the Colyseus `Room` `setSimulationInterval` loop, updating `PlayerState` schema properties on the server.
3. **Interpolate Smoothly on the Three.js Client**: Because server state patches typically arrive at 15–20 Hz while Three.js renders at 60–144 Hz, store the latest server target position/quaternion per remote player and smoothly interpolate (`mesh.position.lerp(targetPos, 1 - Math.exp(-12 * dt))`) inside `requestAnimationFrame` / `useFrame`. For the local player, apply client-side prediction with gentle reconciliation if error exceeds a threshold.
4. **Support Graceful Reconnects**: Inside `onLeave(client, consented)`, if `!consented`, call `await this.allowReconnection(client, 20)` so players refreshing a mobile tab or switching networks resume seamlessly without losing their match slot.

## Performance Budget, Trade-offs & Verification

- **WebSockets (TCP) vs. UDP**: Colyseus runs over WebSockets (reliable ordered TCP), which works effortlessly through every corporate firewall, browser, and mobile carrier without WebRTC STUN/TURN headaches. For hyper-competitive twitch shooters requiring unreliable UDP-style state snapshots, keep patch payloads tiny (quantized ints/floats, spatial interest filtering via `@filter`) and target 20–30 Hz patch rates.
- **Bandwidth Hygiene**: Never stuff static level geometry or unchanging strings into synced `Schema` fields—sync only minimal mutable IDs, quantized transforms, and state enums. Use `room.broadcast()` for transient one-shot VFX events (explosions, hit markers) rather than mutating permanent state maps.
- **Verification Checklist**:
  - Connect 2–4 browser tabs locally (`joinOrCreate('arena')`) and verify join/leave listeners cleanly spawn and dispose Three.js player meshes with zero ghost entities.
  - Simulate 100–150 ms latency and brief offline drops in DevTools Network throttling to confirm client interpolation stays smooth and `allowReconnection()` restores player control.
  - Run a malformed client message test (out-of-bounds velocity, invalid payload types) against the server and confirm authoritative validation rejects it without crashing the room.

## Source & Licensing

- **Repository**: [https://github.com/colyseus/colyseus](https://github.com/colyseus/colyseus)
- **Website & Docs**: [https://colyseus.io](https://colyseus.io)
- **License**: MIT — permissive for commercial games and custom multiplayer backends.
