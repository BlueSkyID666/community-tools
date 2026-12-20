---
title: LightweightVK AI Samples
tagline: MIT-licensed Vulkan C++20 open-world samples featuring a 64 km CDLOD landscape, HPG 2025 GPU trees, mesh-shader grass, volumetric clouds, and starter games.
kind: other
category: worlds-terrain
platforms:
  - cpp
  - universal
tags:
  - vulkan
  - cdlod
  - vegetation
  - mesh-shaders
  - volumetric-clouds
  - atmosphere
  - cpp
  - lightweightvk
license: MIT
repo_url: https://github.com/corporateshark/lightweightvk_ai
demo_url: ""
image_url: https://github.com/user-attachments/assets/c5cfb96b-8c4a-4338-bafb-5a496e5fd17e
install_cmd: git clone https://github.com/corporateshark/lightweightvk_ai.git && cd lightweightvk_ai && cmake -B build && cmake --build build
author:
  github: corporateshark
  name: Sergey Kosarevsky
  url: https://github.com/corporateshark
verify_note: Reviewed corporateshark/lightweightvk_ai CMakeLists.txt, MIT LICENSE, 001_GrassField.cpp (9,371-line GPU open-world demo), GAME_TerrainRunner.cpp, and GAME_DungeonCrawler.cpp.
agent_prompt: |
  You are helping a game developer study, build, or adapt rendering techniques from LightweightVK AI Samples (https://github.com/corporateshark/lightweightvk_ai) into a Vulkan C++20 or WebGPU/Three.js project.
  1. Read the repository README, CMakeLists.txt, and MIT LICENSE first. Note that the build automatically bootstraps LightweightVK, GLFW, GLM, ImGui, and KTX-Software via `deploy_deps.py` during CMake configuration.
  2. Ask the user whether they want to compile and run the native Vulkan C++20 demos (`001_GrassField`, `GAME_TerrainRunner`, `GAME_DungeonCrawler`) or extract a specific rendering subsystem (CDLOD terrain, HPG 2025 GPU tree generation, mesh-shader grass, octahedral impostor MSAA cross-fade, Hillaire 2020 atmosphere LUTs, or volumetric clouds) into their own engine or WebGPU/TSL shader stack.
  3. Check the local Vulkan SDK, C++20 compiler, CMake (>= 3.19), Python 3, and GPU mesh-shader support (`VK_EXT_mesh_shader`) before configuring or running builds; ask before bootstrapping third-party dependencies.
  4. When porting techniques from `001_GrassField.cpp` (e.g., to Three.js WebGPU or a custom Vulkan/DX12 renderer), preserve the core architectural invariants: camera-relative rendering, reversed-Z infinite far plane, single shared sun/atmosphere LUT basis, and complementary coverage/dither cross-fading between 3D foliage and octahedral impostors.
  5. Verify native builds by launching the target executable and checking shader compilation, frame times, and visual transitions across LOD boundaries, seasons, and sun elevation angles.
capabilities:
  - volumetric-clouds
  - atmospheric-scattering
  - foliage-vegetation
  - global-illumination
  - shader-vfx
search_terms:
  - realistic weather
  - volumetric atmosphere
  - terrain grass Vulkan
  - real-time rendering samples
technology:
  - C++
  - Vulkan
  - GLSL
threejs_integration: reference
related:
  - solstice
  - rtxgi
  - directed-lighting
  - three-geospatial
---

> Open-source project by **[corporateshark](https://github.com/corporateshark)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building a believable multi-kilometer outdoor world normally means stitching together half a dozen academic papers—terrain LOD, erosion, hydrology, vegetation, impostors, sky scattering, aerial perspective, and volumetric clouds—and fighting seams wherever two systems disagree on lighting or scale.

**LightweightVK AI Samples** (`corporateshark/lightweightvk_ai`), created by Sergey Kosarevsky (author of *3D Graphics Rendering Cookbook* and `LightweightVK`) in collaboration with Claude, packs an astonishing amount of modern AAA outdoor rendering into readable, self-contained C++20/Vulkan source files under the MIT license. Its flagship **`001_GrassField.cpp`** (~9,371 lines) is a complete 64×64 km open-world vegetation, terrain, ecology, sky, and volumetric-cloud reference engine in a single file—paired with two compact single-file game slices (`GAME_TerrainRunner.cpp` and `GAME_DungeonCrawler.cpp`) that show how quickly AI-assisted coding workflows can ship clean real-time graphics on top of a minimal Vulkan abstraction. Even if you ship in **Three.js / WebGPU**, its shader math and architectural blueprints port directly into WGSL and TSL compute/render passes.

## Key Capabilities & Technical Architecture

- **Real-Time GPU Tree Generation (Kuth et al., HPG 2025)**: Generates Weber-Penn stem hierarchies with curvature, clones/splits, phyllotaxis, and crown shapes directly on the GPU; renders branches as cubic Hermite spline tubes with projected-size culling, procedural Worley + fractal Perlin bark normals, Loop-Blinn per-pixel quadratic Bezier leaves, hierarchical wind bending, continuous leaf LOD widening, and full seasonal transitions (budding, autumn, shedding, blossoms, fruit, snow).
- **64×64 km CDLOD Terrain & Hydrology Ecosystem**: Combines a 3,000-step eroded macro relief with a 16×16 km near heightfield (4 m/texel) and 64×64 km far heightfield (32 m/texel) rendered via Strugar (2009) CDLOD quadtree morphing. Computes multiple-flow-direction hydrology, topographic wetness, and aspect/altitude climate zones to drive biome masks (lowland broadleaves, montane mixed forest, subalpine conifers, alpine meadows, fens, and rock outcrops) across spruce, birch, maple, and oak stands.
- **Mesh-Shader Grass (Ghost of Tsushima–Style)**: Task shaders frustum-cull 4×4 m terrain tiles around the camera and pick blade LODs while mesh shaders synthesize blades procedurally from per-tile hashes—storing zero per-blade buffers, targeting ~1 blade per screen pixel, and widening thinned blades at distance to maintain silhouette coverage.
- **GPU-Driven Forest & Flicker-Free Octahedral Impostors**: Scatters 9 tree prototypes (with 4 wind variants) out to 4 km via compute indirect draws. Transitions smoothly from real geometry (out to 150 m) to 12×12 upper-hemisphere octahedral impostors (blending 3 views per pixel, rebaked dynamically as seasons shift) using complementary 4× MSAA sample masks and soft prefiltered coverage instead of harsh alpha testing.
- **Physically Based HDR Atmosphere, Clouds & Post-Processing**: Implements Hillaire (2020) transmittance, multi-scattering, sky-view, and froxel aerial-perspective LUTs; heightmap-marched mountain horizon shadows with penumbrae; curved-planet volumetric clouds (Schneider 2015 Perlin-Worley erosion, half-res temporal ray marching, multi-scattering, RDR2 Bauer 2019 cirrus layer, and cloud shadows/SH sky tinting); Jimenez (2014) bloom; AgX tone mapping; camera-relative rendering; and reversed-Z infinite far plane.
- **Minimal Single-File Game Slices**: Includes `GAME_TerrainRunner.cpp` (321 lines: animated FBM heightfield, finite-difference normals, biome shading, first-person WASD/mouse controller) and `GAME_DungeonCrawler.cpp` (175 lines: orthographic tilemap dungeon crawler with vertex-index quads and push constants) as clean LightweightVK starter patterns.

## Integration & Implementation Playbook

1. **Clone & Configure with Automatic Dependency Bootstrapping**:
   Ensure CMake 3.19+, Python 3, a C++20 compiler, and the Vulkan SDK are installed, then configure:
   ```bash
   git clone https://github.com/corporateshark/lightweightvk_ai.git
   cd lightweightvk_ai
   cmake -B build -DCMAKE_BUILD_TYPE=Release
   cmake --build build --parallel
   ```
   `CMakeLists.txt` invokes `deploy_deps.py` automatically to pull `LightweightVK`, `ktx-software`, `glm`, `imgui`, `glfw`, and helper headers into `third-party/deps/`.
2. **Run the Flagship Landscape & Starter Demos**:
   Launch `001_GrassField` to inspect the 64 km ecosystem, seasonal transitions, volumetric clouds, and impostor cross-fading in real time, or start from `GAME_TerrainRunner` / `GAME_DungeonCrawler` when scaffolding your own LightweightVK C++20 prototype.
3. **Mine Individual Subsystems for Your Own Engine (Vulkan or WebGPU/Three.js)**:
   Because `001_GrassField.cpp` keeps shaders, pipeline setup, and math inline in one file, both human engineers and coding agents can isolate a single technique—such as the Hillaire atmosphere LUTs, octahedral impostor cross-fade math, CDLOD vertex morphing, or volumetric cloud diffusion approximation—and port it straight into WGSL/TSL or another native renderer without hunting across dozens of engine layers.

## Performance Budget, Trade-offs & Verification

- **Hardware Requirements**: `001_GrassField` relies on modern Vulkan capabilities including compute shaders, indirect drawing, 16-bit floating-point HDR targets (`Format_RGBA_F16` with 4× MSAA), and mesh shaders (`VK_EXT_mesh_shader`) for the grass pass; verify your GPU driver supports mesh shaders before running it.
- **Single-File Trade-off**: Keeping 9,371 lines in `001_GrassField.cpp` makes cross-referencing shaders and C++ host buffers effortless for study and AI-assisted iteration, though production games will want to split terrain, vegetation, atmosphere, and cloud passes into modular render-graph stages.
- **Startup Precomputation**: Macro erosion (3,000 steps), CPU hydrology/wetness maps, 3D Perlin-Worley cloud noise volumes, and octahedral tree impostor atlases are generated procedurally at startup—expect an initial warm-up pause on first launch (or serialize those baked textures to KTX2 caches for shipping builds).
- **Verification Checklist**:
  - Confirm `deploy_deps.py` completes cleanly and builds all three targets (`001_GrassField`, `GAME_TerrainRunner`, `GAME_DungeonCrawler`) without missing Vulkan validation errors.
  - Fly across the 150 m tree-to-impostor transition band in `001_GrassField` and verify zero popping or alpha-test shimmer as MSAA sample masks cross-fade.
  - Scrub sun elevation and season parameters to confirm sky SH bounce, mountain horizon shadows, cloud lighting, and rebaked impostor foliage remain coherent.

## Source & Licensing

- **Repository**: [https://github.com/corporateshark/lightweightvk_ai](https://github.com/corporateshark/lightweightvk_ai)
- **Underlying Graphics Library**: [https://github.com/corporateshark/lightweightvk](https://github.com/corporateshark/lightweightvk)
- **License**: MIT — permissive for study, modification, and commercial game development.
