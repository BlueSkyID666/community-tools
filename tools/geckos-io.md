---
title: geckos.io
tagline: Real-time UDP client/server networking for browser games using WebRTC DataChannels and Node.js to eliminate WebSocket TCP head-of-line blocking.
kind: library
category: gameplay-physics
platforms:
  - universal
  - threejs
  - webgl
  - webgpu
tags:
  - multiplayer
  - netcode
  - webrtc
  - udp
  - nodejs
  - datachannel
  - threejs
  - realtime
license: BSD-3-Clause
repo_url: https://github.com/geckosio/geckos.io
demo_url: ""
image_url: https://raw.githubusercontent.com/geckosio/geckos.io/master/readme/thumbnail.png
install_cmd: npm install @geckos.io/server @geckos.io/client
author:
  github: geckosio
  name: geckos.io
  url: https://github.com/geckosio
verify_note: Reviewed geckosio/geckos.io WebRTC DataChannel architecture, node-datachannel server transport, raw binary packets, and ICE/portRange configuration.
agent_prompt: |
  You are helping a game developer build low-latency UDP multiplayer networking for a Three.js, WebGL/WebGPU, or 2D browser game using geckos.io (https://github.com/geckosio/geckos.io).
  1. Read the repository README, deployment/firewall notes, and BSD-3-Clause LICENSE first.
  2. Ask the user about their multiplayer architecture and deployment host: authoritative tick rate (e.g., 20–60 Hz), whether packets should use binary `channel.raw.emit(buffer)` vs. typed event messages, room structure, and whether their server host allows opening an explicit UDP port range (`portRange`) plus STUN/TURN (`iceServers`).
  3. Ask before installing `@geckos.io/server` / `@geckos.io/client` or creating server packages and firewall/proxy configurations.
  4. Wire `@geckos.io/server` on Node.js with HTTP signaling, explicit `authorization` hooks, fixed-timestep simulation loops, and compact binary state snapshots (`DataView`/`TypedArray` via `channel.raw.emit`) for high-frequency movement while reserving `{ reliable: true }` strictly for critical discrete events (match start, spawn, weapon pickup).
  5. Implement sequence numbers, stale-packet discard, client-side entity interpolation (snapshot buffer ~100 ms behind server time), and graceful disconnect cleanup on the Three.js client.
  6. Verify with two browser clients connected locally and under simulated 100 ms latency + 5% packet loss, confirming smooth movement without TCP freeze spikes and clean room/channel teardown on tab close.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - netcode-multiplayer
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - multiplayer netcode
  - rollback sync
  - multiplayer
  - netcode
  - webrtc
  - udp
technology:
  - Three.js
  - WebGL
  - WebGPU
threejs_integration: ready
related:
  - bevy-replicon
  - box2d
  - colyseus
  - ggpo
---

> Open-source project by **[geckosio](https://github.com/geckosio)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard browser multiplayer leans on WebSockets—which run over TCP. The moment a single Wi-Fi or cellular packet drops, TCP stalls *every* subsequent snapshot behind a retransmission queue (head-of-line blocking), causing players in fast-paced FPS, racing, or physics-driven Three.js games to freeze for 300–800 ms and then violently rubber-band.

**geckos.io** brings true **unreliable, unordered UDP** networking to browser games by pairing native browser **WebRTC DataChannels** (`ordered: false, maxRetransmits: 0`) with a lightweight **Node.js server** powered by C++ `node-datachannel`. It wraps the messy SDP/ICE signaling handshake behind a clean Socket.io-style API—so Directed Games projects can stream 30–60 Hz quantized transform snapshots and client input streams with minimal jitter, while dropping stale packets instead of stalling the simulation.

## Key Capabilities & Technical Architecture

- **True Unreliable UDP over WebRTC DataChannels**: Uses `RTCDataChannel` configured for fire-and-forget datagrams so lost physics/position snapshots are skipped cleanly in favor of the freshest state—eliminating TCP head-of-line stalls.
- **Zero-Overhead Binary Streams (`channel.raw`)**: Send raw `ArrayBuffer` / `Uint8Array` / Node `Buffer` payloads directly via `channel.raw.emit()` without JSON serialization or string event-name overhead, ideal for bit-packed ECS or transform snapshots.
- **Selective Reliability & Built-In Rooms**: Supports per-message `{ reliable: true, interval, runs }` retry options for critical discrete events (join, kill feed, round end) alongside room scoping (`channel.join(roomId)`, `io.room(roomId).emit(...)`).
- **Familiar HTTP Signaling & Auth Hooks**: Performs initial WebRTC offer/answer exchange over standard HTTP/HTTPS (compatible with Express/Fastify/Node `http.Server`), with built-in `authorization(auth, request)` middleware for JWT or session verification before opening a UDP channel.
- **Production Firewall & NAT Controls**: Configurable `iceServers` (STUN/TURN) and explicit UDP `portRange: { min, max }` settings so Linux/Docker game servers can expose predictable firewall rules cleanly.

## Integration & Implementation Playbook

1. **Install Server & Client Packages**:
   Install `@geckos.io/server` in your Node.js `server/` workspace and `@geckos.io/client` in your Three.js/browser `client/` workspace.
2. **Boot the Authoritative Node.js Server**:
   ```ts
   import geckos, { iceServers } from '@geckos.io/server';

   const io = geckos({
     iceServers: process.env.NODE_ENV === 'production' ? iceServers : [],
     portRange: { min: 10000, max: 10500 },
   });

   io.listen(3000);

   io.onConnection((channel) => {
     channel.join('arena-1');

     // Receive compact binary client input packets (seq, moveX, moveZ, yaw)
     channel.onRaw((rawBuffer) => {
       handlePlayerInput(channel.id, rawBuffer as Buffer);
     });

     // Reliable event for match-critical notifications
     channel.emit('spawn', { id: channel.id }, { reliable: true });

     channel.onDisconnect(() => {
       removePlayer(channel.id);
     });
   });
   ```
3. **Connect from the Three.js Browser Client**:
   ```ts
   import geckos from '@geckos.io/client';

   const channel = geckos({ url: 'https://game.example.com', port: 443 });

   channel.onConnect((error) => {
     if (error) {
       console.error('WebRTC connect failed:', error.message);
       return;
     }

     channel.onRaw((buffer) => {
       const view = new DataView(buffer as ArrayBuffer);
       const tick = view.getUint32(0, true);
       // Ignore out-of-order stale snapshots; push fresher ones to interpolation ring buffer
       pushSnapshotIfNewer(tick, view);
     });
   });
   ```
4. **Sequence & Interpolate Unordered Packets**:
   Because UDP datagrams can arrive out of order or vanish completely, prepend a monotonic `uint32` tick/sequence number to every snapshot and discard packets older than the last applied tick. Buffer the last 2–3 server snapshots and interpolate remote Three.js entity positions ~80–100 ms behind live server time.

## Performance Budget, Trade-offs & Verification

- **NAT / Corporate Firewall Reality**: Unlike WebSockets over port 443, WebRTC UDP requires open server UDP ports (`portRange`) and STUN/TURN fallback (`iceServers`) for players behind strict symmetric NATs or corporate firewalls. Budget a lightweight coturn relay if you need 99.9% connectivity on restricted networks.
- **Native Server Addon**: `@geckos.io/server` relies on native C++ bindings (`node-datachannel`). Always build or install on the target Linux/macOS/Windows architecture (or inside your production Docker image) rather than copying `node_modules` across OSes.
- **MTU Payload Discipline**: Keep individual unreliable datagrams under ~1,200 bytes (below typical IPv4/IPv6 MTU) to prevent IP fragmentation—which multiplies packet loss probability. Use quantized `Int16` coordinates and spatial interest culling for large worlds.
- **Verification Checklist**:
  - Connect two clients locally and verify both `channel.raw.emit` binary snapshots and `{ reliable: true }` match events arrive cleanly.
  - Inject 80 ms jitter + 5% packet loss (using Linux `tc netem` or Clumsy on Windows) and confirm out-of-order packets are dropped cleanly without freezing Three.js rendering.
  - Verify server UDP `portRange` connectivity behind a reverse proxy (HTTPS signaling over 443, direct UDP media on configured ports) before shipping to production.

## Source & Licensing

- **Repository**: [https://github.com/geckosio/geckos.io](https://github.com/geckosio/geckos.io)
- **License**: BSD-3-Clause — permissive open-source license suitable for commercial and indie games with upstream copyright attribution.
