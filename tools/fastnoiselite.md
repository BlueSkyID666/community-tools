---
title: FastNoiseLite
tagline: Cross-language portable procedural noise library with OpenSimplex2/2S kernels and progressive or independent domain warping.
kind: library
category: textures-materials
platforms:
  - universal
  - threejs
  - unity
  - godot
  - unreal
  - rust
  - cpp
tags:
  - procedural-noise
  - opensimplex2
  - domain-warping
  - terrain
  - shaders
  - glsl
  - procgen
license: MIT
repo_url: https://github.com/Auburn/FastNoiseLite
demo_url: ""
image_url: https://user-images.githubusercontent.com/1349548/275292148-242e95c7-94e7-4801-bc4a-d683a8822382.png
install_cmd: git clone https://github.com/Auburn/FastNoiseLite.git
author:
  github: Auburn
  name: Jordan Peck (Auburn)
  url: https://github.com/Auburn
agent_prompt: |
  Integrate or port Auburn/FastNoiseLite procedural noise and domain warping into this game project.
  1. First read the upstream README and MIT LICENSE in https://github.com/Auburn/FastNoiseLite before copying or adapting any code.
  2. Inspect the core reference files: `Cpp/FastNoiseLite.h` (`Hash`, `GradCoord`, `SingleOpenSimplex2`, `SingleOpenSimplex2S`, `SingleDomainWarpSimplexGradient`), `C/FastNoiseLite.h` (`_fnlDomainWarpFractalProgressive2D`, `_fnlDomainWarpFractalIndependent2D`, `_fnlSingleDomainWarpBasicGrid2D`), and `GLSL/FastNoiseLite.glsl` (`_fnlTransformNoiseCoordinate2D`, `_fnlTransformNoiseCoordinate3D`).
  3. Ask the user before adding new dependencies or overwriting existing files, and confirm whether they need a direct C/C++/GLSL drop-in or a clean TypeScript/WGSL/TSL port for Three.js/WebGPU.
  4. Preserve deterministic unsigned 32-bit wrapping hash arithmetic, explicit coordinate-transform steps (including XY/XZ plane improvement in 3D), and separate accumulator vs. lookup coordinates in progressive/independent domain warping.
  5. Verify the implementation with unit tests: check progressive vs. independent warp divergence on a synthetic 2-octave linear vector field, verify negative-lattice floor boundaries, confirm OpenSimplex2 single-site analytic output at `(1/32, -1/32)` with seed `0`, and check shared-face continuity on BasicGrid within `1e-6`.
verify_note: Reviewed Auburn/FastNoiseLite C, C++, and GLSL kernels for OpenSimplex2/2S and fractal domain warping.
capabilities:
  - textures-materials
  - pbr-materials
  - volumetric-clouds
  - cloud-shadows
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
search_terms:
  - PBR textures
  - procedural materials
  - realistic weather
  - moving cloud cover
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - realistic characters
technology:
  - Three.js
  - Unity
  - Godot
  - Unreal Engine
  - Rust
  - C++
  - TSL
  - WGSL
threejs_integration: ready
related:
  - material-maker
  - bonedry
  - debroglie
  - draco
---

> Open-source project by **[Auburn](https://github.com/Auburn)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural terrain, dune ripples, cloud densities, and organic surface wear all live or die on fast, artifact-free gradient noise. **FastNoiseLite** is a single-file, multi-language noise library shipping reference implementations in C, C++, GLSL, HLSL, C#, Java, and more. Its two standout workhorses for real-time worlds are **OpenSimplex2 / OpenSimplex2S**—patent-free, low-anisotropy gradient noise kernels with optional 3D planar orientation improvement—and **multi-octave domain warping** in both progressive and independent fractal modes.

For Directed Games teams building stylized sand ridges in **Directed Desert**, wind-sheared foam masks in **Directed Ocean**, or deterministic heightfields and procedural PBR masks in **Directed Workbench**, FastNoiseLite gives both engineers and coding agents an exact, compact blueprint that ports cleanly to TypeScript, WGSL, and Three.js Shading Language (TSL) with zero runtime dependencies.

## Technical Architecture & Key Source Files

FastNoiseLite separates coordinate transformation, deterministic integer hashing, lattice evaluation, and multi-octave accumulation so each piece stays compact and shader-friendly.

### Progressive & Independent Domain Warping

Domain warping constructs a seeded 2D or 3D displacement vector field that bends sample coordinates before they reach a downstream noise or texture sampler. Rather than returning a scalar height, the warp mutates the coordinate vector in world or texture space.

- **Fractal accumulation modes:** In [`_fnlDomainWarpFractalProgressive2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L1951-L1990), each octave transforms and samples the *already displaced* running position, so coarse folds recursively twist finer octaves into organic marble or canyon swirls. In [`_fnlDomainWarpFractalIndependent2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L1994-L2033), every octave transforms and samples the original input coordinate, making octave lookups mutually independent and easier to parallelize.
- **Amplitude normalization & dispatch:** Settings (`mDomainWarpAmp`, frequency, gain, lacunarity, octaves) live in [`Cpp/FastNoiseLite.h`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L104-L138) and [`fnlCreateState`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L2337-L2368), with top-level dispatch in [`fnlDomainWarp2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L2405-L2435) and [`_fnlDoSingleDomainWarp2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L1888-L1947). Initial octave amplitude is normalized by the geometric gain sum $1 + \sum_{k=1}^{N-1} |\text{gain}|^k$.
- **Grid vs. simplex kernels:** [`_fnlSingleDomainWarpBasicGrid2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L2037-L2067) and [`_fnlSingleDomainWarpBasicGrid3D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L2069-L2125) Hermite-blend hashed corner vectors across cell faces. Simplex warp variants ([`SingleDomainWarpSimplexGradient`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L2229-L2264), [`_fnlSingleDomainWarpSimplexGradient`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L2129-L2185), [`_fnlGradCoordDual2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/C/FastNoiseLite.h#L2187-L2224), and [`GradCoordOut`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L556-L583)) sum compact radial weights $\max(0, R^2 - d \cdot d)^4$ in either reduced mode (output vector only) or full mode (output vector modulated by a gradient dot product). Note that [`FastFloor`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L449-L506) steps exact negative integers down by one cell, and [`TransformDomainWarpCoordinate`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L757-L769) applies simplex skew before lattice lookup.

### OpenSimplex2 & OpenSimplex2S Scalar Kernels

OpenSimplex2 (faster, sharper support) and OpenSimplex2S (smoother, wider support) evaluate compact fourth-power radial falloffs multiplied by hashed lattice gradients:

- **Hashing & gradient tables:** [`Hash`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L487-L506) XORs the seed with lattice coordinates scaled by axis primes (`501125321`, `1136930381`, `1720413743`), multiplies by `0x27d4eb2d`, and mixes with a 15-bit shift inside [`GradCoord`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L529-L553) to index [`Gradients2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L2455-L2489) and [`Gradients3D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L2529-L2547).
- **Support radii & output scaling:** Entry points [`GetNoise`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L295-L338) and [`GenNoiseSingle`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L617-L658) dispatch into [`SingleOpenSimplex2`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L1050-L1085) (squared cutoff `0.5` in 2D with scale `99.83685446303647`, `0.6` in 3D with scale `32.69428253173828125`) and [`SingleOpenSimplex2S`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L1156-L1190) / 3D [`SingleOpenSimplex2S`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/Cpp/FastNoiseLite.h#L1283-L1318) (squared cutoff `2/3` in 2D with scale `18.24196194486065`, `0.75` in 3D with scale `9.046026385208288`).
- **Planar orientation transforms:** In GLSL ([`_fnlTransformNoiseCoordinate2D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/GLSL/FastNoiseLite.glsl#L449-L469) and [`_fnlTransformNoiseCoordinate3D`](https://github.com/Auburn/FastNoiseLite/blob/785f37a9ad76e283586a379675085f2063ae03f7/GLSL/FastNoiseLite.glsl#L471-L517)), 3D noise can be rotated to eliminate diagonal slicing artifacts on horizontal terrain planes (`ImproveXZ`) or 2D animated slices (`ImproveXY`).

## Integration & Implementation Playbook

1. **Snapshot immutable settings per pass:** Keep seed, frequency (lattice units per world unit), amplitude (world units), gain, lacunarity, octave count, and 3D plane orientation in a read-only config object; keep running coordinates, octave seeds, and accumulators stack-local for thread-safe or GPU execution.
2. **Enforce deterministic 32-bit integer wrapping:** In TypeScript (`Math.imul` + `>>> 0`) or WGSL (`u32` wrapping arithmetic), explicitly wrap index-prime multiplications and hash products to 32 bits instead of relying on C++ signed overflow behavior.
3. **Implement and test the warp loop before lattice kernels:** Drive progressive and independent octave loops against a mock vector field first, preserving strict separation between the warped world-space output and the transformed lattice lookup position. Never clamp coordinates to texture bounds inside the warp.
4. **Build shared gradient tables once:** Store the 256-entry 2D and 3D gradient tables (2,048 bytes total for scalar OpenSimplex2; 6,144 bytes for 2D+3D warp vector tables) as constant arrays or uniform buffers shared across every sampler instance.
5. **Wire 3D plane improvement for terrain and time-evolving materials:** Use XZ-improved 3D OpenSimplex2 when scrolling vertical layers or time along Y over horizontal terrain, and map raw unclamped outputs to `[0, 1]` only at display/texture write boundaries via `clamp(0.5 + 0.5 * v, 0, 1)`.

## Performance Budget, Trade-offs & Verification

- **Compute & memory footprint:** BasicGrid domain warping costs 4 hashes + 6 scalar lerps per 2D octave (8 hashes + 21 lerps in 3D). Simplex warping tests 3 vertices in 2D and 4 in 3D. A clean 2D/3D OpenSimplex2/2S neighborhood scanner inspects at most 16 candidate sites per sample with only 2 KiB of gradient LUTs. Progressive warping carries a serial data dependency between octaves, whereas independent warping can evaluate octaves concurrently.
- **Common pitfalls:** Swapping progressive and independent lookup inputs silently makes both modes produce identical patterns. Mixing mathematical `floor()` with C++ `FastFloor()` shifts exact negative integer lattice boundaries (`-2.0` maps to `-3` in `FastFloor`). Signed integer overflow mismatches cause cross-compiler seed drift.
- **Verification checks:**
  - *Warp mode split test:* Inject identity transform and $V(q) = (q_x, 0)$ at `(1, 2)` with 2 octaves, amplitude `3`, gain `0.5`, frequency `0.25`, lacunarity `2`; independent mode must return `(2, 2)` and progressive mode `(2.25, 2)`, visiting seeds `s` and `s + 1`.
  - *Single-site OpenSimplex2 analytic test:* At frequency `1`, seed `0`, and 2D input `(1/32, -1/32)`, only the origin site contributes; assert agreement with $99.83685446303647 \times (255/512)^4 \times (\sin 7.5^\circ - \cos 7.5^\circ)/32$ within `1e-6`.
  - *Boundary & continuity checks:* Verify 3D OpenSimplex2S returns exact `0` at transformed `(0.5, 0.5, 0.5)`, check BasicGrid shared-face continuity within `1e-6`, and confirm `N = 0` octaves leaves coordinates untouched.

## Source & Licensing

- **Repository:** [Auburn/FastNoiseLite](https://github.com/Auburn/FastNoiseLite)
- **License:** MIT — permissive for commercial and indie games, both as a vendored library and as a reference for WGSL/TSL/TypeScript ports (retain the MIT copyright notice when reusing upstream source).
