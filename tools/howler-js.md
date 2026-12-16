---
title: howler.js
tagline: Zero-dependency JavaScript Web Audio and HTML5 Audio engine with sound sprites, spatial 3D panning, codec fallbacks, and automatic mobile unlock.
kind: library
category: audio-sfx
platforms:
  - universal
  - threejs
  - webgl
  - webgpu
tags:
  - web-audio
  - audio
  - sfx
  - spatial-audio
  - sound-sprites
  - game-audio
  - javascript
  - threejs
license: MIT
repo_url: https://github.com/goldfire/howler.js
demo_url: https://howlerjs.com
image_url: ""
install_cmd: npm install howler
author:
  github: goldfire
  name: James Simpson (GoldFire Studios)
  url: https://github.com/goldfire
verify_note: Reviewed goldfire/howler.js core and spatial plugin APIs, audio sprites, HTML5 streaming mode, and browser unlock handling.
agent_prompt: |
  You are helping a game developer integrate howler.js (https://github.com/goldfire/howler.js) into a Three.js, WebGL/WebGPU, or 2D browser game.
  1. Read the repository README and MIT LICENSE first; if the project uses TypeScript, also check whether `@types/howler` should be installed.
  2. Ask the user what audio architecture they need: short overlapping SFX / audio sprites (Web Audio buffer mode), long background music tracks (`html5: true` streaming mode), or 3D positional audio synchronized with a Three.js camera and entity transforms (`howler.spatial`).
  3. Ask before adding npm packages or modifying existing audio managers.
  4. Build a clean `AudioManager` wrapper that separates Music, SFX, and UI buses, handles browser autoplay unlock on the first user gesture, supports mute/focus-blur pausing (`visibilitychange`), and encodes dual codec fallbacks (`['clip.webm', 'clip.mp3']` or Opus + AAC/MP3 for Safari).
  5. When using spatial audio with Three.js, sync `Howler.pos(x, y, z)` and `Howler.orientation(fwdX, fwdY, fwdZ, upX, upY, upZ)` from the active camera each frame, and call `sound.pos(x, y, z, id)` for moving emitters.
  6. Verify by testing rapid overlapping SFX triggers, music crossfades (`fade()`), tab-switch mute/resume, and spatial left/right panning as the camera rotates around an emitter.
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
  - web audio
  - audio
  - sfx
  - sound sprites
technology:
  - Three.js
  - WebGL
  - WebGPU
  - JavaScript
threejs_integration: ready
related:
  - kira
  - soloud
  - tone-js
  - zzfx
---

> Open-source project by **[goldfire](https://github.com/goldfire)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Game audio in the browser is packed with subtle traps: iOS Safari silently refuses to play audio until unlocked inside a user gesture, raw `HTMLAudioElement` clones glitch when playing overlapping footsteps or gunfire, WebM/Opus fails on older Safari builds without fallback codecs, and decoding a 5-minute soundtrack into raw PCM Web Audio memory can consume 50+ MB of RAM on mobile.

**howler.js** abstracts away every one of those browser quirks behind a tiny (~7 KB gzipped), zero-dependency API. Defaulting to the low-latency Web Audio API with automatic HTML5 Audio fallback, it gives Directed Games developers sound sprites, voice pooling, smooth volume fades, pitch/rate randomization, and full 3D HRTF spatial audio that syncs effortlessly with a Three.js camera—without pulling in a massive middleware runtime.

## Key Capabilities & Technical Architecture

- **Hybrid Web Audio + HTML5 Streaming**: Short sound effects decode once into cached Web Audio `AudioBuffer`s for sample-accurate overlapping playback, while long music tracks and ambient beds set `html5: true` to stream progressively with minimal memory footprint.
- **Audio Sprites**: Pack dozens of UI clicks, footsteps, and hit sounds into a single `.webm`/`.mp3` file with millisecond `[offset, duration]` sprite maps—drastically cutting HTTP requests during game startup.
- **Modular Core + 3D Spatial Plugin**: Ships as a combined `howler` bundle or separate `howler.core` (2D/SFX/music) and `howler.spatial` (stereo panning, 3D world coordinates, HRTF/equalpower panner models, distance rolloff, and directional audio cones).
- **Cross-Browser Codec Fallback & Auto-Unlock**: Pass ordered source arrays (`src: ['sfx.webm', 'sfx.mp3']`) and howler picks the first codec supported by the current browser while automatically unlocking the `AudioContext` on the player's first click or tap.
- **Per-Instance & Global Control**: Every `sound.play()` returns an integer sound ID so overlapping instances can independently adjust `volume()`, `rate()` (pitch variation), `fade()`, `seek()`, or `pos(x, y, z, id)` while `Howler.mute()` and `Howler.volume()` govern global mix state.

## Integration & Implementation Playbook

1. **Install & Type**: Run `npm install howler` (and `npm install -D @types/howler` for TypeScript).
2. **Split SFX Buffers vs. Streaming Music**:
   ```ts
   import { Howl, Howler } from 'howler';

   const sfx = new Howl({
     src: ['/audio/sfx-sprite.webm', '/audio/sfx-sprite.mp3'],
     sprite: {
       jump: [0, 320],
       hit: [400, 280],
       coin: [750, 240],
     },
     volume: 0.8,
   });

   const bgm = new Howl({
     src: ['/audio/theme.webm', '/audio/theme.mp3'],
     html5: true, // Stream large tracks instead of decoding full PCM in RAM
     loop: true,
     volume: 0.4,
   });

   // Add subtle pitch jitter so repeated impacts never sound robotic
   const id = sfx.play('hit');
   sfx.rate(0.92 + Math.random() * 0.16, id);
   ```
3. **Sync 3D Spatial Audio to Three.js Camera**:
   In your `requestAnimationFrame` loop, extract the camera's world position, forward vector (`camera.getWorldDirection(fwd)`), and up vector (`up.set(0, 1, 0).applyQuaternion(camera.quaternion)`), then pass them to `Howler.pos(...)` and `Howler.orientation(fwd.x, fwd.y, fwd.z, up.x, up.y, up.z)`. Update active 3D emitters via `emitter.pos(x, y, z, id)` with `pannerAttr({ panningModel: 'HRTF', refDistance: 2, rolloffFactor: 1.5, maxDistance: 60 })`.
4. **Handle Tab Visibility & Audio Pools**: Listen to `document.addEventListener('visibilitychange', ...)` to mute or pause background music when the player switches tabs, and call `howl.unload()` when leaving a level to release decoded PCM buffers.

## Performance Budget, Trade-offs & Verification

- **Footprint & Memory Discipline**: ~7 KB gzipped JS, zero external dependencies. The main memory trap is forgetting `html5: true` on long tracks—a 3-minute stereo 48 kHz track decoded in Web Audio occupies ~69 MB of uncompressed Float32 RAM. Keep Web Audio buffers for short SFX (<15 seconds) and stream everything else.
- **No Built-In DSP Graph / Effects Rack**: howler.js focuses on playback, sprites, fading, and 3D panning rather than procedural synthesis, dynamic reverb buses, or low-pass filters. (You can still inspect `Howler.ctx` and `Howler.masterGain` to splice custom Web Audio `BiquadFilterNode` or `ConvolverNode` effects if needed.)
- **Voice Limiting**: Cap rapid-fire triggers (e.g., machine gun or colliding debris) with a short per-sound cooldown (30–50 ms) or `pool` limit so dozens of simultaneous voices don't clip the master output.
- **Verification Checklist**:
  - Test first-interaction audio unlock on desktop Chrome, Firefox, and iOS/mobile Safari (no silent first click or uncaught `NotAllowedError`).
  - Trigger 20 rapid overlapping sprite plays and confirm clean mixing without distortion or memory creep (`performance.memory` / DevTools Web Audio inspector).
  - Rotate a Three.js camera 360° around a looping spatial emitter and verify smooth left/right panning and distance attenuation.

## Source & Licensing

- **Repository**: [https://github.com/goldfire/howler.js](https://github.com/goldfire/howler.js)
- **Website & Demos**: [https://howlerjs.com](https://howlerjs.com)
- **License**: MIT — permissive for commercial and indie games.
