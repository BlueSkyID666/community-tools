#!/usr/bin/env python3
"""100-Prompt Automated Discoverability Benchmark for directedgames.com.

Measures:
  1. Top-5 Recall / Hit Rate across 100 realistic game-developer prompts
  2. Integration-effort & feature-level compatibility accuracy
  3. Simultaneous Tool Pack & Capability Discovery Hub recall
  4. Optional source & page URL accessibility (--check-links)

Usage:
  python3 scripts/benchmark_discoverability.py --base https://directedgames.com
  python3 scripts/benchmark_discoverability.py --base https://directedgames.com --check-links
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class PromptCase:
    prompt: str
    engine: str
    renderer: str
    version: str
    expected_any: tuple[str, ...]
    expected_effort: dict[str, str] | None = None
    expect_pack: bool = False
    expect_cap: str | None = None


# 100 realistic developer prompts covering all 10 capability domains + engines + porting.
BENCHMARK_PROMPTS: list[PromptCase] = [
    # --- 1. Volumetric Clouds & Dynamic Weather (10) ---
    PromptCase("photorealistic weather", "threejs", "webgpu", "187", ("solstice", "three-geospatial", "cloud-lab", "directed-lighting", "threejs-skills"), {"solstice": "reference", "three-geospatial": "experimental"}, True, "volumetric-clouds-weather"),
    PromptCase("realistic weather system for Three.js WebGPU", "threejs", "webgpu", "187", ("threejs-skills", "three-geospatial", "solstice", "directed-lighting"), None, True, "volumetric-clouds-weather"),
    PromptCase("volumetric clouds with moving ground shadows", "threejs", "webgpu", "187", ("solstice", "three-geospatial", "cloud-lab"), {"solstice": "reference"}, True, "volumetric-clouds-weather"),
    PromptCase("AAA skies and atmospheric scattering", "threejs", "webgpu", "187", ("three-geospatial", "solstice", "directed-lighting", "threejs-skills"), None, True, "volumetric-clouds-weather"),
    PromptCase("Three.js cumulus clouds raymarching", "threejs", "webgl", "", ("cloud-lab", "three-geospatial", "solstice")),
    PromptCase("GPU compute snowfall blizzard weather", "threejs", "webgpu", "187", ("threejs-skills", "solstice", "directed-lighting")),
    PromptCase("Rayleigh Mie sky aerial perspective flight sim", "threejs", "webgpu", "187", ("three-geospatial", "directed-lighting", "solstice")),
    PromptCase("WGSL volumetric cloud coverage histogram", "threejs", "webgpu", "187", ("solstice",)),
    PromptCase("photographic sky dome ACES inverse blending", "threejs", "webgpu", "187", ("threejs-skills", "directed-lighting", "three-geospatial")),
    PromptCase("dynamic rain snow fog weather spells", "threejs", "webgpu", "187", ("threejs-skills", "solstice", "directed-lighting")),

    # --- 2. Photorealistic Environments & Oceans (10) ---
    PromptCase("photorealistic Three.js r187 WebGPU desert city", "threejs", "webgpu", "187", ("directed-desert", "directed-lighting", "littlecity-io", "threejs-skills"), {"directed-desert": "ready", "directed-lighting": "ready"}, True),
    PromptCase("photorealistic WebGPU ocean waves foam", "threejs", "webgpu", "187", ("directed-ocean", "threejs-skills"), {"directed-ocean": "ready"}, True),
    PromptCase("3-cascade FFT ocean with WebGL2 fallback", "threejs", "webgpu", "187", ("directed-ocean",)),
    PromptCase("wind-baked desert dunes TSL clipmap terrain", "threejs", "webgpu", "187", ("directed-desert",)),
    PromptCase("Gaussian splatting photorealistic 3D scene WebGPU", "threejs", "webgpu", "187", ("brush", "gsplat", "spark", "gaussian-splatting", "supersplat")),
    PromptCase("open ocean planar reflection caustics Gerstner", "threejs", "webgpu", "187", ("threejs-skills", "directed-ocean")),
    PromptCase("photorealistic desert terrain with footprints and rocks", "threejs", "webgpu", "187", ("directed-desert", "directed-lighting")),
    PromptCase("AAA browser open world environment starter", "threejs", "webgpu", "187", ("directed-lighting", "directed-desert", "directed-ocean", "threejs-skills", "folio-2025"), None, True),
    PromptCase("local AI multi-view 3D prop PBR GLB workflow", "threejs", "webgpu", "187", ("agentic-3d-modelling-workflows", "trellis-2", "hunyuan3d-2-1", "comfyui-3d-pack")),
    PromptCase("orbital to ground planetary rendering Three.js", "threejs", "webgpu", "187", ("three-geospatial",)),

    # --- 3. Global Illumination & Reflections (10) ---
    PromptCase("real-time global illumination for WebGPU", "threejs", "webgpu", "187", ("directed-lighting", "rtxgi", "gmshaders-radiance-cascades", "threejs-skills", "three-gpu-pathtracer"), None, True, "global-illumination-reflections"),
    PromptCase("DDGI irradiance probe grid global illumination", "threejs", "webgpu", "187", ("rtxgi", "directed-lighting", "threejs-skills"), {"rtxgi": "reference"}),
    PromptCase("Radiance Cascades 2D 3D bounce lighting", "threejs", "webgpu", "187", ("gmshaders-radiance-cascades", "directed-lighting"), {"gmshaders-radiance-cascades": "reference"}),
    PromptCase("ReSTIR direct illumination thousands of lights", "threejs", "webgpu", "187", ("rtxdi", "directed-lighting", "threejs-skills"), {"rtxdi": "reference"}),
    PromptCase("Three.js GPU path tracing reflections refractions", "threejs", "webgl", "", ("three-gpu-pathtracer", "directed-lighting")),
    PromptCase("voxel cone tracing diffuse GI specular reflections", "threejs", "webgpu", "187", ("voxel-cone-tracing", "rtxgi", "directed-lighting")),
    PromptCase("LightProbeGrid and LightMapper baked GI Three.js r187", "threejs", "webgpu", "187", ("threejs-skills", "directed-lighting", "rtxgi")),
    PromptCase("ray traced reflections and bounce light C++ reference", "cpp", "", "", ("rtxgi", "rtxdi", "wickedengine", "zetaray", "kajiya")),
    PromptCase("photorealistic interior bounce lighting probes", "threejs", "webgpu", "187", ("directed-lighting", "rtxgi", "threejs-skills", "voxel-cone-tracing")),
    PromptCase("real-time GI techniques portable to WGSL TSL", "threejs", "webgpu", "187", ("gmshaders-radiance-cascades", "rtxgi", "rtxdi", "directed-lighting")),

    # --- 4. Cinematic Lighting & Post-Processing (10) ---
    PromptCase("cinematic lighting and post-processing Three.js WebGPU", "threejs", "webgpu", "187", ("directed-lighting", "threejs-skills", "postprocessing"), None, True, "cinematic-lighting-post-processing"),
    PromptCase("clustered forward+ lighting hundreds of street lamps", "threejs", "webgpu", "187", ("threejs-skills", "directed-lighting", "rtxdi")),
    PromptCase("Three.js WebGL bloom SSAO tone mapping postprocessing", "threejs", "webgl", "", ("postprocessing", "directed-lighting")),
    PromptCase("volumetric fog and god rays WebGPU", "threejs", "webgpu", "187", ("directed-lighting", "three-geospatial", "threejs-skills")),
    PromptCase("stylized toon cel shading shader", "threejs", "webgpu", "187", ("unityurptoonlitshaderexample", "three-custom-shader-material", "threejs-skills", "folio-2025")),
    PromptCase("extend Three.js PBR material with custom shaders", "threejs", "webgl", "", ("three-custom-shader-material", "threejs-skills")),
    PromptCase("layered parallax building window interiors TSL", "threejs", "webgpu", "187", ("threejs-skills",)),
    PromptCase("HDR filmic color grading and lens bloom", "threejs", "webgpu", "187", ("directed-lighting", "postprocessing", "threejs-skills")),
    PromptCase("drop-in WebGPU sky lighting kit Three.js", "threejs", "webgpu", "187", ("directed-lighting", "three-geospatial", "threejs-skills")),
    PromptCase("TSL node materials rust paint metal glass WebGPU", "threejs", "webgpu", "187", ("threejs-skills", "directed-lighting")),

    # --- 5. Procedural Terrain & Erosion (10) ---
    PromptCase("procedural terrain with hydraulic erosion", "threejs", "webgpu", "187", ("hydraulic-erosion", "rootcause", "directed-desert", "terrain3d-scatter"), None, True, "procedural-terrain-erosion"),
    PromptCase("compute shader hydraulic erosion heightmap", "threejs", "webgpu", "187", ("hydraulic-erosion", "rootcause")),
    PromptCase("Rust WASM tectonic terrain erosion generator", "threejs", "webgpu", "187", ("rootcause", "hydraulic-erosion")),
    PromptCase("Godot 4 Terrain3D scattering roads and rivers", "godot", "", "4.7", ("terrain3d-scatter",), {"terrain3d-scatter": "ready"}),
    PromptCase("infinite chunk streamed voxel terrain world", "threejs", "webgpu", "187", ("threejs-skills", "godot-voxel", "directed-desert")),
    PromptCase("procedural desert landscape with erosion and dunes", "threejs", "webgpu", "187", ("directed-desert", "hydraulic-erosion", "rootcause")),
    PromptCase("biomes heightmap terrain generation open world", "threejs", "webgpu", "187", ("rootcause", "directed-desert", "hydraulic-erosion", "terrain3d-scatter")),
    PromptCase("Godot voxel terrain engine C++", "godot", "", "", ("godot-voxel", "terrain3d-scatter")),
    PromptCase("procedural planet terrain generation", "threejs", "webgpu", "187", ("three-geospatial", "rootcause", "hydraulic-erosion")),
    PromptCase("GPU terrain heightfield streaming for driving", "threejs", "webgpu", "187", ("threejs-skills", "directed-desert", "joltphysics")),

    # --- 6. Realistic Vegetation & Wind (10) ---
    PromptCase("realistic vegetation and wind simulation", "threejs", "webgpu", "187", ("living-trees", "ez-tree", "procthreetree", "directed-desert", "threejs-skills", "folio-2025"), None, True, "realistic-vegetation-wind"),
    PromptCase("wind-blown procedural trees with bending branches Three.js", "threejs", "webgl", "", ("living-trees", "ez-tree", "procthreetree")),
    PromptCase("procedural tree mesh generator Three.js", "threejs", "webgpu", "187", ("ez-tree", "procthreetree", "living-trees")),
    PromptCase("stylized billboard grass wind shader Three.js WebGPU", "threejs", "webgpu", "187", ("threejs-skills", "folio-2025", "directed-desert")),
    PromptCase("ecological foliage scattering with baked impostor LODs", "godot", "", "4.7", ("terrain3d-scatter", "scatter", "living-trees")),
    PromptCase("leaf contact physics and 100 year tree growth", "threejs", "webgl", "", ("living-trees",)),
    PromptCase("desert plants rocks and wind Three.js WebGPU", "threejs", "webgpu", "187", ("directed-desert", "threejs-skills", "living-trees")),
    PromptCase("procedural forest scattering and canopy shade", "threejs", "webgpu", "187", ("terrain3d-scatter", "living-trees", "ez-tree", "scatter")),
    PromptCase("far terrain canopy ambient occlusion without shadow pass", "threejs", "webgpu", "187", ("threejs-skills", "directed-desert")),
    PromptCase("procedural foliage placement for large open worlds", "threejs", "webgpu", "187", ("terrain3d-scatter", "directed-desert", "living-trees", "ez-tree", "instanced-mesh")),

    # --- 7. Character Realism, Hair & Cloth (10) ---
    PromptCase("character realism hair and cloth simulation", "threejs", "webgpu", "187", ("humanoit", "mesh-2-hair", "frostbitten-hair-webgpu", "nedo", "meshtailor", "charbaby", "rtxcr"), None, True, "character-realism-hair-cloth"),
    PromptCase("open source 3D character editor browser MetaHuman alternative", "threejs", "webgl", "", ("humanoit", "charbaby", "charactergen")),
    PromptCase("WebGPU strand hair grooming with XPBD physics", "threejs", "webgpu", "187", ("mesh-2-hair", "frostbitten-hair-webgpu", "humanoit")),
    PromptCase("2D garment pattern editor and cloth draping", "threejs", "webgpu", "187", ("humanoit", "meshtailor", "nedo")),
    PromptCase("headless image to 3D realistic character pipeline CC0", "threejs", "webgpu", "187", ("charbaby", "charactergen", "humanoit")),
    PromptCase("photorealistic skin subsurface scattering eyes character rendering", "threejs", "webgpu", "187", ("rtxcr", "charbaby", "humanoit")),
    PromptCase("automatic humanoid skeletal rigging and skinning weights", "threejs", "webgpu", "187", ("unirig", "make-it-animatable", "magicarticulate", "comfyui-unirig", "bonedry")),
    PromptCase("anime illustration to canonical A-pose 3D mesh", "threejs", "webgpu", "187", ("charactergen", "unirig", "three-vrm")),
    PromptCase("VRM avatar loader and spring bones Three.js", "threejs", "webgpu", "187", ("three-vrm", "charactergen")),
    PromptCase("neural cloth simulation wrinkle deformation", "threejs", "webgpu", "187", ("nedo", "meshtailor", "humanoit", "pages")),

    # --- 8. Living Cities & Ambient NPCs (10) ---
    PromptCase("living cities and ambient NPCs", "threejs", "webgpu", "187", ("ai-town", "rvo2", "recast-navigation-js", "littlecity-io", "wavefunctioncollapse"), None, True, "living-cities-ambient-npcs"),
    PromptCase("procedural city building street layout generator", "threejs", "webgpu", "187", ("littlecity-io", "wavefunctioncollapse", "workbench", "threejs-skills")),
    PromptCase("Three.js navmesh generation and crowd pathfinding", "threejs", "webgpu", "187", ("recast-navigation-js", "rvo2", "recastnavigation")),
    PromptCase("reciprocal collision avoidance pedestrian crowd steering", "threejs", "webgpu", "187", ("rvo2", "recast-navigation-js", "godot-steering-ai-framework")),
    PromptCase("autonomous LLM NPCs living town simulation", "threejs", "webgpu", "187", ("ai-town", "tracery", "fluid-hierarchical-task-network")),
    PromptCase("Wave Function Collapse procedural architecture dungeons", "threejs", "webgpu", "187", ("wavefunctioncollapse", "threejs-procedural-dungeon", "hauberk", "littlecity-io")),
    PromptCase("local 2D 3D JSON map editor for Three.js games", "threejs", "webgpu", "187", ("workbench", "littlecity-io")),
    PromptCase("branching RPG dialogue narrative scripting", "threejs", "webgpu", "187", ("ink", "twine", "yarnspinner", "tracery")),
    PromptCase("hierarchical task network behavior tree game AI", "cpp", "", "", ("behaviortree-cpp", "fluid-hierarchical-task-network", "limboai")),
    PromptCase("futuristic megacity facades and parallax windows WebGPU", "threejs", "webgpu", "187", ("threejs-skills", "littlecity-io", "wavefunctioncollapse")),

    # --- 9. Destruction & Environmental Interaction (10) ---
    PromptCase("destructible buildings and real-time mesh fracture", "threejs", "webgpu", "187", ("openfracture", "three-bvh-csg", "meshshears", "rapier"), None, True, "destruction-environmental-interaction"),
    PromptCase("real-time CSG boolean mesh cutting Three.js", "threejs", "webgpu", "187", ("three-bvh-csg", "manifold", "meshshears")),
    PromptCase("Voronoi shattering breakable props", "unity", "", "", ("openfracture",)),
    PromptCase("fast Rust WebAssembly rigid body physics Three.js", "threejs", "webgpu", "187", ("rapier", "joltphysics", "newton")),
    PromptCase("Jolt physics wheeled vehicle suspension trailer towing", "threejs", "webgpu", "187", ("threejs-skills", "joltphysics")),
    PromptCase("watertight constructive solid geometry boolean operations", "threejs", "webgpu", "187", ("manifold", "three-bvh-csg", "meshshears")),
    PromptCase("Jolt CharacterVirtual walking stairs slopes moving platforms", "threejs", "webgpu", "187", ("threejs-skills", "joltphysics")),
    PromptCase("XPBD soft body cloth physics GPU", "threejs", "webgpu", "187", ("pages", "newton", "rapier")),
    PromptCase("mesh slicing and repair geometry cutting", "threejs", "webgpu", "187", ("meshshears", "three-bvh-csg", "manifold", "openfracture")),
    PromptCase("interactive car driving physics sandbox WebGPU", "threejs", "webgpu", "187", ("threejs-skills", "folio-2025", "joltphysics", "rapier")),

    # --- 10. WebGPU Performance Optimization & Core Infra (10) ---
    PromptCase("WebGPU performance optimization and draw call reduction", "threejs", "webgpu", "187", ("instanced-mesh", "meshoptimizer", "gltf-transform", "three-mesh-bvh", "ktx-software", "gpusorting"), None, True, "webgpu-performance-optimization"),
    PromptCase("frustum culling and LOD for InstancedMesh Three.js WebGPU", "threejs", "webgpu", "187", ("instanced-mesh", "three-mesh-bvh")),
    PromptCase("fast BVH raycasting and triangle collision Three.js", "threejs", "webgpu", "187", ("three-mesh-bvh", "three-bvh-csg")),
    PromptCase("optimize GLB file size meshopt KTX2 compression", "threejs", "webgpu", "187", ("gltf-transform", "meshoptimizer", "ktx-software", "draco")),
    PromptCase("GPU radix sort WebGPU compute transparency splats", "threejs", "webgpu", "187", ("gpusorting", "instanced-mesh")),
    PromptCase("meshlet optimization and vertex cache LOD simplifier", "threejs", "webgpu", "187", ("meshoptimizer", "gltf-transform")),
    PromptCase("KTX2 Basis Universal GPU texture compression", "threejs", "webgpu", "187", ("ktx-software", "gltf-transform")),
    PromptCase("3D spatial audio occlusion reverb propagation", "threejs", "webgpu", "187", ("steam-audio", "resonance-audio", "howler-js", "strudel")),
    PromptCase("multiplayer rollback netcode and game server sync", "threejs", "webgpu", "187", ("colyseus", "ggrs", "ggpo", "geckos-io", "lightyear", "nakama")),
    PromptCase("MSDF sharp GPU text and UI for Three.js", "threejs", "webgpu", "187", ("troika-three-text", "uikit", "msdfgen")),
]


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "DirectedGames-Discoverability-Benchmark/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_url_ok(url: str) -> bool:
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": "DirectedGames-Discoverability-Benchmark/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                return 200 <= resp.status < 400
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return False
        except Exception:
            return False
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Run the 100-prompt discoverability benchmark against Directed Games.")
    ap.add_argument("--base", default="https://directedgames.com", help="Base site URL")
    ap.add_argument("--check-links", action="store_true", help="Also verify HTTP 200 on returned tool URLs")
    ap.add_argument("--min-hit-rate", type=float, default=0.90, help="Minimum required Top-5 hit rate (default 0.90)")
    ap.add_argument("--json-out", default="", help="Optional path to write full JSON report")
    args = ap.parse_args()

    assert len(BENCHMARK_PROMPTS) == 100, f"Expected 100 benchmark prompts, got {len(BENCHMARK_PROMPTS)}"
    base = args.base.rstrip("/")

    top5_hits = 0
    compat_checks = 0
    compat_hits = 0
    pack_checks = 0
    pack_hits = 0
    cap_checks = 0
    cap_hits = 0
    misses: list[dict] = []
    urls_to_check: set[str] = set()

    def run_one(case: PromptCase) -> dict:
        params = {
            "q": case.prompt,
            "engine": case.engine,
            "renderer": case.renderer,
            "version": case.version,
            "include": "tools,packs,techniques",
            "limit": "10",
        }
        qs = urllib.parse.urlencode({k: v for k, v in params.items() if v})
        url = f"{base}/api/v1/search?{qs}"
        data = fetch_json(url)
        return {"case": case, "data": data}

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(run_one, BENCHMARK_PROMPTS))

    for item in results:
        case: PromptCase = item["case"]
        data: dict = item["data"]
        top5 = [r["slug"] for r in data.get("results", [])[:5]]
        all_by_slug = {r["slug"]: r for r in data.get("results", [])}

        for r in data.get("results", [])[:3]:
            if r.get("url"):
                urls_to_check.add(r["url"])
            if r.get("markdown_url"):
                urls_to_check.add(r["markdown_url"])

        hit = any(exp in top5 for exp in case.expected_any)
        if hit:
            top5_hits += 1
        else:
            misses.append({"prompt": case.prompt, "expected_any": list(case.expected_any), "got_top5": top5})

        if case.expected_effort:
            for slug, expected_bucket in case.expected_effort.items():
                compat_checks += 1
                got = all_by_slug.get(slug, {}).get("integration_effort")
                if got == expected_bucket:
                    compat_hits += 1
                else:
                    misses.append({"prompt": case.prompt, "compat_mismatch": slug, "expected": expected_bucket, "got": got})

        if case.expect_pack:
            pack_checks += 1
            if data.get("packs"):
                pack_hits += 1

        if case.expect_cap:
            cap_checks += 1
            cap_slugs = [c["slug"] for c in data.get("capabilities", [])]
            if case.expect_cap in cap_slugs:
                cap_hits += 1

    links_checked = 0
    links_ok = 0
    if args.check_links:
        sample_urls = sorted(urls_to_check)[:40]
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            oks = list(ex.map(check_url_ok, sample_urls))
        links_checked = len(sample_urls)
        links_ok = sum(1 for o in oks if o)

    hit_rate = top5_hits / len(BENCHMARK_PROMPTS)
    summary = {
        "base": base,
        "prompts": len(BENCHMARK_PROMPTS),
        "top5_hits": top5_hits,
        "top5_hit_rate": round(hit_rate, 4),
        "compat_accuracy": f"{compat_hits}/{compat_checks}",
        "pack_discovery": f"{pack_hits}/{pack_checks}",
        "capability_hub_discovery": f"{cap_hits}/{cap_checks}",
        "links_checked": links_checked,
        "links_ok": links_ok,
        "misses": misses,
    }

    print(f"Directed Games 100-Prompt Discoverability Benchmark ({base})")
    print(f"  Top-5 Hit Rate:            {top5_hits}/100 ({hit_rate * 100:.1f}%)")
    print(f"  Compatibility Accuracy:    {compat_hits}/{compat_checks}")
    print(f"  Pack Discovery Recall:     {pack_hits}/{pack_checks}")
    print(f"  Capability Hub Recall:     {cap_hits}/{cap_checks}")
    if args.check_links:
        print(f"  Sample URL Accessibility:  {links_ok}/{links_checked}")
    if misses:
        print("\nMisses / notes:")
        for m in misses[:15]:
            print("  -", m)

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2)

    return 0 if hit_rate >= args.min_hit_rate else 1


if __name__ == "__main__":
    sys.exit(main())
