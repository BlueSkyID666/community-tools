---
title: Slime Sim WebGPU
tagline: Three-pass WebGPU WGSL Physarum slime-mold compute simulation with double-buffered trail sensing, decay, and box blur.
kind: library
category: shaders-vfx
platforms:
  - webgpu
tags:
  - physarum
  - slime-mold
  - webgpu
  - wgsl
  - compute-shaders
  - procedural-vfx
  - agent-simulation
license: ""
repo_url: https://github.com/SuboptimalEng/slime-sim-webgpu
demo_url: https://suboptimaleng.github.io/slime-sim-webgpu
image_url: https://raw.githubusercontent.com/SuboptimalEng/slime-sim-webgpu/main/_screenshots/slime-mold-01.png
install_cmd: git clone https://github.com/SuboptimalEng/slime-sim-webgpu.git
author:
  github: SuboptimalEng
  name: SuboptimalEng
  url: https://github.com/SuboptimalEng
agent_prompt: |
  Before copying or porting any code, read the README and check the repository root of SuboptimalEng/slime-sim-webgpu to confirm its current license terms.
  Inspect the three WGSL compute passes and TypeScript host orchestration in `src/slime-mold/shaders/compute-01-update-agents.wgsl` (`checkTrail`, `updateAgents`, `zeroOrOne`), `src/slime-mold/shaders/compute-02-fade-agents-trail.wgsl` (`fadeAgentsTrail`), `src/slime-mold/shaders/compute-03-blur-agents-trail.wgsl` (`blurAgentsTrail`), and `src/slime-mold/main.ts` (`canvasWidth`, `initializeGPUTextures`, `gpuTextureForReadView`, `copyTextureToTexture`, `requestAnimationFrame`).
  Integrate or port this three-pass Physarum compute pipeline (`update/deposit → fade → blur`) into the user's WebGPU/Three.js project (great for organic branching VFX, corruption veins, procedural road/river growth masks, or animated backgrounds). In production ports, optimize the upstream 1×1 agent/fade workgroups to 64/8×8 tiled workgroups with explicit bounds guards, guard stamping inside the agent-count check, and swap ping-pong read/write views rather than copying full textures three times per tick if desired.
  Ask before adding GPU storage textures or altering existing render pipelines.
  Verify with the 9x9 single-agent fixture (agent at `(3,4)` heading `(1,0)`, step `1`, sensor offset `1`, radius `0.5`, decay `0.2`, blur `1` -> exact 3x3 lit block `x=3..5, y=3..5` with RGB `(23,23,23)` and alpha `255`), blur-bypass check (`0.99` -> only `(4,4)` at `204`), boundary reflection at `x=9 -> 10 -> 9`, and the binary32 hash tie-break parity check (`F=2^-25, FR=0.75-2^-24, FL=0.25-2^-26` turning right).
verify_note: Reviewed SuboptimalEng/slime-sim-webgpu WGSL Physarum shaders and TypeScript host orchestration; upstream license not declared in metadata so manual license verification is required.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - procedural-cities
  - living-cities
search_terms:
  - real-time shaders
  - visual effects
  - procedural cities
  - urban environments
  - physarum
  - slime mold
  - webgpu
  - wgsl
  - compute shaders
  - procedural vfx
technology:
  - WebGPU
  - WGSL
  - TypeScript
threejs_integration: ready
related:
  - slang
  - three-quarks
  - typegpu
  - unityurptoonlitshaderexample
---

> Open-source project by **[SuboptimalEng](https://github.com/SuboptimalEng)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Organic branching networks—mycelium corruption spreading across dungeon floors, glowing vein decals, magical energy trails, or procedural transport-network inspiration—emerge naturally from **Physarum slime-mold** agent simulations. **Slime Sim WebGPU** demonstrates the classic three-pass Physarum feedback loop (`agent sense/move/deposit → trail fade → 3×3 trail blur`) in compact, easy-to-follow WebGPU WGSL and TypeScript.

For Directed Games creators building real-time procedural textures, reactive spell decals, or GPU particle ecosystems in WebGPU and Three.js, this repo offers a self-contained compute-shader blueprint with a live browser demo and crisp texel-space semantics.

## Technical Architecture & Key Source Files

Each animation tick runs three compute passes over two persistent `RGBA8` normalized 2D textures—a read snapshot `R` and a writable storage texture `W`—so no agent ever senses another agent's deposit from the same tick:

- **Agent Motion, 3-Cone Trail Sensing & Stamping:** [`checkTrail`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/shaders/compute-01-update-agents.wgsl#L4-L47), [`updateAgents`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/shaders/compute-01-update-agents.wgsl#L50-L91), and [`zeroOrOne`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/shaders/compute-01-update-agents.wgsl#L95-L145) reflect an agent's heading component whenever its old coordinate is strictly outside `[0, resolution]`, advance along normalized heading by `stepSize`, and sample three `3×3` red-channel sums at forward (`F`), `+sensorAngle` (`FL`), and `-sensorAngle` (`FR`) offsets (`(x cos θ + y sin θ, -x sin θ + y cos θ)`). Steering applies *after* movement for the next tick (using a deterministic Knuth-hash `(u32((F + FR) + FL) * 2654435761u) % 2` tie-breaker when forward is strictly weakest), then stamps opaque white into `W` for offsets strictly inside `radius²`.
- **Linear Trail Decay:** [`fadeAgentsTrail`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/shaders/compute-02-fade-agents-trail.wgsl#L4-L16) subtracts a fixed `decay` constant from each RGB channel read from `R`, writes alpha `1`, and lets normalized `RGBA8` storage clamp and quantize the output.
- **Conditional 3×3 Diffusion Blur:** [`blurAgentsTrail`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/shaders/compute-03-blur-agents-trail.wgsl#L4-L54) passes texels through unchanged when the blur control is `< 1`, and otherwise averages the `3×3` neighborhood with fixed divisor `9` (including along borders) to diffuse trails outward for neighboring agents to sense.
- **WebGPU Host Pass & Copy Loop:** [`canvasWidth`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/main.ts#L23-L49), [`initializeGPUTextures`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/main.ts#L63-L96), [`gpuTextureForReadView`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/main.ts#L104-L150), [`copyTextureToTexture`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/main.ts#L155-L202), and [`requestAnimationFrame`](https://github.com/SuboptimalEng/slime-sim-webgpu/blob/99ca2b7444ec41d84e12ffa2145c162b4a3aa74f/src/slime-mold/main.ts#L207-L255) wire the `800×600` textures, sync `W → R` via `copyTextureToTexture` after each pass, and draw final `R` to the canvas.

## Integration & Implementation Playbook

1. **Preserve Texel-Space Contracts:** Keep agent positions, `stepSize`, `sensorOffset`, and stamp `radius` in raw texel coordinates (not normalized `[0, 1]` UVs), headings as 2D floats, angles in degrees, and decay in normalized `[0, 1]` channel units per tick. Start with baseline parameters: `step = 1`, `sensorOffset = 3`, `sensorAngle = 45°`, `turnAngle = 30°`, `radius = 0.5`, `decay = 0.02`, `blur = 1`.
2. **Enforce Snapshot Isolation:** Keep `R` strictly immutable during the entire agent pass, and never clear `W` before stamping—agents only overwrite their stamped footprint over the prior frame's field.
3. **Optimize Workgroup Dispatch & Bounds Guards:** The upstream demo dispatches 1×1 workgroups for agents and fade and truncates `width / 8` for blur (plus leaves stamping outside the agent-count guard). In a production game port:
   - Use 64-thread 1D workgroups for agents and 8×8 2D workgroups for fade and blur, rounding group counts *up* with `Math.ceil(dim / groupSize)` and guarding all reads/writes explicitly against `agentCount` and `(width, height)`.
   - Return zero RGBA on out-of-bounds sensor/blur reads and discard out-of-bounds stamp writes cleanly.
   - Guard against zero-length headings by falling back to `+X`.
4. **Drive Game VFX from the Trail Field:** Sample final `R` as a grayscale or color-ramped emission/alpha mask in your 3D world materials (projected decals, ground terrain blends, or screen-space overlays) rather than rendering only raw white-on-black pixels.

## Performance Budget, Trade-offs & Verification

- **Memory & Bandwidth:** For $N$ agents and $P = W \times H$ texels, persistent GPU storage is $8P + 16N$ bytes (two `RGBA8` textures + four `f32` per agent). Per tick, each agent performs 27 sensor texel loads plus roughly $(\lfloor 4r \rfloor + 1)^2$ stamp candidates; fade touches $2P$ texels; active blur reads $9P$ and writes $P$; three full texture copies move $12P$ bytes (reducible to zero copies by ping-ponging bind groups for fade and blur after the deposit copy).
- **Common Pitfalls:**
  - *Missing right/bottom edge strips:* Integer-dividing canvas dimensions by 8 without ceiling rounding leaves trailing pixels un-blurred or un-copied.
  - *Order-dependent serial ports:* Sensing from `W` instead of `R` breaks parallel semantics so later agents react to earlier agents in the same tick.
  - *Dark border vignetting:* Dividing by a fixed `9` with out-of-bounds reads returning zero gently darkens edge pixels—expected behavior unless edge-clamped or renormalized.
- **Verification Checklist:**
  - *9×9 exact byte fixture:* Black `9×9` field, 1 agent at `(3,4)` heading `(1,0)`, `step=1`, `sensorOffset=1`, `sensorAngle=45°`, `turn=30°`, `radius=0.5`, `decay=0.2`, `blur=1`: assert agent moves to `(4,4)` keeping heading `(1,0)` and produces exact `3×3` block `x=3..5, y=3..5` with RGB `(23,23,23)`, alpha `255` (all other RGB `0`). Repeat with `blur = 0.99` → only `(4,4)` is lit at RGB `(204,204,204)`.
  - *Boundary & radius-zero check:* Start at `x = 9` heading `+X` on width-9 grid with `radius = 0`: expect `x = 10` on tick 1 (strict `>` reflection hasn't fired yet), then `x = 9` heading `-X` on tick 2, with zero stamped pixels.
  - *Floating-point tie-breaker parity:* Inject `F = 2^-25`, `FR = 0.75 - 2^-24`, `FL = 0.25 - 2^-26` and verify `(F + FR) + FL` rounds to `1.0` in binary32 and turns right (preventing compiler reassociation).

## Source & Licensing

- **Repository:** [https://github.com/SuboptimalEng/slime-sim-webgpu](https://github.com/SuboptimalEng/slime-sim-webgpu)
- **Live Demo:** [https://suboptimaleng.github.io/slime-sim-webgpu](https://suboptimaleng.github.io/slime-sim-webgpu)
- **License:** No SPDX license string was detected in the repository metadata for this listing. **Verify the upstream repository's license file and redistribution terms directly on GitHub before using or porting code in commercial or redistributed games.**
