---
title: Sokol (sokol_fetch)
tagline: Bounded multi-channel, fixed-lane asynchronous asset streaming library in portable single-header C.
kind: library
category: cli-pipeline
platforms:
  - cpp
  - webgl
  - webgpu
  - universal
tags:
  - asset-streaming
  - async-io
  - c-library
  - single-header
  - wasm
  - game-engine
  - memory-bounded
license: Zlib
repo_url: https://github.com/floooh/sokol
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/floooh/sokol.git
author:
  github: floooh
  name: Andre Weissflog (floooh)
  url: https://github.com/floooh
agent_prompt: |
  Read the README, Zlib license, and top documentation comments of `sokol_fetch.h` in floooh/sokol first.
  Inspect the channel/lane scheduler and native I/O state machine in `sokol_fetch.h`: `SFETCH_MAX_PATH`, `user_data`, `sfetch_bind_buffer`, `_sfetch_channel_init`, `_sfetch_validate_request`, `sfetch_dowork`, `sfetch_cancel`, `_sfetch_request_handler`, `bytes_to_read`, `_sfetch_channel_thread_func`, `_sfetch_invoke_response_callback`, `_sfetch_pool_item_free`, and `sfetch_shutdown`.
  Either integrate `sokol_fetch.h` directly in C/C++/WASM builds or port its bounded channel + fixed-lane FIFO streaming architecture into the user's engine (such as a Rust or TypeScript/WebWorker asset streamer), ensuring callers own reusable lane buffers and all callbacks execute deterministically on the pump thread. Note: use overflow-safe tail clamping `min(K, S - o)` instead of `o + K > S` and ensure file handles close cleanly on cancellation and shutdown.
  Ask before adding build steps or replacing existing asset loaders.
  Verify with a manually stepped fake backend: stream a 10-byte file in 4-byte chunks (`ABCD`, `EFGH`, `IJ`) followed by a queued 1-byte file on a 1-channel/1-lane/2-slot pool; test pause + cancel of a waiting request; verify `K > B` rejection and whole-file `B < S` error; and regression-test near-32-bit-EOF tail calculation (`S=4294967295, o=4294967292, K=4` must read exactly 3 bytes).
verify_note: Reviewed floooh/sokol sokol_fetch.h channel/lane scheduler, request validation, worker handoff, and pump lifecycle.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
  - spatial-audio
  - procedural-audio
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - spatial audio
  - procedural SFX
  - asset streaming
  - async io
technology:
  - C++
  - WebGL
  - WebGPU
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - comfyui-trellis2
  - luau
  - spector-js
  - bgfx
---

> Open-source project by **[floooh](https://github.com/floooh)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Open-world levels, glTF asset packs, and audio banks can easily blow up memory budgets if an engine spawns unbounded concurrent reads whenever a scene streams in new chunks. **`sokol_fetch.h`**—part of Andre Weissflog's single-header **Sokol** C library suite—solves asynchronous file streaming with strict, predictable memory bounds using **channels** (isolated worker queues) and **lanes** (fixed concurrency slots per channel).

Whether you ship native C/C++/WASM games or want a rock-solid scheduling blueprint to port into a TypeScript Web Worker streamer for browser-based Directed Games projects, `sokol_fetch` keeps peak buffer memory decoupled from backlog size and delivers every chunk and completion callback cleanly on the main application pump thread.

## Technical Architecture & Key Source Files

`sokol_fetch` decouples request admission from worker execution through preallocated fixed-capacity FIFO queues and caller-owned buffers:

- **Request Contract & Validation:** [`SFETCH_MAX_PATH`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L23-L27), [`user_data`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L242-L278), [`sfetch_bind_buffer`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L361-L373), and [`_sfetch_validate_request`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2578-L2621) validate channel bounds, non-null path/callback, path length (`< 1023`), chunk size $K \le B$ (where $K = 0$ selects whole-file mode), and 8-byte-aligned POD user-data copies (default 128-byte cap).
- **Channel & Lane Queues:** [`_sfetch_channel_init`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2390-L2431), [`sfetch_dowork`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2693-L2746), [`sfetch_cancel`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2748-L2804), [`_sfetch_invoke_response_callback`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2433-L2487), and [`_sfetch_pool_item_free`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2535-L2576) orchestrate the pump loop. Each pass admits at most $\min(\text{waiting}, \text{free\_lanes})$ requests. Once admitted, a request retains its lane across every streamed chunk and pause/resume transition, bounding active buffer usage to `channels × lanes`.
- **Worker Handoff, Native Reads & Web Support:** [`_sfetch_thread_enqueue_incoming`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L1823-L1876), [`_sfetch_thread_dequeue_outgoing`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2489-L2533), [`_sfetch_channel_thread_func`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2162-L2181), [`_sfetch_request_handler`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2071-L2111), [`bytes_to_read`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2112-L2159), [`_sfetch_file_read`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L1926-L1941), [`_sfetch_emsc_get_response`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2277-L2294), [`_sfetch_thread_join`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L1794-L1809), and [`sfetch_shutdown`](https://github.com/floooh/sokol/blob/6658226af31cb10cc5857b188a10925a30409350/sokol_fetch.h#L2630-L2672) manage thread-safe handoff (one worker per native channel) or Emscripten HTTP range callbacks, plus clean shutdown teardown.

## Integration & Implementation Playbook

1. **Preallocate Pool & Per-Channel Queues:** Size the shared request pool (default `128` live slots), channels (default `1`, max `16`), and lanes per channel (default `1`). Give each waiting queue capacity equal to the pool size and each active-stage queue capacity equal to the lane count; seed free-lane queues in ascending order.
2. **Enforce Buffer Ownership & Handle Semantics:** Return `0` on invalid submissions or pool exhaustion without invoking callbacks (recycling slots if enqueue fails). Keep caller-owned buffers alive until a terminal response arrives or the callback unbinds/replaces them; treat response spans as callback-scoped and consume or copy `fetched` bytes at `cumulative_fetched - last_read_size` before returning. Remember `finished` is independent of `fetched` and fires on success, error, or cancellation.
3. **Pump Twice Per Frame:** In `sfetch_dowork`, iterate channels in ascending order twice per update: admit waiting requests into free lanes (delivering a dispatch callback only when no buffer was bound upfront), apply pending `pause` → `continue` → `cancel` controls, hand active IDs to the worker, drain completions, invoke owner-thread callbacks, and return unfinished IDs to the active queue (never back to the waiting queue).
4. **Harden Native I/O in Custom Ports:** Validate `0 <= offset <= file_size` and compute chunk read counts with overflow-safe `min(K, S - o)` rather than `o + K > S` (which can wrap on 32-bit offsets near 4 GiB). Ensure every terminal path—including cancellation and shutdown—closes open file handles before waking and joining workers.
5. **Isolate Priorities via Channels:** Because there is no cross-channel priority scheduler inside a single channel, dedicate one channel to urgent UI/gameplay assets and a separate channel to bulk background streaming; add a second lane per channel only if profiling shows worker idle gaps between chunks.

## Performance Budget, Trade-offs & Verification

- **Memory & Overhead:** With $R$ pool slots, $C$ channels, and $L$ lanes per channel, queue storage requires $C(R + 5L)$ 4-byte ID slots—for $R = 128, C = 2, L = 2$, just 1,104 bytes for queues plus request records and worker stacks. Four reusable 64 KiB lane buffers add a flat 256 KiB ceiling regardless of how many hundreds of assets are queued.
- **Common Pitfalls:**
  - *Lane starvation:* Paused requests keep holding their lane; if new work stalls, check paused handles and free-lane counts before blaming disk speed.
  - *Aliased buffers:* Sharing one raw buffer across two active lanes corrupts chunks—bind one dedicated buffer per `(channel, lane)` slot.
  - *Late cancellation:* Cancellation resolves at preparation or completion rather than interrupting a blocking OS read, and a cancelled waiting item sits in the waiting queue until a lane opens for admission.
- **Verification Checklist:**
  - With 1 channel, 1 lane, and 2 pool slots on a stepped fake worker, stream 10-byte file `ABCDEFGHIJ` with `K = B = 4` followed by whole-file `Z` (`B = 1`): assert exact callbacks `(0,4,ABCD,false)`, `(4,4,EFGH,false)`, `(8,2,IJ,true)`, then `(0,1,Z,true)` with zero dispatch callbacks and zero leaked slots.
  - Pause active request A and cancel waiting request B: verify zero reads occur while A is paused, B never triggers a read, and B delivers a terminal cancelled callback once a lane frees.
  - Verify `K = 4, B = 3` rejects at submission, whole-file `S = 5, B = 4` fails with buffer-too-small, and a simulated large file (`S = 4294967295, o = 4294967292, K = B = 4`) reads exactly 3 bytes and terminates cleanly.

## Source & Licensing

- **Repository:** [https://github.com/floooh/sokol](https://github.com/floooh/sokol)
- **License:** Zlib
