---
title: ZzFX
tagline: Ultra-tiny (~1 KB) procedural JavaScript SFX synthesizer and interactive browser designer encoding retro and UI sounds as compact arrays.
kind: tool
category: audio-sfx
platforms:
  - universal
  - threejs
  - webgl
  - webgpu
tags:
  - procedural-audio
  - sfx
  - sound-designer
  - web-audio
  - chiptune
  - retro
  - tiny-bundle
  - game-audio
license: MIT
repo_url: https://github.com/KilledByAPixel/ZzFX
demo_url: https://killedbyapixel.github.io/ZzFX/
image_url: https://raw.githubusercontent.com/KilledByAPixel/ZzFX/master/screenshot.png
install_cmd: npm install zzfx
author:
  github: KilledByAPixel
  name: Frank Force (KilledByAPixel)
  url: https://github.com/KilledByAPixel
verify_note: Reviewed KilledByAPixel/ZzFX 20-parameter synthesis array, zzfxG/zzfxP buffer caching workflow, interactive browser editor, and MIT runtime.
agent_prompt: |
  You are helping a game developer integrate ZzFX (https://github.com/KilledByAPixel/ZzFX) procedural sound effects into a Three.js, WebGL/WebGPU, or 2D browser game.
  1. Read the repository README and MIT LICENSE first, and check the exact parameter array ordering supported by the installed `zzfx` version.
  2. Ask the user how they want to use ZzFX: direct lightweight 2D/UI SFX playback (`zzfx(...params)`), pre-baked zero-overhead buffer caching (`zzfxG` -> `zzfxP`), or injecting ZzFX-generated PCM buffers into Three.js `THREE.PositionalAudio` for 3D spatialized procedural SFX.
  3. Ask before installing `zzfx` or replacing an existing sound manager.
  4. Centralize sound presets in a typed `sfx.ts` catalog (e.g., `SFX.jump`, `SFX.hit`, `SFX.pickup`, `SFX.uiClick`), respect user-gesture `AudioContext` unlock, add subtle cooldown throttling for rapid collision/machine-gun triggers, and expose a master volume/mute toggle (`ZZFX.volume`).
  5. For high-frequency sounds or Three.js 3D emitters, pre-generate raw sample arrays once via `zzfxG(...params)` into reusable `AudioBuffer`s so runtime triggers incur zero CPU synthesis overhead.
  6. Verify by testing first-click audio unlock across desktop and mobile Safari, firing rapid repeated triggers to confirm pitch randomization prevents ear fatigue, and confirming zero network audio requests in DevTools Network.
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
  - procedural audio
  - sfx
  - sound designer
  - web audio
technology:
  - Three.js
  - WebGL
  - WebGPU
  - JavaScript
threejs_integration: ready
related:
  - howler-js
  - kira
  - soloud
  - tone-js
---

> Open-source project by **[KilledByAPixel](https://github.com/KilledByAPixel)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Shipping crisp, responsive game feel often gets bottlenecked by hunting down licensed `.wav`/`.mp3` packs, normalizing loudness, encoding Opus/MP3 fallbacks, and waiting for audio assets to download before the first click. Worse, static audio clips sound robotic when fired ten times in a row unless you build custom pitch-variation wrappers.

**ZzFX** (Zuper Zmall Zound Zynth, by Frank Force) solves instant game audio in **under 1 KB of JavaScript**. Paired with its live browser sound designer, ZzFX synthesizes punches, lasers, jumps, explosions, footsteps, coin chimes, and crisp UI clicks purely from a **compact array of ~20 numbers**—with built-in per-play pitch randomization so repeated triggers feel alive automatically. Zero audio file downloads, zero codec headaches, and effortless integration with both 2D canvases and Three.js `THREE.PositionalAudio`.

## Key Capabilities & Technical Architecture

- **Sub-1 KB Procedural Sound Engine**: Generates raw Web Audio PCM samples directly from a single compact numeric preset array (`[volume, randomness, frequency, attack, sustain, release, shape, shapeCurve, slide, deltaSlide, pitchJump, pitchJumpTime, repeatTime, noise, modulation, bitCrush, delay, sustainVolume, decay, tremolo]`), eliminating audio asset hosting and decode latency.
- **Interactive Browser Sound Designer**: The hosted ZzFX web app lets designers and developers click one-button category generators (Pickup, Powerup, Shoot, Jump, Blip, Hit, Explosion, Random), tweak sliders and waveforms in real time, lock favorite parameters, export `.wav` files if needed, or copy the exact `zzfx(...[...])` code snippet directly into source control.
- **Built-In Micro-Variation (`randomness`)**: Every preset encodes a `randomness` scalar (default `0.05`) that subtly varies pitch on each trigger, eliminating the "machine-gun effect" on repeated footsteps, hits, and UI hovers.
- **Separated Generation (`zzfxG`) & Playback (`zzfxP`)**: Call `zzfxG(...params)` to synthesize raw `Float32` PCM sample arrays once at boot and `zzfxP(samples)` to play them back instantly—or wrap those samples in a Web Audio `AudioBuffer` to drive Three.js `THREE.PositionalAudio` or custom DSP filter chains.
- **Five Waveforms + Retro Modulation**: Supports sine, triangle, sawtooth, tan, and noise oscillators with wave-shaping, pitch slides, arpeggio jumps, FM modulation, bit-crushing, echo delay, and tremolo.

## Integration & Implementation Playbook

1. **Design Presets & Install**:
   Open [https://killedbyapixel.github.io/ZzFX/](https://killedbyapixel.github.io/ZzFX/) to audition and copy sound parameter arrays, then install the tiny runtime via `npm install zzfx` (or vendor the single MIT-licensed ES module directly for zero-dependency builds).
2. **Create a Central Typed SFX Catalog**:
   ```ts
   import { zzfx, ZZFX } from 'zzfx';

   export const SFX = {
     jump: [0.8, 0.05, 290, 0.01, 0.08, 0.14, 1, 1.4, 12, , , , , , , , , 0.7, 0.04],
     hit: [1.0, 0.08, 120, , 0.04, 0.12, 4, 2.2, -8, , , , , 1.2, , 0.3, , 0.6, 0.03],
     coin: [0.7, 0.03, 920, , 0.04, 0.18, 0, 1.0, , , 320, 0.05, , , , , , 0.8, 0.02],
     uiClick: [0.5, 0.02, 640, , 0.01, 0.03, 1, 1.0, 4],
   } as const;

   export function setSfxVolume(vol: number) {
     ZZFX.volume = Math.max(0, Math.min(1, vol));
   }

   export function playSfx(name: keyof typeof SFX) {
     zzfx(...(SFX[name] as unknown as number[]));
   }
   ```
3. **Feed ZzFX into Three.js 3D `PositionalAudio`**:
   ```ts
   import * as THREE from 'three';
   import { zzfxG, ZZFX } from 'zzfx';

   export function createZzfxAudioBuffer(
     listener: THREE.AudioListener,
     params: readonly (number | undefined)[],
   ): AudioBuffer {
     const samples = zzfxG(...(params as number[]));
     const buffer = listener.context.createBuffer(1, samples.length, ZZFX.sampleRate);
     buffer.getChannelData(0).set(samples);
     return buffer;
   }
   ```
   Attach the returned `AudioBuffer` to any `THREE.PositionalAudio` attached to projectiles, doors, or enemies for zero-download 3D spatialized SFX.
4. **Guard Rapid Collision Bursts**:
   Track a `lastPlayedMs` timestamp per sound key (e.g., 35–50 ms minimum interval) so a pile of colliding rigid bodies doesn't stack 20 simultaneous waveforms and clip the output.

## Performance Budget, Trade-offs & Verification

- **On-the-Fly Synthesis Cost**: Synthesizing a short 0.15 s sound takes fractions of a millisecond, but long reverberant explosions (>1.5 s) triggered every frame can add noticeable main-thread work. Pre-bake long or high-frequency sounds once at startup via `zzfxG()` into a small pool of 3–4 slightly pitch-varied `AudioBuffer`s.
- **Stylistic Scope**: ZzFX excels at stylized, retro, arcade, sci-fi, minimalist, and crisp UI/prototyping audio—it is not a substitute for recorded voice acting, orchestral scores, or photorealistic Foley. Many indie web games pair ZzFX for zero-latency UI/gameplay prototyping (or retro SFX) with streaming background music via `howler.js` or `Tone.js`.
- **Browser Autoplay Policy**: Like all Web Audio engines, ZzFX requires a user gesture (`pointerdown` / `keydown`) before the browser permits `AudioContext` output; ensure the first UI button click or "Start Game" press resumes `ZZFX.x` if suspended.
- **Verification Checklist**:
  - Open DevTools Network tab and verify zero `.wav`/`.mp3` requests are made while triggering every game SFX.
  - Rapidly fire `playSfx('hit')` 15 times and confirm clean peak levels (no harsh clipping) and natural micro-pitch variation.
  - Test `setSfxVolume(0)` mute state and first-tap playback on mobile Safari/Chrome.

## Source & Licensing

- **Repository**: [https://github.com/KilledByAPixel/ZzFX](https://github.com/KilledByAPixel/ZzFX)
- **Live Sound Designer**: [https://killedbyapixel.github.io/ZzFX/](https://killedbyapixel.github.io/ZzFX/)
- **License**: MIT — permissive for commercial and indie games.
