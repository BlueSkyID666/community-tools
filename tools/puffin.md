---
title: Puffin
tagline: Lightweight Rust frame profiler recording compact nested scope byte streams per thread with frame-boundary collection.
kind: tool
category: cli-pipeline
platforms:
  - rust
tags:
- profiler
- rust
- performance
- instrumentation
- frame-timing
- telemetry
- dev-tools
license: Apache-2.0
repo_url: https://github.com/EmbarkStudios/puffin
demo_url: ""
image_url: https://raw.githubusercontent.com/EmbarkStudios/puffin/main/puffin_egui.gif
install_cmd: cargo add puffin
author:
  github: EmbarkStudios
  name: Embark Studios
  url: https://github.com/EmbarkStudios
agent_prompt: |
  You are helping integrate EmbarkStudios/puffin into a Rust game engine or port its compact thread-local scope-stream profiler format into another language (e.g. TypeScript/WASM or C++).

  1. Read the upstream README and Apache-2.0 license at https://github.com/EmbarkStudios/puffin first.
  2. Inspect these key Rust source files and symbols:
     - puffin/src/lib.rs (`MACROS_ON`, `now_ns`, `ProfilerScope`, `profile_function_if`, `profile_scope_custom_if`)
     - puffin/src/thread_profiler.rs (`internal_profile_reporter`, `register_named_scope`, `end_scope`, `ThreadInfo`)
     - puffin/src/data.rs (`SCOPE_BEGIN`, `begin_scope`, `write_str`, `StreamInfo`, `extend`, `ScopeSize`, `parse_scope`)
     - puffin/src/global_profiler.rs (`GlobalProfiler`, `new_frame`, `report`, `emit_scope_snapshot`)
  3. Ask the user before adding dependencies, instrumenting hot loops, or modifying frame-loop entry points.
  4. Preserve the binary scope layout (`'('`, u32 id, i64 start_ns, u8 len + <=127B UTF-8 payload, u64 descendant_bytes, children, `')'`, i64 stop_ns), byte-offset patching (never raw buffer pointers), and root-only batch reporting. On WebAssembly targets, supply a custom monotonic clock because the default clock panics without web support.
  5. Verify with a scripted-clock unit test: open ID 1 at 100 ns, nested ID 2 ("x") at 120 ns, close at 150 ns and 190 ns -> assert exact 63-byte batch, descendant length 32, root child range [22, 54), UTF-8 safe truncation at 126 bytes when a 2-byte char crosses 127, and clean error reporting on truncated or negative-duration records.
verify_note: Reviewed EmbarkStudios/puffin thread-local scope encoder, parser, and GlobalProfiler frame collector.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - weather-precipitation
  - wind-simulation
  - foliage-vegetation
  - procedural-cities
  - living-cities
search_terms:
  - game engine architecture
  - profiling pipeline
  - realistic weather
  - dynamic weather
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
  - profiler
  - rust
technology:
  - Rust
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - imguizmo
  - drei
  - scatter
  - tiled
---

> Open-source project by **[EmbarkStudios](https://github.com/EmbarkStudios)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

When frame times spike in a game engine or asset pipeline, blind optimization wastes hours—yet heavy instrumentation profilers distort the very timings they measure. **Puffin** (built by Embark Studios) is a low-overhead Rust frame profiler that records nested timing scopes into compact, thread-local byte streams and flushes completed root trees only once their outermost scope exits, draining batches into frame packets at a single `new_frame()` call.

For Rust-based game engines, headless CLI asset tools, or developers porting a lightweight binary flame-graph tracer into WebAssembly/TypeScript tools (such as custom frame inspectors in **Directed Workbench**), Puffin's binary wire format and zero-contention local recording path show how to get nanosecond-resolution profiling with ~31 bytes per scope.

## Technical Architecture & Key Source Files

Puffin splits instrumentation into four clean layers across `puffin/src/`:

- **Atomic Gate & Scope Guards:** [`lib.rs`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/lib.rs#L49-L84) guards instrumentation behind a relaxed atomic boolean (`MACROS_ON`, default `false`). Enabled macro sites ([`profile_function_if`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/lib.rs#L261-L283), [`profile_scope_custom_if`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/lib.rs#L333-L356)) cache a non-zero `u32` call-site ID once and construct an RAII [`ProfilerScope`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/lib.rs#L134-L169) backed by [`now_ns`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/lib.rs#L90-L129).
- **Thread-Local Recording & Root Flush:** [`thread_profiler.rs`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/thread_profiler.rs#L62-L98) (`register_named_scope`, [`end_scope`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/thread_profiler.rs#L100-L158)) maintains per-thread mutable byte buffers, pending static metadata, live depth, peak depth, completed count, and min/max timestamps—keyed by [`ThreadInfo`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/thread_profiler.rs#L161-L174) (first start timestamp + thread name). No collector mutex is touched during nested scopes; only when depth returns to `0` does [`internal_profile_reporter`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/thread_profiler.rs#L15-L60) submit the entire closed tree and reset local batch state.
- **Self-Skipping Binary Stream Format:** [`data.rs`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/data.rs#L115-L159) (`begin_scope`, [`SCOPE_BEGIN`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/data.rs#L23-L33), [`write_str`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/data.rs#L161-L186)) writes each scope as: `'('` (1B) + `u32` ID + `i64` start ns + `u8` length + UTF-8 payload (truncated cleanly on a UTF-8 char boundary $\le 127$ bytes) + `u64` descendant byte length (initially `u64::MAX` via [`ScopeSize`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/data.rs#L300-L309)) + child records + `')'` (1B) + `i64` stop ns. On exit, the guard patches the descendant length at its saved byte offset $p$ to $L - (p + 8)$, allowing [`parse_scope`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/data.rs#L348-L389) to skip entire subtrees in $O(1)$ time. [`StreamInfo::extend`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/data.rs#L247-L278) merges per-thread batches.
- **Global Frame Collector:** [`global_profiler.rs`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/global_profiler.rs#L12-L51) (`GlobalProfiler`, [`report`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/global_profiler.rs#L140-L157), [`new_frame`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/global_profiler.rs#L53-L108), [`emit_scope_snapshot`](https://github.com/EmbarkStudios/puffin/blob/65e2bfe6e2902e3ff32b5bcf097e7f811508a462/puffin/src/global_profiler.rs#L168-L188)) locks only during root batch appends and frame-boundary swaps, incrementing the frame index, updating static scope catalogs, and forwarding validated frames to UI/network sinks.

## Integration & Implementation Playbook

1. **Separate Static Metadata From Per-Call Payloads:** Register function names, files, and line numbers once per call-site ID so hot scopes only serialize 31 fixed bytes plus any optional dynamic tag string (e.g., entity or pass name).
2. **Store Byte Offsets, Never Buffer Pointers:** Because thread-local byte vectors can reallocate as nested scopes grow, each LIFO scope guard must hold its integer byte offset to the `descendant_length` field—and guards must always drop on their originating thread.
3. **Sample Timestamps Around Serialization:** Write the opening header before reading the start timestamp (to avoid attributing header encoding to the scope) and read the stop timestamp before patching and writing the footer.
4. **Provide a Custom Clock on WebAssembly:** Puffin's default clock panics on WASM targets without web feature support; inject a monotonic nanosecond wrapper (e.g., `performance.now() * 1e6`) when running in browser or WASM environments.
5. **Drain Once Per Frame Outside Open Roots:** Call `new_frame()` once per main-loop iteration. Pre-reserve ~4 KiB per worker thread initially and tune to your observed peak root-tree size. Publish frame packets to UI sinks *after* releasing the collector mutex so slow viewers never stall simulation threads.

## Performance Budget, Trade-offs & Verification

- **Footprint & Contention:** Recording $N$ scopes with $P$ total payload bytes uses exactly **$31N + P$ bytes** (excluding metadata and capacity slack), two monotonic clock reads per scope, and one mutex acquisition per closed root tree. Note that local recording avoids the collector lock, though buffer growth still allocates unless pre-reserved—and many tiny root scopes on worker threads will increase lock frequency compared to wrapping a worker's outer job loop in one root scope.
- **Common Pitfalls:**
  - *Scopes appearing a frame late:* Usually caused by an outer root scope staying open across `new_frame()`—boundaries never inspect unclosed thread-local trees.
  - *Negative durations or corrupt offsets:* Caused by non-monotonic clocks or out-of-order guard destruction; use checked offset arithmetic and validate `stop >= start` in any custom reader.
  - *Frame-end hitches:* Measure collector mutex hold time separately from sink callbacks and guard against re-entrant profiling inside custom sinks.
- **Verification Harness:**
  - *Exact byte-layout fixture:* With a scripted clock, open ID `1` (empty payload) at `100 ns`, open ID `2` (`"x"`) at `120 ns`, close ID `2` at `150 ns`, and close ID `1` at `190 ns`. Assert no submission occurs until root close, then verify a **63-byte** batch, count `2`, peak depth `2`, range `[100, 190] ns`, root size field at offset `14` patched to `32`, and half-open child span `[22, 54)`.
  - *Edge-case checks:* Feed 126 ASCII bytes + a 2-byte UTF-8 character and require 126-byte truncation; verify an unfinished header returns a parse error; accept `stop == start` while rejecting `stop < start`.

## Source & Licensing

- **Repository:** [https://github.com/EmbarkStudios/puffin](https://github.com/EmbarkStudios/puffin)
- **License:** Apache-2.0 — permissive for open-source and commercial games, tools, and derived ports (note: upstream is also commonly dual-licensed MIT/Apache-2.0; confirm the exact `LICENSE-*` files in the repo).
