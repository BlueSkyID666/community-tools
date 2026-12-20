---
title: Crest Ocean System
tagline: Open-source ocean rendering framework demonstrating depth-aware screen-space water refraction that eliminates shoreline halos.
kind: library
category: worlds-terrain
platforms:
  - unity
tags:
  - ocean-rendering
  - water-shader
  - refraction
  - depth-buffer
  - hlsl
  - wgsl
  - caustics
license: MIT
repo_url: https://github.com/wave-harmonic/crest
demo_url: ""
image_url: https://raw.githubusercontent.com/wave-harmonic/crest/master/img/Header.jpg
install_cmd: git clone https://github.com/wave-harmonic/crest.git
author:
  github: wave-harmonic
  name: Wave Harmonic (Crest)
  url: https://github.com/wave-harmonic
agent_prompt: |
  Integrate or port wave-harmonic/crest's depth-aware water refraction and paired optical-thickness attenuation into this Three.js/WebGPU or Unity water shader.
  1. Read the upstream README and MIT LICENSE at https://github.com/wave-harmonic/crest first.
  2. Inspect `crest/Assets/Crest/Crest/Shaders/OceanEmission.hlsl` (`refractOffset` L191-L211 and `depthFogDistance` L212-L251) to study the shallow-fade offset scaling, foreground depth rejection, and synchronized color+depth revert.
  3. Ask before adding dependencies or overwriting files; confirm whether the target renderer uses standard (`0..1`) or reversed-Z depth, and whether MSAA depth resolve is active on the opaque prepass.
  4. Preserve separate opaque color and depth UV transforms, reject refracted samples that hit foreground objects in front of the water surface (reverting *both* color UV and depth together so optical fog thickness stays consistent), keep underwater rendering on an explicit branch, and apply caustics strictly to submerged geometry.
  5. Verify with an analytic fixture: surface eye depth `4`, background eye depth `5`, refraction strength `0.2`, horizontal normal `0.5` must yield offset `0.01`; if the displaced probe hits foreground depth `3`, the shader must revert to unperturbed color UV and optical thickness `1.0`. Orbit a half-submerged rock at multiple distances (including MSAA and reversed-Z) to confirm zero silhouette bleed or dark halos.
verify_note: Reviewed wave-harmonic/crest depth-aware refraction offset scaling and foreground rejection in OceanEmission.hlsl.
capabilities:
  - procedural-terrain
  - worlds-terrain
  - ocean-water
  - fluid-simulation
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - open world terrain
  - procedural environments
  - realistic water
  - ocean waves
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - ocean rendering
  - water shader
technology:
  - Unity
  - TSL
  - WGSL
  - GLSL
  - HLSL
threejs_integration: reference
related:
  - fluid-sim
  - markovjunior
  - sylves
  - webgpu-ocean
---

> Open-source project by **[wave-harmonic](https://github.com/wave-harmonic)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Screen-space water refraction looks gorgeous until a boat hull, dock piling, or half-submerged boulder pokes above the waterline—at which point naive UV perturbation pulls pixels from the dry rock *above* the water into the refracted seabed, creating ugly glowing halos or ghostly doubled silhouettes. **Crest Ocean System** fixes this cleanly in its water emission shader using **depth-aware refraction**: it fades distortion smoothly toward zero at shallow edges, probes the scene depth buffer at the displaced UV *before* sampling color, and whenever a probe hits an object closer than the water surface, reverts **both** the color lookup and depth sample in lockstep.

For **Directed Ocean** scenes and any Three.js/WebGPU coastal, river, or pool shader that blends translucent water over an opaque color/depth prepass, Crest's 60-line HLSL routine ports effortlessly to TSL/WGSL/GLSL and immediately elevates shoreline realism.

## Technical Architecture & Key Source Files

The refraction and underwater absorption logic lives cleanly inside Crest's ocean emission shader:

- **Shallow-attenuated refraction offset & foreground rejection:** [`refractOffset`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanEmission.hlsl#L191-L211) computes above-water screen-space UV perturbation by scaling horizontal perturbed normal components by `refractionStrength` and by $\min(1, 0.5 \cdot (z_{\text{bg}} - z_{\text{surf}})) / z_{\text{bg}}$. Scaling by the depth gap dampens jitter near shallow shorelines, while dividing by background eye depth maintains physical perspective attenuation at distance. Before fetching distorted opaque color, the shader probes scene depth at the offset UV. If the probed geometry lies in front of the water surface (larger raw depth in reversed-Z, or smaller positive linear eye depth in standard conventions), the sample is rejected and *both* the color coordinate and depth revert to the unperturbed water pixel.
- **Synchronized optical thickness, absorption & caustics:** [`depthFogDistance`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanEmission.hlsl#L212-L251) derives non-negative water thickness strictly from the *accepted* background depth minus water-surface eye depth, driving Beer-Lambert RGB absorption (`exp(-absorption * thickness)` + in-scattered water color) and reconstructing the submerged seabed world position from that same accepted UV so caustics never project onto dry foreground rocks.

## Integration & Implementation Playbook

1. **Capture opaque color and depth before the transparent water pass:** Render all opaque world geometry (terrain, rocks, hulls, pilings) into a color buffer and matching depth texture, then bind both to your water material with independent color/depth UV scale transforms when dynamic resolution or viewport scaling is active.
2. **Keep depth comparison convention-agnostic:** Convert hardware depth to positive linear eye-space distance (matching your absorption units) before comparing `probedEyeDepth < surfaceEyeDepth`, guarding denominators near zero and rejecting displaced UVs that fall outside `[0, 1]` viewport bounds.
3. **Revert color and depth together on rejection:** Never keep a rejected displaced depth with an unperturbed color (or vice versa). Treat `(finalUV, finalBgEyeDepth)` as an atomic pair chosen once after the depth probe, and feed that single pair into color fetch, optical thickness, Beer-Lambert attenuation, and seabed caustic projection.
4. **Branch explicitly for underwater cameras:** Bypass above-water shallow offset scaling when the camera is submerged (rendering the underside of the water surface with Snell's window and underwater distance fog instead).
5. **Resolve MSAA depth consistently:** If your opaque prepass uses MSAA, ensure both the base and displaced depth fetches resolve consistently at the chosen pixel so antialiased rock silhouettes do not fringe.

## Performance Budget, Trade-offs & Verification

- **Fragment cost:** Per covered water pixel, depth-aware refraction adds just one base depth read, one displaced depth probe, one final opaque color fetch, and a handful of scalar ALU ops—reusing the existing opaque prepass texture without extra geometry passes. Reducing refraction strength alone can *never* eliminate silhouette bleeding when wave normals tilt across an adjacent rock edge; the single extra depth probe is what guarantees clean edges.
- **Common pitfalls:** Keeping a rejected depth value while reverting color produces dark outline rings around shoreline props because optical thickness mismatches the sampled pixel. Clamping offscreen refracted UVs to viewport edges smears rocks near the sides of the screen—fade offset strength toward viewport borders or revert offscreen probes.
- **Verification checks:**
  - *Analytic offset & rejection fixture:* With water surface eye depth `4`, background eye depth `5`, `refractionStrength = 0.2`, and horizontal normal `0.5`, verify the screen offset along that axis is `0.2 * 0.5 * min(1, 0.5 * (5 - 4)) / 5 = 0.01`. When the displaced probe returns foreground depth `3`, assert the shader reverts to the unperturbed color UV and optical thickness `1.0`.
  - *Visual shoreline stress test:* Orbit a half-submerged boulder at near, mid, and far distances under both standard depth and reversed-Z (plus MSAA if enabled); confirm zero rock-color bleeding into surrounding water, no dark silhouette halos, and smooth seabed motion beneath the waves.

## Source & Licensing

- **Repository:** [wave-harmonic/crest](https://github.com/wave-harmonic/crest)
- **License:** MIT — permissive for commercial and indie games, both in Unity and as a shader blueprint for WebGPU/Three.js ocean rendering.
