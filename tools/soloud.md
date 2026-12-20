---
title: SoLoud
tagline: Portable C++ game audio engine with voice-budgeted mixing, virtual inaudible voice ticking, fixed-point resampling, and nested filterable buses.
kind: library
category: audio-sfx
platforms:
  - universal
  - cpp
tags:
  - audio
  - mixer
  - dsp
  - game-audio
  - c-plus-plus
  - resampling
  - buses
license: ""
repo_url: https://github.com/jarikomppa/soloud
demo_url: ""
image_url: https://repository-images.githubusercontent.com/11425189/65cd3880-c504-11e9-9637-44fd97e9ac40
install_cmd: git clone https://github.com/jarikomppa/soloud.git
author:
  github: jarikomppa
  name: Jari Komppa
  url: https://github.com/jarikomppa
verify_note: Reviewed jarikomppa/soloud voice-budgeted mixer, virtual tick advancement, fixed-point resamplers, and recursive bus routing.
agent_prompt: |
  You are helping a game developer integrate jarikomppa/soloud (https://github.com/jarikomppa/soloud) or port its audibility-budgeted bus mixer architecture into a custom audio engine (C++, Rust, or Web Audio AudioWorklet / WASM).
  1. Read the repository README and check the upstream LICENSE file first to verify license terms before reusing or shipping code.
  2. Inspect the core mixer and bus sources:
     - Voice budgeting, resampling, panning & mix loop: src/core/soloud.cpp (mMaxActiveVoices, postinit_internal, resample_catmullrom, resample_linear, panAndExpand, mixBus_internal, INAUDIBLE_TICK, mapResampleBuffers_internal, calcActiveVoices_internal, interlace_samples_float)
     - Nested bus routing & filters: src/core/soloud_bus.cpp (BusInstance::getAudio, hasEnded, findBusHandle, setFilter)
  3. Ask whether the user wants to embed SoLoud natively/via WASM or port the fixed-voice-pool, virtual-tick, and bus-as-source mixer into their own AudioWorklet or Rust/C++ backend.
  4. Ask before adding dependencies or overwriting existing audio files.
  5. Preserve key real-time contracts: preallocated planar float scratch buffers (channel * stride + frame, stride padded to 16), zero heap allocations in the audio callback, Q=2^20 fixed-point resampling phase with two-block history pool, deterministic tie-breaking on voice priority, zero-progress loop guards on virtual refills, and cyclic bus rejection.
  6. Verify with a 4-frame unity-rate stereo bus fixture (delayed mono voice with gain ramp + inaudible tick peer + half-gain bus filter), a K=2 priority contention test, and a 6-frame scalar ramp regression check.
capabilities:
  - spatial-audio
  - procedural-audio
  - procedural-cities
  - living-cities
search_terms:
  - 3D spatial audio
  - procedural sound effects
  - procedural cities
  - urban environments
  - spatial audio
  - procedural SFX
  - audio
  - mixer
  - dsp
  - game audio
technology:
  - C++
  - WebAssembly
threejs_integration: ready
related:
  - howler-js
  - kira
  - tone-js
  - zzfx
---

> Open-source project by **[jarikomppa](https://github.com/jarikomppa)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Action-heavy games can trigger dozens of footsteps, explosions, ambient loops, and music stems at once—and blowing the audio callback deadline causes immediate clicks and dropouts. **SoLoud** is a self-contained C++ game audio engine designed for real-time reliability: it caps active DSP cost with a hard voice budget (`mMaxActiveVoices`), keeps off-screen or ducked sounds rhythmically synchronized via **virtual ticking** without paying for filters or mixing, and treats **filterable submix buses** uniformly as voices feeding their parent buses.

For Directed Games engineers building either native audio stacks or custom Web Audio `AudioWorklet` / WASM mixers for browser games, SoLoud's architecture is a compact, readable reference for lock-safe parameter ramping, fixed-point sample-rate conversion, and bounded-CPU voice stealing.

## Technical Architecture & Key Source Files

SoLoud drives all audio generation from a single planar float mixing pipeline in `src/core/soloud.cpp` and `src/core/soloud_bus.cpp`.

- **Audibility-budgeted voice selection & buffer pool mapping** ([soloud.cpp#L154-L172](https://github.com/jarikomppa/soloud/blob/e82fd32c1f62183922f08c14c814a02b58db1873/src/core/soloud.cpp#L154-L172), [soloud.cpp#L1914-L2053](https://github.com/jarikomppa/soloud/blob/e82fd32c1f62183922f08c14c814a02b58db1873/src/core/soloud.cpp#L1914-L2053)): When `mActiveVoiceDirty` is raised (such as during volume fades or spawns), `calcActiveVoices_internal` admits unpaused audible voices plus any voice marked `INAUDIBLE_TICK` (moving tick voices—including buses—to the front). If candidates exceed the active cap (default `16`), remaining audible slots are partially partitioned by descending `mOverallVolume`. `mapResampleBuffers_internal` preserves two-block resampling history for voices that stay active, detaches evicted owners, and zeroes freshly assigned history slots.
- **Fixed-point resampling, virtual ticking & gain ramping** ([soloud.cpp#L939-L1256](https://github.com/jarikomppa/soloud/blob/e82fd32c1f62183922f08c14c814a02b58db1873/src/core/soloud.cpp#L939-L1256), [soloud.cpp#L1598-L1911](https://github.com/jarikomppa/soloud/blob/e82fd32c1f62183922f08c14c814a02b58db1873/src/core/soloud.cpp#L1598-L1911)): Uses `Q = 2^20` fixed-point source phase (`step = floor(Q * voiceRate / busRate)`) with point, linear (`resample_linear`), and 4-tap Catmull-Rom (`resample_catmullrom`) interpolation reading across current and previous `B`-frame history blocks. Selected `INAUDIBLE_TICK` voices still consume start delays, advance phase, and trigger source refills/loop ends, while bypassing filters, interpolation, and bus summation. `panAndExpand` ramps per-channel gains linearly across the callback block (`(target - current) / N`) before interleaving and hard-clipping (`clamp(±1) * 0.95` via `mPostClipScaler`).
- **Recursive buses as protected tick voices** ([soloud_bus.cpp#L31-L57](https://github.com/jarikomppa/soloud/blob/e82fd32c1f62183922f08c14c814a02b58db1873/src/core/soloud_bus.cpp#L31-L57), [soloud_bus.cpp#L99-L255](https://github.com/jarikomppa/soloud/blob/e82fd32c1f62183922f08c14c814a02b58db1873/src/core/soloud_bus.cpp#L99-L255)): A submix bus registers itself as a protected tick voice (`hasEnded` always false). When the parent bus pulls audio from `BusInstance::getAudio`, it recursively mixes child voices targeting `findBusHandle`, runs the bus's instance filters (`setFilter`) inside the refill path, and feeds the result into parent resampling and panning.

## Integration & Implementation Playbook

When porting SoLoud's mixing model to a native engine or Web Audio `AudioWorklet`:

1. **Preallocate all callback buffers up front**: Allocate planar float scratch arrays (`sample[c * stride + i]`, padding `stride` to a multiple of 16 frames), per-bus scratch, and a `K`-slot two-block history pool (`B = 512` frames, `K = 16`, 48 kHz, 256-frame callbacks as a crisp baseline). Make zero-frame callbacks no-ops and reject cyclic bus routes or nonpositive sample rates at setup time.
2. **Harden voice selection & pool remapping**: Break `mOverallVolume` ties deterministically by voice ID, and reconcile history pool ownership on *every* rebuild—even when protected tick voices saturate the budget—so detached voices never keep stale history pointers.
3. **Use clean wide arithmetic and loop-progress guards**: Compute consumable frames within a source block via wide `ceil((B * Q - P) / S)` for `P < B * Q`, silence invalid/zero/extreme steps (`ratio > 4096`) in *both* audible and virtual tick paths, zero-pad short reads in both paths, and break refill loops if a looping reader returns zero progress (preventing callback hangs).
4. **Stick to exact scalar gain ramping before optimizing SIMD**: Upstream SSE panning computes tail frames (when `N` is not a multiple of 4) with `4×` step increments compared to scalar linear ramping. Keep uniform per-frame `(target - current) / N` increments across all frames—including delay-silenced frames—for click-free behavior at arbitrary block sizes.

## Performance Budget, Trade-offs & Verification

- **Memory & scan cost**: For `K = 16`, `B = 512`, stereo float32, the two-block resampling history pool requires exactly `128 KiB`. Across `R` root/bus render passes, scanning the selected voice prefix visits at most `R * K` slots; pool remapping performs up to `K²` owner comparisons when the dirty flag triggers (negligible at `K = 16–64`, worth replacing with direct indices at larger budgets).
- **Common pitfalls**:
  - *Silent gameplay sounds during chaos*: Protected tick voices (including buses and persistent music stems) consume slots from the front of `K`; if tick voices fill `K`, regular audible SFX get starved.
  - *Pops when a quiet voice promotes to audible*: Caused by stale history buffers, un-rebased fractional phase, or jumping straight to target gain instead of ramping from zero.
  - *Audio thread freeze on empty looping clips*: A virtual tick refill loop without a zero-read guard can spin indefinitely on a 0-length looping source.
- **Verification checklist**:
  - **4-frame stereo bus fixture**: Render 4 frames at unity rate with point sampling: one mono voice supplying `0.5` with `1`-frame start delay, left gain ramping `0 → 1`, right gain `0.5 → 0.5`, plus one `INAUDIBLE_TICK` peer, routed through a `0.5×` bus filter. Assert raw bus output `L = [0, 0.25, 0.375, 0.5]`, `R = [0, 0.25, 0.25, 0.25]`, post-filter `L = [0, 0.125, 0.1875, 0.25]`, `R = [0, 0.125, 0.125, 0.125]`, and verify the tick peer advanced phase with zero filter calls and zero mix contribution.
  - **Budget & delay invariants**: With `K = 2`, one tick voice, and two audible voices (`0.75` and `0.25`), confirm the tick voice and `0.75` voice win; confirm `delay == N` outputs silence with zero reader pulls; on a 6-frame `0 → 0.75` ramp, verify scalar tail gains equal `[0.625, 0.75]` and stored end gain is `0.75`.

## Source & Licensing

- **Repository**: [https://github.com/jarikomppa/soloud](https://github.com/jarikomppa/soloud)
- **License**: Not specified in catalog metadata — **verify the upstream repository's `LICENSE` file** (typically Zlib/libpng upstream, plus third-party decoder notices) before shipping in commercial or indie games.
