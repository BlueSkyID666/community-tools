---
title: "Yojimbo"
tagline: "Production C/C++ game netcode library multiplexing reliable-ordered messages, unreliable snapshots, and fragmented blocks over UDP."
kind: library
category: gameplay-physics
platforms:
  - cpp
tags:
  - udp
  - netcode
  - multiplayer
  - cpp
  - reliable-udp
  - fragmentation
  - game-networking
license: "BSD-3-Clause"
repo_url: "https://github.com/mas-bandwidth/yojimbo"
demo_url: ""
image_url: https://github.com/mas-bandwidth/yojimbo/assets/696656/098935f2-ba2b-4540-8d7f-474acc7f2cd8
install_cmd: "git clone https://github.com/mas-bandwidth/yojimbo.git"
author:
  github: "mas-bandwidth"
  name: "Glenn Fiedler (mas-bandwidth)"
  url: "https://github.com/mas-bandwidth"
agent_prompt: |
  Before integrating or porting the multiplexed UDP channel architecture from `mas-bandwidth/yojimbo`, read the upstream `README.md` and `LICENCE` (BSD-3-Clause).

  Inspect these key source files:
  - `include/yojimbo_config.h` (`ChannelConfig`, `ConnectionConfig`, `packetFragmentSize`)
  - `include/yojimbo_sequence_buffer.h` (`Advance`, `Find`)
  - `source/yojimbo_connection.cpp` (`GeneratePacket`, `AllocateChannelData`, `ReadPacket`, `ProcessPacket`, `ProcessAcks`)
  - `source/yojimbo_reliable_ordered_channel.cpp` (`BlockFragmentHeaderBits`, `Reset`, `ReceiveMessage`, `GetMessagesToSend`, `AddMessagePacketEntry`, `ProcessPacketMessages`, `ProcessAck`, `UpdateOldestUnackedMessageId`, `AddFragmentPacketEntry`, `ProcessPacketFragment`, `AttachBlock`)
  - `source/yojimbo_unreliable_unordered_channel.cpp` (`messagePackedBits`, `GetPacketData`, `usedBits`, `ProcessAck`)

  Then integrate Yojimbo or port its multi-channel reliable/unreliable + block-fragmentation protocol into the target game repo (C++, Rust, TypeScript over WebRTC/WebTransport):
  1. Ask the user before changing build systems or existing netcode layers.
  2. Maintain separate modulo-65536 spaces for packet sequences and per-channel reliable message IDs using exact-tag ring buffers and half-range wrap comparison (`1..32767` newer).
  3. Preserve channel budget accounting, reliable block takeover at `oldestUnackedMessageId` (with fragment 0 carrying type/body metadata), ACK-driven retirement of message lists and individual fragment bits, and parse-before-apply validation.
  4. Verify with a fake-clock test harness: reproduce the 128-byte rounded / 150-byte block (`F=64` -> `64, 64, 22` bytes) out-of-order delivery + dropped-fragment retry fixture, out-of-order reliable delivery (`1, 0, 0`), 65535->0 wraparound, truncated-packet rejection, and zero leaked references after `Reset`.
verify_note: "Reviewed mas-bandwidth/yojimbo connection packet packing, sequence buffers, reliable-ordered block fragmentation, and unreliable channels at commit 5cbbe94."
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
  - udp
  - netcode
  - multiplayer
  - cpp
technology:
  - C++
threejs_integration: reference
related:
  - bevy-replicon
  - box2d
  - colyseus
  - geckos-io
---

> Open-source project by **[mas-bandwidth](https://github.com/mas-bandwidth)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Fast-paced multiplayer games constantly juggle conflicting network traffic: state snapshots must arrive fresh and never stall behind lost packets, while chat, inventory trades, RPCs, and initial level blobs must arrive intact and in exact order. **Yojimbo** (by Glenn Fiedler / `mas-bandwidth`) is a gold-standard C/C++ game networking library that multiplexes both **reliable-ordered** (including multi-kilobyte fragmented blocks) and **unreliable-unordered** channels inside a single UDP datagram, using packet-level ACKs to retire messages and individual block fragments cleanly.

For Directed Games engineers building dedicated servers in C++/Rust—or porting multiplexed reliable/unreliable framing on top of browser WebRTC DataChannels or WebTransport—Yojimbo provides a battle-hardened protocol blueprint for exact-tag sequence rings, bit-budgeted packet packing, and bounded block reassembly without TCP head-of-line stalls.

## Technical Architecture & Key Source Files

Yojimbo organizes a connection into an ordered array of typed channels backed by fixed-size sequence buffers and a packet-ACK history table.

- **Channel & connection configuration**: [`yojimbo_config.h#L141-L269`](https://github.com/mas-bandwidth/yojimbo/blob/5cbbe9497a99e3795dd676e1f64f15a080b1967e/include/yojimbo_config.h#L141-L269) (`ChannelConfig`, `ConnectionConfig`, `packetFragmentSize`) defines channel modes, payload budgets (default `8,192 B` payload, `1,024`-slot send/receive/history buffers, `256` messages/packet, `262,144 B` max block, `1,024 B` fragments, `0.1 s` message resend delay, and `0.25 s` fragment resend delay).
- **Exact-tag modulo sequence buffers**: [`yojimbo_sequence_buffer.h#L100-L188`](https://github.com/mas-bandwidth/yojimbo/blob/5cbbe9497a99e3795dd676e1f64f15a080b1967e/include/yojimbo_sequence_buffer.h#L100-L188) (`Advance`, `Find`) maps 16-bit sequences modulo buffer capacity (where capacities divide `65536`) while storing explicit sequence tags per slot so stale wrapped entries never alias live data.
- **Connection multiplexing & ACK dispatch**: [`yojimbo_connection.cpp#L245-L486`](https://github.com/mas-bandwidth/yojimbo/blob/5cbbe9497a99e3795dd676e1f64f15a080b1967e/source/yojimbo_connection.cpp#L245-L486) (`GeneratePacket`, `AllocateChannelData`, `ReadPacket`, `ProcessPacket`, `ProcessAcks`) rounds payload capacity down to an 8-byte multiple, deducts packet header overhead, and polls channels in ascending index order—offering each channel the remaining bit budget minus its entry header and charging that header only when the channel produces data.
- **Reliable-ordered channel & block fragmentation**: [`yojimbo_reliable_ordered_channel.cpp#L30-L921`](https://github.com/mas-bandwidth/yojimbo/blob/5cbbe9497a99e3795dd676e1f64f15a080b1967e/source/yojimbo_reliable_ordered_channel.cpp#L30-L921) (`BlockFragmentHeaderBits`, `Reset`, `ReceiveMessage`, `GetMessagesToSend`, `AddMessagePacketEntry`, `ProcessPacketMessages`, `ProcessAck`, `UpdateOldestUnackedMessageId`, `AddFragmentPacketEntry`, `ProcessPacketFragment`, `AttachBlock`) scans from `oldestUnackedMessageId` packing eligible ordinary messages until hitting a budget, count cap, or a block message. When a block reaches `oldestUnackedMessageId`, it takes over that channel's slot and transmits one fragment per packet (`N = ceil(B/F)`, fragment `0` carrying message type/body metadata; subsequent fragments omitting it). Packet history tracks which reliable IDs or `(blockId, fragmentIndex)` each outgoing packet sequence carried so ACKs retire messages or flip per-fragment ACK bits once; blocks retire only when all `N` bits are set and enter ordered delivery once reassembled at the receive insertion frontier.
- **Unreliable-unordered channel**: [`yojimbo_unreliable_unordered_channel.cpp#L118-L338`](https://github.com/mas-bandwidth/yojimbo/blob/5cbbe9497a99e3795dd676e1f64f15a080b1967e/source/yojimbo_unreliable_unordered_channel.cpp#L118-L338) (`messagePackedBits`, `GetPacketData`, `usedBits`, `ProcessAck`) strips wire message IDs completely, packs best-effort FIFOs (inline for unreliable blocks), discards messages that exceed remaining budget, drains leftovers on poll, and treats ACKs as no-ops.

## Integration & Implementation Playbook

Core protocol contracts to maintain when integrating Yojimbo or porting its framing to Rust/TypeScript:

- **Independent modulo-65536 spaces**: Packet sequences and per-channel reliable message IDs are completely separate 16-bit ring spaces. Compare serials via forward modulo distance (`1..32767` is newer), reject exact half-range ambiguity, and keep active windows strictly below `32,768`.
- **Ownership & clean reset**: Enqueue transfers message ownership into send queues; reliable queues retain messages until ACKed, packet history holds ID/fragment metadata, and receive polling transfers ownership to gameplay. `Reset()` must release all queued messages, block scratch buffers, and reset cursors to `0`.
- **MTU-friendly starting profile**: For internet gameplay (avoiding IP fragmentation), pair channel `0` (reliable-ordered, `768 B` ordinary budget) and channel `1` (unreliable-unordered, `320 B` budget) inside a `1,200 B` connection payload cap, validating admission against the exact same cap used during packing.

Porting sequence:

1. **Build exact-tag sequence rings & bounded FIFOs**: Implement `sendNext`, `oldestUnacked`, `receiveFrontier`, and `deliveryNext` cursors alongside `SequenceBuffer` exact-tag validation.
2. **Define a checked wire codec**: Either use Yojimbo's bitpacker or implement a strict byte-aligned framing (entry count, per-entry channel + list/fragment tag, message counts, 16-bit reliable IDs, type + length-prefixed bodies, and 4x16-bit fragment headers carrying `messageId, fragmentCount, fragmentIndex, byteCount` with type/body on fragment `0`). Enforce exact input consumption and network byte order.
3. **Wire packet packing & staged ACK history**: Budget packet, entry, and list headers accurately, checking empty-packet admission at enqueue time (respecting the 32-bit remaining-space scan floor). Stage resend timestamps and packet history until encoding and socket send succeed, and age history on every outgoing sequence even if a channel was skipped. Notice retry boundaries: ordinary messages retry at `elapsed >= delay` (`0.1 s`), whereas block fragments retry at `elapsed > delay` (`0.25 s`).
4. **Parse completely before mutating state**: Buffer in-window reliable ordinary messages, dropping duplicates and reporting overflow. For fragments at the receive insertion frontier, validate consistent `(blockId, fragmentCount)`, full non-final lengths, and `i * F + len <= maxBlockSize` before copying into scratch; deliver completed blocks in strict order. Run your per-tick order as: advance clock → ingest packets & ACKs → drain received messages → enqueue outgoing work → generate & transmit packets.

## Performance Budget, Trade-offs & Verification

- **Memory footprint**: At default `1,024` history slots and `256` message IDs per packet, each reliable channel's packet-history ID slab consumes `2 * 1,024 * 256 = 524 KB` before tags and entries, plus up to `256 KB` of reassembly scratch per block-enabled reliable channel (and another owned copy upon block completion). Each packing call may scan up to `1,024` queue slots or `256` fragment indices. Measure packing CPU, copy bandwidth, per-channel budget utilization, and ACK age under synthetic loss and reordering.
- **Common pitfalls**:
  - *Block starvation of later channels*: Ordinary per-channel byte caps do not throttle reliable block fragments (which draw from the shared remaining packet budget); choose modest fragment sizes or reserve bandwidth for trailing unreliable snapshot channels.
  - *Stalled reliable queue*: Distinguish a missing head message (`deliveryNext` gap), an active block barrier at `oldestUnacked`, or an oversized message that can never fit the payload cap by logging both receive cursors and `oldestUnacked`.
  - *History wraparound*: If packet RTT + loss pushes ACK age past the `1,024`-packet history window, ACKs stop retiring sent IDs and retries spiral; alert when ACK age approaches half of history capacity.
- **Verification checks**:
  - *Multiplexed block + unreliable fixture*: Configure `129 B` available payload (rounded down to `128 B`), `F = 64`, block limit `150`, and block ID `0` containing `150` bytes (`0..149`) plus 1 metadata byte (`64, 64, 22` byte fragments). Pack fragment `0` alongside a 2-byte unreliable message into packet `40` (verifying exact `88 B` output under the byte-aligned codec), send fragments `0, 1, 2` at `0, 0.01, 0.02 s` in packets `40–42`, deliver & ACK `42` then `40` (confirming the unreliable message arrives tagged `40` while block `0` waits), drop `41`, and verify packet `43` at `0.27 s` retransmits fragment `1`, delivers block `0` intact once, and empties the send queue upon ACK `43`.
  - *Ordering, wraparound & safety checks*: Deliver reliable IDs `1, 0, 0` in separate packets and assert polling yields nothing until `0` arrives, then `[0, 1]`, then nothing; cross `65535 -> 0` on both packet and message IDs ensuring stale ACKs never retire new messages; verify exact `128 B` vs. short-final `150 B` blocks; reject truncated inputs atomically; and assert zero leaked temporary references after `Reset()`.

## Source & Licensing

- **Repository**: [https://github.com/mas-bandwidth/yojimbo](https://github.com/mas-bandwidth/yojimbo)
- **License**: `BSD-3-Clause` — permissive open-source license allowing commercial and indie game networking integration with attribution.
