---
title: Voxel Cone Tracing
tagline: Open-source GLSL & C++ real-time global illumination engine using dominant-axis voxelization, 3D mipmaps, and 9-cone diffuse/glossy tracing.
kind: library
category: rendering-lighting
platforms:
  - cpp
tags:
  - global-illumination
  - voxel-cone-tracing
  - glsl
  - rendering
  - lighting
  - 3d-textures
  - graphics
license: MIT
repo_url: https://github.com/Friduric/voxel-cone-tracing
demo_url: ""
image_url: https://raw.githubusercontent.com/Friduric/voxel-cone-tracing/master/Assets/Screenshots/vct2s.png
install_cmd: git clone https://github.com/Friduric/voxel-cone-tracing.git
author:
  github: Friduric
  name: Fredrik Prantare (Friduric)
  url: https://github.com/Friduric
agent_prompt: |
  Study `Friduric/voxel-cone-tracing` before modifying the user's project.
  1. Read the repository README and verify the MIT license terms.
  2. Inspect the voxelization and cone-tracing shaders plus host scheduling:
     - `Shaders/Voxelization/voxelization.geom` (`worldPositionFrag`)
     - `Shaders/Voxelization/voxelization.frag` (`attenuate`, `imageStore`)
     - `Source/Graphic/Graphics.cpp` (`voxelizeNow`, `regenerateMipmapQueued`, `voxelTexture`)
     - `Shaders/Voxel Cone Tracing/voxel_cone_tracing.frag` (`VOXEL_SIZE`, `orthogonal`, `textureLod`, `indirectDiffuseLight`, `GAMMA_CORRECTION`)
  3. Ask the user whether they want to port this 3D-mipmapped voxel GI pipeline into WebGPU/Three.js (replacing the geometry shader with a compute or multi-view voxelizer) or native OpenGL/Vulkan, and confirm before editing files or adding packages.
  4. Preserve key coordinate and storage contracts: cubic `(-1, 1)^3` world volume mapped via `(p + 1) / 2` onto a `128^3` RGBA8 3D texture (`h = 1/64`), premultiplied linear RGB with `(1 - transparency)^4` alpha, strict dominant-axis projection tie rules, distinct 9-cone diffuse vs. 1-cone glossy accumulators, and explicit mip barriers before shading.
  5. Verify with deterministic checks: assert `(1, 1, 63)/64` writes `(1, 0, 0, 1)` to voxel `(65, 65, 127)`, confirm box-downsampling one red child with seven empty children yields `(1/8, 0, 0, 1/8)`, check boundary rejection at `±1`, and verify glossy tracing from `(1, 1, 47)/64` along `+Z` returns linear RGB `(1/256, 0, 0)` on the reference trilinear sampler.
verify_note: Reviewed Friduric/voxel-cone-tracing GLSL voxelization, cone-tracing shaders, and C++ Graphics.cpp scheduling.
capabilities:
  - global-illumination
  - reflections
  - ambient-occlusion
search_terms:
  - VXGI voxel cone tracing
  - real-time diffuse GI
  - specular reflections
technology:
  - C++
  - GLSL
  - OpenGL
threejs_integration: reference
related:
  - rtxgi
  - directed-lighting
  - gmshaders-radiance-cascades
---

> Open-source project by **[Friduric](https://github.com/Friduric)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Dynamic bounce lighting and glossy reflections without ray-tracing hardware remain one of the hardest visual upgrades for indie 3D scenes—especially when lights, doors, or architectural walls move at runtime. Prebaked lightmaps break the moment geometry shifts, while screen-space reflections miss anything off-screen.

**Voxel Cone Tracing** by Fredrik Prantare provides a compact, readable reference implementation of **Crassin-style mipmapped voxel global illumination** in OpenGL/GLSL and C++. Scenes are rasterized into a `128³` 3D radiance grid, downsampled into an 8-level 3D mip pyramid, and queried in a single forward pass using nine diffuse cones and one reflected glossy cone. For Directed Games builders working on **Directed Lighting** prototypes or WebGPU compute-voxelized interiors, this repo lays out every projection rule, step formula, and shading weight cleanly in one place.

## Technical Architecture & Key Source Files

The pipeline splits into three clean stages—voxel injection, 3D mip reduction, and cone gathering:

- **Dominant-axis projection** ([`worldPositionFrag` in `voxelization.geom`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxelization/voxelization.geom#L17-L33)): Computes the absolute cross product of two triangle edges and projects onto `XY` if `|Z|` strictly dominates, `YZ` if `|X|` strictly dominates, and `XZ` otherwise (note that an exact `X == Z` tie falls through to `XZ`), while forwarding the original 3D world position and normal to the fragment stage.
- **Direct lighting & premultiplied voxel injection** ([`attenuate`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxelization/voxelization.frag#L7-L17), [`imageStore` in `voxelization.frag`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxelization/voxelization.frag#L33-L71)): Discards fragments with any coordinate `|coord| >= 1`, evaluates attenuated Lambertian/specular light (`1 / (1 + (1.1r)²)`) plus clamped diffuse emission, and writes premultiplied linear RGB alongside occupancy-style alpha `(1 - transparency)^4` into level 0.
- **Rebuild cadence & mipmap management** ([`voxelizeNow`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Source/Graphic/Graphics.cpp#L38-L56), [`regenerateMipmapQueued`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Source/Graphic/Graphics.cpp#L139-L182), [`voxelTexture` in `Graphics.cpp`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Source/Graphic/Graphics.cpp#L264-L272)): Clears level 0 to zero, runs voxelization either on demand or every *N* frames, and queues 3D mip regeneration so wide cones approximate large spatial neighborhoods in one trilinear fetch.
- **9-cone diffuse & 1-cone glossy gathering** ([`VOXEL_SIZE`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxel%20Cone%20Tracing/voxel_cone_tracing.frag#L23-L43), [`orthogonal`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxel%20Cone%20Tracing/voxel_cone_tracing.frag#L76-L100), [`textureLod`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxel%20Cone%20Tracing/voxel_cone_tracing.frag#L128-L180), [`indirectDiffuseLight`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxel%20Cone%20Tracing/voxel_cone_tracing.frag#L185-L243), [`GAMMA_CORRECTION` in `voxel_cone_tracing.frag`](https://github.com/Friduric/voxel-cone-tracing/blob/746fa6cd1f8c2703ad12937128cc65b1798ec4bd/Shaders/Voxel%20Cone%20Tracing/voxel_cone_tracing.frag#L317-L343)): Constructs an orthonormal tangent basis `(t, b)` around the surface normal, marches 9 hemisphere cones (normal plus 4 cardinal and 4 diagonal tilts) and 1 specular reflection cone with progressively wider LODs capped at `5.4`, then blends linear indirect light before display gamma (`1 / 2.2`).

## Integration & Implementation Playbook

1. **Normalize scene coordinates into the `(-1, 1)³` voxel cube:** Allocate a `128³` RGBA8 3D texture with mip levels down to `1³` (`8` levels total). Map world positions `p` into `[0, 1]` via `u = (p + 1) / 2` and integer write coordinates `floor(128 * u)`. Keep the step pitch `h = 2 / N = 1/64` locked to resolution `N = 128`.
2. **Rasterize without depth test or culling (or voxelize in compute for WebGPU):** Because WebGPU has no geometry shaders, port the injection stage either as a compute triangle voxelizer or a vertex-pulled dominant-axis raster pass with depth test, face culling, and blending disabled. Explicitly zero-clear level 0 before every rebuild and emit premultiplied linear RGBA.
3. **Synchronize and downsample all 3D mips before shading:** Insert an explicit storage-to-sampled barrier after injection, then reduce each `2×2×2` block by componentwise averaging into RGBA8 with trilinear + mip-linear clamp-to-edge sampling. Return zero indirect light before the first complete pyramid is published.
4. **Preserve the separate diffuse and glossy accumulation laws:**
   - *Diffuse:* Trace 9 cones from `p + n*(1 + 4*0.707106)*h - 0.01*q` starting at `d = 0.1953125` until `d >= 1.414213` or `acc.a >= 1`, using `L = log2(1 + 0.325 * d / h)`, `w = (L + 1)^2`, adding `0.075 * w * V * (1 - V.a)^2`, and advancing by `2 * h * w`. Raise `(2 * acc.rgb)^1.5` per cone and scale the sum by `0.52 * diffuseReflectivity * (diffuseColor + 0.001)`.
   - *Glossy:* Reflect view direction about `n`, start at `p + 8*h*n` with `d = 8*h`, compute `L = 0.1 * s * log2(1 + d / h)` for diffusion `s`, accumulate `0.25 * (1 + s) * V.rgb * V.a * (1 - acc.a)` into RGB and `0.25 * V.a * (1 - acc.a)` into alpha, and step by `h * (1 + 0.125 * L)`.
5. **Composite in linear space:** Add direct, indirect diffuse, and indirect glossy radiance linearly before tonemapping/gamma; keep shadow cones and refraction gated off until the base diffuse/glossy GI matches reference tests.

## Performance Budget, Trade-offs & Verification

- **Memory & lookup budget:** At `N = 128`, the 8-level RGBA8 3D texture occupies **~9.59 MiB** before alignment padding. A full `2×2×2` mip rebuild reads ~2.40M child voxels and writes ~300k parents. Worst-case step bounds are ≤40 texture fetches per diffuse cone and ≤214 for the glossy cone before alpha saturation exits early.
- **Common pitfalls:** Thin walls vanishing under non-conservative rasterization; flickering voxel colors when multiple overlapping triangles race on `imageStore` (consider atomic averaging in WebGPU/GLSL); stale wide reflections if mip barriers are missing; and edge streaking on diffuse cones that wander past `(-1, 1)³` under clamp-to-edge addressing.
- **Verification checks:**
  - *Injection & tie rule:* Reject any fragment with `|x|, |y|, or |z| >= 1`; verify a triangle with vertices `(0,0,0), (0,0.5,0), (-0.5,0,0.5)` picks `XZ` on the `X == Z` tie.
  - *Mip reduction:* Downsample one opaque red child `(1, 0, 0, 1)` and seven zero children and confirm the parent averages to `(1/8, 0, 0, 1/8)` before UNORM rounding.
  - *Single-voxel glossy fixture:* Inject one opaque emissive red voxel at `(1, 1, 63)/64` → integer cell `(65, 65, 127)`. Shade `p = (1, 1, 47)/64` with normal and reflection `+Z`, diffusion `0`, white specular reflectivity `1`, and no gamma: confirm exactly one LOD-0 lookup yielding `V = (1/8, 0, 0, 1/8)` on the trilinear boundary, alpha `1/32`, and linear RGB `(1/256, 0, 0)` within `1e-6`, followed by immediate out-of-cube exit.

## Source & Licensing

- **Repository:** [Friduric/voxel-cone-tracing](https://github.com/Friduric/voxel-cone-tracing)
- **License:** MIT — permissive for studying, porting, and shipping in commercial or open-source renderers.
