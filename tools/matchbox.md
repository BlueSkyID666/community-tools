---
title: "Matchbox"
tagline: "Rust cross-platform WebRTC data-channel transport and WebSocket room signaller for seamless browser-to-native multiplayer netcode."
kind: library
category: gameplay-physics
platforms:
  - universal
  - rust
tags:
  - webrtc
  - netcode
  - multiplayer
  - rust
  - wasm
  - browser-games
  - p2p
license: "Apache-2.0"
repo_url: "https://github.com/johanhelsing/matchbox"
demo_url: ""
image_url: ""
install_cmd: "cargo add matchbox_socket"
author:
  github: "johanhelsing"
  name: "johanhelsing"
  url: "https://github.com/johanhelsing"
agent_prompt: |
  Before integrating or porting WebRTC multiplayer transport from `johanhelsing/matchbox`, read the upstream `README.md` and `LICENSE` (Apache-2.0).

  Inspect these key source files:
  - `matchbox_signaling/src/topologies/full_mesh.rs` (`PeerRequest`, `add_peer`, `remove_peer`)
  - `matchbox_socket/src/webrtc_socket/mod.rs` (`signaling_loop`, `KeepAlive`, `handshake_signals`)
  - `matchbox_socket/src/webrtc_socket/socket.rs` (`ChannelConfig`, `WebRtcSocketBuilder`, `build`, `is_relayed`, `try_send`, `try_update_peers`, `create_data_channels_ready_fut`, `signaling_error`)
  - `matchbox_socket/src/webrtc_socket/wasm.rs` (`WasmSignaller`, `received_candidates`, `report_candidate_pairs`, `channels_ready`, `try_add_rtc_ice_candidate`, `create_rtc_peer_connection`, `notify_on_connection_failure`, `data_channel_config`)
  - `matchbox_socket/src/webrtc_socket/native.rs` (`attempts`, `complete_handshake`, `create_answer`, `peer_loop`, `report_candidate_pairs`, `ConnectionGuard`, `send_pending_candidates`, `forward_data_channel_events`)

  Then integrate `matchbox_socket` (or port its negotiated-channel WebRTC handshake to TypeScript/browser or another engine):
  1. Ask the user before modifying `Cargo.toml`, signaling server configs, or existing networking layers.
  2. Enforce identical non-empty ordered channel tables across all peers using explicit negotiated 16-bit channel IDs (index 0..C-1), and publish `Connected` only once every configured channel opens.
  3. Register incoming peers in the signaling room *before* broadcasting `NewPeer` to avoid join races, buffer early remote ICE candidates on both browser and native sides, and ensure established peer-to-peer sessions keep running even if the signaling WebSocket drops.
  4. Verify with local two-peer tests: reject empty channel tables, confirm `Connected` waits for all channels (e.g., ID 1 opens before ID 0), test byte-exact binary delivery isolated per channel, verify signaling dial retry intervals (0, 3, 6 s), and confirm established peers survive signaling disconnect while signaling errors before any peer connects terminate the socket with that error.
verify_note: "Reviewed johanhelsing/matchbox full-mesh signaller, socket builder, and WASM/native WebRTC backends at commit 02ca848."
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
  - webrtc
  - netcode
  - multiplayer
  - rust
technology:
  - Rust
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - bevy-replicon
  - box2d
  - colyseus
  - geckos-io
---

> Open-source project by **[johanhelsing](https://github.com/johanhelsing)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Shipping real-time multiplayer in the browser hits an immediate wall: browsers cannot open raw UDP sockets, and TCP WebSockets introduce head-of-line blocking that ruins fast action, rollback netcode, and physics sync. **Matchbox** bridges this gap with a clean Rust + WASM WebRTC data-channel transport paired with a lightweight WebSocket room signaller, letting browsers and native desktop clients exchange low-latency unordered/unreliable and ordered/reliable binary game packets directly peer-to-peer.

For Directed Games creators building browser-first multiplayer games (whether in Rust/WASM/Bevy or porting the exact signaling and negotiated-channel architecture into TypeScript for Three.js/WebGPU worlds), Matchbox eliminates the messy boilerplate of asymmetric browser/native SDP negotiation, trickle ICE buffering, multi-channel readiness gating, and STUN/TURN relay diagnostics.

## Technical Architecture & Key Source Files

Matchbox separates room-level WebSocket signaling from peer-to-peer WebRTC media/data loops and abstracts browser (`web-sys`) and native (`webrtc-rs`) quirks behind one uniform channel-indexed socket API.

- **Full-mesh room signaling**: [`full_mesh.rs#L61-L249`](https://github.com/johanhelsing/matchbox/blob/02ca84838c138ca1b15815780a1a6ded1f5df508/matchbox_signaling/src/topologies/full_mesh.rs#L61-L249) (`PeerRequest`, `add_peer`, `remove_peer`) manages room membership and relays JSON-framed SDP offers, answers, and ICE candidates strictly within a room—never touching game packet traffic. Existing room members receive `NewPeer` and act as WebRTC offerers while the joining peer acts as answerer.
- **Shared signaling & peer mailbox orchestration**: [`mod.rs#L95-L297`](https://github.com/johanhelsing/matchbox/blob/02ca84838c138ca1b15815780a1a6ded1f5df508/matchbox_socket/src/webrtc_socket/mod.rs#L95-L297) (`signaling_loop`, `KeepAlive`, `handshake_signals`) drives signaling reconnect attempts (default 3 attempts, 3 s finite retry delay, 10 s keepalive) and dispatches signals into per-peer mailboxes. Retaining each peer's mailbox prevents late signaling messages from accidentally restarting a fresh handshake.
- **Multi-channel socket API & lifecycle**: [`socket.rs#L31-L949`](https://github.com/johanhelsing/matchbox/blob/02ca84838c138ca1b15815780a1a6ded1f5df508/matchbox_socket/src/webrtc_socket/socket.rs#L31-L949) (`ChannelConfig`, `WebRtcSocketBuilder`, `build`, `is_relayed`, `try_send`, `try_update_peers`, `create_data_channels_ready_fut`, `signaling_error`) configures an identical ordered list of negotiated data channels (`id = 0..C-1`), where reliable means ordered with unlimited retries and unreliable means unordered with `0` retransmissions. A peer transitions to `Connected` only after *every* configured channel reports open; once peers are active, a signaling drop does not tear down established P2P links. Unit tests for signaling failures and empty channel tables live in [`socket.rs#L1001-L1088`](https://github.com/johanhelsing/matchbox/blob/02ca84838c138ca1b15815780a1a6ded1f5df508/matchbox_socket/src/webrtc_socket/socket.rs#L1001-L1088).
- **WASM browser backend**: [`wasm.rs#L52-L796`](https://github.com/johanhelsing/matchbox/blob/02ca84838c138ca1b15815780a1a6ded1f5df508/matchbox_socket/src/webrtc_socket/wasm.rs#L52-L796) (`WasmSignaller`, `received_candidates`, `report_candidate_pairs`, `channels_ready`, `try_add_rtc_ice_candidate`, `create_rtc_peer_connection`, `notify_on_connection_failure`, `data_channel_config`) waits for local ICE gathering to complete before emitting SDP, buffers early remote ICE candidates until remote descriptions install, sends directly onto `RTCDataChannel`, and polls candidate-pair stats every 1 s to report whether traffic is TURN-relayed.
- **Native Rust backend**: [`native.rs#L59-L751`](https://github.com/johanhelsing/matchbox/blob/02ca84838c138ca1b15815780a1a6ded1f5df508/matchbox_socket/src/webrtc_socket/native.rs#L59-L751) (`attempts`, `complete_handshake`, `create_answer`, `peer_loop`, `report_candidate_pairs`, `ConnectionGuard`, `send_pending_candidates`, `forward_data_channel_events`) queues local ICE candidates until descriptions settle, routes outgoing packets through per-peer/per-channel async workers, and tears down cleanly via RAII `ConnectionGuard`.

## Integration & Implementation Playbook

Transport contracts to enforce in Rust or a TypeScript/JS WebRTC port:

- **Identical negotiated channel tables**: Every peer in a room must declare the exact same non-empty ordered list of `ChannelConfig` entries so both sides pre-create matching 16-bit negotiated channel IDs (`0..C-1`) without waiting for remote `ondatachannel` announcements. Remember that `max_retransmits` counts retry attempts (not milliseconds).
- **Decoupled send/receive ownership**: Enqueuing a `(peerId, bytes)` packet returns immediately without delivery acknowledgment; unknown destinations drop cleanly. Always drain peer state transitions (`Connected` / `Disconnected`) before refreshing relay metadata or processing gameplay packets.

Implementation steps:

1. **Stand up the room WebSocket relay**: Define an explicit JSON signaling envelope (`assign(id)`, `join(id)`, `leave(id)`, `keepalive`, `signal(dest/src, subtype, payload)`). Serialize room mutations and register each newcomer *before* broadcasting `join` to existing members to prevent early-offer lookup races.
2. **Pre-allocate negotiated channels & mailboxes**: For each remote peer, spin up a signal mailbox and pre-create every configured channel with `negotiated: true, id: channelIndex`, attaching per-channel open readiness flags and binary receive queues.
3. **Harden SDP + trickle ICE ordering**: Handle asymmetric offer/answer timing cleanly and buffer early remote ICE candidates on *both* browser and native clients until `setRemoteDescription` finishes. Treat `null` ICE candidates as end-of-candidates cleanly.
4. **Gate readiness & idempotent teardown**: Publish `Connected(peerId)` only when all `C` channels have opened; if failure occurs before readiness, emit `Disconnected` instead. On peer leave or RTC failure/close, make teardown idempotent—removing stale send handles, detaching callbacks, and closing `RTCPeerConnection` cleanly.
5. **Expose optional TURN relay diagnostics**: Poll candidate-pair stats on a 1 s cadence and emit changes only when the `(localType, remoteType)` tuple changes (reporting `is_relayed = true` if either side is `Relay`, and `unknown` rather than `direct` when stats are absent).

## Performance Budget, Trade-offs & Verification

- **Full-mesh connection scaling**: With `N` players and `C` channels per peer, a full mesh opens `N * (N - 1) / 2` WebRTC peer connections and `(N - 1) * C` channel endpoints per client. At `N = 8, C = 2`, that equals `28` total connections (`14` local channel endpoints per player). Because Matchbox's application queues are unbounded by default, bound or monitor outbound queue depth (`64` queued `256 B` packets across 14 endpoints already uses ~229 KB before receive buffers and SCTP/WebRTC internal buffering) and profile browser receive / native send buffer copies.
- **Common pitfalls**:
  - *Connected never fires despite signaling success*: Almost always a mismatched channel list order/count across peers or dropped early ICE candidates before `setRemoteDescription`.
  - *Duplicate `Disconnected` events*: `PeerLeft` from signaling and RTC worker teardown can both emit disconnect transitions; deduplicate state changes in your game layer.
  - *Signaling drop vs. gameplay drop*: A room that stops accepting newcomers while active players keep fighting has lost its WebSocket signaller, not its WebRTC mesh; surface signaling health separately before recreating the socket.
- **Verification checks**:
  - *Two-peer local handshake fixture*: Launch peers `A` and `B` with empty ICE URLs and two channels `[ordered/unlimited, unordered/0]`. In a scripted test, open channel `1` first and confirm readiness stays `1/2` with zero `Connected` events; then open channel `0` and assert `Connected(B)` fires. Send `[0x00, 0x7F, 0xFF]` on channel `0` and assert `B` drains those exact 3 bytes on channel `0` and nothing on channel `1`.
  - *Retry & fault-isolation checks*: With a fake clock and failing dialer, assert signaling retries at `0 s`, `3 s`, and `6 s` with no 4th attempt. Reject zero-channel configs, confirm malformed signaling JSON does not kill subsequent valid events, verify signaling failure with zero peers terminates the socket with the signaling error, and confirm established peer packets keep flowing even after the signaling server stops.

## Source & Licensing

- **Repository**: [https://github.com/johanhelsing/matchbox](https://github.com/johanhelsing/matchbox)
- **License**: `Apache-2.0` — permissive open-source license suitable for commercial and indie multiplayer titles (preserve Apache-2.0 attribution and NOTICE terms).
