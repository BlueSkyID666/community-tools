---
title: Dear ImGui (Scissored Draw Replay)
tagline: Industry-standard immediate-mode C++ GUI library with scissored indexed draw-list replay, base-vertex offsets, and sampler switching.
kind: library
category: ui-hud
platforms:
  - cpp
  - universal
tags:
- immediate-mode-ui
- imgui
- debug-ui
- vulkan
- webgpu-ui
- cpp
- shaders
license: MIT
repo_url: https://github.com/ocornut/imgui
demo_url: ""
image_url: https://repository-images.githubusercontent.com/22067521/01b5ff00-53d7-11ea-86fa-52aee7e335a2
install_cmd: git clone https://github.com/ocornut/imgui.git
author:
  github: ocornut
  name: Omar Cornut
  url: https://github.com/ocornut
agent_prompt: |
  You are helping integrate ocornut/imgui or implement a clean scissored indexed UI draw-list renderer (for Vulkan, WebGPU/WGSL, or custom engines) modeled on Dear ImGui's backend architecture.

  1. Read the upstream README and MIT license at https://github.com/ocornut/imgui first.
  2. Inspect these reference backend and shader files/symbols:
     - backends/imgui_impl_vulkan.cpp (`DrawCallback_ResetRenderState`, `FramebufferScale`, `ImGui_ImplVulkan_SetupRenderState`, `VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST`, `SamplerLinear`, `ImGuiBackendFlags_RendererHasVtxOffset`, `ImGui_ImplVulkan_AddTexture`, `ImGui_ImplVulkan_DestroyFrameRenderBuffers`)
     - backends/vulkan/glsl_shader.vert (`uScale`)
     - backends/vulkan/glsl_shader.frag (`_Sampler`)
  3. Ask the user before adding ImGui dependencies, modifying render-pass pipelines, or overwriting existing UI backends.
  4. Preserve the rendering contract: pack per-frame lists into fence-guarded vertex/index buffers using prefix element offsets (`I + i`, `V + v`), quantize logical clip rects with `(p - O) * S` clamped to `[0,W] x [0,H]` (floor min, ceil max), support mid-stream linear/nearest sampler switches and state resets, and use straight-alpha blending (`RGB = Cs*As + Cd*(1-As)`, `A = As + Ad*(1-As)`). If the target API lacks `baseVertex`, widen to 32-bit absolute indices.
  5. Verify with a deterministic mock-recorder fixture: `O=(10,20), S=(2,2), 200x100` target, List A `(i=0,v=0,n=3)` clip `(5,15)-(120,80)` -> linear, scissor `(0,0,200,100)`, draw `(0,0,3)`; List B switches to nearest then `(i=3,v=3,n=3)` clip `(8,25)-(40.25,75)` -> nearest, scissor `(0,10,61,90)`, draw `(9,9,3)`; verify reset restores linear, zero-width clip skips draw, and half-alpha red then green over transparent black blends to `(0.25, 0.5, 0, 0.75)` within `1e-4`.
verify_note: Reviewed ocornut/imgui Vulkan backend pipeline state, samplers, texture registration, and GLSL shaders.
capabilities:
  - ui-hud
  - ui-text
  - procedural-cities
  - living-cities
search_terms:
  - game UI
  - HUD rendering
  - procedural cities
  - urban environments
  - immediate mode ui
  - imgui
  - debug ui
  - vulkan
  - webgpu ui
  - cpp
technology:
  - C++
  - WGSL
  - Vulkan
threejs_integration: reference
related:
  - lil-gui
  - msdfgen
  - stats-gl
  - troika-three-text
---

> Open-source project by **[ocornut](https://github.com/ocornut)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Every serious game engine and creative toolset needs crisp, zero-bloat inspector panels, profilers, gizmo overlays, and hot-reloadable debug HUDs. **Dear ImGui** is the gold standard for immediate-mode C++ tool UIs—and its rendering contract (ordered lists of indexed triangles, per-draw pixel scissors, base-vertex offsets, and inline sampler/state callbacks) is equally valuable as a clean **UI overlay renderer specification** for WebGPU, Vulkan, and custom browser/native engines.

Whether you embed Dear ImGui directly into native tools or build a lightweight WebGPU/WGSL scissored draw-list replay pass for custom **Directed Workbench** inspectors, studying `imgui_impl_vulkan.cpp` and its minimal shaders keeps UI compositing fast, pixel-sharp, and free of HiDPI clipping bugs.

## Technical Architecture & Key Source Files

Dear ImGui decouples widget layout completely from GPU rendering by emitting flat vertex/index lists and ordered draw commands:

- **Pipeline & Straight-Alpha Compositing:** [`imgui_impl_vulkan.cpp`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L1047-L1082) (`VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST`) configures an uncullled, depth-disabled triangle-list pipeline that overlays onto an existing color target without clearing. Straight-alpha source color $(C_s, A_s)$ blends as:
  $$\text{RGB} = C_s A_s + C_d (1 - A_s), \qquad A = A_s + A_d (1 - A_s)$$
- **Scale/Translate Vertex & Texture-Multiplied Fragment Shaders:** [`glsl_shader.vert`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/vulkan/glsl_shader.vert#L2-L25) (`uScale`) maps logical UI coordinates into NDC via a single componentwise scale and translation, forwarding normalized UV and vertex RGBA. [`glsl_shader.frag`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/vulkan/glsl_shader.frag#L2-L15) (`_Sampler`) multiplies interpolated vertex color by the sampled texture image.
- **Independent Samplers & Texture Handles:** [`imgui_impl_vulkan.cpp`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L1205-L1229) creates paired clamp-to-edge [`SamplerLinear`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L1205-L1229) and nearest samplers (LOD `[-1000, 1000]`, max anisotropy `1`) so font atlases and pixel-art previews can switch filtering mid-stream without duplicating image descriptors registered via [`ImGui_ImplVulkan_AddTexture`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L1495-L1528).
- **Per-Frame Buffers, Vertex Offsets & Callbacks:** [`ImGui_ImplVulkan_SetupRenderState`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L541-L548), [`DrawCallback_ResetRenderState`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L30-L36), [`FramebufferScale`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L99-L105), [`ImGuiBackendFlags_RendererHasVtxOffset`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L1415-L1425), and [`ImGui_ImplVulkan_DestroyFrameRenderBuffers`](https://github.com/ocornut/imgui/blob/f81df82ba56d69b58adf881525f1f0ca980c3677/backends/imgui_impl_vulkan.cpp#L1546-L1563) manage fence-isolated vertex/index upload buffers per in-flight frame and enable 16-bit index streams to address $>65{,}535$ vertices via per-draw base-vertex offsets.

## Integration & Implementation Playbook

When writing a WebGPU/WGSL or custom native backend for Dear ImGui (or your own scissored 2D UI draw stream):

1. **Enforce Logical-to-Pixel Transform Contracts:** Accept a top-left logical origin $O$, positive per-axis HiDPI scale $S$, and physical target dimensions $(W, H)$. Map logical point $p$ to pixel $q = (p - O) \odot S$ and NDC $(2q_x / W - 1,\; 1 - 2q_y / H)$ (flip Y once in your API adapter if using Vulkan vs. WebGPU/OpenGL conventions). Bail early on zero-sized targets.
2. **Validate & Upload Into Ring-Buffered Slots:** Maintain one vertex buffer (`20 B/vertex`: `vec2 pos`, `vec2 uv`, `rgba8`) and one index buffer (`u16`) per in-flight submission slot. After waiting on the slot's completion fence, concatenate all draw lists unmodified while tracking element-count prefixes $(V, I)$, validating that every draw's index span is divisible by 3 and every `v + idx` lies in bounds.
3. **Replay Commands Strictly in Order:** Initialize full-target viewport/scissor, UI pipeline, slot buffers, and linear sampler. Walk lists and commands sequentially:
   - *Filter / Reset commands:* Swap the active sampler across list boundaries, or restore full initial UI state (including linear filtering) on reset.
   - *Draw commands:* Transform both logical clip corners with $q = (p - O) \odot S$, clamp to $[0, W] \times [0, H]$, skip if empty, then quantize with `floor(min)` and `ceil(max)` for pixel extents. Issue `drawIndexed(count=n, firstIndex=I+i, baseVertex=V+v)`.
4. **Provide a 32-Bit Fallback When Base-Vertex Is Unavailable:** On backends lacking `baseVertex` offsets, bake `V + v + idx` into a staging `u32` index buffer and issue draws with base vertex `0`.
5. **Retain Referenced Textures Until GPU Completion:** Never destroy dynamic preview textures (e.g., render-target thumbnails) until the submitting command buffer's fence signals, and make downstream passes rebind their own pipeline state rather than assuming UI post-state.

## Performance Budget, Trade-offs & Verification

- **Upload Bandwidth & Memory:** At 20 bytes/vertex and 2 bytes/index, a dense debug frame of **10,000 vertices and 30,000 indices** uploads **260 KB** per frame (~520 KB across 2 in-flight slots before alignment padding). CPU cost scales linearly with vertex/index copy size and command count.
- **Common Pitfalls:**
  - *Shifted or inverted clip rectangles:* Almost always a mismatch between logical origin $O$, HiDPI `FramebufferScale`, or Y-axis orientation between vertices and scissors.
  - *Garbled triangles starting on List 2:* Byte-offset vs. element-offset confusion in `I + i` or `V + v`.
  - *Stale nearest filtering leaking into text:* Missing sampler reset inside `DrawCallback_ResetRenderState`.
  - *Intermittent UI flicker:* Overwriting upload buffers or destroying preview images before the prior frame's GPU fence completes.
- **Verification Harness:**
  - *Mock-recorder fixture:* `O = (10, 20)`, `S = (2, 2)`, target `200×100`, two lists of 6 vertices and indices `[0,1,2,0,1,2]`. List A draws `(i=0, v=0, n=3)` with clip `(5,15)–(120,80)` → must emit linear sampler, scissor `(0,0,200,100)`, and draw `(0,0,3)`. List B emits a nearest-filter command then draws `(i=3, v=3, n=3)` with clip `(8,25)–(40.25,75)` → must emit nearest sampler, scissor `(0,10,61,90)`, and draw `(9,9,3)` (fetching global vertices `9, 10, 11`).
  - *Edge & blend checks:* Insert a reset between nearest and B and assert linear resumes; shrink B's `max.x` to `10` (clamped width 0) and assert B is skipped; bump `v` to `4` (out-of-bounds index 6) and require rejection; test a 65,539-vertex list with `v = 65536` across native and 32-bit fallback; blend half-alpha red then half-alpha green over transparent black on a float target and assert RGBA `(0.25, 0.5, 0, 0.75)` within `1e-4`.

## Source & Licensing

- **Repository:** [https://github.com/ocornut/imgui](https://github.com/ocornut/imgui)
- **License:** MIT — permissive for indie and commercial games, editors, and custom UI backends.
