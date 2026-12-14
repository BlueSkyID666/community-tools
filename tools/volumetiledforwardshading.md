---
title: VolumeTiledForwardShading
tagline: Clustered forward shading with 30-bit Morton-sorted 32-way light BVHs for rendering thousands of dynamic lights.
kind: library
category: rendering-lighting
tags:
  - clustered-shading
  - forward-rendering
  - light-bvh
  - morton-codes
  - hlsl
  - dynamic-lights
  - webgpu
license: MIT
repo_url: https://github.com/jpvanoosten/VolumeTiledForwardShading
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/jpvanoosten/VolumeTiledForwardShading.git
author:
  github: jpvanoosten
  name: Jeremiah van Oosten
  url: https://github.com/jpvanoosten
agent_prompt: |
  Read the README and MIT license in jpvanoosten/VolumeTiledForwardShading first.
  Inspect the five HLSL compute and pixel shader stages: `Assets/shaders/ComputeClusterAABBs_CS.hlsl` (`RWClusterAABBs`), `Assets/shaders/ComputeLightMortonCodes_CS.hlsl` (`MortonCode`, `gs_AABBRange`), `Assets/shaders/BuildBVH_CS.hlsl` (`LogStepReduction`, `BuildBottom`, `BuildTop`), `Assets/shaders/AssignLightsToClustersBVH_CS.hlsl` (`AppendLight`, `GetFirstChild`, `PointLightIndices`, `SpotLightIndices`, `RWPointLightGrid_Cluster`), and `Assets/shaders/Clustered_PS.hlsl` (`DoLighting`, `ComputeClusterIndex1D`).
  Port the 3D frustum clustering and 32-way Morton-sorted light BVH culling pipeline (separate trees for point and spot lights) into the user's forward renderer (e.g. WebGPU WGSL, Three.js custom lighting, or Vulkan/D3D12). Important hardening: replace the upstream fixed 2048-entry shared list / 1024-slot stack with overflow-safe bounds checks and an explicit all-lights fallback when global light-list storage fills, and use explicit subgroup/workgroup barriers during 32-wide reductions.
  Ask before modifying core forward shader lighting loops or adding compute dispatches.
  Verify against a brute-force sphere/AABB cluster oracle across light counts 0, 1, 32, 33, 1024, and 1025 (including duplicate Morton keys, disabled lights, and tangent range spheres) plus a 32x32 two-slice fixture verifying exact Morton codes (`0` and `153391689`) and cluster grid spans.
verify_note: Reviewed jpvanoosten/VolumeTiledForwardShading HLSL compute shaders for cluster AABBs, Morton coding, 32-way BVH construction, light assignment, and clustered forward shading.
---

> Open-source project by **[jpvanoosten](https://github.com/jpvanoosten)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Forward rendering preserves MSAA, crisp transparency, and flexible per-material BRDFs, but looping over hundreds or thousands of point and spot lights per fragment quickly crushes frame budgets. **VolumeTiledForwardShading** implements clustered forward shading accelerated by **30-bit Morton-sorted 32-way light BVHs**—turning brute-force $O(\text{clusters} \times \text{lights})$ light culling into shallow hierarchical box queries that scale cleanly to dense urban nights, dungeon torches, and neon interiors.

For engineers extending **Directed Lighting**, WebGPU forward+ pipelines, or native D3D12/Vulkan renderers, this repository provides a clear HLSL blueprint for partitioning the view frustum into exponential depth slices, sorting lights spatially via Z-order curves, and packing compact per-cluster light ID spans for the fragment shader.

## Technical Architecture & Key Source Files

The pipeline builds separate 32-way BVHs for point and spot lights each frame, culls them against view-space frustum cluster AABBs, and streams compact offset/count pairs to forward shading:

- **Frustum Cluster AABB Generation:** [`RWClusterAABBs`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/ComputeClusterAABBs_CS.hlsl#L3-L43) divides the screen into pixel tiles (e.g., `16×16`) and exponential depth slices $z_k = n \cdot |K|^k$, intersecting view rays through tile corners against each slice's near/far planes to build tight view-space AABBs.
- **30-Bit Morton Code Generation:** [`MortonCode`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/ComputeLightMortonCodes_CS.hlsl#L3-L30) and [`gs_AABBRange`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/ComputeLightMortonCodes_CS.hlsl#L32-L78) normalize view-space light centers into the global light AABB, quantize each axis into 10-bit integers `[0, 1023]`, and interleave X/Y/Z bits into 30-bit Morton keys per light type prior to radix sorting.
- **32-Way Breadth-First Light BVH:** [`LogStepReduction`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/BuildBVH_CS.hlsl#L19-L66), [`BuildBottom`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/BuildBVH_CS.hlsl#L77-L123), [`RWSpotLightBVH`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/BuildBVH_CS.hlsl#L125-L162), and [`BuildTop`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/BuildBVH_CS.hlsl#L167-L214) reduce consecutive 32-light blocks (`center ± range`) bottom-up into a compact 32-ary hierarchy stored breadth-first (level $j$ starts at $(32^j - 1)/31$), using inverted sentinel bounds for unused trailing lanes.
- **BVH Cluster Assignment & Forward Evaluation:** [`AppendLight`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/AssignLightsToClustersBVH_CS.hlsl#L3-L52), [`GetFirstChild`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/AssignLightsToClustersBVH_CS.hlsl#L54-L107), [`PointLightIndices`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/AssignLightsToClustersBVH_CS.hlsl#L109-L157), [`SpotLightIndices`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/AssignLightsToClustersBVH_CS.hlsl#L159-L193), and [`RWPointLightGrid_Cluster`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/AssignLightsToClustersBVH_CS.hlsl#L195-L218) assign one 32-lane group per active cluster to traverse the BVH with a shared stack, test enabled leaves via sphere-vs-AABB distance, and atomically reserve global index spans. [`DoLighting`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/Clustered_PS.hlsl#L3-L60) and [`ComputeClusterIndex1D`](https://github.com/jpvanoosten/VolumeTiledForwardShading/blob/47ac3a5aad0a2978d60dfcac0be40b04417a33b1/Assets/shaders/Clustered_PS.hlsl#L155-L159) map fragment `(xy, viewZ)` to the 1D cluster index and accumulate point, spot, and directional lighting.

## Integration & Implementation Playbook

1. **Build Frustum Clusters Once Per Resize/FOV Change:** Start with `16×16`-pixel tiles and `16` exponential depth slices ($K = (\text{far}/\text{near})^{1/16}$). Unproject all four clipped tile corners to view rays, intersect both slice planes, bound the eight points, and use the exact same slice boundaries for fragment lookup (`x + Nx * (y + Ny * z)`).
2. **Sort Lights by Spatial Morton Keys:** Transform active point and spot centers into view space, reduce their bounding box, quantize `floor(1023 * clamp((p - min)/(max - min), 0, 1))` (using `0` for zero-extent axes), interleave bits (`3b + a` for X=0, Y=1, Z=2), and sort `(key, original_light_id)` pairs per type. Note that emitted IDs index the *original* light buffer, not the sorted array.
3. **Construct the 32-Way Hierarchy:** For $N \le 32$, skip internal nodes and test leaves directly. For $N > 32$, pick the smallest $L$ with $32^L \ge N$, store $S = (32^L - 1)/31$ internal nodes breadth-first, and reduce leaf blocks then upper levels with explicit memory barriers between levels—do not assume implicit 32-lane warp lockstep on non-NVIDIA or WebGPU targets.
4. **Traverse, Pack & Guard Overflow Safely:** Traverse from the root's children (`32p + 1 .. 32p + 32`, treating indices $\ge S$ as leaf slots `index - S`), testing enabled lights with exact closest-point squared distance $\le \text{range}^2$ (tangent contact counts). Rather than replicating the upstream fixed 2048-entry shared list or unchecked counter overflow, guard list capacity explicitly and mark overflowed clusters to fall back to shading all enabled lights of that type.
5. **Shade in Forward Pass:** Publish the two `(offset, count)` cluster grids and packed uint ID arrays with full read visibility before drawing opaque and transparent forward geometry; evaluate directional lights separately and re-check enabled flags and spot cones inside your engine's lighting loop.

## Performance Budget, Trade-offs & Verification

- **Memory Footprint:** With $S$ internal nodes (each two `float4` AABB bounds = 32 bytes) and $N$ lights (8 bytes per key/ID pair before sort scratch), $N = 1{,}000$ lights ($L = 2, S = 33$) takes just `1,056 + 8,000` bytes per light type. Two `(offset, count)` grids cost 16 bytes per cluster plus 4 bytes per emitted candidate light ID.
- **Trade-offs & Failure Modes:**
  - *Huge light radii:* Massive-range lights inflate internal BVH boxes and degrade pruning (still correct, just closer to brute force); consider handling global/giant lights outside the BVH.
  - *Slice seam dropouts:* Mismatched view-space Z sign (`-Z` vs `+Z` forward) or boundary rounding discrepancies between cluster generation and fragment lookup cause missing lights on slice planes—visualize 1D cluster IDs as false color to catch mismatches instantly.
  - *Shared-memory & stack bounds:* On WebGPU/Metal/Vulkan, verify explicit workgroup barriers during reductions and bound traversal stack depth cleanly.
- **Verification Checklist:**
  - *Deterministic fixture:* 32×32 viewport, 16-px tiles, `near = 1`, `far = 4`, 2 slices (`K = 2`), two point lights at `(-1, 1, 1.5)` and `(1, 1, 1.5)` with range `0.25`: assert cluster `(0,0,0)` bounds `[-2,0,1]..[0,2,2]`, Morton codes `0` and `153391689`, point span `(0, 1)` with list `[0]`, and empty spot span `(0, 0)`.
  - *Brute-force oracle:* Compare BVH cluster candidate sets against an exhaustive sphere-vs-AABB scan across `N = 0, 1, 32, 33, 1024, 1025`, duplicate keys, disabled lights, and exact tangent spheres; require 100% set equality and zero duplicate IDs.
  - *Overflow & dynamic state checks:* Force an undersized output list buffer and verify the all-lights fallback produces exact lighting with zero out-of-bounds writes; move the camera and toggle lights across frames to confirm zero stale spans.

## Source & Licensing

- **Repository:** [https://github.com/jpvanoosten/VolumeTiledForwardShading](https://github.com/jpvanoosten/VolumeTiledForwardShading)
- **License:** MIT
