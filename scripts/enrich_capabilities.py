#!/usr/bin/env python3
"""Enrich community-tools/tools/*.md frontmatter with semantic capability metadata.

Populates:
  - capabilities        (canonical capability slugs for capability pages & search)
  - search_terms        (natural-language developer goals & synonyms)
  - technology          (concrete APIs/languages/engines)
  - threejs_integration (ready | adaptation | reference | experimental | incompatible)
  - feature_compat      (feature-level WebGPU/Three.js status where nuanced)
  - related             (complementary or comparable slugs in Directed Games)
  - benchmarks          (optional concise verified performance note)

Safe to re-run (idempotent); replaces previously generated semantic keys only
and preserves hand-authored prose and multiline agent_prompt blocks verbatim.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
import yaml

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"

# Hand-curated precision metadata for flagship, nuanced, and cross-engine tools.
CURATED: dict[str, dict] = {
    "solstice": {
        "capabilities": ["volumetric-clouds", "cloud-shadows", "dynamic-sky", "atmospheric-scattering", "weather-precipitation"],
        "search_terms": ["realistic weather", "AAA skies", "moving cloud cover", "cloud shadows on terrain", "volumetric cloud coverage", "atmospheric realism"],
        "technology": ["WebGPU", "WGSL", "Rust"],
        "threejs_integration": "reference",
        "feature_compat": {"volumetric-clouds": "requires-port", "cloud-shadows": "requires-port", "coverage-cdf": "requires-port"},
        "related": ["three-geospatial", "cloud-lab", "directed-lighting", "threejs-skills"],
        "benchmarks": "16-tap midpoint sun-ray optical depth into RGBA16F shadow map + 256-bin GPU coverage histogram.",
    },
    "anywater": {
        "capabilities": ["ocean-water", "fluid-simulation", "shader-vfx", "lighting-post-processing", "worlds-terrain", "gameplay-physics"],
        "search_terms": ["realistic ocean water", "underwater caustics", "Snell's window refraction", "buoyant camera", "boat buoyancy physics", "Three.js FFT ocean", "Unreal Engine 5 ocean HLSL", "Blender ocean shader", "cross-renderer wave sync", "seawall wave splash"],
        "technology": ["Three.js", "WebGL", "GLSL", "HLSL", "Unreal Engine", "Blender", "Python", "JavaScript"],
        "threejs_integration": "adaptation",
        "feature_compat": {"threejs-webgl": "native", "webgpu-tsl": "requires-port", "underwater-caustics": "webgl-only", "buoyancy-physics": "native", "unreal-hlsl": "native"},
        "related": ["directed-ocean", "webgpu-ocean", "crest", "threejs-skills"],
        "benchmarks": "4-cascade GPU FFT ocean (Harbor/Windsea/Squall), 1.38 cm max cross-renderer height transfer error across 24M samples, 175-column boat buoyancy.",
    },
    "three-geospatial": {
        "capabilities": ["atmospheric-scattering", "volumetric-clouds", "dynamic-sky", "aerial-perspective", "planetary-rendering"],
        "search_terms": ["realistic weather", "photorealistic sky", "Rayleigh Mie scattering", "Three.js clouds", "orbital to ground atmosphere", "flight sim sky"],
        "technology": ["Three.js", "TypeScript", "WebGPU", "WebGL", "TSL"],
        "threejs_integration": "ready",
        "feature_compat": {"atmospheric-scattering": "native", "aerial-perspective": "native", "volumetric-clouds": "experimental", "3d-tiles": "native"},
        "related": ["solstice", "cloud-lab", "directed-lighting", "threejs-skills"],
        "benchmarks": "Precomputed Bruneton atmosphere LUTs native on WebGPURenderer; @takram/three-clouds WebGPU rewrite in progress.",
    },
    "cloud-lab": {
        "capabilities": ["volumetric-clouds", "cloud-shadows", "dynamic-sky", "procedural-weather"],
        "search_terms": ["cumulus clouds", "realistic weather", "raymarched clouds", "moving cloud cover", "temporal cloud stability"],
        "technology": ["Three.js", "WebGL", "GLSL", "JavaScript"],
        "threejs_integration": "adaptation",
        "feature_compat": {"volumetric-clouds": "webgl-only", "ellipsoid-scaffold": "native", "temporal-stability-tests": "native"},
        "related": ["solstice", "three-geospatial", "directed-lighting", "threejs-skills"],
        "benchmarks": "112x80x112 8-bit 3D scaffold volume with automated 16x13 wisp temporal-stability regression harness.",
    },
    "threejs-skills": {
        "capabilities": ["agent-skills", "volumetric-clouds", "weather-precipitation", "dynamic-sky", "foliage-vegetation", "ocean-water", "global-illumination", "physics-vehicles", "character-controller", "procedural-cities"],
        "search_terms": ["Three.js r187 WebGPU", "TSL materials", "realistic weather", "blizzard snow rain", "photo sky dome", "clustered forward lighting", "Jolt driving", "parallax building window interiors", "megacity facades", "far terrain canopy ambient occlusion", "Gerstner ocean planar reflection"],
        "technology": ["Three.js", "WebGPU", "TSL", "Jolt Physics", "JavaScript"],
        "threejs_integration": "ready",
        "feature_compat": {"tsl-materials": "native", "clustered-lighting": "native", "snow-weather": "native", "ocean-water": "native", "indirect-lighting": "experimental"},
        "related": ["directed-lighting", "directed-ocean", "directed-desert", "three-geospatial"],
        "benchmarks": "30 Three.js 0.187 WebGPU skills; 64k-flake GPU compute blizzard, 1,500+ clustered lights, 3x3 streamed Jolt terrain.",
    },
    "humanoit": {
        "capabilities": ["character-sculpting", "hair-groom", "cloth-simulation", "skeletal-rigging", "animation-export"],
        "search_terms": ["3D character creator", "realistic characters", "strand hair grooming", "2D garment patterns", "MetaHuman alternative", "Marvelous Designer open source"],
        "technology": ["Three.js", "WebGL", "React", "Node.js", "MCP"],
        "threejs_integration": "ready",
        "feature_compat": {"glb-export": "native", "character-sculpting": "native", "cloth-simulation": "experimental", "mcp-control": "native"},
        "related": ["charbaby", "mesh-2-hair", "meshtailor", "nedo"],
        "benchmarks": "Browser Three.js 0.181 editor exporting rigged GLB, neutral animation-rig GLB, OBJ, and CSV measurements.",
    },
    "charbaby": {
        "capabilities": ["character-sculpting", "image-to-3d", "hair-groom", "skeletal-rigging", "skin-shading"],
        "search_terms": ["photo to 3D character", "realistic human avatar", "commercial-safe character pipeline", "CC0 character mesh"],
        "technology": ["Python", "Blender", "Rust", "Three.js", "WebGPU", "MCP"],
        "threejs_integration": "ready",
        "feature_compat": {"glb-export": "native", "webgpu-skin-materials": "experimental", "mcp-server": "native"},
        "related": ["humanoit", "mesh-2-hair", "charactergen", "unirig"],
    },
    "mesh-2-hair": {
        "capabilities": ["hair-groom", "cloth-simulation", "strand-hair", "xpbd-physics"],
        "search_terms": ["realistic hair", "3D hair grooming", "facial hair beard", "WebGPU hair strands", "UE5 Alembic groom"],
        "technology": ["Three.js", "WebGPU", "TSL", "TypeScript"],
        "threejs_integration": "ready",
        "feature_compat": {"webgpu-strands": "native", "xpbd-hair-physics": "native", "glb-export": "native", "alembic-export": "native"},
        "related": ["frostbitten-hair-webgpu", "humanoit", "charbaby", "rtxcr"],
        "benchmarks": "120 Hz grooming brushes + 60 Hz GPU FTL-XPBD guide solver skinned via RGBA32F DataTexture.",
    },
    "frostbitten-hair-webgpu": {
        "capabilities": ["hair-groom", "strand-hair", "webgpu-optimization", "shader-vfx"],
        "search_terms": ["WebGPU strand hair", "photorealistic hair rendering", "Frostbite hair", "anisotropic Marschner hair"],
        "technology": ["WebGPU", "WGSL", "TypeScript"],
        "threejs_integration": "reference",
        "feature_compat": {"strand-rendering": "requires-port", "webgpu-compute": "native"},
        "related": ["mesh-2-hair", "rtxcr", "humanoit", "charbaby"],
    },
    "nedo": {
        "capabilities": ["cloth-simulation", "garment-draping", "character-realism"],
        "search_terms": ["realistic clothing", "neural cloth simulation", "garment draping", "wrinkle deformation"],
        "technology": ["Python", "PyTorch", "CUDA"],
        "threejs_integration": "reference",
        "feature_compat": {"cloth-simulation": "requires-port"},
        "related": ["meshtailor", "humanoit", "pages", "newton"],
    },
    "meshtailor": {
        "capabilities": ["cloth-simulation", "garment-draping", "character-realism", "mesh-processing"],
        "search_terms": ["fit clothing to character", "garment fitting", "outfit rigging", "character wardrobe"],
        "technology": ["Python", "Blender", "Three.js"],
        "threejs_integration": "ready",
        "related": ["nedo", "humanoit", "meshshears", "meshgrip"],
    },
    "rtxcr": {
        "capabilities": ["character-realism", "skin-shading", "hair-groom", "subsurface-scattering"],
        "search_terms": ["photorealistic skin", "subsurface scattering", "realistic eyes", "AAA character rendering"],
        "technology": ["C++", "HLSL", "DirectX 12", "Vulkan"],
        "threejs_integration": "reference",
        "feature_compat": {"subsurface-scattering": "requires-port", "hair-shading": "requires-port"},
        "related": ["frostbitten-hair-webgpu", "mesh-2-hair", "humanoit", "rtxgi"],
    },
    "living-trees": {
        "capabilities": ["foliage-vegetation", "wind-simulation", "procedural-trees", "leaf-physics"],
        "search_terms": ["realistic vegetation", "wind blown trees", "procedural trees", "swaying leaves", "forest wind simulation"],
        "technology": ["Three.js", "WebGL", "JavaScript"],
        "threejs_integration": "adaptation",
        "feature_compat": {"threejs-webgl": "native", "webgpu-tsl": "requires-port", "headless-simulation": "native"},
        "related": ["ez-tree", "procthreetree", "directed-desert", "threejs-skills"],
        "benchmarks": "Pure ES modules with worker-audited leaf contact resolution across 4 tree species.",
    },
    "ez-tree": {
        "capabilities": ["foliage-vegetation", "procedural-trees", "wind-simulation"],
        "search_terms": ["Three.js procedural trees", "realistic trees", "forest foliage", "tree generator"],
        "technology": ["Three.js", "JavaScript", "WebGL"],
        "threejs_integration": "ready",
        "feature_compat": {"threejs-geometry": "native", "wind-shader": "requires-port"},
        "related": ["living-trees", "procthreetree", "terrain3d-scatter", "directed-desert"],
    },
    "procthreetree": {
        "capabilities": ["foliage-vegetation", "procedural-trees", "wind-simulation"],
        "search_terms": ["procedural trees", "forest generation", "tree meshes Three.js"],
        "technology": ["Three.js", "TypeScript"],
        "threejs_integration": "ready",
        "related": ["ez-tree", "living-trees", "directed-desert"],
    },
    "terrain3d-scatter": {
        "capabilities": ["foliage-vegetation", "procedural-terrain", "wind-simulation", "lod-impostors", "rivers-roads"],
        "search_terms": ["procedural foliage scattering", "impostor LODs", "Godot terrain vegetation", "roads and rivers", "open world biome scatter"],
        "technology": ["Godot", "C++", "GDExtension"],
        "threejs_integration": "reference",
        "feature_compat": {"godot-terrain3d": "native", "impostor-baking": "requires-port"},
        "related": ["living-trees", "directed-desert", "hydraulic-erosion", "scatter"],
        "benchmarks": "Worker-threaded 32m cell scattering directly into Terrain3D native instancer with baked impostors.",
    },
    "hydraulic-erosion": {
        "capabilities": ["procedural-terrain", "hydraulic-erosion", "heightmaps"],
        "search_terms": ["realistic terrain erosion", "hydraulic erosion heightmap", "mountain canyons", "procedural landscape"],
        "technology": ["C#", "Unity", "HLSL", "Compute Shaders"],
        "threejs_integration": "reference",
        "feature_compat": {"compute-erosion": "requires-port"},
        "related": ["directed-desert", "rootcause", "terrain3d-scatter", "world-machine"],
    },
    "rootcause": {
        "capabilities": ["procedural-terrain", "hydraulic-erosion", "worlds-terrain", "biome-generation"],
        "search_terms": ["realistic terrain", "tectonic erosion", "procedural landscapes", "heightmap generator"],
        "technology": ["Rust", "WebAssembly", "Three.js"],
        "threejs_integration": "ready",
        "related": ["hydraulic-erosion", "directed-desert", "terrain3d-scatter"],
    },
    "gmshaders-radiance-cascades": {
        "capabilities": ["global-illumination", "real-time-gi", "lighting-post-processing", "webgpu-optimization"],
        "search_terms": ["radiance cascades GI", "2D 3D global illumination", "real-time bounce lighting", "photorealistic lighting"],
        "technology": ["GLSL", "WGSL", "WebGPU"],
        "threejs_integration": "reference",
        "feature_compat": {"radiance-cascades": "requires-port"},
        "related": ["rtxgi", "directed-lighting", "voxel-cone-tracing", "rtxdi"],
    },
    "rtxgi": {
        "capabilities": ["global-illumination", "ddgi", "real-time-gi", "reflections"],
        "search_terms": ["DDGI dynamic diffuse global illumination", "real-time bounce light", "AAA global illumination", "photorealistic interiors"],
        "technology": ["C++", "HLSL", "DirectX 12", "Vulkan"],
        "threejs_integration": "reference",
        "feature_compat": {"ddgi-probes": "requires-port"},
        "related": ["directed-lighting", "rtxdi", "gmshaders-radiance-cascades", "voxel-cone-tracing"],
    },
    "rtxdi": {
        "capabilities": ["global-illumination", "restir", "many-lights", "lighting-post-processing"],
        "search_terms": ["ReSTIR direct illumination", "thousands of dynamic lights", "photorealistic city lighting", "ray traced shadows"],
        "technology": ["C++", "HLSL", "DirectX 12", "Vulkan"],
        "threejs_integration": "reference",
        "feature_compat": {"restir-di": "requires-port"},
        "related": ["rtxgi", "directed-lighting", "threejs-skills", "three-gpu-pathtracer"],
    },
    "voxel-cone-tracing": {
        "capabilities": ["global-illumination", "reflections", "ambient-occlusion"],
        "search_terms": ["VXGI voxel cone tracing", "real-time diffuse GI", "specular reflections"],
        "technology": ["C++", "GLSL", "OpenGL"],
        "threejs_integration": "reference",
        "related": ["rtxgi", "directed-lighting", "gmshaders-radiance-cascades"],
    },
    "three-gpu-pathtracer": {
        "capabilities": ["global-illumination", "ray-tracing", "reflections", "lighting-post-processing"],
        "search_terms": ["Three.js path tracing", "photorealistic rendering", "progressive GI", "accurate reflections refractions"],
        "technology": ["Three.js", "WebGL", "GLSL", "TypeScript"],
        "threejs_integration": "adaptation",
        "feature_compat": {"threejs-webgl": "native", "webgpu": "experimental"},
        "related": ["directed-lighting", "three-mesh-bvh", "rtxgi", "postprocessing"],
    },
    "postprocessing": {
        "capabilities": ["lighting-post-processing", "bloom-tonemapping", "ambient-occlusion", "anti-aliasing"],
        "search_terms": ["cinematic post-processing", "Three.js bloom SSAO", "color grading LUT", "tone mapping DOF"],
        "technology": ["Three.js", "WebGL", "TypeScript"],
        "threejs_integration": "adaptation",
        "feature_compat": {"threejs-webgl": "native", "webgpu": "unsupported"},
        "related": ["directed-lighting", "threejs-skills", "three-gpu-pathtracer"],
    },
    "openfracture": {
        "capabilities": ["destruction-fracture", "mesh-cutting", "voronoi-fracture", "physics-interaction"],
        "search_terms": ["destructible buildings", "real-time mesh fracture", "Voronoi shattering", "breakable props", "environmental destruction"],
        "technology": ["C#", "Unity"],
        "threejs_integration": "reference",
        "feature_compat": {"voronoi-fracture": "requires-port"},
        "related": ["three-bvh-csg", "meshshears", "manifold", "rapier"],
    },
    "three-bvh-csg": {
        "capabilities": ["destruction-fracture", "mesh-cutting", "boolean-csg", "environmental-interaction"],
        "search_terms": ["real-time boolean cutting", "destructible walls", "Three.js CSG", "slice meshes", "carve craters"],
        "technology": ["Three.js", "TypeScript", "JavaScript"],
        "threejs_integration": "ready",
        "feature_compat": {"threejs-geometry": "native", "webgpu-compatible": "native"},
        "related": ["three-mesh-bvh", "openfracture", "manifold", "meshshears"],
    },
    "three-mesh-bvh": {
        "capabilities": ["webgpu-optimization", "ray-tracing", "spatial-acceleration", "collision-detection"],
        "search_terms": ["fast raycasting Three.js", "BVH acceleration", "mesh collision", "WebGPU scene optimization"],
        "technology": ["Three.js", "TypeScript", "JavaScript"],
        "threejs_integration": "ready",
        "feature_compat": {"bvh-raycast": "native", "webgpu-compatible": "native"},
        "related": ["three-bvh-csg", "three-gpu-pathtracer", "instanced-mesh", "meshoptimizer"],
    },
    "instanced-mesh": {
        "capabilities": ["webgpu-optimization", "gpu-culling", "instancing", "lod-impostors"],
        "search_terms": ["frustum culling Three.js", "InstancedMesh LOD", "draw call reduction", "millions of instances", "WebGPU instancing LOD"],
        "technology": ["Three.js", "WebGPU", "WebGL", "TypeScript"],
        "threejs_integration": "ready",
        "feature_compat": {"instanced-lod": "native", "frustum-culling": "native", "webgpu": "native"},
        "related": ["three-mesh-bvh", "meshoptimizer", "gpusorting", "directed-desert"],
    },
    "gpusorting": {
        "capabilities": ["webgpu-optimization", "gpu-compute", "particle-sorting"],
        "search_terms": ["GPU radix sort", "WebGPU compute sorting", "Gaussian splat sorting", "transparency sorting"],
        "technology": ["HLSL", "WGSL", "WebGPU", "DirectX 12"],
        "threejs_integration": "reference",
        "feature_compat": {"radix-sort-compute": "requires-port"},
        "related": ["instanced-mesh", "meshoptimizer", "brush", "three-quarks"],
    },
    "littlecity-io": {
        "capabilities": ["procedural-cities", "living-cities", "level-design", "urban-generation"],
        "search_terms": ["procedural city generator", "desert city buildings", "urban street layout", "city blocks"],
        "technology": ["JavaScript", "Three.js", "WebGL"],
        "threejs_integration": "adaptation",
        "related": ["wavefunctioncollapse", "ai-town", "rvo2", "threejs-skills"],
    },
    "ai-town": {
        "capabilities": ["crowd-npcs", "living-cities", "llm-npcs", "narrative-dialogue"],
        "search_terms": ["ambient NPCs", "AI town simulation", "autonomous villagers", "living city agents"],
        "technology": ["TypeScript", "Convex", "JavaScript"],
        "threejs_integration": "adaptation",
        "related": ["rvo2", "recast-navigation-js", "littlecity-io", "tracery"],
    },
    "rvo2": {
        "capabilities": ["crowd-npcs", "living-cities", "crowd-steering", "navmesh-pathfinding"],
        "search_terms": ["crowd simulation", "ambient pedestrian NPCs", "collision avoidance steering", "living city crowds"],
        "technology": ["C++", "WebAssembly"],
        "threejs_integration": "adaptation",
        "related": ["recast-navigation-js", "recastnavigation", "ai-town", "godot-steering-ai-framework"],
    },
    "recast-navigation-js": {
        "capabilities": ["navmesh-pathfinding", "crowd-npcs", "living-cities", "gameplay-physics"],
        "search_terms": ["Three.js navmesh", "NPC pathfinding", "crowd navigation", "AI agents in cities"],
        "technology": ["TypeScript", "WebAssembly", "Three.js"],
        "threejs_integration": "ready",
        "feature_compat": {"navmesh-gen": "native", "crowd-steering": "native", "threejs": "native"},
        "related": ["rvo2", "recastnavigation", "ai-town", "three-mesh-bvh"],
    },
    "folio-2025": {
        "capabilities": ["foliage-vegetation", "wind-simulation", "shader-vfx", "webgpu-optimization", "physics-vehicles"],
        "search_terms": ["Bruno Simon Three.js WebGPU", "stylized grass wind", "TSL shaders", "photorealistic WebGPU showcase"],
        "technology": ["Three.js", "WebGPU", "TSL", "Rapier", "JavaScript"],
        "threejs_integration": "ready",
        "feature_compat": {"tsl-shaders": "native", "webgpu": "native", "rapier-physics": "native"},
        "related": ["threejs-skills", "directed-lighting", "directed-desert", "living-trees"],
    },
    "lightweightvk-ai": {
        "capabilities": ["volumetric-clouds", "atmospheric-scattering", "foliage-vegetation", "global-illumination", "shader-vfx"],
        "search_terms": ["realistic weather", "volumetric atmosphere", "terrain grass Vulkan", "real-time rendering samples"],
        "technology": ["C++", "Vulkan", "GLSL"],
        "threejs_integration": "reference",
        "related": ["solstice", "rtxgi", "directed-lighting", "three-geospatial"],
    },
    "meshoptimizer": {
        "capabilities": ["webgpu-optimization", "mesh-processing", "lod-impostors", "glb-compression"],
        "search_terms": ["meshlet optimization", "vertex cache LOD", "GLB compression", "WebGPU geometry performance"],
        "technology": ["C++", "WebAssembly", "JavaScript"],
        "threejs_integration": "ready",
        "feature_compat": {"wasm-decoder": "native", "lod-simplifier": "native", "meshlets": "native"},
        "related": ["gltf-transform", "instanced-mesh", "three-mesh-bvh", "draco"],
    },
    "gltf-transform": {
        "capabilities": ["webgpu-optimization", "glb-compression", "mesh-processing", "textures-materials"],
        "search_terms": ["optimize GLB for web", "KTX2 texture compression", "meshopt Draco pipeline", "reduce draw calls"],
        "technology": ["TypeScript", "Node.js", "JavaScript"],
        "threejs_integration": "ready",
        "related": ["meshoptimizer", "ktx-software", "draco", "instanced-mesh"],
    },
    "ktx-software": {
        "capabilities": ["webgpu-optimization", "textures-materials", "gpu-textures"],
        "search_terms": ["KTX2 Basis Universal textures", "VRAM compression WebGPU", "fast web texture loading"],
        "technology": ["C++", "WebAssembly", "CLI"],
        "threejs_integration": "ready",
        "related": ["gltf-transform", "meshoptimizer", "three-js"],
    },
    "pbr-surface-library": {
        "capabilities": ["textures-materials", "pbr-materials", "surface-library", "photorealistic-environments", "worlds-terrain", "level-design"],
        "search_terms": ["free PBR materials", "tileable PBR textures", "surface library", "16-bit height maps", "packed ARM textures", "Three.js PBR materials", "Unreal Engine PBR textures", "Blender glTF materials", "MIT licensed textures", "JSON API material catalog"],
        "technology": ["Three.js", "WebGL", "JavaScript", "Python", "Node.js", "glTF", "Unreal Engine", "Blender"],
        "threejs_integration": "ready",
        "feature_compat": {"threejs-pbr": "native", "webgpu-tsl": "native", "gltf-export": "native", "unreal-arm": "native", "json-api": "native"},
        "related": ["material-maker", "ktx-software", "gltf-transform", "directed-lighting"],
        "benchmarks": "667 tileable 1024/1536px PBR materials (10 kinds, 13 scene collections) with 16-bit height maps; 24 SHA-256 verified release packs (~7.28 GB total) + keyless static JSON API.",
    },
    "handcraft": {
        "capabilities": ["skeletal-rigging", "animation-export", "hand-animation", "character-realism", "retargeting", "environmental-interaction"],
        "search_terms": ["hand animations library", "finger rigging animations", "60 fps hand motions", "glTF GLB hand animations", "Three.js hand retargeting", "Unreal Engine 5 hand animations", "Blender hand animation library", "prop grip hand animations", "climbing rope stylus hand clips", "MIT licensed animation library"],
        "technology": ["Three.js", "glTF", "JavaScript", "Blender", "Unreal Engine", "Python", "Node.js"],
        "threejs_integration": "ready",
        "feature_compat": {"glb-export": "native", "webgpu-tsl": "native", "browser-retargeting": "native", "blender-library": "native", "unreal-plugin": "native"},
        "related": ["meshgrip", "three-vrm", "unirig", "ozz-animation", "gltf-transform"],
        "benchmarks": "64 sided hand animations (128 clips + climbing recovery) at 60 fps across 8 groups with millimeter-audited contact gaps and browser GLB retargeting.",
    },
    "three-custom-shader-material": {
        "capabilities": ["shader-vfx", "lighting-post-processing", "textures-materials"],
        "search_terms": ["extend Three.js PBR material", "custom vertex fragment shader", "stylized water foliage shader"],
        "technology": ["Three.js", "WebGL", "TypeScript"],
        "threejs_integration": "adaptation",
        "feature_compat": {"threejs-webgl": "native", "webgpu-tsl": "unsupported"},
        "related": ["threejs-skills", "three-js", "postprocessing"],
    },
    "wavefunctioncollapse": {
        "capabilities": ["procedural-cities", "level-design", "dungeon-generation"],
        "search_terms": ["Wave Function Collapse", "procedural buildings", "tile-based city dungeon generator"],
        "technology": ["C#", "Algorithms"],
        "threejs_integration": "reference",
        "related": ["littlecity-io", "threejs-procedural-dungeon", "hauberk", "workbench"],
    },
    "rapier": {
        "capabilities": ["gameplay-physics", "destruction-fracture", "environmental-interaction", "character-controller"],
        "search_terms": ["Three.js WASM physics", "rigid body collisions", "destructible props physics", "fast Rust physics"],
        "technology": ["Rust", "WebAssembly", "TypeScript"],
        "threejs_integration": "ready",
        "feature_compat": {"wasm-physics": "native", "threejs": "native"},
        "related": ["joltphysics", "newton", "threejs-skills", "openfracture"],
    },
    "joltphysics": {
        "capabilities": ["gameplay-physics", "physics-vehicles", "character-controller", "environmental-interaction"],
        "search_terms": ["AAA physics engine", "Jolt WASM vehicles", "character controller physics", "rigid body simulation"],
        "technology": ["C++", "WebAssembly"],
        "threejs_integration": "ready",
        "feature_compat": {"wasm-compat": "native", "vehicles": "native", "character-virtual": "native"},
        "related": ["threejs-skills", "rapier", "newton", "box2d"],
    },
}

# Category -> baseline capabilities + developer search terms
CATEGORY_DEFAULTS: dict[str, tuple[list[str], list[str]]] = {
    "modeling-cad": (["3d-modeling", "procedural-geometry"], ["3D asset creation", "parametric modeling"]),
    "mesh-processing": (["mesh-processing", "webgpu-optimization"], ["mesh repair", "LOD decimation"]),
    "rigging-animation": (["skeletal-rigging", "animation-export"], ["character animation", "skeletal rigging"]),
    "textures-materials": (["textures-materials", "pbr-materials"], ["PBR textures", "procedural materials"]),
    "clothing": (["cloth-simulation", "garment-draping"], ["realistic clothing", "cloth simulation"]),
    "hair-groom": (["hair-groom", "strand-hair"], ["realistic hair", "hair grooming"]),
    "worlds-terrain": (["procedural-terrain", "worlds-terrain"], ["open world terrain", "procedural environments"]),
    "level-design": (["level-design", "procedural-cities"], ["level design", "procedural worlds"]),
    "rendering-lighting": (["lighting-post-processing", "global-illumination"], ["photorealistic lighting", "real-time rendering"]),
    "shaders-vfx": (["shader-vfx", "lighting-post-processing"], ["real-time shaders", "visual effects"]),
    "vector-2d": (["vector-2d", "2d-graphics"], ["2D vector graphics", "SVG CAD"]),
    "ui-hud": (["ui-hud", "ui-text"], ["game UI", "HUD rendering"]),
    "video-storyboard": (["video-storyboard", "ai-workflows"], ["AI storyboarding", "game trailers"]),
    "narrative-dialogue": (["narrative-dialogue", "crowd-npcs"], ["branching dialogue", "game narrative"]),
    "audio-sfx": (["spatial-audio", "procedural-audio"], ["3D spatial audio", "procedural sound effects"]),
    "agent-guardrails": (["agent-skills", "agent-guardrails"], ["coding agent skills", "AI game dev"]),
    "cli-pipeline": (["cli-pipeline", "webgpu-optimization"], ["game engine architecture", "profiling pipeline"]),
    "gameplay-physics": (["gameplay-physics", "environmental-interaction"], ["game physics", "gameplay systems"]),
}

# Keyword -> extra capabilities & search terms
KEYWORD_RULES: list[tuple[str, list[str], list[str]]] = [
    (r"\bcloud|cumulus|overcast\b", ["volumetric-clouds", "cloud-shadows"], ["realistic weather", "moving cloud cover"]),
    (r"\bweather|rain|snow|blizzard|storm|wind\b", ["weather-precipitation", "wind-simulation"], ["realistic weather", "dynamic weather"]),
    (r"\bsky|atmosphere|atmospheric|rayleigh|mie|sunset\b", ["dynamic-sky", "atmospheric-scattering"], ["photorealistic sky", "atmospheric scattering"]),
    (r"\bocean|water|fluid|wave|buoyancy|fft\b", ["ocean-water", "fluid-simulation"], ["realistic water", "ocean waves"]),
    (r"\berosion|hydraulic|heightmap|terrain|planet|voxel\b", ["procedural-terrain", "hydraulic-erosion"], ["procedural terrain", "erosion landscape"]),
    (r"\btree|foliage|grass|forest|plant|vegetation|biome\b", ["foliage-vegetation", "wind-simulation"], ["realistic vegetation", "procedural foliage"]),
    (r"\bglobal illumination|ddgi|restir|radiance cascade|path ?trac|ray ?trac|voxel cone\b", ["global-illumination", "ray-tracing", "reflections"], ["global illumination", "photorealistic lighting"]),
    (r"\bshadow|bloom|tone ?map|ssao|gtao|post-?process|volumetric|fog\b", ["lighting-post-processing", "reflections"], ["cinematic lighting", "post-processing"]),
    (r"\bgaussian splat|3dgs|nerf\b", ["gaussian-splatting", "photorealistic-environments"], ["photorealistic 3D scenes", "Gaussian splatting"]),
    (r"\bhair|groom|strand|eyebrow|beard\b", ["hair-groom", "character-realism"], ["realistic hair", "character hair"]),
    (r"\bcloth|garment|fabric|drap|xpbd\b", ["cloth-simulation", "character-realism"], ["realistic cloth", "garment simulation"]),
    (r"\bcharacter|avatar|face|skin|subsurface|vrm|humanoid|rig\b", ["character-realism", "skeletal-rigging"], ["realistic characters", "3D avatars"]),
    (r"\bcity|urban|building|street|architecture|dungeon|wfc\b", ["procedural-cities", "living-cities"], ["procedural cities", "urban environments"]),
    (r"\bnpc|crowd|steering|flocking|navmesh|pathfind|behavior tree|llm\b", ["crowd-npcs", "navmesh-pathfinding", "living-cities"], ["ambient NPCs", "crowd simulation"]),
    (r"\bfracture|destruct|shatter|voronoi|csg|boolean|cut|slice|deform\b", ["destruction-fracture", "environmental-interaction"], ["destructible environments", "real-time fracture"]),
    (r"\binstanc|cull|meshlet|lod|impostor|radix sort|bvh|ktx2|meshopt|draco|profil\b", ["webgpu-optimization", "lod-impostors"], ["WebGPU performance", "draw call optimization"]),
    (r"\bimage-to-3d|text-to-3d|multi-view|comfyui|glb\b", ["image-to-3d", "3d-modeling"], ["AI 3D asset generation", "GLB pipeline"]),
    (r"\bnetcode|rollback|multiplayer|replication|webrtc\b", ["netcode-multiplayer", "gameplay-physics"], ["multiplayer netcode", "rollback sync"]),
    (r"\baudio|sound|reverb|synth|music|dsp\b", ["spatial-audio", "procedural-audio"], ["spatial audio", "procedural SFX"]),
]

PLATFORM_TECH = {
    "threejs": "Three.js",
    "webgpu": "WebGPU",
    "webgl": "WebGL",
    "godot": "Godot",
    "unity": "Unity",
    "unreal": "Unreal Engine",
    "rust": "Rust",
    "cpp": "C++",
}

TECH_PATTERNS = [
    (r"\btsl\b", "TSL"),
    (r"\bwgsl\b", "WGSL"),
    (r"\bglsl\b", "GLSL"),
    (r"\bhlsl\b", "HLSL"),
    (r"\btypescript\b|\b\.ts\b", "TypeScript"),
    (r"\bjavascript\b|\bnpm\b|\besm\b", "JavaScript"),
    (r"\bwebassembly\b|\bwasm\b", "WebAssembly"),
    (r"\bpython\b|\bpytorch\b|\bpip\b", "Python"),
    (r"\bblender\b", "Blender"),
    (r"\bvulkan\b", "Vulkan"),
    (r"\bdirectx|dx12|d3d12\b", "DirectX 12"),
    (r"\bcomfyui\b", "ComfyUI"),
    (r"\bc#\b|\bdotnet\b", "C#"),
]


def infer_integration(fm: dict, text_lower: str) -> str:
    plats = [str(p).lower() for p in (fm.get("platforms") or [])]
    kind = str(fm.get("kind") or "").lower()
    if "threejs" in plats:
        if "webgpu" in plats or "tsl" in text_lower or kind in ("skill", "tool", "workflow"):
            return "ready"
        if "webgl" in plats:
            return "adaptation"
        return "ready"
    if "webgpu" in plats and ("javascript" in text_lower or "typescript" in text_lower or "npm" in text_lower):
        return "ready"
    if "wasm" in text_lower or "webassembly" in text_lower or "npm install" in str(fm.get("install_cmd") or "").lower():
        return "ready"
    if "universal" in plats and kind in ("tool", "workflow", "skill"):
        return "ready"
    if any(p in plats for p in ("godot", "unity", "unreal", "cpp", "rust")):
        return "reference"
    return "adaptation"


def infer_technology(fm: dict, text_lower: str) -> list[str]:
    tech: list[str] = []
    for p in fm.get("platforms") or []:
        t = PLATFORM_TECH.get(str(p).lower())
        if t and t not in tech:
            tech.append(t)
    for pat, label in TECH_PATTERNS:
        if re.search(pat, text_lower) and label not in tech:
            tech.append(label)
    return tech[:8]


def infer_capabilities_and_terms(fm: dict, text_lower: str) -> tuple[list[str], list[str]]:
    cat = str(fm.get("category") or "").lower()
    base_caps, base_terms = CATEGORY_DEFAULTS.get(cat, ([], []))
    caps = list(base_caps)
    terms = list(base_terms)

    for pat, extra_caps, extra_terms in KEYWORD_RULES:
        if re.search(pat, text_lower):
            for c in extra_caps:
                if c not in caps:
                    caps.append(c)
            for t in extra_terms:
                if t.lower() not in {x.lower() for x in terms}:
                    terms.append(t)

    # Add clean tag-derived search phrases if room remains
    for tag in fm.get("tags") or []:
        phrase = str(tag).replace("-", " ").strip()
        if len(phrase) >= 3 and phrase.lower() not in {x.lower() for x in terms}:
            terms.append(phrase)

    return caps[:8], terms[:10]


def parse_split(raw: str) -> tuple[str, dict, str]:
    lines = raw.splitlines()
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Missing closing ---")
    fm_text = "\n".join(lines[1:end_idx])
    body = "\n".join(lines[end_idx + 1 :])
    fm = yaml.safe_load(fm_text)
    return fm_text, fm, body


SEMANTIC_KEYS = ("capabilities", "search_terms", "technology", "threejs_integration", "feature_compat", "related", "benchmarks")


def strip_existing_semantic_keys(fm_text: str) -> str:
    """Remove any previously injected semantic keys from raw YAML frontmatter while preserving other formatting."""
    lines = fm_text.splitlines()
    out: list[str] = []
    skipping = False
    for line in lines:
        if skipping:
            if line.startswith("  ") or line.startswith("- ") or line.strip() == "":
                continue
            skipping = False
        key_match = re.match(r"^([a-z_]+):", line)
        if key_match and key_match.group(1) in SEMANTIC_KEYS:
            skipping = True
            continue
        out.append(line)
    return "\n".join(out).rstrip()


def format_semantic_yaml(meta: dict) -> str:
    blocks: list[str] = []
    for k in ("capabilities", "search_terms", "technology"):
        vals = meta.get(k) or []
        if vals:
            blocks.append(f"{k}:")
            for v in vals:
                if any(ch in str(v) for ch in (":", "#", "[", "]", "{", "}", ",", "&", "*", "!", "|", ">", "'", '"')):
                    blocks.append(f"  - {json.dumps(str(v), ensure_ascii=False)}")
                else:
                    blocks.append(f"  - {v}")
    if meta.get("threejs_integration"):
        blocks.append(f"threejs_integration: {meta['threejs_integration']}")
    fc = meta.get("feature_compat") or {}
    if fc:
        blocks.append("feature_compat:")
        for fk, fv in fc.items():
            blocks.append(f"  {fk}: {fv}")
    rel = meta.get("related") or []
    if rel:
        blocks.append("related:")
        for r in rel:
            blocks.append(f"  - {r}")
    if meta.get("benchmarks"):
        b = str(meta["benchmarks"]).replace('"', "'")
        blocks.append(f'benchmarks: "{b}"')
    return "\n".join(blocks)


def main() -> int:
    files = sorted(TOOLS_DIR.glob("*.md"))
    parsed: dict[str, tuple[Path, str, dict, str]] = {}
    inferred: dict[str, dict] = {}

    for path in files:
        slug = path.stem
        fm_text, fm, body = parse_split(path.read_text(encoding="utf-8"))
        parsed[slug] = (path, fm_text, fm, body)
        hay = " ".join([
            slug,
            str(fm.get("title") or ""),
            str(fm.get("tagline") or ""),
            " ".join(str(t) for t in (fm.get("tags") or [])),
            str(fm.get("engine_version") or ""),
            body[:1200],
        ]).lower()

        caps, terms = infer_capabilities_and_terms(fm, hay)
        tech = infer_technology(fm, hay)
        integ = infer_integration(fm, hay)

        meta = {
            "capabilities": caps,
            "search_terms": terms,
            "technology": tech,
            "threejs_integration": integ,
            "feature_compat": {},
            "related": [],
            "benchmarks": "",
        }
        if slug in CURATED:
            cur = CURATED[slug]
            for k, v in cur.items():
                meta[k] = v
        inferred[slug] = meta

    # Auto-fill `related` for entries without curated related links using capability overlap.
    valid_slugs = set(parsed.keys()) | {
        "workbench",
        "directed-lighting",
        "directed-ocean",
        "directed-desert",
        "agentic-3d-modelling-workflows",
    }
    for slug, meta in inferred.items():
        # Filter any curated related slug that doesn't exist
        meta["related"] = [r for r in meta["related"] if r in valid_slugs and r != slug][:6]
        if len(meta["related"]) >= 3:
            continue
        my_caps = set(meta["capabilities"])
        my_cat = str(parsed[slug][2].get("category") or "")
        scores: list[tuple[int, str]] = []
        for other, ometa in inferred.items():
            if other == slug or other in meta["related"]:
                continue
            overlap = len(my_caps & set(ometa["capabilities"]))
            cat_bonus = 1 if str(parsed[other][2].get("category") or "") == my_cat else 0
            score = overlap * 3 + cat_bonus
            if score >= 3:
                scores.append((score, other))
        scores.sort(key=lambda x: (-x[0], x[1]))
        for _, other in scores[: 4 - len(meta["related"])]:
            meta["related"].append(other)

    updated = 0
    for slug, (path, fm_text, _fm, body) in parsed.items():
        clean_fm = strip_existing_semantic_keys(fm_text)
        sem_yaml = format_semantic_yaml(inferred[slug])
        new_content = f"---\n{clean_fm}\n{sem_yaml}\n---\n\n{body.lstrip()}\n"
        # Preserve single trailing newline
        new_content = new_content.rstrip("\n") + "\n"
        if new_content != path.read_text(encoding="utf-8"):
            path.write_text(new_content, encoding="utf-8")
            updated += 1

    print(f"Enriched {updated}/{len(files)} tool files with semantic capability metadata.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
