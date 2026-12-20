---
title: Material Maker
tagline: Open-source procedural PBR material authoring tool whose graph engine compiles templated node networks into clean GLSL shaders.
kind: tool
category: textures-materials
platforms:
  - universal
  - godot
  - unity
  - unreal
  - threejs
tags:
  - procedural-materials
  - pbr-textures
  - shader-graph
  - glsl-codegen
  - godot
  - texture-baking
  - material-authoring
license: MIT
repo_url: https://github.com/RodZill4/material-maker
demo_url: ""
image_url: https://raw.githubusercontent.com/RodZill4/material-maker/master/material_maker/doc/images/screenshot.png
install_cmd: git clone https://github.com/RodZill4/material-maker.git
author:
  github: RodZill4
  name: Rodolphe Suescun (RodZill4)
  url: https://github.com/RodZill4
agent_prompt: |
  Use RodZill4/material-maker to author procedural PBR texture maps or port its templated node-graph-to-GLSL compiler into this game's material/texture tooling.
  1. First read the upstream README and MIT LICENSE at https://github.com/RodZill4/material-maker.
  2. Inspect the shader-graph compiler files: `addons/material_maker/engine/nodes/gen_shader.gd` (`set_shader_model`, `generate_input_function`, `replace_input`, `replace_variables`, `_get_shader_code`, `use_alias`), `addons/material_maker/engine/nodes/gen_base.gd` (`ShaderCode`, `init_parameters`, `set_parameter`, `generate_output_shader`, `get_shader_code`), and `addons/material_maker/engine/nodes/gen_graph.gd` (`get_port_source`, `connect_children`).
  3. Ask the user before adding dependencies or overwriting files; confirm whether they want to export baked PBR maps from Material Maker or embed a lightweight templated shader-graph compiler (GLSL/WGSL) into a browser/workbench tool.
  4. Preserve cycle rejection on edge edits, separate declaration scoping vs. `(statementScope, node, exactCoordinateText, outputIndex)` caching so UV-transformed fan-out never aliases stale samples, and value-only uniform updates without shader recompilation.
  5. Verify with a deterministic scalar fixture: producer `A` outputs `uv.x * gain` (`gain=0.5`), consumer `B` sums `left=A(uv)`, `right=A(uv)`, `bias=0.25`; at `UV=(0.25, 0.75)` assert exact `0.5` with one `gain` uniform and one `A` assignment; sampling `right` at `(0.5, 0.75)` must emit two `A` assignments and `0.625`; updating `gain=1.0` must keep shader text identical and output `0.75`; reject back-edge cycles `B -> A`.
verify_note: Reviewed RodZill4/material-maker templated GLSL shader graph compiler in gen_shader.gd, gen_base.gd, and gen_graph.gd.
capabilities:
  - textures-materials
  - pbr-materials
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - procedural-cities
  - living-cities
search_terms:
  - PBR textures
  - procedural materials
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
technology:
  - Godot
  - Unity
  - Unreal Engine
  - Three.js
  - GLSL
threejs_integration: ready
related:
  - fastnoiselite
  - debroglie
  - tone-js
  - rectpack2d
---

> Open-source project by **[RodZill4](https://github.com/RodZill4)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural PBR materials—weathered sandstone, brushed steel, tiled roof slate, ocean foam masks—let small teams generate crisp, infinitely tweakable albedo/normal/roughness/AO textures without bloated gigabyte texture libraries. **Material Maker** (built on Godot) is a beloved open-source Substance Designer alternative, and its hidden superpower is its **templated GLSL graph compiler**: instead of executing one heavy render-to-texture pass per node, it walks upstream from a requested output port, expands lightweight shader templates with coordinate substitution, shares declarations and identical-coordinate subexpressions, and compiles whole node subgraphs into a single fast fragment shader.

For Directed Games creators authoring textures for **Directed Workbench**, **Directed Desert**, or Three.js/WebGPU PBR pipelines—or for engineers building a browser-native procedural texture generator—Material Maker works both as a standalone artist tool and as a battle-tested reference for pull-based shader graph compilation.

## Technical Architecture & Key Source Files

Material Maker's compiler is implemented cleanly across three GDScript engine classes:

- **Template substitution & pull-based codegen:** [`gen_shader.gd`](https://github.com/RodZill4/material-maker/blob/8ab66fa760e241a125cfcacf54a204778d349f51/addons/material_maker/engine/nodes/gen_shader.gd#L368-L792) (`set_shader_model`, `generate_input_function`, `replace_input`, `replace_variables`, `_get_shader_code`, `use_alias`) drives recursive upstream expansion from a single output. Placeholder parsing (`replace_variables`) scans right-to-left for `$name`, `$(name)`, and balanced input calls like `$in(uv * 2.0)`. Connected inputs recursively lower their source node at the supplied coordinate expression and merge upstream uniforms, globals, helper definitions, and inline statements; unconnected inputs expand their default expression with `uv` bound to that coordinate. Inputs marked as callable functions (`generate_input_function`) lower into child-scoped helper functions accepting `(uv, seed, variation)` so iterative/warping nodes (blur, splatter, domain warp) can sample upstream subgraphs multiple times in a loop.
- **Shader bundle assembly & live parameter updates:** [`gen_base.gd`](https://github.com/RodZill4/material-maker/blob/8ab66fa760e241a125cfcacf54a204778d349f51/addons/material_maker/engine/nodes/gen_base.gd#L135-L607) (`ShaderCode`, `get_default_generated_shader`, `init_parameters`, `set_parameter`, `generate_output_shader`, `get_shader_code`) defines the structured output bundle (`globals`, `uniforms`, `defs`, `code`, logical type, and type-conversion map). Float and RGBA parameters become live GPU uniforms so dragging sliders updates uniform bindings without recompiling shader source, while structural or expression edits trigger recompilation.
- **Directed port graph & cycle guards:** [`gen_graph.gd`](https://github.com/RodZill4/material-maker/blob/8ab66fa760e241a125cfcacf54a204778d349f51/addons/material_maker/engine/nodes/gen_graph.gd#L168-L373) (`get_port_source`, `connect_children`, `_get_shader_code`) manages directed `(srcNode, srcPort) -> (dstNode, dstPort)` edges, rejects graph cycles at connection time, and routes nested subgraph boundary ports seamlessly.

## Integration & Implementation Playbook

1. **Use directly for PBR baking or port the pull-based compiler:** Artists can export seamless albedo, roughness, metallic, normal, height, and AO maps straight to glTF/Three.js. If you are embedding a procedural material graph into a custom WebGPU/WebGL 2 tool, start with a minimal type registry (e.g., scalar `f -> float` and `vec2` UVs) and float uniform parameters before adding automatic type conversions or `@KEEPTYPE` / `@NOCODE` alias directives.
2. **Scope declarations and coordinate-keyed caches separately:** Never cache node results by node ID alone—a node sampled at `uv` and again at `uv + vec2(0.5, 0.0)` produces two distinct values. Key *declarations* (`uniforms`, `globals`, `defs`) by `(declarationScope, nodeId)`, and key *inline statements / output temporaries* by `(statementScope, nodeId, exactCoordinateExpr, outputIndex)`. Only reuse symbols lexically visible at the use site.
3. **Avoid fragile substring pruning on globals:** Material Maker's preview assembler optionally strips unused globals via reverse substring scanning. In a custom port, deduplicate globals by exact text and retain all reachable globals for the compiled graph rather than risking dropped helper dependencies.
4. **Separate structural compiles from uniform uploads:** Recompile shader text only on topology, node-model, or expression changes; push numeric/color parameter edits straight to uniform buffers before the next draw. Emit a safe transparent/magenta fallback shader with originating `(nodeId, port, placeholder)` diagnostics on compile failure.

## Performance Budget, Trade-offs & Verification

- **Host compile & runtime profile:** With hash-indexed destination edges and scoped memoization tables (improving on linear list scans), compiling $K$ unique `(node, coordinate)` evaluation keys across $R$ input references and $T$ template characters runs in $O(K + R + T + B)$ time for $B$ emitted bytes. Watch out for combinatorial key growth ($K$) when deeply nested coordinate warps generate unique expression strings at every branch—wrap repeated warps behind function-marked inputs or intermediate render-target bake buffers.
- **Common pitfalls:** Caching outputs by node ID without coordinate strings silently breaks tiled/warped sampling. Reusing a main-body temporary variable inside a child helper function causes undeclared-identifier shader errors. Allowing cyclic edits or unguarded recursive placeholder expansion hangs the compiler—validate DAG acyclicity on edge connect and cap expansion depth.
- **Verification checks:**
  - *Shared-coordinate deduplication fixture:* Producer `A` computes `uv.x * gain` (`gain = 0.5`); consumer `B` sums `left + right + bias` where `left` and `right` both connect to `A(uv)` and unconnected `bias` defaults to `0.25`. At `UV = (0.25, 0.75)`, assert output is exact `0.5` with **1** `gain` uniform, **1** `A` inline assignment, and **1** `B` assignment.
  - *Distinct-coordinate & live-uniform tests:* Change `right` to sample `A` at `(0.5, 0.75)` and require **2** `A` assignments, **1** `gain` uniform, and exact output `0.625`. Restore identical coordinates and change `gain = 1.0`: assert shader source string is byte-identical while output updates to `0.75`.
  - *Graph safety checks:* Disconnect both `A` edges (defaults `0`) and confirm `0.25` with zero `A` symbols; attempt back-edge `B -> A` and assert rejection with unchanged graph; request an out-of-range output index and verify diagnostic + fallback output.

## Source & Licensing

- **Repository:** [RodZill4/material-maker](https://github.com/RodZill4/material-maker)
- **License:** MIT — permissive for commercial asset pipelines, indie games, and browser/WGSL shader-graph compiler ports.
