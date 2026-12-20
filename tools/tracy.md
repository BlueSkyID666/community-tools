---
title: "Tracy Profiler"
tagline: "Nanosecond-resolution C++ frame and zone profiler built on lock-free per-thread SPSC event queues and off-thread compressed streaming."
kind: tool
category: cli-pipeline
platforms:
  - universal
  - cpp
  - rust
tags:
  - profiler
  - performance
  - frame-timing
  - lock-free
  - cpp
  - telemetry
  - game-dev-tools
license: ""
repo_url: "https://github.com/wolfpld/tracy"
demo_url: "https://tracy.nereid.pl/"
image_url: https://raw.githubusercontent.com/wolfpld/tracy/master/doc/profiler.png
install_cmd: "git clone https://github.com/wolfpld/tracy.git"
author:
  github: "wolfpld"
  name: "Bartosz Taudul (wolfpld)"
  url: "https://github.com/wolfpld"
agent_prompt: |
  Before integrating Tracy or porting its lock-free zone profiler architecture from `wolfpld/tracy`, read the upstream `README.md` and check the repository's `LICENSE` file on GitHub.

  Inspect these key C++ client/common/server files:
  - `public/client/TracyProfiler.hpp` (`TracyLfqCommit`, `GetTime`, `CLOCK_MONOTONIC_RAW`, `SendFrameMark`, `NeedDataSize`)
  - `public/client/TracyProfiler.cpp` (`ThreadCtxCheck`)
  - `public/common/TracyQueue.hpp` (`QueueZoneBegin`, `QueueFrameMark`, `QueueHeader`, `QueueDataSize`, `QueueItemSize`)
  - `server/TracyWorker.cpp` (`LZ4_createStreamDecode`, `NewZone`, `TscTime`, `ProcessFrameMark`, `ProcessFrameMarkEnd`)

  Then integrate Tracy into a C++/Rust game build OR port a minimal lock-free per-thread zone profiler into the target engine:
  1. Ask the user before altering build configs (`CMakeLists.txt`, `Cargo.toml`) or instrumenting hot engine loops.
  2. For a custom port, allocate one cache-line-separated 4,096-slot SPSC ring per registered thread lane, gate RAII scope guards by capture generation (so reconnecting mid-scope never closes a new capture's zone), drain lanes round-robin (up to 64 records/lane/pass) on one background thread into validated 4,096-byte blocks, and reconstruct nested half-open `[start, end)` intervals per lane via a collector stack without global timestamp sorting.
  3. Never serialize raw process pointers—share an immutable `siteId -> label` table—and handle ring overflow cleanly by publishing a generation-tagged fault without overwriting unread slots.
  4. Verify with the multi-lane fixture (`origin = 1000 ns`, Lane A nested sites `7` `[10,25)` and `9` `[14,20)`, Lane B site `7` `[12,18)`, frame marks `1000, 1030` -> `136 B` raw block, identical intervals across any FIFO-preserving lane interleaving), 4,096-slot overflow fault, 240-record block split (`241st` starts next block), reconnect generation isolation, and truncated-block rejection.
verify_note: "Reviewed wolfpld/tracy lock-free client queues, monotonic timing, frame marks, and worker reconstruction at commit f5bc14a."
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - profiler
  - performance
  - frame timing
  - lock free
  - cpp
  - telemetry
technology:
  - C++
  - Rust
  - WebAssembly
threejs_integration: ready
related:
  - comfyui-3d-pack
  - comfyui-hunyuan3dwrapper
  - comfyui-trellis2
  - enkits
---

> Open-source project by **[wolfpld](https://github.com/wolfpld)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Statistical sampling profilers tell you where your engine spends *average* CPU time, yet real-time games live or die on single-frame tail spikes—a 22 ms shader compile, a lock contention stall on the physics worker, or a surprise GC/allocation hitch that ruins 60/120 FPS pacing. **Tracy Profiler** is the indie and AAA industry standard for nanosecond-resolution **instrumented frame and zone tracing**, achieving negligible runtime overhead by pushing tiny fixed-size timestamps into per-thread lock-free queues and offloading batching, LZ4 compression, and network streaming onto a dedicated background thread.

For Directed Games engineers profiling native C++/Rust engines—or coding agents building a lightweight, custom embedded telemetry tracer for browser/WASM or headless simulation servers—Tracy's architecture demonstrates exactly how to observe 100,000+ nested zones per second without perturbing the frame times you are trying to measure.

## Technical Architecture & Key Source Files

Tracy cleanly splits hot-path instrumentation, lock-free wire event definitions, and offline/live timeline reconstruction across three layers.

- **Lock-free producer queue, monotonic clocks & frame marks**: [`TracyProfiler.hpp#L177-L411`](https://github.com/wolfpld/tracy/blob/f5bc14a2d1ca1535542738a004f4b952a1b548f6/public/client/TracyProfiler.hpp#L177-L411) (`TracyLfqCommit`, `GetTime`, `CLOCK_MONOTONIC_RAW`, `SendFrameMark`) and [`TracyProfiler.hpp#L1015-L1065`](https://github.com/wolfpld/tracy/blob/f5bc14a2d1ca1535542738a004f4b952a1b548f6/public/client/TracyProfiler.hpp#L1015-L1065) (`NeedDataSize`) implement non-copyable, non-movable `ScopedZone` guards. Active constructors acquire an explicit producer token, write a hardware/monotonic timestamp plus a 64-bit static source-location reference, and release-publish the tail index; destructors push a matching end timestamp (suppressing exit if an on-demand capture reconnected under a new connection ID). Fibers and frame markers route through a serialized queue, and [`TracyProfiler.cpp#L2647-L2673`](https://github.com/wolfpld/tracy/blob/f5bc14a2d1ca1535542738a004f4b952a1b548f6/public/client/TracyProfiler.cpp#L2647-L2673) (`ThreadCtxCheck`) handles single-producer bulk dequeuing with thread-context verification before flushing batches capped at `TargetFrameSize`.
- **Compact event layout**: [`TracyQueue.hpp#L150-L1114`](https://github.com/wolfpld/tracy/blob/f5bc14a2d1ca1535542738a004f4b952a1b548f6/public/common/TracyQueue.hpp#L150-L1114) (`QueueZoneBegin`, `QueueFrameMark`, `QueueHeader`, `QueueDataSize`, `QueueItemSize`) stores uniform 32-byte queue slots in memory while packing serialized records tightly on the wire (17 bytes for full-width static zone begin, 9 bytes for zone end, and 17 bytes for frame marks before LZ4 compression).
- **Stream decoding & stack-based timeline reconstruction**: [`TracyWorker.cpp#L105-L257`](https://github.com/wolfpld/tracy/blob/f5bc14a2d1ca1535542738a004f4b952a1b548f6/server/TracyWorker.cpp#L105-L257) (`LZ4_createStreamDecode`, `NewZone`), [`TracyWorker.cpp#L2745-L2767`](https://github.com/wolfpld/tracy/blob/f5bc14a2d1ca1535542738a004f4b952a1b548f6/server/TracyWorker.cpp#L2745-L2767) (`TscTime`), and [`TracyWorker.cpp#L5247-L5327`](https://github.com/wolfpld/tracy/blob/f5bc14a2d1ca1535542738a004f4b952a1b548f6/server/TracyWorker.cpp#L5247-L5327) (`ProcessFrameMark`, `ProcessFrameMarkEnd`) calibrate hardware ticks using the welcome handshake's timer multiplier and base, stream-decompress incoming LZ4 blocks, pair per-thread begin/end events via per-lane LIFO stacks, and assemble continuous and explicit start/end frame tracks.

## Integration & Implementation Playbook

When integrating Tracy directly into C++/Rust, enable its official client macros (`ZoneScoped`, `FrameMark`) and connect the Tracy desktop viewer. When porting a **minimal embedded zone profiler** (e.g., for custom engines, WebAssembly workers, or headless CI regression runners), uphold these contracts:

- **Portable record & table contract**: Never serialize raw process memory addresses across captures; share an immutable `siteId -> label` dictionary. A clean minimal 17-byte little-endian record carries `kind (1 B: 1=begin, 2=end, 3=frameMark)`, `laneId (4 B)`, `monotonicNsSinceStart (8 B)`, and `siteOrTrackId (4 B)`.
- **Strict thread-lane ownership**: Each thread writes exclusively to its own preallocated single-producer/single-consumer (SPSC) ring; scope guards must be entered and destroyed LIFO on the exact same thread. Keep read and write atomic cursors on separate cache lines to prevent false sharing.

Minimal embedded profiler build sequence:

1. **Allocate per-lane SPSC rings**: Register each instrumented thread with a unique `laneId` and a `4,096`-slot power-of-two ring (`index = counter & 0xFFF`) with acquire/release atomic read and write counters on distinct cache lines.
2. **Gate RAII scope guards by capture generation**: Use generation `0` for disabled; publish a fresh nonzero generation only after the output file/socket sink is ready. On scope entry, snapshot generation, check capacity (`write - read < 4096`), write the record, release-store `write + 1`, and arm the guard only if enqueue succeeded; on exit, emit `end` strictly if the active generation still matches. Designate one frame-loop producer to emit continuous `frameMark` records on each frame boundary.
3. **Drain round-robin & batch off-thread**: Poll lanes on one background thread (`1 ms` idle sleep), copying at most `64` records per lane per pass, filtering out stale generations, and flushing validated blocks (header: `mode [0=raw, 1=RLE]`, `rawLen <= 4096` divisible by `17`, `storedLen`) whenever the next record would exceed `4,096` raw bytes, the oldest staged record waits `>= 2 ms`, or on graceful shutdown. On ring overflow, have the producer set a generation-tagged fault flag and halt writes for that generation rather than overwriting unread slots.
4. **Reconstruct intervals per lane**: Decode and validate every block completely before applying its records. Push each `begin` onto its lane's stack (recording `depth = stack.size()` prior to push) and pop on `end` to emit half-open intervals `[start, end)` without globally sorting records. Close the previous frame interval whenever a new continuous `frameMark` arrives, displaying still-open scopes or the trailing frame mark as incomplete rather than fabricating end times.

## Performance Budget, Trade-offs & Verification

- **Memory & throughput**: With 32-byte in-memory queue slots, `8` threads × `4,096` slots consume exactly **1 MiB** of ring memory before cursor padding and collector tables. Each completed zone costs just two monotonic clock reads, two atomic capacity checks, and two release stores. At `100,000` completed zones/sec, uncompressed 17-byte records generate **3.4 MB/s** before framing and compression. Always compare disabled vs. enabled p99 frame times under identical workloads while monitoring ring high-water marks, worker CPU, oldest-batch latency, and compression ratios.
- **Common pitfalls**:
  - *Cross-thread guard destruction*: Passing a `ScopedZone` across coroutines/threads breaks LIFO stack pairing; assert thread/lane ownership in debug builds.
  - *Backward timestamps*: Indicates inconsistent per-core TSC or mixed clock origins; verify monotonic process-wide clock sources and reject any `end < start` or empty-stack `end` during replay with the exact lane and block offset.
  - *Rising ring fill on idle threads*: Points to disk/socket sink backpressure or worker starvation; abort cleanly on fault and open a fresh capture generation rather than blocking game threads.
- **Verification checks**:
  - *Multi-lane nesting fixture*: With `origin = 1,000 ns`, record Lane A beginning site `7` at `1,010`, site `9` at `1,014`, ending at `1,020` and `1,025`; Lane B beginning site `7` at `1,012`, ending at `1,018`; frame marks at `1,000` and `1,030`. Assert a single raw flush equals `136 B` (`8 * 17`), Lane A stack depths trace `1, 2, 1, 0`, and reconstructed intervals are exactly: `A/site 9/depth 1 [14, 20) = 6 ns`, `A/site 7/depth 0 [10, 25) = 15 ns`, `B/site 7/depth 0 [12, 18) = 6 ns`, plus one closed frame `[0, 30)` and one open boundary at `30 ns`. Replay across arbitrary lane interleavings preserving per-lane FIFO order and verify identical outputs.
  - *Overflow, block-split & generation checks*: Pause the consumer, write `4,096` records into an empty ring, and confirm record `4,097` faults without overwriting slot `0`. Verify `240` records (`4,080 B`) fit in one `4,096 B` block while record `241` rolls into block 2. Reconnect under a new generation while an old scope is still open and assert its destructor never closes a new scope. Verify zero-duration (`start == end`) zones succeed while truncated blocks and mismatched RLE expanded lengths abort atomically before applying any records.

## Source & Licensing

- **Repository**: [https://github.com/wolfpld/tracy](https://github.com/wolfpld/tracy)
- **Website & Docs**: [https://tracy.nereid.pl/](https://tracy.nereid.pl/)
- **License**: Not specified in registry metadata — verify the upstream repository's `LICENSE` file directly on GitHub before commercial or game distribution.
