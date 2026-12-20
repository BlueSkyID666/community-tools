---
title: Nvdiffrast
tagline: Modular PyTorch and CUDA differentiable rasterization primitives for inverse rendering, mesh optimization, and multi-view PBR texture baking.
kind: library
category: rendering-lighting
platforms:
  - universal
  - cpp
tags:
  - differentiable-rendering
  - inverse-rendering
  - pytorch
  - cuda
  - rasterization
  - texture-baking
  - mesh-optimization
  - 3d-ai
license: ""
repo_url: https://github.com/NVlabs/nvdiffrast
demo_url: https://nvlabs.github.io/nvdiffrast
image_url: https://raw.githubusercontent.com/NVlabs/nvdiffrast/main/docs/img/teaser.png
install_cmd: pip install setuptools wheel ninja && pip install git+https://github.com/NVlabs/nvdiffrast.git --no-build-isolation
author:
  github: NVlabs
  name: NVIDIA Research (NVlabs)
  url: https://github.com/NVlabs
agent_prompt: |
  Use Nvdiffrast (NVlabs/nvdiffrast) in an offline Python/PyTorch/CUDA asset pipeline for differentiable rasterization, multi-view PBR texture baking, or mesh-silhouette/normal optimization.

  Repository: https://github.com/NVlabs/nvdiffrast
  Documentation: https://nvlabs.github.io/nvdiffrast

  1. Read the repository README and `LICENSE.txt` (Nvidia Source Code License) first—note that Nvdiffrast is NOT MIT/Apache-2.0, so verify non-commercial vs. commercial licensing requirements before integrating it into commercial production pipelines.
  2. Scope Nvdiffrast strictly as an offline PyTorch/CUDA asset-processing library (never a game runtime or browser dependency). Use its four modular primitives (`rasterize`, `interpolate`, `texture`, `antialias`) to project multi-view photos/AI renders onto UV-unwrapped `.glb` meshes, optimize PBR albedo/normal/roughness maps, or refine geometry.
  3. Ask me before installing PyTorch/CUDA/Ninja build tools or running `pip install --no-build-isolation` (which compiles CUDA/OpenGL kernels locally). Choose `RasterizeCudaContext` for pure headless CUDA servers or `RasterizeGLContext` when OpenGL rasterization is available and faster.
  4. Verify with a minimal forward + `loss.backward()` pass confirming non-zero vertex/texture gradients and crisp anti-aliased silhouette edges.
verify_note: Reviewed NVlabs/nvdiffrast README (ACM TOG 2020; PyTorch/CUDA modular differentiable rasterization primitives); Nvidia Source Code License applies.
capabilities:
  - lighting-post-processing
  - global-illumination
  - image-to-3d
  - 3d-modeling
search_terms:
  - photorealistic lighting
  - real-time rendering
  - AI 3D asset generation
  - GLB pipeline
  - differentiable rendering
  - inverse rendering
  - pytorch
  - cuda
  - rasterization
  - texture baking
technology:
  - C++
  - Python
  - Blender
threejs_integration: reference
related:
  - jolteon
  - 3dgrut
  - babylon-js
  - bevy
---

> Open-source project by **[NVlabs](https://github.com/NVlabs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Almost every modern 3D AI pipeline—from multi-view texture projection (`nvdiffrec`, `SyncMVD`, `Hunyuan3D` texture stages) to inverse PBR material recovery and silhouette-guided mesh deformation—relies under the hood on **Nvdiffrast**. Rather than locking you into a monolithic differentiable renderer with hardcoded shading models, Nvdiffrast exposes **four ultra-fast, hardware-accelerated PyTorch/CUDA primitives** (`rasterize`, `interpolate`, `texture`, `antialias`) that let you backpropagate gradients from 2D pixel losses straight into 3D vertex positions, camera poses, and UV-mapped PBR textures at thousands of frames per second.

For Directed Games creators and AI tool builders:
- **Offline PBR Texture Baking & Multi-View Projection:** Take an untextured `.glb` mesh from Blender, **[Sculta](/tools/sculta/)**, or **[Direct3D-V3](/tools/direct3d-v3/)**, and optimize crisp, seamless 2K/4K albedo, normal, roughness, and metallic UV maps directly against multi-view concept art or real photos via PyTorch gradient descent.
- **Game-Ready Mesh Optimization:** Unlike volumetric NeRF pipelines that output messy marching-cubes soups, Nvdiffrast differentiates directly over **standard indexed triangle meshes**—making the outputs natively compatible with Three.js, WebGPU, Godot, Unity, and Unreal without costly conversion steps.

## Key Capabilities & Technical Architecture

- **Four Composable Differentiable Primitives:**
  - `dr.rasterize`: Hardware OpenGL (`RasterizeGLContext`) or pure headless CUDA (`RasterizeCudaContext`) triangle rasterization returning barycentric coordinates, triangle IDs, and analytical screen-space derivatives (`rast_db`) for mipmapping.
  - `dr.interpolate`: Differentiably interpolates arbitrary per-vertex attributes (UVs, normals, tangents, vertex colors) across rasterized pixels.
  - `dr.texture`: Differentiable mipmapped 2D and cubemap texture lookup supporting trilinear/anisotropic filtering gradients so textures optimize cleanly across all mip levels without aliasing.
  - `dr.antialias`: Computes analytical silhouette edge gradients by analytically anti-aliasing boundary pixels—critical for moving 3D mesh vertices to match target silhouettes.
- **PyTorch Native Autograd:** Integrates seamlessly with PyTorch optimizers (`Adam`), perceptual losses (LPIPS/CLIP), and custom Python/CUDA shading functions—write any Cook-Torrance PBR or stylized toon shader directly in PyTorch tensor ops between `interpolate` and `antialias`.
- **Headless Server Ready:** Supports pure CUDA rasterization (`RasterizeCudaContext`) on headless Linux GPU instances without requiring an X11/EGL display context.

## Integration & Implementation Playbook

1. **Install in an Isolated CUDA PyTorch Environment:** Install `setuptools wheel ninja` first, then run `pip install git+https://github.com/NVlabs/nvdiffrast.git --no-build-isolation` so the CUDA C++ extension compiles against your active PyTorch/CUDA toolkit version.
2. **Build a Clean Multi-View Texture Optimizer:** Load a UV-unwrapped mesh (keeping UV seams padded and non-overlapping), rasterize from 6–24 orbiting cameras with `dr.rasterize`, sample trainable `albedo/roughness/normal` tensors via `dr.texture(..., filter_mode='linear-mipmap-linear')`, apply your engine-matched PBR lighting equation, pass through `dr.antialias`, and optimize with Adam + TV/smoothness regularization.
3. **Match Target Engine Color & Normal Conventions:** Ensure your PyTorch PBR shader uses the exact sRGB-to-linear conversion, OpenGL vs. DirectX normal-map Y-flip, and glTF metallic-roughness channel packing (`G=roughness, B=metallic`) used by Three.js/WebGPU or your native engine.
4. **Post-Process & Export:** Export the optimized UV textures as PNG/KTX2, pack them onto the original clean `.glb` via **[glTF-Transform](/tools/gltf-transform/)**, and inspect seam alignment in the Directed GLB Viewer.

## Performance Budget, Trade-offs & Verification

- **Licensing Restriction (Critical):** Nvdiffrast is released under the **Nvidia Source Code License** (`LICENSE.txt`), which is **non-commercial research only** unless you obtain commercial clearance via NVIDIA Research Licensing. Never bundle Nvdiffrast into a commercial game tool or commercial pipeline without legal review.
- **Rasterization Limitations:** Nvdiffrast is a primary-visibility differentiable rasterizer, not a multi-bounce differentiable path tracer; for shadows or indirect illumination in inverse rendering, combine it with shadow maps, split-sum IBL environment maps, or differentiable ray tracers.
- **Verification Checklist:**
  - Verify gradients flow to both interior texture pixels (`dr.texture`) and mesh silhouette vertices (`dr.antialias`) in a 10-iteration sanity test.
  - Inspect UV seam boundaries and higher mipmap levels after optimization to ensure zero bleeding or dead texels outside UV islands.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVlabs/nvdiffrast
- **Documentation:** https://nvlabs.github.io/nvdiffrast
- **Paper:** *Modular Primitives for High-Performance Differentiable Rendering* (Laine et al., ACM TOG 2020)
- **License:** Nvidia Source Code License (`LICENSE.txt` — non-commercial research terms; commercial inquiries require NVIDIA Research Licensing). Sample assets in `samples/data/` carry separate MIT / TurboSquid notices.
