---
title: Godot Vertex Animation Textures Plugin
tagline: Drive thousands of independently animated crowd characters in a single instanced draw call using packed per-instance VAT playback state.
kind: plugin
category: rigging-animation
tags:
- vertex-animation
- vat
- instancing
- crowds
- godot
- shaders
- webgpu-port
- animation
license: MIT
repo_url: https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin.git
author:
  github: antzGames
  name: antzGames
  url: https://github.com/antzGames
agent_prompt: |
  Integrate or port instanced Vertex Animation Texture (VAT) playback from https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin into my game project.
  1. Read the upstream README and MIT LICENSE first.
  2. Inspect the key playback files: `addons/godot_vat/vat_multi_mesh_instance_3d.gd` (`default_fps`, `get_current_timestamp`, `reset_one_shot`, `_encode_color_channel_red`), `addons/godot_vat/src/vat_animation_track.gd`, and `addons/godot_vat/shaders/vat_multiple_anims.gdshader` (`offset_map`, `current_frame_raw`, `frame_floor_uv_offset`).
  3. Ask me before adding dependencies or overwriting existing files, and confirm whether we are installing the Godot plugin directly or porting the per-instance VAT shader and clip manager into my engine (e.g., Three.js `InstancedMesh` / WebGPU vertex shader).
  4. When porting, preserve per-instance `(phase, startRow, endRow, opacity)` and `(flags, timestamp, fps)` state, use a unified unwrapped clock, resolve clips by explicit ID rather than overlapping bounds, and guard `startRow == endRow` before modulo wrap.
  5. Verify with a synthetic 8-row atlas fixture (`bounds=[2,6]`, `fps=4`, `stamp=10s`, `opacity=0.75`): confirm rows 4/5 at `t=10.375s` (weight 0.5), wrap at `0.625s` and `0.75s`, one-shot hold at row 6, and isolated per-instance clip switches.
verify_note: Reviewed antzGames/Godot_Vertex_Animation_Textures_Plugin GDScript, shader, and VisualShader playback sources at commit 7659ea7.
---

> Open-source project by **[antzGames](https://github.com/antzGames)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Animating hundreds or thousands of skinned characters—whether marching regiments, flocking wildlife, or bustling market crowds—quickly saturates CPU bone-matrix updates and GPU skinning bandwidth. **Godot Vertex Animation Textures Plugin** replaces per-frame skeletal evaluation with baked displacement and normal atlases sampled directly in the vertex shader, allowing a single instanced draw call to advance every character independently off a shared GPU clock.

For Directed Games builders and AI coding agents targeting Three.js, WebGPU, or Godot, this repository offers a compact, readable reference for packing per-instance playback state (clip row range, phase offset, loop/blend flags, start timestamp, framerate, and opacity) into two 4-component instance attributes. Once an instance's clip is stamped on the CPU, the vertex stage handles looping, one-shot clamping, and inter-frame blending autonomously—leaving CPU frame budgets free for gameplay, steering, and AI logic.

## Technical Architecture & Key Source Files

The plugin separates clip table management on the CPU from frame selection and mesh deformation on the GPU. Each animated clip is stored as a contiguous band of rows inside aligned RGB offset and normal textures, while each vertex maps to a fixed texel column via secondary UVs (`UV2`), preserving primary UVs for albedo and PBR materials.

- **Instance State & Clip Control:** [`vat_multi_mesh_instance_3d.gd`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/vat_multi_mesh_instance_3d.gd#L11-L53) defines playback defaults (`default_fps`), allocates per-instance attribute buffers, and manages timestamping via [`get_current_timestamp`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/vat_multi_mesh_instance_3d.gd#L78-L118). Clip switching and one-shot resets live in [`reset_one_shot`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/vat_multi_mesh_instance_3d.gd#L124-L179), while [`get_animation_from_instance`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/vat_multi_mesh_instance_3d.gd#L201-L213) and [`get_current_frame_from_instance`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/vat_multi_mesh_instance_3d.gd#L315-L352) expose CPU-side queries. Boolean flags (`loop`, `blend`, `reverse`) are decimal-packed into the red color channel inside [`_encode_color_channel_red`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/vat_multi_mesh_instance_3d.gd#L355-L394), backed by track descriptors in [`vat_animation_track.gd`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/src/vat_animation_track.gd#L9-L30).
- **Vertex Shader Playback & Deformation:** [`vat_multiple_anims.gdshader`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/shaders/vat_multiple_anims.gdshader#L40-L48) binds `offset_map` and the companion normal texture, computes raw frame progression in [`current_frame_raw`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/shaders/vat_multiple_anims.gdshader#L69-L122), and samples lower/upper texel rows before blending positions and normals in [`frame_floor_uv_offset`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/shaders/vat_multiple_anims.gdshader#L124-L159).
- **VisualShader Node Equivalent:** [`vat_visual_shader.gd`](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin/blob/7659ea7eca6b4df443dc2c2b9b6367020fdab60f/addons/godot_vat/src/vat_visual_shader.gd#L30-L132) emits equivalent playback math (`_get_global_code`, `_get_code`, `output_vars`) exposing deformed position, normal, tangent, and binormal outputs. Note that the repository covers runtime playback only—offline VAT baking is performed in your DCC (e.g., Blender or Houdini).

## Integration & Implementation Playbook

When integrating into Godot or porting the playback kernel to a Three.js `InstancedMesh` / WebGPU vertex shader, preserve the data layout and coordinate contracts below:

1. **Author Aligned VAT Maps & Secondary UVs:** Bake one column per mesh vertex (`UV2.x` centered on each texel column, `UV2.y = 1.0` at baseline) and one row per animation frame across both the position-offset and normal atlases. Store offsets in mesh-local units as linear floating-point data (e.g., `RGBA16F`) with nearest-neighbor base-level sampling so adjacent vertices never bleed across columns.
2. **Allocate Per-Instance Playback Records:** Attach two `vec4` instance attributes alongside the instance transform:
   - `custom` (`vec4`): `(phaseFraction, startRow, endRow, opacity)` with integer row indices (`0–8191`) and phase/opacity clamped to `[0, 1]`.
   - `color` (`vec4`): `(packedFlags, startTimestampSec, fps, unused)` where `packedFlags = 0.1 * loop + 0.01 * blend + 0.001 * reverse` (note: upstream packs `reverse` but does not apply it; in a clean port, prefer explicit bitflags or integer attributes).
3. **Decode Timing & Select Frame Rows:** Using start row `s`, end row `e`, span `D = e - s`, `d = clamp(D, 0.0001, 8192.0)`, `f = max(1.0, fps)`, and normalized cycles `q = (clock - startTimestamp) * f / d`, compute progress `p = d * fract(q)` for looping clips or `p = d * q` for one-shots. Guard `s == e` explicitly before any integer modulo so single-frame poses never divide by zero.
4. **Sample, Blend & Reconstruct Shading Basis:** Compute row V-coordinates by subtracting `(row + 0.5) / textureHeight` from `UV2.y`. Sample lower and upper rows from both maps, linearly blend by the fractional frame weight, swizzle RGB to `XZY` (or match your DCC-to-engine axis convention), add the displacement to local vertex position, and unpack the normal via `2.0 * n - 1.0` (renormalizing in your port for clean lighting). Derive tangent/binormal from the decoded normal if your pipeline requires an updated tangent frame, then apply instance and camera transforms.
5. **Harden Port Safeguards:** Store clip IDs directly rather than inferring active tracks from overlapping `[start, end]` row bounds, share an unwrapped monotonic clock between CPU stamps and GPU uniforms to eliminate rollover pops, and keep playback attributes outside physics transform interpolation.

## Performance Budget, Trade-offs & Verification

- **Memory Footprint:** Two `vec4` float32 instance records consume **32 bytes per instance** (320 KB for 10,000 animated characters, excluding transforms). Two `RGBA16F` atlases of dimensions `W × H` without mipmaps take `16 × W × H` bytes of VRAM.
- **Vertex Fetch Cost:** The reference shader issues four texture fetches per vertex (lower and upper rows for both offset and normal) even when blending is disabled. On WebGPU or mobile GPUs, branching or specializing a stepped variant cuts vertex texture bandwidth in half.
- **Common Pitfalls:**
  - *Clock rollover glitches:* Upstream subtracts a rollover-wrapped CPU timestamp (`ticks % rollover - 0.5s`) from raw shader `TIME`; if the wrap occurs mid-session, instances jump. Always feed the shader a unified unwrapped clock or uniform delta.
  - *CPU/GPU frame query mismatch:* Upstream's `get_current_frame_from_instance` counts `end - start + 1` and treats phase differently from the shader—do not treat it as an exact GPU oracle.
  - *Equal bounds modulo:* When `startRow == endRow`, integer wrap math hits a zero divisor unless short-circuited to a static row lookup.
- **Verification Checklist:**
  - Build a tiny 8-row synthetic atlas with distinct constant RGB triples per row and read back deformed vertex outputs.
  - Verify a looping blended clip (`bounds=[2, 6]`, `fps=4`, `stamp=10s`, `opacity=0.75`) at `t = 10.375s`: lower/upper rows should be `4` and `5` with weight `0.5`, matching expected displaced coordinates and unpacked normal within `1e-5`.
  - Confirm wrap-around at `0.625s` elapsed (rows `5` and `2`, weight `0.5`) and `0.75s` (row `2`, weight `0.0`), one-shot hold at row `6` after `2.0s`, and finite output for a single-row (`s == e`) clip.
  - Switch one instance's clip in a multi-instance batch and verify its `phase` and `opacity` remain untouched while sibling instances stay invariant.

## Source & Licensing

- **Repository:** [antzGames/Godot_Vertex_Animation_Textures_Plugin](https://github.com/antzGames/Godot_Vertex_Animation_Textures_Plugin)
- **License:** MIT — permissive for commercial and indie games; preserve the upstream copyright and license notice when adapting or porting code.
