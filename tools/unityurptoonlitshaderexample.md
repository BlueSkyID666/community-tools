---
title: UnityURPToonLitShaderExample
tagline: Reference cel-shading and distance-compensated inverted-hull outline shader with depth-bias masking for stylized games.
kind: library
category: shaders-vfx
platforms:
  - unity
tags:
  - toon-shader
  - cel-shading
  - inverted-hull
  - outlines
  - hlsl
  - stylized-rendering
  - urp
license: MIT
repo_url: https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample
demo_url: ""
image_url: https://i.imgur.com/lfu2wZdh.jpg
install_cmd: git clone https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample.git
author:
  github: ColinLeung-NiloCat
  name: ColinLeung-NiloCat
  url: https://github.com/ColinLeung-NiloCat
agent_prompt: |
  Read the README and MIT license in ColinLeung-NiloCat/UnityURPToonLitShaderExample before porting or integrating any shader code.
  Inspect the lighting and outline architecture in `SimpleURPToonLitOutlineExample_LightingEquation.hlsl` (`ShadeSingleLight`, `CompositeAllLightResults`), `NiloOutlineUtil.hlsl` (`GetOutlineCameraFovAndDistanceFixMultiplier`), `NiloZOffset.hlsl` (`NiloGetNewClipPosWithZOffset`), `SimpleURPToonLitOutlineExample_Shared.hlsl` (`TransformPositionWSToOutlinePositionWS`, `InitializeSurfaceData`, `ShadeFinalColor`), and `SimpleURPToonLitOutlineExample.shader` (`ForwardLit`, `ToonShaderIsOutline`).
  Port the smoothstepped cel-band lighting model and the two-pass front-culled inverted-hull outline (including FOV/distance scaling, raw-UV mip-0 depth-bias mask, and clip-Z projection bias) to the user's renderer (e.g., Three.js ShaderMaterial / TSL, WebGPU WGSL, or Unity URP).
  Ask before modifying existing material pipelines or introducing extra render passes.
  Verify with numerical float32 tests on the cel band (softness boundaries and zero-softness hard step), perspective FOV/distance clamp ratios at view depths 0.5, 1, and 2, mask-driven depth bias preserving clip X/Y/W, and a visual render test of a smooth sphere partially occluded by a foreground blocker.
verify_note: Reviewed ColinLeung-NiloCat/UnityURPToonLitShaderExample HLSL lighting, outline extrusion, and Z-offset shader files.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - reflections
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - real-time shaders
  - visual effects
  - cinematic lighting
  - post-processing
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - toon shader
  - cel shading
technology:
  - Unity
  - TSL
  - WGSL
  - GLSL
  - HLSL
threejs_integration: reference
related:
  - slang
  - charactergen
  - kajiya
  - xegtao
---

> Open-source project by **[ColinLeung-NiloCat](https://github.com/ColinLeung-NiloCat)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Achieving crisp anime and comic-book aesthetics in real-time 3D takes more than a posterized ramp texture: character faces need softer shadow transitions, shadows need warm/tinted falloff instead of muddy gray, and outlines must stay clean without poking through bangs, noses, or overlapping limbs. **UnityURPToonLitShaderExample** is a compact, production-proven HLSL reference for stylized cel lighting paired with a lit inverted-hull outline pass.

For artists and engineers building stylized characters or environments in **Directed Lighting**, Three.js, WebGPU, or Unity URP, the repository cleanly isolates every math equation—from smoothstep diffuse banding and spherical-harmonic indirect floors to FOV-aware normal extrusion and clip-space Z-offset masking—making it straightforward to port to WGSL, GLSL, or Three.js TSL.

## Technical Architecture & Key Source Files

The technique renders the same indexed mesh in two passes sharing a depth buffer: a double-sided opaque base pass followed by a front-face-culled extruded shell that inherits the full surface lighting rather than drawing a flat unlit stroke.

- **Cel-Banded Direct & Indirect Lighting:** [`ShadeSingleLight`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample_LightingEquation.hlsl#L10-L58) and [`CompositeAllLightResults`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample_LightingEquation.hlsl#L61-L74) compute $d = \hat{N} \cdot \hat{L}$, map $t = \operatorname{clamp}((d - m + s)/(2s), 0, 1)$ through cubic smoothstep $t^2(3 - 2t)$, apply occlusion (with a `[0.5, 1.0]` face remap when face mode is enabled), modulate by receive-shadow strength, and lerp between a configurable shadow tint and white. Additional lights contribute at `0.25×` weight with attenuation capped at `4`, and indirect light uses the componentwise maximum of zero-direction spherical harmonics and a material ambient floor before combining with albedo and optional emission.
- **FOV & Distance-Compensated Hull Extrusion:** [`GetOutlineCameraFovAndDistanceFixMultiplier`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/NiloOutlineUtil.hlsl#L9-L51) and [`TransformPositionWSToOutlinePositionWS`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitOutlineExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample_Shared.hlsl#L151-L202) displace vertices along world normals prior to projection by $\text{width} \times 5 \times 10^{-5} \times K$, where $K$ scales with clamped view depth (`[0, 1]`) and vertical FOV in degrees (or orthographic size, halved in stereo VR). Clamping at 1 view unit prevents distant silhouettes from ballooning while keeping close-ups clean.
- **Mask-Driven Clip-Space Depth Bias:** [`NiloGetNewClipPosWithZOffset`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/NiloZOffset.hlsl#L14-L35) and [`outlineZOffsetMask`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample_Shared.hlsl#L204-L218) sample a vertex-stage mip-0 mask at raw UV, invert and remap it, add a small face-material constant (`0.03`), and push the hull's clip-space `Z` deeper along a virtual view-space depth without perturbing `X`, `Y`, or `W`. This cleanly hides inner-face outlines around eyes and noses.
- **Pass Structure & Surface Setup:** [`InitializeSurfaceData`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample_Shared.hlsl#L242-L301), [`shadowTestPosWS`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample_Shared.hlsl#L339-L383), [`ShadeFinalColor`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample_Shared.hlsl#L385-L429), [`_OutlineWidth`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample.shader#L179-L233), [`ForwardLit`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample.shader#L279-L306), [`ToonShaderApplyShadowBiasFix`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample.shader#L447-L505), [`ToonShaderIsOutline`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample.shader#L520-L564), and [`DepthNormalsFragment`](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/fbe276e0df1d1f9379e13581c20b6a080a1a6977/SimpleURPToonLitOutlineExample.shader#L574-L624) show how the shader handles shadow-lookup offsets, hull tinting, fog, and auxiliary depth/shadow passes.

## Integration & Implementation Playbook

1. **Configure Dual Passes on One Mesh:** Render the opaque base geometry first with culling disabled, depth writes enabled, and nearer-or-equal depth testing. Skip the second pass entirely if outline width is zero; otherwise draw the same mesh with front-face culling enabled into the shared color and depth attachments.
2. **Preserve Normal & Projection Contracts:** Transform normals via the inverse-transpose model matrix and normalize them. Keep hull lighting on the displaced world position with the *original* world normal. Before porting `NiloGetNewClipPosWithZOffset`, verify your engine's clip-space depth range (`[0, 1]` vs `[-1, 1]`, reverse-Z vs standard-Z) and handedness (`W = -viewZ` vs `+viewZ`), falling back to original clip Z if the virtual perspective depth becomes invalid.
3. **Seed Sensible Defaults:** Start with midpoint `-0.5`, softness `0.05`, shadow receive strength `0.65`, warm shadow tint `(1.0, 0.825, 0.78)`, indirect floor `0.1`, outline width `1.0`, outline tint `0.5`, and depth bias `0.0001`. For zero softness or degenerate remap bounds, switch to an inclusive hard step.
4. **Shade the Hull Consistently:** Evaluate the exact same cel-lighting equation on surviving back-face rim fragments, multiply the lit color by the outline tint RGB, and apply scene fog afterward so outlines recede naturally into atmosphere.
5. **Audit Auxiliary Passes:** Remember that the reference depth-only pass expands outlines while the depth-normals and shadow-caster passes do not—account for this if screen-space AO, depth-of-field, or post-process outlines consume those buffers.

## Performance Budget, Trade-offs & Verification

- **Runtime Cost:** The hull requires no extra mesh asset and no fullscreen post-processing render target, but doubles draw submission and vertex throughput for outlined characters. For a 20,000-vertex mesh shading 30,000 rim pixels under one main plus two additional lights, budget 20,000 extra mip-0 vertex texture reads and 90,000 cel-band evaluations beyond the base draw.
- **Common Pitfalls:**
  - *Split-normal cracks:* Hard-edged meshes extrude coincident vertices along different normals, leaving gaps at sharp corners; smooth or pre-bake welded outline normals into a secondary vertex attribute or vertex color channel.
  - *Inverted/missing rims:* Mirrored negative-scale transforms or mismatched winding flip front/back culling.
  - *Depth-bias artifacts:* Incorrect projection signs pull hidden back-faces in front of the base mesh instead of pushing them behind it.
- **Verification Checklist:**
  - Verify float32 cel-band values at `d = -0.55`, `-0.5`, and `-0.45` yield `0.0`, `0.5`, and `1.0` within `1e-5` (and confirm default albedo `0.5` under unit white light produces base RGB `(0.5, 0.45625, 0.445)` and hull RGB `(0.25, 0.228125, 0.2225)`).
  - Verify perspective extrusion scales in `0.5 : 1 : 1` ratio at view depths `0.5`, `1.0`, and `2.0` under fixed FOV.
  - Toggle the Z-offset mask between black and white (face flag off) and confirm clip `Z` changes while `X`, `Y`, and `W` remain bit-identical.
  - Render a smooth closed sphere partially behind an opaque occluder: confirm a crisp rim around the visible silhouette, zero hull bleed on the sphere's interior, and zero outline bleeding over the foreground blocker.

## Source & Licensing

- **Repository:** [https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample)
- **License:** MIT
