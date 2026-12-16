---
title: Tone.js
tagline: Web Audio framework for interactive music, procedural synthesis, sample-accurate Transport sequencing, and real-time DSP effects in browser games.
kind: library
category: audio-sfx
platforms:
  - universal
  - threejs
  - webgl
  - webgpu
tags:
  - web-audio
  - procedural-audio
  - interactive-music
  - synthesizer
  - dsp
  - game-audio
  - typescript
  - threejs
license: MIT
repo_url: https://github.com/Tonejs/Tone.js
demo_url: https://tonejs.github.io/
image_url: ""
install_cmd: npm install tone
author:
  github: Tonejs
  name: Yotam Mann (Tone.js)
  url: https://github.com/Tonejs
verify_note: Reviewed Tonejs/Tone.js Transport scheduling, Synth/Sampler/PolySynth instruments, DSP effects routing, Tone.Draw visual sync, and AudioContext unlock flow.
agent_prompt: |
  You are helping a game developer build interactive music, adaptive soundtracks, or procedural DSP audio with Tone.js (https://github.com/Tonejs/Tone.js) in a Three.js, WebGL/WebGPU, or 2D browser game.
  1. Read the repository README, docs (https://tonejs.github.io/), and MIT LICENSE first.
  2. Ask the user what audio role Tone.js will serve: beat-synced/rhythm gameplay (`Tone.getTransport()` + `Tone.Draw`), adaptive multi-stem interactive music (crossfading layers or reactive filters based on combat intensity), procedural sound synthesis (`PolySynth`, `FMSynth`, `NoiseSynth`, `MembraneSynth`), or spatialized 3D audio (`Panner3D`) synced to Three.js objects.
  3. Ask before installing `tone` or refactoring existing Web Audio / `AudioContext` code.
  4. Gate initialization cleanly behind a user gesture (`await Tone.start()`), build a dedicated `AudioEngine` module with reusable synth pools and shared effect buses (`Reverb`, `Filter`, `Compressor` -> `toDestination()`), and dispose all Tone nodes (`dispose()`) on scene teardown to prevent audio-graph leaks.
  5. Keep visual animations strictly decoupled from audio scheduling callbacks by wrapping Three.js / DOM reactions inside `Tone.Draw.schedule(() => ..., time)` so audio timing remains sample-accurate.
  6. Verify by checking zero console autoplay warnings on first click, rock-solid beat timing across 60+ seconds of looping playback, smooth real-time parameter ramping (`rampTo`), and clean silence + node disposal on scene exit.
capabilities:
  - spatial-audio
  - procedural-audio
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - procedural-cities
  - living-cities
search_terms:
  - 3D spatial audio
  - procedural sound effects
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural cities
  - urban environments
  - spatial audio
  - procedural SFX
technology:
  - Three.js
  - WebGL
  - WebGPU
  - TypeScript
  - JavaScript
threejs_integration: ready
related:
  - debroglie
  - material-maker
  - ldtk
  - littlejs
---

> Open-source project by **[Tonejs](https://github.com/Tonejs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Static MP3 loops quickly feel flat in interactive games: boss fights need seamless vertical music layers that fade in on the downbeat, underwater or stealth states want real-time low-pass filters, rhythm games demand sample-accurate beat timing impervious to JavaScript frame jitter, and procedural worlds benefit from reactive chimes, wind beds, and synth SFX that adapt to velocity or combo pitch.

**Tone.js** turns the raw browser Web Audio API into a full-featured, DAW-grade interactive audio engine in TypeScript. Built around a global sample-accurate **`Transport`** clock, rich synthesizers and samplers, modular audio-rate signals, and a deep DSP effects rack (`Reverb`, `FeedbackDelay`, `Filter`, `BitCrusher`, `Compressor`, `Panner3D`), Tone.js lets Directed Games developers build adaptive soundtracks, rhythm mechanics, and procedural soundscapes directly in the browser—without shipping megabytes of pre-baked audio variations.

## Key Capabilities & Technical Architecture

- **Sample-Accurate Global `Transport` & Musical Time**: Schedule loops, patterns, stingers, and stem transitions in musical units (`'4n'`, `'8t'`, `'1m'`, `BPM` with swing) anchored to the Web Audio hardware clock rather than jittery `setInterval` or `requestAnimationFrame` callbacks.
- **Built-In Synthesizers & Samplers**: Includes `Synth`, `AMSynth`, `FMSynth`, `DuoSynth`, `MembraneSynth` (kicks/impacts), `MetalSynth` (cymbals/clangs), `NoiseSynth` (wind/explosions/footsteps), `PolySynth` for chords, `Sampler` for pitch-shifted multisampled instruments, and `GrainPlayer` for time-stretched ambient textures.
- **Modular DSP Effects & Bus Routing**: Chain `Filter`, `Reverb`, `Convolver`, `FeedbackDelay`, `PingPongDelay`, `Distortion`, `BitCrusher`, `Chorus`, `Compressor`, `Limiter`, and `Panner3D` (HRTF 3D spatialization) with smooth, zipper-free parameter ramps (`param.rampTo(target, 0.4)`).
- **Audio-to-Visual Synchronization (`Tone.Draw`)**: Schedules Three.js shader uniforms, beat pulses, or particle bursts via `Tone.Draw.schedule(cb, audioTime)` so visuals lock tightly to exact audio playback timestamps without stalling the audio lookahead scheduler.
- **Audio-Rate Modulation (`Signal`, `LFO`, `Envelope`)**: Modulate filter cutoffs, pitch bends, or reverb wet/dry mix at audio sample rate for organic engine hums, sci-fi shields, and dynamic weather.

## Integration & Implementation Playbook

1. **Install Tone.js**:
   Run `npm install tone` (ships full TypeScript definitions out of the box).
2. **Unlock Audio on First User Gesture & Build a Shared Bus**:
   ```ts
   import * as Tone from 'tone';

   // Call once inside a click/keydown/pointerdown handler
   export async function unlockAudio() {
     await Tone.start();
   }

   // Route game audio through a master limiter + dynamic low-pass filter (e.g., pause/underwater)
   const masterFilter = new Tone.Filter(18000, 'lowpass');
   const masterLimiter = new Tone.Limiter(-1).toDestination();
   masterFilter.connect(masterLimiter);

   const impactSynth = new Tone.MembraneSynth({
     pitchDecay: 0.04,
     octaves: 4,
     envelope: { attack: 0.002, decay: 0.25, sustain: 0, release: 0.2 },
   }).connect(masterFilter);

   export function playImpact(intensity = 1) {
     const freq = 70 + Math.random() * 25;
     impactSynth.triggerAttackRelease(freq, '16n', Tone.now(), Math.min(1, intensity));
   }

   export function setUnderwaterMix(active: boolean) {
     masterFilter.frequency.rampTo(active ? 550 : 18000, 0.35);
   }
   ```
3. **Sync Three.js Visuals to the Beat Safely**:
   ```ts
   const transport = Tone.getTransport();
   transport.bpm.value = 120;

   const beatLoop = new Tone.Loop((time) => {
     impactSynth.triggerAttackRelease('C2', '8n', time);
     // Never mutate Three.js scene state directly in the lookahead callback—use Tone.Draw
     Tone.Draw.schedule(() => {
       triggerThreeJsBeatPulse();
     }, time);
   }, '4n');

   beatLoop.start(0);
   transport.start();
   ```
4. **Dispose Audio Graphs on Scene Teardown**:
   Keep references to every synth, player, loop, and effect bus inside your `AudioEngine` class and call `.dispose()` on all of them when leaving a game mode so orphaned Web Audio nodes never accumulate CPU load.

## Performance Budget, Trade-offs & Verification

- **Bundle Size & DSP CPU Budget**: Tone.js is substantially richer—and heavier (~65 KB gzipped)—than minimalist SFX players. Keep voice polyphony bounded (`PolySynth({ maxPolyphony: 8 })`), share one `Reverb` or `Delay` send bus across multiple synths instead of instantiating per-entity reverbs, and prefer `Tone.getContext().lookAhead = 0.05` (or tune between `0.02`–`0.1` s) to balance interactive SFX responsiveness against glitch-free scheduling on low-power mobile CPUs.
- **Avoid Per-Hit Node Creation**: Never call `new Tone.Synth().toDestination()` inside a collision handler—creating and garbage-collecting Web Audio nodes rapidly causes clicks and memory leaks. Pre-allocate a small voice pool or `PolySynth` at startup.
- **Tab Backgrounding**: Pause `Tone.getTransport()` or ramp master gain down on `document.visibilitychange` so background tabs don't keep burning CPU or playing music after the player switches away.
- **Verification Checklist**:
  - Verify `await Tone.start()` unlocks cleanly on Chrome, Firefox, and iOS Safari with zero `AudioContext was not allowed to start` warnings.
  - Trigger 30 rapid impacts plus an active `Transport` loop while monitoring audio stability (zero pops/crackles) and Chrome DevTools Web Audio graph node count (must stay constant, never climbing).
  - Test dynamic transitions (`rampTo` filter sweeps, crossfading combat stems on the next measure boundary `'@1m'`) and confirm clean `.dispose()` silence on unmount.

## Source & Licensing

- **Repository**: [https://github.com/Tonejs/Tone.js](https://github.com/Tonejs/Tone.js)
- **Website & Interactive Examples**: [https://tonejs.github.io/](https://tonejs.github.io/)
- **License**: MIT — permissive for commercial and indie games.
