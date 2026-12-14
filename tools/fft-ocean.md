---
title: "FFT-Ocean"
tagline: "GPU compute shader implementation of JONSWAP spectral ocean waves, 2D inverse FFT displacement, and Jacobian breaking-crest foam."
kind: library
category: worlds-terrain
tags:
  - ocean
  - fft
  - water-shader
  - compute-shaders
  - jonswap
  - unity
  - webgpu
license: "MIT"
repo_url: "https://github.com/gasgiant/FFT-Ocean"
demo_url: ""
image_url: ""
install_cmd: "git clone https://github.com/gasgiant/FFT-Ocean.git"
author:
  github: "gasgiant"
  name: "gasgiant"
  url: "https://github.com/gasgiant"
agent_prompt: |
  Before integrating or porting GPU FFT ocean synthesis from `gasgiant/FFT-Ocean`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key compute shaders:
  - `Assets/ComputeShaders/InitialSpectrum.compute` (`JONSWAP`, `CalculateInitialSpectrum`)
  - `Assets/ComputeShaders/TimeDependentSpectrum.compute` (`CalculateAmplitudes`)
  - `Assets/ComputeShaders/FastFourierTransform.compute` (`Permute`)
  - `Assets/ComputeShaders/WavesTexturesMerger.compute` (`jacobian`)

  Then integrate into Unity or port the spectral ocean pipeline to WebGPU/WGSL or Three.js compute shaders:
  1. Ask the user before adding dependencies or overwriting existing ocean/water shaders.
  2. Preserve the centered wavenumber grid `k = (i - N/2, j - N/2) * (2*pi/L)`, explicit zero-mode guard, conjugate symmetry pairing (`h0(k)` with `conj(h0(-k))`), finite-depth dispersion `omega = sqrt(g*|k|*tanh(|k|*d))`, and sign-permutation parity after inverse FFT.
  3. Pack two real spectral channels per complex FFT (`A + iB`) to run four packed transforms (vertical/lateral displacement, slopes, and horizontal displacement derivatives), then compute the surface Jacobian `J = (1 + lambda*Dxx)*(1 + lambda*Dzz) - lambda^2*Dxz^2` and temporal foam decay.
  4. Verify with a single-mode cosine fixture (conjugate pair of real amplitude `N^2/2` at horizontal offset `+/-1` bin): confirm a unit-amplitude cosine wave across the tile, uniform columns, zero checkerboard sign flip, `J == 1` when `lambda == 0`, and seamless periodic edges.
verify_note: "Reviewed gasgiant/FFT-Ocean JONSWAP spectrum, time-evolution, butterfly FFT, and Jacobian merger compute shaders at commit ac3ea95."
---

> Open-source project by **[gasgiant](https://github.com/gasgiant)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Sum-of-sines Gerstner waves can look great up close for a handful of swells, but open seas quickly reveal repetition and lack realistic directional chop, finite-depth shoaling, and crisp whitecap breakup. **FFT-Ocean** delivers a clean, well-structured GPU compute implementation of the **JONSWAP spectral wave model**, advancing conjugate-symmetric frequency fields in real time via 2D inverse Fast Fourier Transforms and driving persistent breaking-crest foam directly from the horizontal surface Jacobian.

For Directed Games engineers building **Directed Ocean** simulations, naval games, or WebGPU/Three.js maritime environments, this repository is one of the clearest open-source references for porting physically grounded ocean math—from finite-depth dispersion and directional spreading to packed dual-channel FFTs and foam persistence—into WGSL, GLSL, or HLSL compute passes.

## Technical Architecture & Key Source Files

The pipeline splits ocean simulation into one-time spectrum initialization (whenever wind/depth settings change) and a three-stage per-frame GPU compute sequence.

- **JONSWAP spectrum & initial complex amplitudes**: [`InitialSpectrum.compute#L82-L126`](https://github.com/gasgiant/FFT-Ocean/blob/ac3ea95448376eb61265ff7a4c71a5d7d82d6a83/Assets/ComputeShaders/InitialSpectrum.compute#L82-L126) (`JONSWAP`) and [`InitialSpectrum.compute#L130-L168`](https://github.com/gasgiant/FFT-Ocean/blob/ac3ea95448376eb61265ff7a4c71a5d7d82d6a83/Assets/ComputeShaders/InitialSpectrum.compute#L130-L168) (`CalculateInitialSpectrum`) construct a centered wave-vector grid `k = (i - N/2, j - N/2) * (2*pi / L)` over patch length `L`. After rejecting the DC zero mode and out-of-band frequencies, it evaluates one or two JONSWAP energy spectra (with peak width `sigma = 0.07` for `omega <= p` and `0.09` above, TMA shallow-water depth correction via `x = omega * sqrt(depth / g)`, directional spreading `2*cos^2(angle)/pi` at zero spread blend, and short-wave damping `exp(-fade^2 * |k|^2)`), scales complex Gaussian noise by `sqrt(2 * S * |domega/dk| * dk^2 / |k|)`, and pairs each bin with its wrapped conjugate `conj(h0(-k))`.
- **Time evolution & channel packing**: [`TimeDependentSpectrum.compute#L19-L44`](https://github.com/gasgiant/FFT-Ocean/blob/ac3ea95448376eb61265ff7a4c71a5d7d82d6a83/Assets/ComputeShaders/TimeDependentSpectrum.compute#L19-L44) (`CalculateAmplitudes`) evolves each mode at time `t` via `h(k, t) = h0(k)*exp(i*omega*t) + conj(h0(-k))*exp(-i*omega*t)`, ensuring real-valued spatial heights. It derives lateral displacement spectra (`i * h * kx / |k|` and `i * h * kz / |k|`) and spatial derivatives (multiplying by `i * kx` or `i * kz`), packing pairs of real fields `(A, B)` into single complex spectra `A + iB` to halve the number of inverse FFTs.
- **2D Inverse FFT & centered-grid sign permutation**: [`FastFourierTransform.compute#L91-L118`](https://github.com/gasgiant/FFT-Ocean/blob/ac3ea95448376eb61265ff7a4c71a5d7d82d6a83/Assets/ComputeShaders/FastFourierTransform.compute#L91-L118) (`Permute`) executes horizontal then vertical ping-pong butterfly passes, normalizing once by `1 / N^2` and flipping texel signs by `(i + j) % 2` parity to account for the centered frequency origin.
- **Texture merging & Jacobian foam persistence**: [`WavesTexturesMerger.compute#L16-L28`](https://github.com/gasgiant/FFT-Ocean/blob/ac3ea95448376eb61265ff7a4c71a5d7d82d6a83/Assets/ComputeShaders/WavesTexturesMerger.compute#L16-L28) (`jacobian`) scales horizontal displacement by choppiness `lambda`, evaluates surface folding via the determinant `J = (1 + lambda*Dxx)*(1 + lambda*Dzz) - lambda^2*Dxz^2`, and updates a persistent turbulence/foam history channel via `min(J, prev + 0.5 * dt / max(J, 0.5))` alongside merged displacement and normal-derivative textures.

## Integration & Implementation Playbook

Physical units and buffer contracts to preserve when porting to WebGPU/WGSL, Three.js, or native engines:

- **SI units & grid dimensions**: Choose power-of-two `N` (e.g., `256`), physical patch length `L` and water depth `d` in meters, gravity `g` in `m/s^2`, and angular frequencies `omega` in `rad/s`. Remember that increasing `N` at fixed `L` adds higher spatial frequencies rather than enlarging the ocean patch.
- **Buffer ownership**: Persist the Gaussian seed pairs, initial conjugate spectrum, and precomputed wave-vector/dispersion textures across frames. Allocate ping-pong complex scratch buffers for FFT passes plus persistent output textures for displacement, derivatives, and decaying foam history.

Recommended port workflow:

1. **Precompute initial spectrum and finite-depth dispersion**: Implement `omega = sqrt(g * |k| * tanh(|k| * d))` and its derivative `domega/dk = g * (tanh(qd) + qd / cosh^2(qd)) / (2 * omega)` (`q = |k|`). Guard `|k| == 0` strictly before any division, and validate your inverse FFT using a single narrow spectral spike before enabling full JONSWAP wind controls.
2. **Evolve conjugate pairs and pack transforms**: Advance `h(k, t)` each frame, compute horizontal displacement spectra and partial derivatives (`Dx`, `Dz`, `Dxx`, `Dzz`, `Dxz`, height slopes), and pack two real fields per complex buffer (`A + iB`) so four inverse FFTs cover all eight real outputs.
3. **Run row-then-column inverse FFTs with clean barriers**: Precompute twiddle factors, track ping-pong read/write parity across every butterfly stage, synchronize buffers between stages, and verify whether your chosen FFT library already divides by `N^2` or expects unshifted zero-corner frequencies before applying `Permute`.
4. **Merge displacement, normals, and Jacobian foam**: Combine spatial fields into vertex displacement and fragment normal maps using repeat/wrap sampling at patch borders. Compute `J` and update persistent breaking-wave history, clamping extreme slope denominators before mipmap generation so steep crests never produce `NaN` normals.

## Performance Budget, Trade-offs & Verification

- **Compute dispatch budget**: Four packed complex transforms require `8 * log2(N)` full-grid butterfly stages when dispatched independently—`64` stage dispatches at `N = 256` before the texture-merger pass (which can be fused into workgroup shared-memory row/column passes in WebGPU/WGSL to slash barrier overhead).
- **Trade-offs & common pitfalls**:
  - *Cascaded energy double-counting*: When layering multiple patch sizes `L` to eliminate tiling, band-pass filter each cascade's `|k|` bounds cleanly so overlapping wavelengths do not double wave amplitude.
  - *Wave fold-over singularities*: Excessive lateral choppiness `lambda` drives `1 + lambda*Dxx` near zero or negative, causing inverted geometry and exploding slope normals; cap `lambda` and clamp denominators prior to mip filtering.
- **Verification checks**:
  - *Single-mode cosine fixture*: Inject one conjugate pair at horizontal bins `+/-1` from center with equal real amplitude `N^2 / 2` (all other bins zero). Assert the inverse FFT produces a clean unit-amplitude cosine wave across the tile, identical values down every column, zero imaginary residual, seamless periodic wrap, and no alternating checkerboard sign artifact. Set `lambda = 0` and confirm `J == 1` everywhere.
  - *Multi-resolution stability test*: Compare calm-water energy, seam continuity, and crest fold-over behavior at `N = 128` and `N = 256` over the same physical patch length `L`.

## Source & Licensing

- **Repository**: [https://github.com/gasgiant/FFT-Ocean](https://github.com/gasgiant/FFT-Ocean)
- **License**: `MIT` — permissive open-source license allowing direct use and cross-engine shader ports with attribution.
