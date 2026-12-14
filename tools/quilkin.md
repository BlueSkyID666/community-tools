---
title: Quilkin
tagline: Open-source Rust UDP proxy for multiplayer games featuring fixed-width token routing and pooled reverse-mapped session relays.
kind: tool
category: gameplay-physics
tags:
  - netcode
  - udp
  - rust
  - matchmaking
  - relay
  - multiplayer
  - game-server
license: Apache-2.0
repo_url: https://github.com/EmbarkStudios/quilkin
demo_url: ""
image_url: ""
install_cmd: cargo install quilkin
author:
  github: EmbarkStudios
  name: Embark Studios
  url: https://github.com/EmbarkStudios
agent_prompt: |
  Study `EmbarkStudios/quilkin` before modifying the user's project.
  1. Read the repository README and verify the Apache-2.0 license terms.
  2. Inspect Quilkin's token-capture, routing, and pooled UDP session pipeline:
     - `src/filters/capture/affix.rs` (`CaptureStrategy`)
     - `src/filters/token_router.rs` (`default_metadata_key`, `assert_write_no_change`)
     - `src/net/cluster.rs` (`TokenHash`, `build_token_map`, `token_map_diff`, `apply_token_diff`, `destination_for_token`)
     - `src/net/packet.rs` (`RECV_BUFFER_LEN`, `disallowed_source_ip`, `process_inner`)
     - `src/net/sessions.rs` (`SESSION_TIMEOUT_SECONDS`, `SessionLimit`, `destination_to_sources`, `release_socket`, `SessionKey`)
  3. Ask the user whether they want to deploy Quilkin directly in front of dedicated game servers or port its token-routed UDP relay architecture into a custom Rust/Go/Node relay service, and confirm before editing files or adding dependencies.
  4. Preserve key contracts: zero-based UDP payload offsets, exact-byte route lookup (or verified hash map with atomic snapshot replacement so deleted routes cannot linger), `(client, server)` forward session keys, `(server, local_relay_port)` reverse reply keys, source-IP sanitization, and serialized 60-second TTL sweeps.
  5. Verify with fake sockets and a deterministic clock: test suffix `N=3` token stripping, port reuse across distinct servers, isolation between two clients hitting the same server, short/unknown packet drops, capacity=1 enforcement, and 60s expiry sweep behavior.
verify_note: Reviewed EmbarkStudios/quilkin token capture, cluster route indexing, packet filtering, and pooled UDP session manager in Rust.
---

> Open-source project by **[EmbarkStudios](https://github.com/EmbarkStudios)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Exposing dedicated game-server IPs directly to players invites DDoS attacks, complicates Kubernetes/fleet orchestration, and forces brittle reconnect dances when matchmakers allocate fresh instances. At the same time, heavyweight TCP or per-packet inspection proxies wreck fast-paced action netcode.

**Quilkin** (built by Embark Studios in Rust) is a non-transparent **UDP proxy and relay** engineered specifically for multiplayer game traffic. By stamping a tiny fixed-width routing token onto the prefix or suffix of each client datagram, Quilkin routes players straight to their assigned backend server while multiplexing server replies back through a compact pool of ephemeral UDP sockets—without requiring game servers to know anything about routing tokens. For indie multiplayer teams and Directed Games engineers building dedicated-server fleets or custom relay meshes, Quilkin is both a deployable proxy and a battle-tested reference design.

## Technical Architecture & Key Source Files

Quilkin separates datagram inspection, control-plane route lookups, and pooled upstream socket multiplexing into clean Rust stages:

- **Prefix/suffix token capture** ([`CaptureStrategy` in `affix.rs`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/filters/capture/affix.rs#L20-L72)): Checks `payload.len() >= N` for a configured 32-bit byte width `N`, slices `[0, N)` for prefix or `[L - N, L)` for suffix into packet metadata, and emits a signed strip offset (`-N`, `+N`, or `0` when removal is disabled).
- **Token router & write pass-through** ([`default_metadata_key`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/filters/token_router.rs#L177-L215), [`assert_write_no_change` in `token_router.rs`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/filters/token_router.rs#L288-L323)): Reads captured bytes under `CAPTURED_BYTES` (distinguishing missing metadata from unmatched tokens) on ingress, while leaving server-to-client reply payloads untouched.
- **Aggregate cluster token index** ([`TokenHash`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/cluster.rs#L35-L89), [`build_token_map`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/cluster.rs#L366-L399), [`token_map_diff`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/cluster.rs#L446-L455), [`apply_token_diff`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/cluster.rs#L816-L845), [`destination_for_token`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/cluster.rs#L1032-L1076)): Hashes routing tokens (`gxhash64`, seed `0xdeadbeef`) to a single target endpoint and optional locality metadata, updating incrementally via cluster diffs.
- **Ingress packet guards** ([`RECV_BUFFER_LEN`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/packet.rs#L35-L40), [`disallowed_source_ip`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/packet.rs#L89-L105), [`process_inner`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/packet.rs#L224-L279)): Uses 2,048-byte receive buffers, canonicalizes IPv4-mapped IPv6 addresses, blocks loopback/multicast/unspecified/broadcast sources in release builds, and executes read filters before socket dispatch.
- **Pooled UDP session multiplexing** ([`SESSION_TIMEOUT_SECONDS`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/sessions.rs#L131-L187), [`SessionLimit`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/sessions.rs#L281-L339), [`destination_to_sources`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/sessions.rs#L364-L417), [`release_socket`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/sessions.rs#L536-L577), [`SessionKey`](https://github.com/EmbarkStudios/quilkin/blob/c21e795e0cfa3076cf604ad6ec5b5d31dd1e42c0/src/net/sessions.rs#L691-L712)): Maps `(client IP:port, server IP:port)` forward and `(server IP:port, local_relay_port)` backward. A single pooled upstream socket can safely serve multiple clients talking to *different* backend servers, while two clients hitting the *same* server receive distinct relay ports.

## Integration & Implementation Playbook

1. **Publish validated route snapshots:** Load `(token_bytes -> server IP:port, locality)` from your matchmaker or control plane. If porting Quilkin's logic into a standalone relay, prefer exact-byte map keys (avoiding hash-only collisions) and atomic full-table replacement after rejecting duplicate tokens so deleted endpoints never linger.
2. **Slice and strip tokens before I/O:** Check `L >= N` on UDP payload bytes (zero-based inside the UDP payload, never IP/UDP headers). Copy the affix into per-packet metadata, optionally adjust the payload window, and resolve the route before touching any upstream socket. Drop short, missing-token, or unknown-token datagrams silently with distinct metrics.
3. **Reserve pooled upstream sockets cleanly:** Look up the canonicalized `(client, server)` forward session. On a miss, enforce `SessionLimit` (rejecting new pairs without disturbing active ones) and claim the first pooled socket whose `(server, local_port)` reverse slot is free—or bind a new OS-assigned UDP port. Install both forward and reverse bindings before calling `send`.
4. **Return replies without tokens:** When any upstream socket receives a datagram, canonicalize the sender IP, look up `(sender IP:port, local_relay_port)`, drop unmapped packets, run write filters (identity by default), and send from the client-facing listener.
5. **Sweep idle sessions atomically:** Run a serialized 60-second expiry sweep (`now - last_activity >= 60s`) that removes forward and reverse entries together and returns the socket to the free pool without double-assigning ports. Start with suffix mode, `N = 3` bytes, removal enabled, empty ingress disabled, and a 1,024-session cap.

## Performance Budget, Trade-offs & Verification

- **Memory & port scaling:** Warm ingress costs one `N`-byte slice, one route lookup, and one session lookup; replies cost a single reverse lookup. Pooled socket count `P` scales with the *peak concurrent clients on your single hottest game server*, not total clients across the fleet. At 2,048 bytes per receive buffer, 256 upstream sockets consume ~512 KiB before kernel buffers.
- **Security & operational caveats:** Routing tokens are *routing hints*, not cryptographic authentication—lock down control-plane feeds and pair with DTLS or game-layer auth. Also note that stale server replies arriving right after port reassignment could land on a new client unless you add a brief port-reuse hold-down. When studying upstream diffs, double-check locality deletions and endpoint updates so removed tokens do not survive in the aggregate index.
- **Verification checks:**
  - *Multiplexing fixture:* With suffix `N = 3` (strip enabled), map `123 -> 127.0.0.1:9001` and `456 -> 127.0.0.1:9002` on fake sockets starting at port `40000`. Client A sends `hello123` → server `9001` receives `hello` from `40000`. Client B sends `ok456` → server `9002` receives `ok` from the *same* port `40000`. Client C sends `x123` → server `9001` receives `x` from `40001`. Replies from `9001` to `40001` must go *only* to C; replies to `40000` must go *only* to A.
  - *Boundary & expiry checks:* Assert 2-byte packets drop, exact 3-byte `123` forwards an empty upstream payload, unknown `999` drops, capacity=1 keeps an existing pair flowing while rejecting a second, and a 60-second fake-clock sweep removes idle bindings cleanly.

## Source & Licensing

- **Repository:** [EmbarkStudios/quilkin](https://github.com/EmbarkStudios/quilkin)
- **License:** Apache-2.0 — free for commercial multiplayer deployments and open-source forks under Apache-2.0 terms.
