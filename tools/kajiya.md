---
title: Kajiya
tagline: Real-time ray-traced reflection temporal-spatial denoiser with virtual hit-proxy reprojection in HLSL.
kind: library
category: rendering-lighting
platforms:
  - rust
tags:
  - reflection-denoising
  - ray-tracing
  - temporal-filtering
  - hlsl
  - reprojection
  - rendering
  - lighting
license: Apache-2.0
repo_url: https://github.com/EmbarkStudios/kajiya
demo_url: ""
image_url: https://user-images.githubusercontent.com/16522064/146789417-0cc84f60-157d-4a7d-99f5-79122c1fa982.png
install_cmd: git clone https://github.com/EmbarkStudios/kajiya.git
author:
  github: EmbarkStudios
  name: Embark Studios
  url: https://github.com/EmbarkStudios
agent_prompt: |
  First read the README and Apache-2.0 license in EmbarkStudios/kajiya.
  Inspect the real-time ray-traced reflection denoiser in `assets/shaders/rtr/temporal_filter.hlsl` (`hit_prev_uv`, `n_deviations`, `h0_score`, `max_sample_count`) and `assets/shaders/rtr/spatial_cleanup.hlsl` (`kernel_scale`).
  Port the dual-reprojection temporal filter (surface motion + virtual reflection-ray proxy reprojection, 3x3 depth-weighted color moment clamping, and roughness-aware history cap) plus the separate edge-aware spatial cleanup pass into the user's lighting/rendering pipeline (e.g. WebGPU WGSL, Vulkan/D3D12 HLSL, or custom Three.js compute pipeline).
  Ask before allocating new fullscreen RGBA16F ping-pong render targets or altering existing G-buffer layouts.
  Verify with synthetic unit tests: feed constant radiance for 32 frames and confirm new-sample blend weight converges toward 1/17; invalidate all history taps and confirm exact current-radiance output; slide a bright reflected highlight behind a dark occluder and compare trailing artifacts and flat-patch variance with and without virtual hit-proxy reprojection.
verify_note: Reviewed EmbarkStudios/kajiya real-time ray-traced reflection temporal filter and spatial cleanup HLSL shaders.
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - reflection denoising
  - ray tracing
  - temporal filtering
technology:
  - Rust
  - HLSL
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - zetaray
  - xegtao
  - falcor
  - rtxpt
---

> Open-source project by **[EmbarkStudios](https://github.com/EmbarkStudios)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Noisy 1-spp stochastic glossy reflections are one of the toughest problems in real-time rendering: standard surface-motion reprojection smears reflected highlights across wet floors and metallic props because a reflected image moves according to the *virtual reflection point*, not just the receiving surface. **Kajiya**—Embark Studios' experimental real-time global illumination renderer—includes a concise, high-craft HLSL reflection denoiser that tackles parallax smearing and firefly variance directly.

For graphics engineers working on **Directed Lighting**, WebGPU ray-marched/ray-traced reflections, or native Vulkan/D3D12 pipelines, Kajiya's split temporal-and-spatial denoiser is an ideal blueprint for stabilizing glossy reflections without smearing moving silhouettes or turning bright emissive signs into ghost trails.

## Technical Architecture & Key Source Files

Kajiya splits reflection denoising into a **dual-candidate temporal accumulation pass** followed by a **non-recursive edge-aware spatial cleanup pass**:

- **Virtual Hit-Proxy Reprojection:** [`hit_prev_uv`](https://github.com/EmbarkStudios/kajiya/blob/9fdec0f074f9f822d395f9cfd041b58749e32303/assets/shaders/rtr/temporal_filter.hlsl#L48-L68) computes a second reprojection candidate by extending the view ray past the reflecting surface by the traced reflection hit distance (clamped to `1000` units) and projecting that virtual reflection point into previous-frame clip space.
- **Depth-Weighted Neighborhood Moments & Clamping:** [`n_deviations`](https://github.com/EmbarkStudios/kajiya/blob/9fdec0f074f9f822d395f9cfd041b58749e32303/assets/shaders/rtr/temporal_filter.hlsl#L129-L164) gathers first and second color moments across a `3×3` window weighted by $2^{-200 \cdot |\Delta z_{\text{rel}}|}$, computes local standard deviation $\sqrt{\max(m_2 - \mu^2, \varepsilon)}$ in a compressed perceptual/tone space, and clips reprojected history into a mean-centered confidence box to suppress lagging trails.
- **Candidate Scoring & History Cap:** [`h0_score`](https://github.com/EmbarkStudios/kajiya/blob/9fdec0f074f9f822d395f9cfd041b58749e32303/assets/shaders/rtr/temporal_filter.hlsl#L179-L207) and [`max_sample_count`](https://github.com/EmbarkStudios/kajiya/blob/9fdec0f074f9f822d395f9cfd041b58749e32303/assets/shaders/rtr/temporal_filter.hlsl#L237-L257) score surface-reprojected vs. proxy-reprojected history using validity masks, roughness, view-vector agreement, and distance from current neighborhood statistics, then cap effective history sample count at `16` before blending in the new observation at weight $1 / (1 + n_{\text{trusted}})$.
- **Decoupled Edge-Aware Spatial Cleanup:** [`kernel_scale`](https://github.com/EmbarkStudios/kajiya/blob/9fdec0f074f9f822d395f9cfd041b58749e32303/assets/shaders/rtr/spatial_cleanup.hlsl#L33-L64) filters unreliable, low-sample-count pixels using 2 to 8 taps—doubling kernel radius when accumulated history drops below 4 samples—weighted by cubed saturated normal similarity and a depth falloff of $2^{-50 \cdot |\Delta z_{\text{rel}}| \cdot |N_{v,z}|}$. Crucially, this output goes straight to shading rather than feeding back into temporal history, preventing progressive blur accumulation.

## Integration & Implementation Playbook

1. **Maintain the Required G-Buffer & History Contract:** Supply current and previous reflection radiance, positive hit ray length, roughness, linear depth, geometric world normals, motion vectors, a disocclusion/validity mask, and previous camera transforms (accounting accurately for TAA subpixel jitter and viewport resolution). Double-buffer temporal history in `RGBA16F` storing filtered RGB and effective sample count in alpha.
2. **Start with Direct Surface Reprojection:** Validate screen-bounds checks, disocclusion rejection, renormalized bilinear tap weights, and instant history resets on camera cuts first. Run moment accumulation and history clipping in a consistent compressed color space (e.g., Reinhard/log-luminance), converting back to linear radiance for lighting composition.
3. **Layer In Virtual Hit-Proxy Scoring:** Once surface reprojection is rock-solid, enable the virtual ray-length proxy reprojection and score both candidates using roughness and view-similarity metrics so mirror-like reflections track parallax accurately while rough surfaces favor surface motion.
4. **Attach Non-Feedback Spatial Cleanup:** Run the edge-aware cleanup shader into a separate output target consumed by your lighting composite pass, falling back to the center pixel whenever all neighbor weights collapse to zero and guarding against invalid/sky depths before relative-depth divisions.

## Performance Budget, Trade-offs & Verification

- **Memory & Bandwidth:** At 1080p, two ping-pong `RGBA16F` history buffers require ~31.6 MiB before temporary spatial-cleanup or scratch targets. Each pixel reads a `3×3` neighborhood for moment statistics plus history bilinear taps and 2–8 spatial cleanup samples.
- **Trade-offs & Pitfalls:**
  - *Feedback blur:* Feeding spatial cleanup back into temporal history progressively washes out sharp reflections over time—keep history and cleaned outputs strictly separate.
  - *Parallax vs. ghosting:* Overly long history caps turn moving highlights into bright comets, while overly aggressive clamping reintroduces shimmer on rough glossy surfaces.
  - *Border & sky edges:* Always clamp texel coordinates at viewport edges and guard against zero/infinite sky depths before computing relative depth differences.
- **Verification Checklist:**
  - *Convergence check:* Feed constant radiance for 32 frames with full history trust and verify the current-frame blend weight converges cleanly toward `1/17`.
  - *Disocclusion check:* Invalidate all bilinear history taps and verify output equals exact current-frame radiance with reset sample count.
  - *Parallax stress test:* Pan a camera across bright emissive signs reflected in a wet street and slide a bright reflected object behind a dark occluder; compare static flat-patch variance, moving-edge ghost trails, and GPU compute timestamps with history disabled, surface-only, and dual-proxy enabled.

## Source & Licensing

- **Repository:** [https://github.com/EmbarkStudios/kajiya](https://github.com/EmbarkStudios/kajiya)
- **License:** Apache-2.0
