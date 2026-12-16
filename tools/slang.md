---
title: Slang
tagline: Khronos-stewarded modular shading language and cross-compiler targeting WGSL, SPIR-V, DXIL, Metal, GLSL, and CUDA with generics and automatic differentiation.
kind: tool
category: shaders-vfx
platforms:
  - universal
  - webgpu
  - cpp
  - unreal
  - unity
tags:
  - shaders
  - wgsl
  - hlsl
  - spir-v
  - webgpu
  - shader-compiler
  - differentiable-rendering
  - graphics
license: ""
repo_url: https://github.com/shader-slang/slang
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/shader-slang/slang.git
author:
  github: shader-slang
  name: Khronos Slang Working Group (shader-slang)
  url: https://github.com/shader-slang
verify_note: Reviewed shader-slang/slang modular shader compiler, multi-target codegen (WGSL/SPIR-V/DXIL/MSL/CUDA), autodiff, and flagged license check.
agent_prompt: |
  You are helping a game developer integrate the Slang shading language and compiler (`slangc`, https://github.com/shader-slang/slang) into a WebGPU (WGSL), Vulkan, D3D12, Metal, Unity, Unreal, or C++ shader build pipeline.
  1. IMPORTANT: Read the repository README and upstream LICENSE file first—GitHub metadata leaves `license` unspecified, so confirm the exact upstream license terms before redistributing Slang compiler binaries or runtime libraries alongside a commercial game.
  2. Ask whether the user wants prebuilt `slangc` release binaries (recommended over building C++ from source) for offline build-time compilation (e.g., `.slang` -> `.wgsl` for WebGPU/Three.js, `.spv` for Vulkan, `.dxil` for D3D12, `.metal` for Apple), or embedded runtime `libslang` linking.
  3. Ask before adding build steps to `package.json`, Vite plugins, CMakeLists, or overwriting existing `.wgsl`/`.hlsl`/`.glsl` shaders.
  4. Structure shader code cleanly with Slang `module` / `import` declarations, `interface` + generic specialization (replacing brittle `#ifdef` preprocessor permutations), and explicit capability/target flags (`-target wgsl`, `-target spirv`, `-entry`, `-stage`).
  5. When targeting WebGPU, validate the emitted `.wgsl` directly in the browser's `device.createShaderModule()` (or Tint/Naga) to ensure binding groups, storage buffer layouts, and workgroup limits match WebGPU constraints.
  6. Verify by compiling a modular `.slang` compute or fragment shader via `slangc` into the target format, inspecting the generated output for readable identifiers and clean reflection metadata, and running a visual or compute parity test.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - real-time shaders
  - visual effects
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - shaders
  - wgsl
  - hlsl
  - spir v
technology:
  - WebGPU
  - C++
  - Unreal Engine
  - Unity
  - WGSL
  - GLSL
  - HLSL
  - Vulkan
threejs_integration: ready
related:
  - unityurptoonlitshaderexample
  - charactergen
  - kajiya
  - xegtao
---

> Open-source project by **[shader-slang](https://github.com/shader-slang)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

As indie games scale across **WebGPU (WGSL)**, native Vulkan/Direct3D 12/Metal, and compute-driven neural or procedural graphics, maintaining parallel shader codebases—or drowning in brittle `#ifdef` uber-shader permutations—rapidly becomes a maintenance nightmare.

**Slang** (developed by researchers from NVIDIA, CMU, Stanford, MIT, UCSD, and UW, now stewarded under the **Khronos Group**) is a modern shading language and compiler engineered to let teams **write modular shaders once and compile cleanly to WGSL, SPIR-V, DXIL, Metal (MSL), GLSL, CUDA, and CPU**. Building on familiar HLSL syntax (plus a GLSL compatibility layer), Slang replaces fragile string-pasting and preprocessor hacks with real **modules, generics, interfaces, capability checking, and first-class automatic differentiation**—making it a powerhouse for Directed Games teams authoring WebGPU compute pipelines, cross-platform custom renderers, or differentiable neural rendering tools.

## Key Capabilities & Technical Architecture

- **Write Once, Target Every Modern GPU API**: Compiles cleanly to **WGSL** (for WebGPU browser engines), **SPIR-V** (Vulkan), **DXIL** (D3D12), **Metal Shading Language**, **GLSL**, **CUDA**, and **C++ CPU**—preserving readable identifier names and call structures on textual targets for painless debugging.
- **True Modules, Interfaces & Pre-Checked Generics**: Organize shader libraries into separately compiled `.slang` modules (`import brdf;`) and specialize materials, lights, or procedural noise via type-checked interfaces and generics rather than fragile `#ifdef` macro explosions.
- **Compile-Time Capability System**: Validates feature requirements across targets during type checking before code generation, preventing silent breakage when porting shaders between desktop Vulkan/D3D12 and WebGPU's stricter feature set.
- **Built-In Automatic Differentiation (`[Differentiable]`)**: Automatically generates forward- and reverse-mode derivative shaders across arbitrary control flow and dynamic dispatch—unlocking differentiable rendering, inverse material/lighting optimization, and PyTorch kernel workflows (`slangpy` / `slangtorch`).
- **First-Class Tooling & IDE Support**: Ships with a Language Server Protocol (LSP) extension for VS Code and Visual Studio (real IntelliSense, go-to-definition, diagnostics) plus RenderDoc and SPIR-V debugging support.

## Integration & Implementation Playbook

1. **Prefer Prebuilt `slangc` Binaries for Asset/Shader Builds**: Unless embedding `libslang` directly in a C++ engine, download official release binaries of `slangc` rather than compiling the entire C++ compiler from scratch, and invoke `slangc` in your Vite/Node/Makefile build step.
2. **Compile Modular `.slang` to `.wgsl` for WebGPU & Three.js**:
   ```bash
   slangc shaders/water.slang -target wgsl -entry computeMain -stage compute -o dist/shaders/water.wgsl
   ```
   Import the generated `.wgsl` statically into your WebGPU pipeline (`device.createShaderModule({ code })`) or Three.js WebGPU custom compute/TSL `wgslFn` wrappers—shipping zero compiler overhead to browser players.
3. **Replace Macro Uber-Shaders with Interfaces**: Define a `interface IMaterialBRDF` or `interface INoiseField` in a shared `.slang` module and specialize entry points cleanly via generic parameters (`void main<M : IMaterialBRDF>(...)`) so the compiler type-checks every permutation once at author time.
4. **Emit Reflection JSON for Automatic Bind-Group Wiring**: Pass `-reflection-json` to `slangc` during build to inspect exact binding indices, struct byte offsets, and push-constant/uniform layouts—eliminating manual JS/C++ ↔ GPU buffer layout mismatches.

## Performance Budget, Trade-offs & Verification

- **Zero Browser Runtime Cost (When Compiled Offline)**: Running `slangc` at build time emits pure `.wgsl` / `.spv` / `.dxil` with zero extra client bundle size. (Shipping the compiler itself in WASM is only worthwhile for browser shader playgrounds/IDEs.)
- **WebGPU Feature Subset Awareness**: Not every HLSL/Vulkan feature (such as bindless descriptor arrays, 64-bit floats, or unrestricted raw pointers) maps directly to baseline WebGPU WGSL. Keep WebGPU shaders within standard storage/uniform buffer bindings and test emitted `.wgsl` early on Chrome, Firefox, and Safari WebGPU backends.
- **Verification Checklist**:
  - Compile every `.slang` entry point with `slangc -target wgsl` (and any secondary native targets) in CI with warnings enabled.
  - Validate generated `.wgsl` through WebGPU `device.createShaderModule()` (checking `getCompilationInfo()` for zero errors/warnings) or `naga`/`tint` CLI validators.
  - Diff struct byte sizes and member offsets from `slangc` reflection output against your TypeScript `Float32Array` / C++ uniform buffer structs to catch 16-byte alignment bugs before rendering.

## Source & Licensing

- **Repository**: [https://github.com/shader-slang/slang](https://github.com/shader-slang/slang)
- **License**: **Unspecified SPDX in GitHub metadata** — inspect and verify the exact upstream `LICENSE` file in `shader-slang/slang` (including any Apache-2.0 / LLVM exception or third-party submodule notices) before redistributing Slang binaries or embedding `libslang` in a commercial product.
