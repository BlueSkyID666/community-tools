---
title: Steam Audio
tagline: Valve's open-source spatial audio engine splicing early-reflection Ambisonic convolution seamlessly into a low-cost Hadamard FDN reverb tail.
kind: library
category: audio-sfx
platforms:
  - universal
  - unity
  - unreal
  - cpp
tags:
- spatial-audio
- reverb
- ambisonics
- convolution
- fdn
- dsp
- cpp
- acoustics
license: Apache-2.0
repo_url: https://github.com/ValveSoftware/steam-audio
demo_url: ""
image_url: https://raw.githubusercontent.com/ValveSoftware/steam-audio/master/unity/doc/media/18-probe-box.png
install_cmd: git clone https://github.com/ValveSoftware/steam-audio.git
author:
  github: ValveSoftware
  name: Valve Software
  url: https://github.com/ValveSoftware
agent_prompt: |
  Integrate Steam Audio or port its hybrid early-convolution + parametric FDN reverb tail architecture from https://github.com/ValveSoftware/steam-audio into my game's spatial audio pipeline.
  1. Read the upstream README and Apache-2.0 LICENSE first.
  2. Inspect the core DSP files: `core/src/core/hybrid_reverb_estimator.cpp` (`calcRelativeEDC`, `estimateDelay`, `overallGain`), `reverb_estimator.cpp` (`kMinEnergyForLineFit`, `reverbTimes`, `reverbTime`), `hybrid_reverb_effect.cpp` (`reset`, `mReverbTemp`, `tail`), `reverb_effect.cpp` (`mAllpass`, `calcAbsorptiveGains`, `multiplyHadamardMatrix`, `calcDelaysForReverbTime`, `nextPowerOfPrime`), and `overlap_save_convolution_effect.cpp` (`partition`, `mPrevWet`, `fftIRUpdated`, `numBlocks`).
  3. Ask before adding dependencies/SDK binaries or modifying my audio graph, and clarify whether we are linking Steam Audio's C API directly or porting a compact hybrid convolution + 16-line Hadamard FDN reverb to Web Audio `AudioWorklet` / Rust / C++.
  4. Preserve Ambisonic channel-0 omnidirectional tail injection, exact alignment between IR ramp start `S` and live tail delay `D`, squared-amplitude overlap compensation (`sqrt(a)` on IR, subtracting `(1 - sqrt(1 - a)) * refTail` from channel 0), zero-padded FFT partitions, and atomic block-boundary configuration swaps.
  5. Verify with the overlap-splice fixture (`F=100 Hz, T=0.08 s, p=0.5, N=10` → `E=8, S=D=4`): at sample `7` (`a=0.25`), input `(4, 6)` + reference `2` must yield corrected `(sqrt(3), 3)`, live combined channel 0 `= 2 + sqrt(3)`, channel 1 `= 3`, and zeros at indices `8–9` within `1e-6`, plus FFT vs. direct FIR parity within `1e-5`.
verify_note: Reviewed ValveSoftware/steam-audio hybrid reverb estimator, FDN reverb, and overlap-save convolution sources at commit b93101c.
capabilities:
  - spatial-audio
  - procedural-audio
  - ocean-water
  - fluid-simulation
search_terms:
  - 3D spatial audio
  - procedural sound effects
  - realistic water
  - ocean waves
  - spatial audio
  - procedural SFX
  - reverb
  - ambisonics
  - convolution
  - fdn
technology:
  - Unity
  - Unreal Engine
  - C++
threejs_integration: reference
related:
  - tone-js
  - howler-js
  - kira
  - soloud
---

> Open-source project by **[ValveSoftware](https://github.com/ValveSoftware)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Physically simulated room acoustics (ray-traced early reflections encoded in Spherical Harmonics / Ambisonics) sound extraordinarily grounded, yet convolving multi-second spatial impulse responses across every active sound source quickly blows through real-time CPU budgets. **Steam Audio** solves this with **hybrid reverb**: it preserves full spatial detail through partitioned FFT convolution for the short early-reflection window (e.g., first `120 ms`), splices seamlessly into a much cheaper mono 16-line Hadamard feedback delay network (FDN) for the diffuse late tail, and compensates the crossfade overlap right inside the truncated convolution kernel.

For Directed Games audio pipelines—whether linking Steam Audio natively or having a coding agent port a streamlined hybrid spatial reverb into a Web Audio `AudioWorklet` or custom C++/Rust DSP graph—this codebase provides an authoritative, production-tested recipe for realistic acoustics on tight frame deadlines.

## Technical Architecture & Key Source Files

Steam Audio divides hybrid reverb into offline/async acoustic parameter estimation, kernel overlap compensation, partitioned overlap-save convolution, and a 16-line Hadamard FDN late reverb:

- **Energy-Decay & RT60 Estimation:** [`hybrid_reverb_estimator.cpp`](https://github.com/ValveSoftware/steam-audio/blob/b93101c9dc1c80c7489b15755aea3e2b69873077/core/src/core/hybrid_reverb_estimator.cpp#L50-L243) (`calcRelativeEDC`, `estimateDelay`, `overallGain`) and [`reverb_estimator.cpp`](https://github.com/ValveSoftware/steam-audio/blob/b93101c9dc1c80c7489b15755aea3e2b69873077/core/src/core/reverb_estimator.cpp#L28-L214) (`kMinEnergyForLineFit`, `reverbTimes`, `reverbTime`) fit multi-band RT60 decay times via linear regression over `[-2.5, -0.5]` on the log10 reverse cumulative energy histogram (clamping below `1e-4` energy and flooring hybrid RT60 at `0.1 s`) and derive per-band late-tail gains.
- **Overlap-Compensated Kernel Splicing & Hybrid Mix:** [`hybrid_reverb_effect.cpp`](https://github.com/ValveSoftware/steam-audio/blob/b93101c9dc1c80c7489b15755aea3e2b69873077/core/src/core/hybrid_reverb_effect.cpp#L44-L256) (`reset`, `mReverbTemp`, `tail`) truncates the early IR at `E = ceil(T * F)` and ramps across `[S, E)` (`S = trunc((1 - p) * E)`). For `a = (E - i) / (E - S)`, every active Ambisonic channel scales by `sqrt(a)`, while channel `0` (omnidirectional) subtracts `[1 - sqrt(1 - a)] * refTail[i - S]` using an undelayed unit-impulse render of the parametric reverb—so adding the full delayed live tail leaves exactly `sqrt(1 - a)` of the tail across the transition.
- **16-Line Hadamard FDN Reverb:** [`reverb_effect.cpp`](https://github.com/ValveSoftware/steam-audio/blob/b93101c9dc1c80c7489b15755aea3e2b69873077/core/src/core/reverb_effect.cpp#L42-L380) (`mAllpass`, `mNumTailFramesRemaining`, `calcAbsorptiveGains`, `multiplyHadamardMatrix`, `calcDelaysForReverbTime`, `nextPowerOfPrime`) mixes 16 prime-power feedback delay lines through a `1/4`-scaled Hadamard matrix, absorptive band gains `max(0.001, exp(-6.91 * delay / (F * RT60)))`, four series allpass diffusers (`225, 341, 441, 556` samples, gain `0.5`), and tone correction (`∝ 1 / sqrt(RT60)`).
- **Partitioned Overlap-Save FFT Convolution:** [`overlap_save_convolution_effect.cpp`](https://github.com/ValveSoftware/steam-audio/blob/b93101c9dc1c80c7489b15755aea3e2b69873077/core/src/core/overlap_save_convolution_effect.cpp#L72-L401) (`partition`, `mPrevWet`, `fftIRUpdated`, `numBlocks`) splits the truncated multi-channel IR into block-sized zero-padded FFT partitions, multiplies historical two-block input spectra per partition, keeps the second half of each inverse FFT, and linearly crossfades (`j / blockSize`) across IR updates.

## Integration & Implementation Playbook

1. **Preserve Ambisonic Channel Conventions & Immutability:** Keep planar `float32` spatial IRs in a consistent Spherical Harmonics (SH) normalization throughout estimation, kernel preparation, and downstream decoding, with channel `0` always omnidirectional. Keep raw simulated IRs immutable so transition time `T` or overlap `p` can be refit cleanly without re-tracing rays.
2. **Align Ramp Start `S` and Live Tail Delay `D`:** Start with `F = 48000 Hz`, `block = 256`, `T = 0.12 s`, and `p = 0.25`. Note that upstream computes `S = trunc((1 - p) * E)` vs. `D = floor((1 - p) * T * F)`, which can differ by 1 sample on fractional `T * F`—in a clean port, explicitly set `D = S` so reference subtraction cancels the delayed live tail sample-for-sample.
3. **Render Matched Reference & Live Parametric Tails:** Generate the overlap reference by running a unit impulse through a reset copy of the exact same EQ/band-split and 16-line Hadamard FDN (with identical SH order-0 scaling). For a compact standalone browser/AudioWorklet port, you can split into 3 bands using two 33-tap Hamming-windowed sinc lowpasses (`500 Hz`, `4000 Hz`, delayed 16 samples for the high band) feeding parallel 16-line Hadamard banks (`round(F * (0.011 + 0.00079 * j))`).
4. **Swap Configs Atomically & Drain Cleanly:** Explicitly zero-pad partial trailing IR partitions and swap `(processedKernel, tailConfig)` together at a block boundary (crossfading two complete renderers for live room-size changes). After input stops, zero-feed the FIR for `L - 1` samples and the late path through `D + 32` plus `2 * ceil(maxRT60 * F / block)` decay blocks before idling.

## Performance Budget, Trade-offs & Verification

- **DSP Workload (`48 kHz`, `block = 256`, `4` 1st-order Ambisonic channels, `T = 0.12 s` / `5,760` taps):** Naive direct FIR convolution would burn **23,040 real MACs per sample** (~1.1 billion MACs/sec per source). Partitioned overlap-save FFT (23 partitions × 257 complex bins) cuts steady-state work to **23,644 complex MACs per 256-sample block** plus 1 forward + 4 inverse 512-point FFTs—comfortably fitting inside the `5.33 ms` callback budget alongside the lightweight 16-line FDN.
- **Common Pitfalls:**
  - *Transition notch or volume bump:* Usually a 1-sample offset between `S` and `D` or mismatched SH/EQ gain between the reference render and live tail—compare reset reference vs. delayed live impulse sample-by-sample.
  - *Periodic buzz after partial tail partition:* Stale garbage in the zero-padded half of the final IR partition; test with an impulse at the final sample of a block against direct FIR.
- **Verification Checklist:**
  - *Overlap Splice Fixture:* Set `F = 100 Hz, T = 0.08 s, p = 0.5, N = 10` (`E = 8, S = D = 4`). At sample `7` (`a = 0.25`), original channels `(4, 6)` and reference `2` must produce corrected IR `(sqrt(3), 3)`, live summed channel 0 `= 2 + sqrt(3)`, channel 1 `= 3`, and exact zeros at indices `8–9` (error `<= 1e-6`).
  - *FFT & Edge Checks:* Verify overlap-save FFT matches direct FIR within `1e-5` on a final-sample impulse with a partial trailing partition; verify `p = 0`, `p = 1`, `N = 1`, silent IRs, and overlong `T` produce finite output without out-of-bounds reads; verify aligned `D = S = 4` for `T * F = 7.25, p = 0.5`.

## Source & Licensing

- **Repository:** [ValveSoftware/steam-audio](https://github.com/ValveSoftware/steam-audio)
- **License:** Apache-2.0 — permissive for commercial and indie games; preserve the upstream copyright, license, and NOTICE attributions.
