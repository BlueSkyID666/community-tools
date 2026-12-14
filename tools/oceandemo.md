---
title: OceanDemo
tagline: WebGPU TypeScript/WGSL three-cascade JONSWAP/TMA ocean wave simulator using inverse 2D FFTs to generate periodic displacement, slopes, and foam turbulence.
kind: library
category: worlds-terrain
tags:
- ocean
- water
- webgpu
- wgsl
- fft
- jonswap
- shaders
- typescript
license: MIT
repo_url: https://github.com/Popov72/OceanDemo
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/Popov72/OceanDemo.git
author:
  github: Popov72
  name: Popov72
  url: https://github.com/Popov72
agent_prompt: |
  Integrate or port the WebGPU 3-cascade spectral FFT ocean simulator from https://github.com/Popov72/OceanDemo into my WebGPU/Three.js project.
  1. Read the upstream README and MIT LICENSE first.
  2. Inspect the WGSL compute shaders and TypeScript orchestrators: `src/assets/ocean/initialSpectrum.wgsl` (`frequencyDerivative`, `spreadPower`, `JONSWAP`, `calculateInitialSpectrum`), `src/assets/ocean/timeDependentSpectrum.wgsl` (`calculateAmplitudes`), `src/scenes/wavesGenerator.ts` (`initializeCascades`, `_generateNoiseTexture`), `src/scenes/wavesCascade.ts` (`_initialSpectrum`, `calculateInitials`, `calculateWavesAtTime`), and `src/scenes/fft.ts` (`precomputeTwiddleFactorsAndInputIndices`, `IFFT2D`).
  3. Ask before adding dependencies or modifying my water rendering/compute shaders, and confirm grid resolution `N` (e.g., 256) and whether CPU buoyancy readback is needed.
  4. Preserve meter/second units (`x,z` horizontal, `y` vertical), three non-overlapping wavenumber bands (`L = 250, 17, 5 m` with cutoffs `0.0001, 12π/17, 12π/5, 9999`), conjugate Hermitian pairing (`(-i mod N, -j mod N)` with zeroed Nyquist lines), and packed complex pairs `(F + iG)` so 4 inverse FFTs yield 8 real displacement/derivative channels per cascade.
  5. Verify against a direct inverse DFT on an `N = 8, Δk = 1` fixture seeding `k = (1,0) → 2+i` and `(-1,0) → 1+2i`: assert `(Dx, Dy, Dz) = (1/32, 3/32, 0)`, `Dyx = 1/32`, `Dxx = -3/32` within `1e-5`, verify inclusive cutoff endpoints + zero DC, and check spread power at `ω = p` (`6.97`) and `ω = 2p` (`9.77 * 2^-2.5`).
verify_note: Reviewed Popov72/OceanDemo WGSL JONSWAP/TMA spectrum, time evolution, cascade manager, and WebGPU IFFT2D pipeline at commit 3b9866a.
---

> Open-source project by **[Popov72](https://github.com/Popov72)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Convincing open-water surfaces require both rolling hundred-meter swells and crisp meter-scale wind ripples without visible tiling seams. **OceanDemo** implements a physically grounded **WebGPU / WGSL three-cascade spectral ocean simulator**: it seeds three complementary wavelength patches (`250 m`, `17 m`, `5 m`) from dual JONSWAP + TMA shallow-water spectra with Hasselmann directional spreading, evolves complex amplitudes in frequency space, and runs four inverse 2D FFTs per band to unpack eight real displacement and slope/Jacobian fields every frame.

This repository is a direct fit for **Directed Ocean** projects and any WebGPU/Three.js maritime, naval, or coastal world—giving both human graphics engineers and AI coding agents ready-to-study WGSL compute shaders for choppy Gerstner-like wave peaks, analytic surface normals, foam Jacobian cues, and async CPU buoyancy readback.

## Technical Architecture & Key Source Files

OceanDemo splits simulation into one-time spectrum synthesis, per-frame dispersion evolution, radix-2 Stockham/Cooley-Tukey inverse FFTs, and cascade texture merging:

- **JONSWAP / TMA Spectrum & Directional Spreading (WGSL):** [`initialSpectrum.wgsl`](https://github.com/Popov72/OceanDemo/blob/3b9866a1e8ac36e27025f5eb708f1fa5bf21564b/src/assets/ocean/initialSpectrum.wgsl#L1-L138) computes finite-depth dispersion `ω = sqrt(g * q * tanh(min(q * d, 20)))` and its derivative (`frequencyDerivative`), piecewise Hasselmann `spreadPower` (`6.97 * u^5` for `ω <= peakOmega`, `9.77 * u^-2.5` above, plus swell boost), TMA depth attenuation (`JONSWAP`), and stores per-texel seed `H0K` alongside metadata `(kx, 1/q, kz, ω)` (`calculateInitialSpectrum`). Modes outside inclusive band cutoffs—including DC (`q = 0`)—are zeroed safely before division.
- **Time Evolution & Packed Hermitian Pairs (WGSL):** [`timeDependentSpectrum.wgsl`](https://github.com/Popov72/OceanDemo/blob/3b9866a1e8ac36e27025f5eb708f1fa5bf21564b/src/assets/ocean/timeDependentSpectrum.wgsl#L1-L46) (`calculateAmplitudes`) evolves `h(k, t) = A * exp(iωt) + B * exp(-iωt)` and packs four pairs `(F + iG)` of Hermitian fields—`(i·kx·h/q, i·kz·h/q)`, `(h, -kx·kz·h/q)`, `(i·kx·h, i·kz·h)`, and `(-kx²·h/q, -kz²·h/q)`—so linearity recovers two real spatial fields per inverse FFT.
- **Three-Cascade Orchestration & WebGPU IFFT2D (TypeScript):** [`wavesGenerator.ts`](https://github.com/Popov72/OceanDemo/blob/3b9866a1e8ac36e27025f5eb708f1fa5bf21564b/src/scenes/wavesGenerator.ts#L23-L135) allocates the three bands (`initializeCascades`) and shared Gaussian noise (`_generateNoiseTexture`); [`wavesCascade.ts`](https://github.com/Popov72/OceanDemo/blob/3b9866a1e8ac36e27025f5eb708f1fa5bf21564b/src/scenes/wavesCascade.ts#L43-L169) drives per-band initialization and frame evolution (`_initialSpectrum`, `calculateInitials`, `calculateWavesAtTime`); and [`fft.ts`](https://github.com/Popov72/OceanDemo/blob/3b9866a1e8ac36e27025f5eb708f1fa5bf21564b/src/scenes/fft.ts#L31-L114) precomputes twiddle factors (`precomputeTwiddleFactorsAndInputIndices`) and dispatches ping-pong row/column `IFFT2D` stages.

## Integration & Implementation Playbook

1. **Enforce Physical Units & Band Partitioning:** Use meters and seconds consistently (`x, z` horizontal, `y` vertical, `k` in `rad/m`, `ω` in `rad/s`). Configure the three cascades at patch lengths `250 m`, `17 m`, and `5 m` with contiguous inclusive wavenumber cutoffs `[0.0001, 12π/17]`, `[12π/17, 12π/5]`, and `[12π/5, 9999]` so wave energy partitions cleanly without double-counting across scales.
2. **Maintain Exact Hermitian Conjugation:** Keep the shared 2-channel standard-normal Gaussian noise fixed across frames. Pair `A = H0K(i, j)` with `B = conj(H0K((-i) mod N, (-j) mod N))` on centered indices `k = (i - N/2, j - N/2) * 2π/L`, and zero Nyquist lines (`i == 0` or `j == 0`) in your port so odd derivative multipliers remain strictly Hermitian with zero cross-talk between packed real/imaginary channels.
3. **Run Four Inverse 2D FFTs & Merge Outputs:** Evolve all cascades against one shared elapsed timestamp, dispatch horizontal then vertical radix-2 FFT stages (shifting centered DC to index 0 or applying the matching sign permutation), and unpack real/imaginary lanes into `RGBA16F` displacement, slope/derivative, and ping-ponging turbulence textures (capping merge `dt` at `0.5 s` and regenerating mipmaps for derivative/turbulence maps).
4. **Sample World-Space Cascades & Optional Buoyancy:** In the ocean surface shader, wrap `UV = (worldX / L, worldZ / L)` per cascade, sum vertical displacements, scale horizontal displacements by choppiness `λ` (start at `0`, test `1` for sharp crests), and combine analytic slopes for lighting. If vessels need buoyancy, request async readback from cascade `0` only and decode 16-bit half-floats properly before sampling height.

## Performance Budget, Trade-offs & Verification

- **Compute Load:** Three cascades × four 2D inverse FFTs execute `12 * N² * log2(N)` complex butterflies per frame—**6,291,456 butterflies at `N = 256`** (or ~1.4M at `N = 128` for mobile/integrated GPUs), plus evolution, merge, and mipmap passes. Note that the upstream `8 × 8` WGSL workgroups omit explicit bounds guards—always dispatch exact multiples of 8 or add bounds checks.
- **Common Pitfalls:**
  - *Checkerboard artifacts:* Mismatched DC-centering between frequency init and inverse FFT flips signs on alternating texels—test a single conjugate wave pair first.
  - *NaN blowups:* Admitting `q = 0` (DC) or non-positive `peakOmega` / `depth` produces division by zero or negative square roots.
  - *Broken buoyancy heights:* Cascade-zero GPU readback arrives asynchronously as raw `uint16` half-float bit patterns, not decoded `float32` meters.
- **Verification Checklist:**
  - *Exact 8×8 Inverse DFT Fixture:* With `N = 8, Δk = 1`, seed only `k = (1, 0) → 2 + i` and `k = (-1, 0) → 1 + 2i` at `t = 0`: assert normalized spatial output at `(0, 0)` equals `(Dx, Dy, Dz) = (1/32, 3/32, 0)`, `Dyx = 1/32`, `Dxx = -3/32`, and all remaining derivatives `0` (error `<= 1e-5` vs direct DFT).
  - *Spectrum & Merge Checks:* Confirm inclusive cutoff acceptance and one-ULP outside rejection, zero DC seed with finite metadata, `spreadPower` matching `6.97` at `ω = p` and `9.77 * 2^-2.5` at `ω = 2p`, and three `1000 ms` merges clamping to `0.5 s` while alternating turbulence buffers `B → A → B`.

## Source & Licensing

- **Repository:** [Popov72/OceanDemo](https://github.com/Popov72/OceanDemo)
- **License:** MIT — permissive for commercial and indie games; preserve the upstream copyright and license notice.
