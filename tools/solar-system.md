---
title: "Solar System (Procedural Planets)"
tagline: "Unity C#/HLSL compute-displaced octahedral sphere planets with multi-LOD topology caching, crater/ridge height kernels, and UV0 biome/ejecta shading."
kind: library
category: worlds-terrain
platforms:
  - unity
  - universal
tags:
  - procedural-planets
  - compute-shaders
  - octahedron-sphere
  - craters
  - hlsl
  - unity
  - lod
license: "MIT"
repo_url: "https://github.com/SebLague/Solar-System"
demo_url: ""
image_url: https://raw.githubusercontent.com/SebLague/Images/master/Atmosphere.png
install_cmd: "git clone https://github.com/SebLague/Solar-System.git"
author:
  github: "SebLague"
  name: "Sebastian Lague (SebLague)"
  url: "https://github.com/SebLague"
agent_prompt: |
  Before integrating or porting procedural planet generation from `SebLague/Solar-System`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key source files:
  - `Assets/Scripts/Celestial/SphereMesh.cs` (`SphereMesh`, `CreateFace`)
  - `Assets/Scripts/Celestial/CelestialBodyGenerator.cs` (`HandleGameModeGeneration`, `HandleEditModeGeneration`, `Dummy`, `GenerateTerrainMesh`, `CreateMesh`, `ReleaseAllBuffers`, `ResolutionSettings`)
  - `Assets/Scripts/Celestial/Shape/MoonShape.cs` (`SetShapeData`, `SetRidgeNoiseSettings`)
  - `Assets/Scripts/Celestial/Shaders/Compute/Height/MoonHeight.compute` (`CSMain`)
  - `Assets/Scripts/Celestial/Shaders/Compute/Shading/MoonShading.compute` (`calcSphereNoise`, `ejectaUV`)

  Then integrate into Unity or port the compute-displaced planet pipeline to WebGPU/WGSL, Three.js, or Rust:
  1. Ask the user before adding dependencies or overwriting existing terrain/planet files.
  2. Cache immutable unit-sphere octahedral topologies by resolution `r` (`n = max(0, r) + 1`, `N = 4n^2 + 2` vertices, `F = 8n^2` triangles) with shared undirected edge vertices and outward winding across both hemispheres.
  3. Evaluate radial multipliers `h` and 4-channel `UV0` shading data `(ejectaAngle, normalizedCraterDist, detail, biome)` on unit-radius sample vectors (using 512-thread compute groups guarded by `id >= N`, or an equivalent CPU loop), build separate collision meshes from unperturbed displaced samples, and guard cross products near crater poles/centers against `NaN`s.
  4. Verify with the `r = 0` fixture (`N = 6, F = 8`, `h = 1`, `p = (1,0,0)`, detail `0.25`, biome at origin radius `2`, ejecta crater at `(0,0,1)` radius `1` -> exact `UV0 = (-pi/2, sqrt(2), 0.25, 0.5)` within `1e-6`), plus `r = 2` manifold checks (`38` vertices, `72` triangles, 2 incident faces per edge) and `r = 11` (`N = 577`) out-of-bounds thread-guard tests.
verify_note: "Reviewed SebLague/Solar-System SphereMesh, CelestialBodyGenerator, MoonShape, and MoonHeight/MoonShading compute shaders at commit 0c60882."
capabilities:
  - procedural-terrain
  - worlds-terrain
  - weather-precipitation
  - wind-simulation
  - hydraulic-erosion
  - foliage-vegetation
  - character-realism
  - skeletal-rigging
search_terms:
  - open world terrain
  - procedural environments
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - realistic vegetation
  - procedural foliage
  - realistic characters
  - 3D avatars
technology:
  - Unity
  - WGSL
  - HLSL
threejs_integration: reference
related:
  - fantasy-map-generator
  - mapgen4
  - scatter
  - ecctrl
---

> Open-source project by **[SebLague](https://github.com/SebLague)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building whole procedural moons and planets without polar pinching or visible seam cracks requires a clean sphere subdivision scheme paired with GPU-accelerated terrain evaluation. **Solar System** (by Sebastian Lague) provides an approachable, high-craft Unity C#/HLSL pipeline that subdivides a shared octahedron into an exact `4n^2 + 2`-vertex unit sphere, caches base topologies across LOD tiers, dispatches compute shaders to compute cratered/ridged radial displacements and 4-channel surface shading attributes, and generates decoupled render and physics collider meshes.

For Directed Games creators developing orbital sandboxes, stylized planetary dioramas, or space exploration games in Unity, Three.js, or WebGPU/WGSL, this repository serves as a clear blueprint for separating immutable sphere topology from pluggable GPU height and biome/ejecta shading kernels.

## Technical Architecture & Key Source Files

The pipeline decouples sphere triangulation, GPU height displacement, and surface shading attribute synthesis across modular C# drivers and 512-thread HLSL compute shaders.

- **Shared-edge octahedral sphere builder**: [`SphereMesh.cs#L17-L124`](https://github.com/SebLague/Solar-System/blob/0c60882be69b8e96d6660c28405b9d19caee76d5/Assets/Scripts/Celestial/SphereMesh.cs#L17-L124) (`SphereMesh`, `CreateFace`) starts from the six signed axis directions (`+/-X`, `+/-Y`, `+/-Z`) and splits all 12 octahedron edges into `n = max(0, r) + 1` equal spherical-interpolation (`slerp`) segments, reusing shared boundary vertex indices across adjacent faces. Each triangular face interpolates interior rows via `slerp` and reverses lower-hemisphere triangle winding relative to the upper hemisphere, yielding a watertight manifold with `N = 4n^2 + 2` vertices and `F = 8n^2` triangles.
- **LOD orchestration & mesh/buffer lifecycle**: [`CelestialBodyGenerator.cs#L66-L455`](https://github.com/SebLague/Solar-System/blob/0c60882be69b8e96d6660c28405b9d19caee76d5/Assets/Scripts/Celestial/CelestialBodyGenerator.cs#L66-L455) (`HandleGameModeGeneration`, `HandleEditModeGeneration`, `Dummy`, `GenerateTerrainMesh`, `CreateMesh`, `ReleaseAllBuffers`, `ResolutionSettings`) caches immutable unit-sphere topologies per resolution (`300 / 100 / 50` render LOD defaults and `100` collision default, capped at `500`), runs GPU height and optional sample-perturbation dispatches, reduces height min/max extrema for the planet's instanced material, rebuilds smooth normals and unnormalized tangents `(-n.z, 0, n.x, 1)`, constructs collision meshes from unperturbed displaced vertices, and disposes transient structured buffers cleanly.
- **Crater & ridged noise height kernel**: [`MoonShape.cs#L13-L95`](https://github.com/SebLague/Solar-System/blob/0c60882be69b8e96d6660c28405b9d19caee76d5/Assets/Scripts/Celestial/Shape/MoonShape.cs#L13-L95) (`SetShapeData`, `SetRidgeNoiseSettings`) seeds PRNG crater counts/radii and fractal noise parameters, feeding [`MoonHeight.compute#L1-L36`](https://github.com/SebLague/Solar-System/blob/0c60882be69b8e96d6660c28405b9d19caee76d5/Assets/Scripts/Celestial/Shaders/Compute/Height/MoonHeight.compute#L1-L36) (`CSMain`), which launches 512-thread groups to evaluate `h = 1 + craterDepth(p) + 0.01 * (simpleShape(p) + smoothedRidge1(p) + smoothedRidge2(p))` per unit direction `p`.
- **Biome warp & directional crater ejecta shading**: [`MoonShading.compute#L1-L87`](https://github.com/SebLague/Solar-System/blob/0c60882be69b8e96d6660c28405b9d19caee76d5/Assets/Scripts/Celestial/Shaders/Compute/Shading/MoonShading.compute#L1-L87) (`calcSphereNoise`, `ejectaUV`) computes a 3-axis biome domain warp (sampling `p`, `p + 100`, `p - 100`), takes the minimum normalized distance `|p + 0.1*warp - center| / radius` over biome centers, evaluates warped detail noise, locates the closest crater with normalized distance `< 999`, computes angular orientation around that crater (`acos(a . b) * sign(c . (b x a))` where `a = normalize(c x Y)` and `b = normalize(p x c)`), and packs `(angle, normalizedCraterDist, detail, biome)` into `UV0`.

## Integration & Implementation Playbook

Key contracts to uphold when porting this generator to WebGPU/WGSL, Three.js, or custom native engines:

- **Aligned body-local arrays**: Maintain zero-based indices with parallel arrays for unit `float3` sample directions, `float` radial multipliers `h` (unitless multipliers applied before body scale, not world heights), displaced `float3` positions, and `float4` `UV0` shading and tangent attributes. Never mutate cached base unit-sphere arrays—always copy or displace into a per-planet buffer.
- **Consistent shading sample space**: Generate `UV0` shading from the *undisplaced* unit sample directions (note that upstream's edit-mode shading-only refresh accidentally feeds displaced preview positions instead, which can shift UVs between fresh and refreshed passes—keep both paths on unit directions in your port).
- **Pole & empty-biome hardening**: In `ejectaUV`, fall back to an alternate reference axis whenever `c` aligns with `+/-Y`, return angle `0` when `p` aligns with `c`, clamp the `acos` argument to `[-1, 1]`, and substitute a finite sentinel when the biome list is empty (instead of `+infinity`).

Porting steps:

1. **Build and cache the octahedral unit sphere**: Construct the poles and equator (`-X, -Z, +X, +Z`), cache each undirected edge's `slerp` vertices once (reversing traversal when needed), fill all 8 faces with outward triangle winding, and select 16-bit vs. 32-bit index buffers safely (`32768`+ vertices require 32-bit indices).
2. **Dispatch height evaluation (GPU or CPU fallback)**: Upload unit directions to a storage buffer and dispatch `ceil(N / 512)` workgroups of `512` threads (guarding `id >= N`), or run an identical CPU loop for headless/WebGL fallbacks.
3. **Apply optional vertex perturbation & radial scaling**: If vertex jitter/perturbation is enabled, scale perturbation strength by `perturbStrength * 0.5 * firstEdgeLength` before displacing along `p * h`, and reduce `min(h)` / `max(h)` across all vertices for material uniforms.
4. **Compute normals, shading `UV0` & separate physics mesh**: Recalculate smooth render normals from displaced triangles, run the shading kernel on the undisplaced sample directions, and cook the physics collider separately from unperturbed `baseSample * h` vertices before releasing transient GPU buffers.

## Performance Budget, Trade-offs & Verification

- **Memory & compute scaling**: With 32-bit indices and tightly packed float attributes (`pos + norm + uv4 + tan4`), a render mesh consumes `56*N + 12*F` bytes before staging buffers. At default LOD0 `r = 300` (`n = 301`), that equals `362,406` vertices, `724,808` triangles, and **~29.0 MB** per planet mesh. The shading pass evaluates `N * (B + E)` distances across `B` biome centers and `E` ejecta craters; keep `B` and `E` compact or bin craters spatially on the sphere if targeting high resolutions on mobile WebGPU. Profile topology cache build, compute dispatch, GPU-to-CPU readback stalls, normal recomputation, and collider cooking separately.
- **Common pitfalls**:
  - *Visible edge cracks*: Caused by duplicating octahedron edge vertices instead of reusing shared edge arrays in reverse order on adjacent faces.
  - *Inverted hemisphere lighting*: Happens when the lower four octahedron faces reuse upper-hemisphere triangle winding.
  - *Crater pole NaNs*: Zero-length cross products (`c x Y` or `p x c`) or floating-point drift past `+/-1` inside `acos` produce black/NaN pixels in fragment shaders unless guarded.
- **Verification checks**:
  - *Exact `r = 0` shading & height fixture*: Run with `r = 0` (`N = 6, F = 8`), no perturbation, `craterDepth = -0.02`, `simpleShape = 3`, `ridge1 = 1`, `ridge2 = -2` -> every `h = 1 - 0.02 + 0.01*2 = 1`, `min = max = 1`. With zero warps, constant `detail = 0.25`, one biome at origin (`radius = 2`), and one ejecta crater at `(0, 0, 1)` (`radius = 1`), assert vertex `p = (1, 0, 0)` stays unchanged and yields `UV0 = (-pi/2, sqrt(2), 0.25, 0.5)` within `1e-6`.
  - *Topology & dispatch guard checks*: At `r = 2`, assert `38` vertices, `72` triangles, strictly outward face normals, and exactly `2` incident faces per undirected edge; verify `r = -1` clamps identically to `r = 0`. At `r = 11` (`N = 577`, requiring two 512-thread groups), confirm all `577` slots write cleanly while sentinel padding beyond `577` stays untouched. With zero ejecta craters, verify `UV0.xy == (1, 1)`.

## Source & Licensing

- **Repository**: [https://github.com/SebLague/Solar-System](https://github.com/SebLague/Solar-System)
- **License**: `MIT` — permissive open-source license allowing Unity use or cross-engine WebGPU/Three.js porting with attribution.
