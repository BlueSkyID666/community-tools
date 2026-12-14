---
title: "Jungle Trail (Procedural Wildlife Audio)"
tagline: "Zero-asset Web Audio procedural synthesizer baking off-thread cicada/cricket beds and spatially anchored bird call bouts."
kind: library
category: audio-sfx
tags:
  - procedural-audio
  - web-audio
  - soundscape
  - dsp
  - javascript
  - spatial-audio
  - ambient-sfx
license: "MIT"
repo_url: "https://github.com/StarKnightt/jungle-trail"
demo_url: ""
image_url: ""
install_cmd: "git clone https://github.com/StarKnightt/jungle-trail.git && cd jungle-trail && npm install"
author:
  github: "StarKnightt"
  name: "StarKnightt"
  url: "https://github.com/StarKnightt"
agent_prompt: |
  Before integrating or porting procedural wildlife audio from `StarKnightt/jungle-trail`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key audio source files:
  - `src/audio/bakeWorker.js` (`bankJobs`)
  - `src/audio/bank.js` (`DEFAULT_SEED`)
  - `src/audio/birds.js` (`addTone`, `chirper`, `SPECIES`, `boutSeq`)
  - `src/audio/insects.js` (`renderCicadaBed`, `renderCricketBed`, `renderKatydid`, `makeInsectEvents`)
  - `src/audio/engine.js` (`HORIZON`, `makeGesture`, `_birdSched`, `_bake`, `_bakeInWorker`, `_buildGraph`, `_controlTick`, `_spawnBird`, `_spawnOneShotAt`, `setPaused`)

  Then integrate or port this zero-asset procedural ambience engine into the user's browser / Three.js / WebGPU game repo:
  1. Ask the user before adding dependencies or overwriting existing audio managers.
  2. Bake reusable mono Float32 PCM clips in a Web Worker (with clean 30 s timeout and inline fallback discarding partial results), transferring backing ArrayBuffers and copying into AudioBuffers at the device sample rate.
  3. Preserve per-species bird bout scheduling (anchoring all calls in a bout at one fixed world coordinate cached in a 12-entry FIFO map so birds never follow the moving listener), strict lookahead horizon (`eventTime < elapsed + 1.5 s`), 16-voice wildlife cap, distance low-pass filtering, and master dynamics compression (`-12 dB`, `18 dB` knee, `4:1`).
  4. Verify with deterministic scripted-RNG fixtures: earliest whistler at `2 s` (`count=2`, `boutId=0`, `az=pi/2`, `dist=21`, `elev=8`, `variant=2`, `gain=0.78625`, `rate=1`, listener `(10,2,30)` -> fixed anchor `(31,10,30)` preserved on call 2 at `5.85 s` even after listener moves), horizon boundary equality (`eventTime == horizon` waits), 16-voice skip cap, and worker-crash inline-fallback parity.
verify_note: "Reviewed StarKnightt/jungle-trail off-thread PCM baking, bird/insect DSP synthesis, and Web Audio spatial bout scheduler at commit 89820b2."
---

> Open-source project by **[StarKnightt](https://github.com/StarKnightt)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Shipping lush outdoor soundscapes in browser games usually means downloading tens of megabytes of looping MP3/OGG files that still reveal repetitive rhythms after two minutes. **Jungle Trail** takes a radically cleaner path: it synthesizes its entire tropical wildlife bank from pure math inside a background Web Worker—producing non-repeating cicada and cricket loop beds, katydid rasps, and five distinct bird species—then plays them through a spatial Web Audio scheduler where each bird's multi-call **bout** stays anchored to a real 3D world spot as the player walks past.

For Directed Games creators building web-native explorations, **Directed Workbench** biomes, or lightweight indie adventures where instant load time and rich spatial ambience matter, Jungle Trail shows how to get rich, dynamic procedural audio with zero external WAV assets and rock-solid Web Audio timing.

## Technical Architecture & Key Source Files

The audio architecture decouples heavy sample synthesis from lightweight real-time Web Audio scheduling across five JavaScript modules.

- **Off-thread PCM sample baking**: [`bakeWorker.js#L21-L35`](https://github.com/StarKnightt/jungle-trail/blob/89820b205d515dbbc1fc084b532d5d7e289ab5b1/src/audio/bakeWorker.js#L21-L35) (`bankJobs`) and [`bank.js#L20-L56`](https://github.com/StarKnightt/jungle-trail/blob/89820b205d515dbbc1fc084b532d5d7e289ab5b1/src/audio/bank.js#L20-L56) (`DEFAULT_SEED`, default `7311`) render mono `Float32Array` buffers at the audio device's native sample rate using deterministic additive seed offsets: three cicada beds (`13.37 / 11.73 / 14.91 s`), two cricket beds (`16.41 / 13.93 s`), and three seeded variants (`v = 0..2`) for every bird species, katydid, and cricket chirp, transferring backing buffers zero-copy back to the main thread.
- **Additive/FM bird synthesis & bout scheduling**: [`birds.js#L20-L219`](https://github.com/StarKnightt/jungle-trail/blob/89820b205d515dbbc1fc084b532d5d7e289ab5b1/src/audio/birds.js#L20-L219) (`addTone`, `chirper`, `SPECIES`, `boutSeq`) synthesizes five distinct vocal profiles—*whistler* (falling multi-note vibrato), *hooter* (low two-note owl descent), *chirper* (fast upward FM chirps), *trill* (20–27 Hz FM with quadrature AM), and *screech* (6 harmonic partials + 105 Hz AM + 2800 Hz band-pass noise). Its bout scheduler picks the earliest species candidate, tests smoothstep trail-progress habitat weights only when starting a new bout, assigns an immediate `boutId`, and locks azimuth, horizontal distance, and vertical elevation for all calls in that bout before picking per-call variant, gain, and pitch rate.
- **Insect beds & discrete stridulations**: [`insects.js#L23-L194`](https://github.com/StarKnightt/jungle-trail/blob/89820b205d515dbbc1fc084b532d5d7e289ab5b1/src/audio/insects.js#L23-L194) (`renderCicadaBed`, `renderCricketBed`, `renderKatydid`, `makeInsectEvents`) crafts cicada choruses from dual band-pass filters (`fc` and `0.72*fc`) amplitude-modulated by slow band-passed noise, cricket beds from four raised-cosine-gated oscillators (`3900–4900 Hz` with slow vibrato), katydid rasps from 4500 Hz high-passed noise ring-modulated against a `850–1250 Hz` sine, and an independent exponential insect one-shot stream (`mean 5.5 s`, 45% katydid).
- **Web Audio graph, lookahead & fallback**: [`engine.js#L37-L600`](https://github.com/StarKnightt/jungle-trail/blob/89820b205d515dbbc1fc084b532d5d7e289ab5b1/src/audio/engine.js#L37-L600) (`HORIZON`, `makeGesture`, `_birdSched`, `_bake`, `_bakeInWorker`, `_buildGraph`, `_controlTick`, `_spawnBird`, `_spawnOneShotAt`, `setPaused`) handles a 30 s worker timeout with clean inline fallback, loops beds at randomized phase offsets with smooth gesture-modulated gain curves, updates listener poses every `50 ms` (`dt >= 0.05 s`), schedules due bird events before insect events strictly inside the `elapsed + 1.5 s` lookahead horizon, caches bird bout world anchors in a 12-entry FIFO map, caps live wildlife voices at `16`, and routes every voice through `rate-adjusted source -> gain -> distance low-pass -> equal-power inverse-distance PannerNode -> master -> DynamicsCompressor (-12 dB, 18 dB knee, 4:1)`.

## Integration & Implementation Playbook

Core spatial and protocol contracts to preserve when wiring this into a Three.js or WebGPU game:

- **Coordinate convention**: Azimuth is measured in radians in the world XZ plane from `+Z` toward `+X`; horizontal distance offsets `(dist * sin(az), 0, dist * cos(az))` while elevation is an additive world-Y offset (not a polar pitch angle).
- **Fixed bout anchoring**: Compute a bird bout's 3D world position *only* on the first call of that `boutId` (from the current listener position) and cache it (evicting the oldest bout above 12 entries). Subsequent calls in the same bout must look up that cached world point so a singing bird stays in its tree as the player walks past.
- **Explicit local DSP helpers**: Since low-level PRNG, peak normalizer, loop-seam crossfader, and trail-score curves sit in helper modules outside the cited excerpts, provide clean documented stand-ins (seeded PRNG, `-mean * ln(1 - U)` exponential draws, silence-guarded peak normalization, 50 ms tail-to-head loop crossfades, and distance low-pass `clamp(18000 / (1 + dist/20), 1500, 18000) Hz`).

Implementation steps:

1. **Bake the wildlife sample bank off-thread**: Launch the Web Worker on startup (or lazy audio unlock) with `(sampleRate, seed)`. Transfer mono `Float32Array` buffers back and copy into Web Audio `AudioBuffer` objects; if the worker errors or hits the 30 s timeout, terminate it, discard partial results, and rerun jobs inline yielding between clips.
2. **Stand up the persistent bed & master bus graph**: Start the 3 cicada beds (pans `-0.5, 0.12, 0.55`) and 2 cricket beds (pans `-0.3, 0.35`) at seeded random playback offsets and zero initial gain, feeding into the master compressor.
3. **Run a 20 Hz control tick**: After updating the game camera, accumulate `dt`; once `>= 0.05 s`, reset the accumulator, sync the Web Audio `AudioListener`, smoothly ramp bed gains (`0.12 s` time constant) using gesture modulation and normalized biome/trail progress, and drain bird events then insect events whose timestamps are strictly `< audioElapsed + 1.5 s`.
4. **Enforce voice budgets & pause cleanliness**: Skip (rather than backlog) any event whose buffer is missing or when `activeVoices >= 16`, releasing slots cleanly in `onended`. Suspend and resume the `AudioContext` clock on game pause so scheduled bouts never pile up.

## Performance Budget, Trade-offs & Verification

- **Memory & baking CPU**: At `48 kHz`, the five continuous insect beds span `70.35 s` (`3,376,800` mono samples), consuming **~13.5 MB** of raw float32 PCM before one-shot bird/insect clips and browser AudioBuffer copies. Each cicada sample executes 3 biquad filter steps and each cricket bed sample updates 4 oscillators. Measure audio-context initialization, per-clip worker bake time, main-thread buffer copies, control-tick CPU, and forced inline fallback latency separately.
- **Common pitfalls**:
  - *Birds drifting with the player*: Indicates `boutId` anchors are being recomputed per call or evicted prematurely from the 12-entry cache.
  - *Loop click artifacts*: Uncrossfaded bed wraps produce rhythmic ticks every 11–16 seconds; inspect sample continuity across the loop seam after applying a 50 ms tail-to-head crossfade.
  - *Silent gaps*: Log skip counts separately for missing buffer keys vs. hitting the `16`-voice cap so you can tune `densityScale` or voice limits intentionally.
- **Verification checks**:
  - *Deterministic bout-anchor fixture*: Schedule an earliest whistler at `2 s` (other species `> 10 s`) with scripted uniform draws: `0` (habitat accept), `0` (count -> `2`, assigning `boutId = 0` before azimuth), `0.25` (azimuth `pi/2`), `0.5` (distance `21`), `0.5` (elevation `8`), then `0.8, 0.5, 0.5` (variant `2`, gain `0.78625`, rate `1`), and `0.5` (gap `3.85 s`). With listener at `(10, 2, 30)`, assert call 1 plays at `2 s` anchored at `(31, 10, 30)` and call 2 schedules at `5.85 s`; move the listener before scheduling call 2 and verify its anchor remains `(31, 10, 30)` within `1e-6`.
  - *Horizon, voice-cap & fallback checks*: Verify an event at exact equality `eventTime == elapsed + 1.5` does not schedule until the next tick; fill all `16` voices and confirm a due event drops cleanly without exceeding `16`; force a worker failure after one completed clip and verify inline fallback generates byte-identical keys and PCM with zero double-counted memory.

## Source & Licensing

- **Repository**: [https://github.com/StarKnightt/jungle-trail](https://github.com/StarKnightt/jungle-trail)
- **License**: `MIT` — permissive open-source license allowing direct browser game integration and DSP adaptation with attribution.
