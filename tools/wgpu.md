---
title: wgpu
tagline: Cross-platform, memory-safe Rust implementation of the WebGPU API targeting Vulkan, Metal, DX12, OpenGL ES, and browser WebGPU/WASM.
kind: library
category: rendering-lighting
platforms:
  - webgpu
  - rust
tags:
  - wgpu
  - webgpu
  - rust
  - wasm
  - wgsl
  - naga
  - graphics-api
  - rendering
license: Apache-2.0
repo_url: https://github.com/gfx-rs/wgpu
demo_url: https://wgpu.rs/
image_url: https://repository-images.githubusercontent.com/148686316/dcb2b64a-3456-4433-88f6-8ec610874759
install_cmd: cargo add wgpu
author:
  github: gfx-rs
  name: gfx-rs Community
  url: https://github.com/gfx-rs
verify_note: Reviewed gfx-rs/wgpu crate architecture (wgpu-core, wgpu-hal, naga), WebAssembly browser targets, and WebGPU spec alignment.
agent_prompt: |
  You are helping a game developer integrate wgpu (https://github.com/gfx-rs/wgpu) into a Rust native or Rust-to-WASM browser game project.
  1. Read the repository README, CHANGELOG (wgpu evolves rapidly across minor releases), and Apache-2.0/MIT LICENSE files first. Inspect `Cargo.toml` for the pinned `wgpu` version and target platforms (`native`, `wasm32-unknown-unknown`, `webgl` fallback).
  2. Ask the user which target backends they require (desktop Vulkan/Metal/DX12, browser WebGPU, browser WebGL2 fallback via `wgpu/webgl`) and whether they use `winit` or an existing canvas/windowing surface.
  3. Ask before adding Cargo features (`webgl`, `wgsl`, `spirv`) or modifying `Cargo.toml` / `.cargo/config.toml` WASM linker flags.
  4. Structure initialization asynchronously (`Instance -> Surface -> Adapter -> Device/Queue`) so the exact same startup code compiles cleanly on both native (`pollster::block_on`) and browser WASM (`wasm_bindgen_futures::spawn_local`), and handle `SurfaceError::Lost | Outdated` resize recovery gracefully.
  5. Keep uniform structs `#[repr(C)]` with `bytemuck::Pod + Zeroable` and enforce WebGPU's 16-byte uniform alignment and `min_uniform_buffer_offset_alignment` limits, especially if supporting WebGL2 downlevel limits.
  6. Verify by compiling for both native and `wasm32-unknown-unknown` (if targeting web), enabling validation layers in debug builds, and confirming clean frame presentation across window resize events.
capabilities:
  - lighting-post-processing
  - global-illumination
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - procedural cities
  - urban environments
  - wgpu
  - webgpu
  - rust
  - wasm
  - wgsl
  - naga
technology:
  - WebGPU
  - Rust
  - WGSL
  - JavaScript
  - WebAssembly
  - Vulkan
  - DirectX 12
threejs_integration: ready
related:
  - babylon-js
  - bgfx
  - brush
  - drei
---

> Open-source project by **[gfx-rs](https://github.com/gfx-rs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Shipping a high-performance 3D game to both desktop (Windows, macOS, Linux) and the browser usually forces a painful split between C++/Vulkan/Metal backends and a separate JavaScript/WebGL renderer. **wgpu** eliminates that divide by implementing the W3C WebGPU standard in safe, portable Rust.

Powering Firefox's WebGPU implementation, Deno, and Rust engines like Bevy, **wgpu** lets indie studios write a single WGSL-based rendering and compute architecture that runs natively on Vulkan, Metal, DirectX 12, and OpenGL ES—and compiles straight to WebAssembly (`wasm32-unknown-unknown`) targeting native browser WebGPU or falling back to WebGL2 with zero shader rewrites.

## Key Capabilities & Technical Architecture

- **Multi-Backend Hardware Abstraction (`wgpu-hal` & `wgpu-core`)**: Translates a clean, modern explicit GPU API—command encoders, render passes, compute passes, bind groups, render bundles, and indirect draws—into Vulkan, Metal, DX12, OpenGL ES, or browser WebGPU calls while enforcing memory safety, resource lifetime tracking, and state validation.
- **Built-In `naga` Shader Compiler**: Translates WGSL (as well as SPIR-V and GLSL inputs) into backend-native SPIR-V, MSL, HLSL, GLSL, or WGSL at runtime or offline without requiring external C++ shader toolchains like `glslang` or `DXC` in standard pipelines.
- **First-Class Browser WASM Support**: Compiles directly to `wasm32-unknown-unknown`, delegating straight to `navigator.gpu` in WebGPU-capable browsers and optionally activating the `webgl` feature to run WebGPU code on WebGL2 devices under `Limits::downlevel_webgl2_defaults()`.
- **Modern GPU-Driven Rendering Primitives**: Supports compute shaders, indirect draw/dispatch (`draw_indirect`, `multi_draw_indirect` on native), storage textures, timestamp queries, push constants (native feature), bindless texture arrays (native feature), and ray queries where hardware supports them.
- **Cross-Language C ABI (`wgpu-native`)**: Companion C/C++ bindings expose the same validated core for non-Rust engines and bindings in C, C++, Go, Zig, and Python.

## Integration & Implementation Playbook

1. **Add Dependencies (`Cargo.toml`)**:
   ```bash
   cargo add wgpu bytemuck --features bytemuck/derive
   # For browser WebAssembly builds, also enable webgpu (default) or webgl fallback in Cargo.toml
   ```
2. **Write Unified Async Device Setup**:
   ```rust
   let instance = wgpu::Instance::new(&wgpu::InstanceDescriptor {
       backends: wgpu::Backends::PRIMARY | wgpu::Backends::BROWSER_WEBGPU,
       ..Default::default()
   });
   let surface = instance.create_surface(window.clone())?;
   let adapter = instance
       .request_adapter(&wgpu::RequestAdapterOptions {
           power_preference: wgpu::PowerPreference::HighPerformance,
           compatible_surface: Some(&surface),
           force_fallback_adapter: false,
       })
       .await?;

   let (device, queue) = adapter
       .request_device(&wgpu::DeviceDescriptor {
           required_limits: wgpu::Limits::downlevel_webgl2_defaults()
               .using_resolution(adapter.limits()),
           ..Default::default()
       })
       .await?;
   ```
3. **Separate Static Pipelines from Per-Frame Encoding**: Create `RenderPipeline`, `ComputePipeline`, and `BindGroupLayout` objects once during asset/engine init. In your frame loop, update uniform buffers via `queue.write_buffer`, record passes into a `CommandEncoder`, and submit once (or in minimal batches) via `queue.submit`.
4. **Handle Resize & Surface Loss Properly**: Reconfigure `surface.configure(&device, &config)` whenever the window or HTML `<canvas>` changes pixel dimensions (ignoring 0×0 minimized sizes), and recreate the swapchain on `SurfaceError::Lost` or `SurfaceError::Outdated`.
5. **Guard Native-Only Features for Web Portability**: If your game targets both desktop and browser WebGPU, keep baseline shaders within standard WebGPU limits (no push constants or unbounded bindless arrays) or branch cleanly on `device.features()`.

## Performance Budget, Trade-offs & Verification

- **Validation & Abstraction Cost**: `wgpu` validates resource states, barrier transitions, and lifetimes automatically. For draw-call-heavy scenes (thousands of static props), use `RenderBundleEncoder` to pre-record immutable draw lists or batch geometry with GPU instancing and indirect draws to minimize per-frame CPU validation overhead.
- **WebGL2 Downlevel Constraints**: Enabling the `webgl` fallback imposes stricter limits (no compute shaders, 2048px/4096px texture caps on older GPUs, no storage buffers in vertex shaders). Keep a WebGPU-first feature set and explicitly test downlevel paths if targeting older mobile browsers.
- **WASM Binary Size**: A WebGPU-only WASM build is substantially smaller than bundling both WebGPU + WebGL2 + full Naga translators. Enable LTO, `opt-level = "z"` or `"s"`, and `wasm-opt -Oz` in release web builds.
- **Verification Checklist**:
  - Run with `RUST_LOG=wgpu=warn` (or `info` during bring-up) and verify zero validation errors or unhandled device-lost callbacks.
  - Capture a native frame in RenderDoc or Xcode Metal Debugger and a browser frame in WebGPU Inspector to audit barrier counts, bind-group churn, and render-pass load/store ops.
  - Confirm identical rendering output across desktop (Vulkan/Metal/DX12) and browser WebGPU builds, paying special attention to clip-space depth (`[0, 1]`) and sRGB surface formats.

## Source & Licensing

- **Repository**: [https://github.com/gfx-rs/wgpu](https://github.com/gfx-rs/wgpu)
- **Live Examples & Docs**: [https://wgpu.rs/](https://wgpu.rs/)
- **License**: Apache-2.0 (dual-licensed upstream under MIT OR Apache-2.0) — permissive for commercial and indie games.
