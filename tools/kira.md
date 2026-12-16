---
title: Kira
tagline: Rust game audio library with audio-thread musical tempo clocks that release synchronized adaptive music cues and stems without main-thread jitter.
kind: library
category: audio-sfx
platforms:
  - rust
tags:
- audio
- adaptive-music
- rhythm
- tempo-clock
- audio-thread
- rust
- sound-engine
- scheduling
license: Apache-2.0
repo_url: https://github.com/tesselode/kira
demo_url: ""
image_url: ""
install_cmd: cargo add kira
author:
  github: tesselode
  name: Andrew Minniear (tesselode)
  url: https://github.com/tesselode
agent_prompt: |
  Integrate Kira or port its audio-thread musical clock scheduling model from https://github.com/tesselode/kira into my game audio engine.
  1. Read the upstream README and Apache-2.0 LICENSE first.
  2. Inspect `crates/kira/src/clock.rs` (`ClockHandle`, `StartTime`, `ClockShared`, `State`, `on_start_processing`, `Clock`), `crates/kira/src/clock/time.rs` (`ClockTime`, `partial_cmp`), `crates/kira/src/backend/renderer.rs` (`on_change_sample_rate`, `process_chunk`), `crates/kira/src/info.rs` (`when_to_start`), and `crates/kira/src/sound/static_sound/sound.rs` (`start_time`).
  3. Ask before adding dependencies or modifying my audio graph/mixer, and confirm whether we are using Kira in Rust/WASM or porting the tempo-clock scheduler to a Web Audio `AudioWorklet` / native C++ audio callback.
  4. Preserve `(u64 wholeTicks, f64 fractionalTick in [0,1))` clock coordinates, chunk-based audio-thread advancement (updating modulators → clocks → listeners → mixer), inclusive threshold comparison (`Now` / `Later` / `Never`), latching active cues so later pauses/resets cannot re-arm them, and generation-safe clock IDs.
  5. Verify with an offline 8 Hz synthetic audio fixture (`2 frames/chunk`, `120 ticks/min`, two cues targeting `(1, 0.5)` with initial PCM `0.25` and `0.5`): confirm silence across frames `0–3`, synchronized release at frame `4` summing to `0.75`, carry `(3, 0.75) + 2.5 → (6, 0.25)`, and `Later` when a clock is paused even past the target tick.
verify_note: Reviewed tesselode/kira Clock, ClockTime, renderer chunk update ordering, and cue start-time gating at commit b032571.
capabilities:
  - spatial-audio
  - procedural-audio
  - procedural-cities
  - living-cities
  - webgpu-optimization
  - lod-impostors
search_terms:
  - 3D spatial audio
  - procedural sound effects
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - spatial audio
  - procedural SFX
  - audio
  - adaptive music
technology:
  - Rust
  - WebAssembly
threejs_integration: ready
related:
  - sokol
  - howler-js
  - soloud
  - tone-js
---

> Open-source project by **[tesselode](https://github.com/tesselode)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Seamless interactive soundtracks—layering combat percussion on the next bar, firing rhythm-synced combat stingers, or crossfading exploration stems cleanly on beat—fall apart when scheduled from a variable-framerate main loop. **Kira** is an expressive Rust audio library built specifically for games, solving musical timing directly on the **audio thread** via high-precision tempo clocks that advance per internal audio chunk and release every cue targeting the same musical tick in tight lockstep.

Whether you use Kira directly in a Rust/WASM engine or instruct an AI coding agent to port its clock-and-gate scheduler into a browser **Web Audio `AudioWorkletProcessor`** or C++ DSP mixer, Kira's clean split between `ClockTime` (`u64` whole ticks + `f64` fraction), chunk-level evaluation, and latched cue states eliminates main-thread audio drift.

## Technical Architecture & Key Source Files

Kira decouples logical tempo clocks from wall time and sample counters, running all clock advancement and start-time checks deterministically inside the audio renderer's chunk loop:

- **Clock State Machine & Shared Atomics:** [`clock.rs`](https://github.com/tesselode/kira/blob/b0325713c2cf090f980b46246505509f838d48f5/crates/kira/src/clock.rs#L19-L349) (`ClockHandle`, `StartTime`, `ClockShared`, `State`, `on_start_processing`, `Clock`) separates a clock's `ticking` boolean from its `NotStarted` / `Started` lifecycle. Speed parameter updates run *before* checking `ticking`, so pausing freezes musical phase without ignoring tempo changes; resetting zeroes position without toggling `ticking`.
- **Whole + Fractional Musical Coordinates:** [`clock/time.rs`](https://github.com/tesselode/kira/blob/b0325713c2cf090f980b46246505509f838d48f5/crates/kira/src/clock/time.rs#L11-L212) (`ClockTime`, `partial_cmp`) represents positions as `(clockId, u64 ticks, f64 fraction)` with lexicographic ordering (whole ticks first, fractional remainder second; timestamps from distinct clocks are incomparable).
- **Audio-Thread Chunk Pipeline & Cue Gating:** [`backend/renderer.rs`](https://github.com/tesselode/kira/blob/b0325713c2cf090f980b46246505509f838d48f5/crates/kira/src/backend/renderer.rs#L37-L102) (`on_change_sample_rate`, `process_chunk`) enforces a strict per-chunk execution order—modulators → clocks → listeners → mixer—using `dt = 1 / sample_rate`. [`info.rs`](https://github.com/tesselode/kira/blob/b0325713c2cf090f980b46246505509f838d48f5/crates/kira/src/info.rs#L43-L82) (`when_to_start`) evaluates live audio-thread registry state into three outcomes: `Never` (missing clock → cancel cue), `Later` (stopped or below target → stay silent), or `Now` (ticking and `>= target` → release), consumed by [`static_sound/sound.rs`](https://github.com/tesselode/kira/blob/b0325713c2cf090f980b46246505509f838d48f5/crates/kira/src/sound/static_sound/sound.rs#L196-L246) (`start_time`).

## Integration & Implementation Playbook

1. **Build an Audio-Thread Clock Registry & Command Inbox:** Give each clock a generation-tagged (non-reused) ID, initial `(0, 0.0)` position, and `not ticking / not started` state. At the top of every audio batch, apply queued commands in deterministic order: rate changes → ticking flag → reset → publish a coherent read snapshot for gameplay/UI threads.
2. **Advance Clocks Per Internal Chunk:** Split each callback buffer into fixed internal chunks (e.g., 64–128 frames, using exact frame count on any trailing short chunk). For a ticking clock at rate `R` ticks/sec over `N` frames at sample rate `F`, compute `x = fraction + R * (N / F)`, add `floor(x)` to `wholeTicks`, and store `x - floor(x)`—avoiding per-tick carry loops on rapid tempos. Validate finite non-negative rates and canonical fractions in `[0, 1)`.
3. **Evaluate & Latch Pending Cues After Clock Step:** Immediately after advancing clocks for the chunk, test every pending cue against the live registry. Keep `Later` cues silent without consuming PCM frames; cancel `Never` cues cleanly; latch `Now` cues to `Immediate/Active` so a subsequent clock pause, reset, or removal never cuts off or re-arms an already-started stem.
4. **Decouple Musical Tempo From Playback Pitch:** Feed released cues into your standard PCM mixer at their native sample rate (starting at frame `0` of the triggering chunk in a minimal port, or sub-chunk offset if sample-accurate triggers are required) rather than altering playback speed when clock BPM changes.

## Performance Budget, Trade-offs & Verification

- **Real-Time Audio Callback Cost:** Per internal chunk, advancing `C` clocks and checking `P` pending cues costs `O(C + P)` with zero heap allocations and at most two scalar comparisons per cue. Each `ClockTime` pair takes just **16 bytes** (`u64 + f64`), making hundreds of concurrent musical stems trivial inside a 128-frame `AudioWorklet` or native DSP callback.
- **Trade-offs & Pitfalls:**
  - *Chunk-boundary quantization:* Releasing cues at frame `0` of the chunk whose end crosses the target keeps simultaneous stems 100% phase-locked, with up to one chunk of early jitter (`~2.67 ms` at 128 frames / 48 kHz)—shrink internal chunk size or add intra-chunk sample offsets for tight rhythm-game hits.
  - *Paused clocks past target:* A paused clock returns `Later` even if its position already exceeds a cue's target tick—always check `ticking` alongside position when debugging silent cues.
  - *ID reuse hazards:* Recycling raw clock IDs can accidentally trigger an orphaned cue from a destroyed clock; use generation counters.
- **Verification Checklist:**
  - *Offline 8 Hz Synthetic Fixture:* Render `2 frames/chunk` at `8 Hz` with a clock at `(0, 0)` started at `120 ticks/min` (`0.5 tick/chunk`) and two cues targeting `(1, 0.5)` whose first PCM samples are `0.25` and `0.5`. Verify chunk-end ticks `(0, 0.5)`, `(1, 0)`, `(1, 0.5)`, silence across output frames `0–3`, and exact unity sum `0.75` at frame `4`.
  - *Boundary & Lifecycle Checks:* Assert `(3, 0.75) + 2.5 → (6, 0.25)` reporting whole count `6`; verify exact equality → `Now`, paused past target → `Later`, missing ID → `Never`; test pause/resume phase retention, batch-start reset, sample-rate changes, and non-reused clock IDs after removal.

## Source & Licensing

- **Repository:** [tesselode/kira](https://github.com/tesselode/kira)
- **License:** Apache-2.0 — permissive for commercial and indie games; preserve the upstream copyright, license, and NOTICE files.
