---
title: Playdead Temporal (TAA)
tagline: Playdead's reference temporal anti-aliasing pipeline with Halton frustum jitter, 3x3 depth dilation, and YCoCg neighborhood clipping.
kind: library
category: rendering-lighting
tags:
- taa
- anti-aliasing
- temporal-reprojection
- shaders
- post-processing
- rendering
- webgpu-port
license: MIT
repo_url: https://github.com/playdeadgames/temporal
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/playdeadgames/temporal.git
author:
  github: playdeadgames
  name: Playdead
  url: https://github.com/playdeadgames
agent_prompt: |
  You are helping integrate playdeadgames/temporal (Unity) or port its Temporal Anti-Aliasing (TAA) frustum jitter and neighborhood-clipped reprojection resolve pass into a Three.js/WebGPU or custom renderer.

  1. Read the upstream README and MIT license at https://github.com/playdeadgames/temporal first.
  2. Inspect these core source files and symbols:
     - Assets/Scripts/FrustumJitter.cs (`InitializeHalton_2_3`, `activeIndex`, `SUPPORT_STEREO`)
     - Assets/Shaders/IncDepth.cginc (`find_closest_fragment_3x3`)
     - Assets/Shaders/TemporalReprojection.shader (`FLT_EPS`, `RGB_YCoCg`, `clip_aabb`, `temporal_reprojection`, `k_feedback`, `_VelocityBuffer`, `to_screen`)
     - Assets/Scripts/TemporalReprojection.cs (`feedbackMin`, `reprojectionMaterial`, `indexWrite`, `OnRenderImage`)
  3. Ask the user before modifying camera projection matrices, post-processing chains, or G-buffer velocity outputs.
  4. Preserve the critical invariants: calibrate projection jitter so stationary features shift by `-jitter / sourceSize` when unjittering current color; use point sampling for depth/velocity and bilinear for color; select closest raw depth across 3x3 (min for standard Z, max for reversed Z) before sampling velocity; use separate read/write history targets invalidated on resize or camera cut; and reject out-of-bounds history UVs.
  5. Verify with a noise-free float fixture: 4x4 target at UV `(0.625, 0.625)`, zero jitter, standard Z, depth `0.2` at left tap vs `0.8` elsewhere, motion `(0.25, 0)`, YCoCg + exact clipping, current gray `0.25`, 8 neighbors `0.5`, history `0.75` -> history clips to `0.5`, `d=0.5`, `h=0.9025`, output RGBA `(0.475625, 0.475625, 0.475625, 1)` within `1e-6`. Also verify reversed-Z parity, tie-break to first scan tap, and jitter sequence starting `0` then `(0, -1/6)`.
verify_note: Reviewed playdeadgames/temporal FrustumJitter, IncDepth 3x3 dilation, and TemporalReprojection shaders/scripts.
---

> Open-source project by **[playdeadgames](https://github.com/playdeadgames)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Thin geometry, specular highlights, and foliage edges shimmer aggressively in real-time 3D scenes—and MSAA fails to clean up shader aliasing inside deferred or PBR post-processing pipelines. **Playdead's Temporal** (used in *INSIDE*) is one of the most influential, readable open-source **Temporal Anti-Aliasing (TAA)** references in game graphics: it pairs a 16-sample Halton(2,3) camera frustum jitter with 3×3 closest-depth velocity dilation, rounded YCoCg neighborhood color-box clipping, and luminance-adaptive feedback blending.

For Three.js/WebGPU renderers and lighting setups such as **Directed Lighting** or **Directed Ocean**, porting Playdead's resolve shader gives dramatic edge stability and subpixel detail recovery in a single fullscreen pass without heavy MSAA memory overhead.

## Technical Architecture & Key Source Files

Playdead's implementation is split cleanly between per-camera projection jitter and a ping-pong fullscreen resolve pass:

- **Halton(2,3) Frustum Jitter:** [`FrustumJitter.cs`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Scripts/FrustumJitter.cs#L114-L150) (`InitializeHalton_2_3`, [`activeIndex`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Scripts/FrustumJitter.cs#L201-L260), [`SUPPORT_STEREO`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Scripts/FrustumJitter.cs#L292-L327)) precomputes 16 centered Halton offsets (indices `1..16` minus `0.5`). On reset (`activeIndex = -2`), the first pre-cull tick uses zero jitter before cycling sequentially through the sequence (suppressing jitter automatically on stereo cameras when stereo support is compiled in).
- **3×3 Closest-Depth Velocity Dilation:** To prevent background velocities from smearing foreground silhouettes, [`IncDepth.cginc`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/IncDepth.cginc#L13-L68) (`find_closest_fragment_3x3`) scans a 3×3 raw depth neighborhood using point taps—picking minimum depth on standard Z or maximum depth on reversed Z (first scan tap on ties)—and samples [`_VelocityBuffer`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/TemporalReprojection.shader#L332-L358) at that winning texel to compute `historyUV = uv - velocity`.
- **Rounded Bounds, YCoCg Clipping & Adaptive Blend:** [`TemporalReprojection.shader`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/TemporalReprojection.shader#L212-L258) (`temporal_reprojection`) gathers 9 current-color taps and averages the min/max/mean of the full 3×3 box with the 5-tap cross to form rounded color bounds (reducing corner clipping artifacts). Optional [`RGB_YCoCg`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/TemporalReprojection.shader#L78-L120) converts color into luma/chroma space (tightening chroma half-extents to $(Y_{\max} - Y_{\min}) / 8$), and [`clip_aabb`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/TemporalReprojection.shader#L122-L161) clamps stale history along the segment toward the neighborhood anchor ([`FLT_EPS`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/TemporalReprojection.shader#L34-L40): `1e-8` desktop, `1e-4` mobile). [`k_feedback`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/TemporalReprojection.shader#L260-L319) blends current and clipped history using luminance contrast $d = |L_0 - L_1| / \max(L_0, L_1, 0.2)$ and weight $h = 0.88 + (0.97 - 0.88)(1 - d)^2$.
- **Ping-Pong History & Display Split:** [`TemporalReprojection.cs`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Scripts/TemporalReprojection.cs#L24-L67) (`feedbackMin`, [`reprojectionMaterial`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Scripts/TemporalReprojection.cs#L70-L120), [`indexWrite`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Scripts/TemporalReprojection.cs#L122-L159), [`OnRenderImage`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Scripts/TemporalReprojection.cs#L162-L187)) alternates two history buffers per eye and outputs next history separately from display color ([`to_screen`](https://github.com/playdeadgames/temporal/blob/4795aa0007d464371abe60b7b28a1cf893a4e349/Assets/Shaders/TemporalReprojection.shader#L360-L394)) so optional display-only motion blur never feeds back into history.

## Integration & Implementation Playbook

1. **Calibrate Projection Jitter & Unjitter Sign Together:** Preserve your camera's unjittered projection matrix for motion-vector generation, and offset the jittered projection so that a static point shifts by $-\text{jitter} / \text{sourceSize}$ on the color buffer when the resolve pass samples current color at `uv - currentJitter`.
2. **Enforce Velocity & Sampler Conventions:** Output screen-space motion in normalized UV units such that `previousUV = resolveUV - velocity`. Sample depth and motion with **point/nearest** filtering, sample color and history with **bilinear** filtering (clamped to edge), and reject history samples falling outside $[0, 1]^2$.
3. **Start With a Clean Minimal Resolve Path:** Disable display-only motion blur and dithering noise during initial bring-up, use YCoCg clipping with `Y` as luminance for feedback, seed the read history with current color on the first frame, and invalidate history on viewport resize or camera cuts.
4. **Never Assume Differing-Size MRT Targets:** In WebGPU/Vulkan, MRT attachments must match dimensions. Always resolve TAA at source resolution first, then present or upscale to the swapchain in a separate blit pass (note: bilinear scaling of TAA output is not a full temporal upscaler like FSR/TSR).

## Performance Budget, Trade-offs & Verification

- **Texture Bandwidth & VRAM:** With 3×3 depth dilation and 9-tap rounded bounds (no blur), each resolve pixel issues **21 logical texture fetches** (9 depth, 1 velocity, 9 neighborhood, 1 current, 1 history) before compiler/cache reuse. Two single-sampled RGBA8 history buffers require **$8WH$ bytes** per view (~16.6 MB at 1080p; double for RGBA16F HDR TAA).
- **Common Pitfalls:**
  - *Smearing/ghost trails:* Usually an inverted velocity sign or flipped V-axis; render `historyUV` directly on a moving debug box to confirm lock-on.
  - *Halos around foreground silhouettes:* Caused by reversed-Z comparator mismatch or bilinear filtering applied to the depth buffer.
  - *Subtle crawl on static edges:* Projection jitter sign disagrees with current-color unjitter offset.
- **Verification Harness:**
  - *Exact float resolve fixture:* On a `4×4` target at UV `(0.625, 0.625)` with zero jitter, standard Z, left-tap depth `0.2` vs. `0.8` elsewhere, left-tap velocity `(0.25, 0)`, YCoCg + exact clipping, current gray `0.25`, 8 neighbors `0.5`, history `0.75`, alpha `1`: history clips to `0.5`, $d = 0.5$, $h = 0.9025$, yielding exact RGBA `(0.475625, 0.475625, 0.475625, 1)` within `1e-6`.
  - *Parity & lifecycle checks:* Invert depth to `1 - depth` under reversed Z and require the identical output; verify equal-depth ties select the first scan tap; confirm out-of-range history UVs fall back to current color; verify Halton sequence emits `(0, 0)` after reset then `(0, -1/6)` pixels, and resize triggers history reseeding without read/write aliasing.

## Source & Licensing

- **Repository:** [https://github.com/playdeadgames/temporal](https://github.com/playdeadgames/temporal)
- **License:** MIT — permissive for indie and commercial games, custom shaders, and WebGPU/Three.js ports.
