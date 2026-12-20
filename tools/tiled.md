---
title: Tiled Map Editor
tagline: Industry-standard 2D/2.5D tilemap level editor with orthogonal, isometric, and hex grids, terrain autotiling, object layers, and JSON export.
kind: tool
category: level-design
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - level-editor
  - tilemap
  - isometric
  - autotiling
  - level-design
  - json-export
  - 2d-worlds
  - threejs
license: ""
repo_url: https://github.com/mapeditor/tiled
demo_url: https://www.mapeditor.org/
image_url: https://raw.githubusercontent.com/mapeditor/tiled/master/docs/manual/images/infinite/infinite-map-overview.png
install_cmd: git clone https://github.com/mapeditor/tiled.git
author:
  github: mapeditor
  name: Thorbjørn Lindeijer (Tiled)
  url: https://github.com/mapeditor
verify_note: Reviewed mapeditor/tiled TMJ/TMX schema, Wang terrain brushes, typed custom properties, headless CLI export, and GPL-2.0/BSD-2-Clause dual licensing.
agent_prompt: |
  You are helping a game developer integrate Tiled Map Editor (https://github.com/mapeditor/tiled) maps into a Three.js, WebGL/WebGPU, Godot, Unity, or 2D browser game pipeline.
  1. Read the repository README, JSON map format docs (https://doc.mapeditor.org/en/stable/reference/json-map-format/), and COPYING / LICENSE files first—note that the Tiled editor itself is GPL-2.0 while `libtiled` is BSD-2-Clause, and all exported `.tmj`/`.tmx`/`.tsj` maps belong solely to the creator.
  2. Ask the user about their map architecture: orthogonal vs. isometric vs. hexagonal projection, fixed vs. infinite chunked maps, whether maps render as 2D WebGL tile layers or extrude into 3D Three.js modular rooms/voxels (`InstancedMesh`), and whether they want headless `tiled --export-map json` automation in their build pipeline.
  3. Ask before adding map-parsing dependencies, modifying Vite/bundler asset loaders, or overwriting existing level loaders.
  4. Handle Tiled's Global Tile ID (GID) bitmasks strictly: strip the top flip/rotation flags (`0x80000000` horizontal, `0x40000000` vertical, `0x20000000` diagonal, `0x10000000` hex-120°) before resolving `localId = gid - tileset.firstgid`, and resolve external `.tsj` tileset references cleanly.
  5. Separate visual tile layers, physics collision rectangles/polygons (object layers), and typed gameplay spawn markers (NPCs, triggers, portals, patrol paths) into distinct named layers with typed custom properties.
  6. Verify by loading a multi-layer `.tmj` fixture with flipped tiles, custom properties, and polygon colliders, asserting exact world-coordinate alignment, proper flip transforms, and clean texture-atlas rendering without tile seams.
capabilities:
  - level-design
  - procedural-cities
  - weather-precipitation
  - wind-simulation
  - procedural-terrain
  - hydraulic-erosion
  - living-cities
  - webgpu-optimization
search_terms:
  - level design
  - procedural worlds
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
threejs_integration: ready
related:
  - scatter
  - debroglie
  - draco
  - enkits
---

> Open-source project by **[mapeditor](https://github.com/mapeditor)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Hardcoding level layouts in code arrays or wrestling with ad-hoc JSON files slows down level iteration to a crawl—and makes playtesting, enemy placement, trigger wiring, and collision tuning painful for both designers and coding agents.

**Tiled Map Editor** is the veteran open-source **flexible 2D/2.5D level editor** powering thousands of shipped indie games across web, desktop, and consoles. Beyond classic orthogonal pixel-art maps, Tiled excels at **isometric, staggered, and hexagonal worlds**, infinite chunked overworlds, smart Wang/Terrain autotiling, polygon/polyline navigation and collision volumes, typed custom properties, and **2.5D/3D Three.js blockout pipelines** (where Tiled tile layers and height properties drive instanced 3D modular wall/floor/prop kits).

## Key Capabilities & Technical Architecture

- **Multi-Projection Tile & Infinite World Support**: Supports orthogonal, isometric, staggered isometric, and hexagonal tile grids, multi-layer parallax scrolling, animated tiles, and infinite chunk-streamed maps (`chunks[]`) for sprawling metroidvanias and open-world RPGs.
- **Wang / Terrain Autotiling & Automapping**: Define edge/corner terrain sets and rule-based automapping sheets so painting a grass path, dungeon wall, or cliff automatically selects matching corner transitions, shadows, and decorative props.
- **Rich Object, Collision & Custom Property System**: Author rectangle, ellipse, point, polygon, polyline, and tile-object entities with strongly typed custom properties (enums, classes, object references, colors, file paths) and per-tile collision shapes embedded directly inside tilesets (`.tsj`/`.tsx`).
- **Clean JSON (`.tmj`/`.tsj`) & XML (`.tmx`/`.tsx`) Schemas**: Exports human-readable, diff-friendly JSON maps with optional gzip/zstd/base64 layer compression—trivial to ingest directly in TypeScript/Three.js without heavy runtime parsers.
- **Scriptable JavaScript Extensions & Headless CLI**: Automate custom engine exports via built-in JS scripting extensions and run headless CI conversions (`tiled --export-map json level.tmx level.tmj`) to keep binary/JSON build artifacts always in sync with source maps.

## Integration & Implementation Playbook

1. **Install Tiled**:
   Download official builds from [https://www.mapeditor.org/](https://www.mapeditor.org/) (or install via `flatpak install flathub org.mapeditor.Tiled`, `brew install --cask tiled`, or build from `https://github.com/mapeditor/tiled.git`). Configure **Tiled Projects** (`.tiled-project`) to share typed custom classes and enums across every map in your game.
2. **Export Clean `.tmj` JSON in Build Scripts**:
   Save maps directly as `.tmj` (Tiled Map JSON) and external tilesets as `.tsj`, or export deterministically in CI:
   ```bash
   tiled --export-map json --embed-tilesets maps/dungeon_01.tmx public/levels/dungeon_01.tmj
   ```
3. **Decode Tile GIDs & Flip Flags Accurately in TypeScript**:
   ```ts
   const FLIP_H = 0x80000000;
   const FLIP_V = 0x40000000;
   const FLIP_D = 0x20000000;
   const GID_MASK = ~(FLIP_H | FLIP_V | FLIP_D | 0x10000000);

   export function decodeTileGid(rawGid: number) {
     const flipH = (rawGid & FLIP_H) !== 0;
     const flipV = (rawGid & FLIP_V) !== 0;
     const flipD = (rawGid & FLIP_D) !== 0;
     const gid = (rawGid & GID_MASK) >>> 0;
     return { gid, flipH, flipV, flipD };
   }
   ```
   Use decoded `gid` against your sorted `tilesets[].firstgid` table to map tiles to 2D WebGL sprite quads or Three.js `InstancedMesh` 3D modular room pieces (using `x = col * tileSize`, `z = row * tileSize` in 3D space).
4. **Extract Collision & Gameplay Entities from Object Layers**:
   Iterate `map.layers.filter((l) => l.type === 'objectgroup')`: convert `collision` layer rectangles/polygons into Rapier/Jolt/Box2D static bodies (merging adjacent grid cells into larger rectangles to prevent internal-edge snagging) and spawn actors/triggers from `entities` layer custom properties.

## Performance Budget, Trade-offs & Verification

- **Tile Seam Bleeding in WebGL / Three.js**: Standard WebGL bilinear filtering samples neighboring tiles on a tight sprite sheet, producing 1-pixel flicker lines when cameras zoom or move at sub-pixel offsets. Extrude tilesets by 1–2 px padding (`margin`/`spacing` in Tiled) and use `THREE.NearestFilter` with integer pixel snapping or padded UV insets.
- **Batching Large Maps**: Never create one `THREE.Mesh` per tile on a `128×128` map (16,384 draw calls!). Pack tile layers into a single merged chunk `BufferGeometry`, a `THREE.InstancedMesh` per modular 3D asset, or a GPU tilemap lookup texture (`DataTexture` sampled in a fragment shader) for single-draw-call rendering.
- **Coordinate System Conversion**: Tiled uses top-left origin (`+X` right, `+Y` down, pixel coordinates). Convert carefully when feeding Y-up WebGL/Three.js (`+Z` down on XZ ground plane, or negated Y in 2D) and double-check tile-object bottom-left vs. rectangle top-left anchor conventions in the Tiled docs.
- **Verification Checklist**:
  - Test a fixture map containing horizontally, vertically, and diagonally flipped tiles and confirm rendered UVs/rotations match Tiled's viewport pixel-for-pixel.
  - Overlay debug collision wireframes over rendered tiles to verify polygon/rectangle offsets and Y-axis inversions align with zero drift.
  - Run `tiled --export-map json` cleanly in CI and verify missing external tileset paths fail fast with a clear error.

## Source & Licensing

- **Repository**: [https://github.com/mapeditor/tiled](https://github.com/mapeditor/tiled)
- **Website & Documentation**: [https://www.mapeditor.org/](https://www.mapeditor.org/)
- **License (Dual Split)**: Tiled's core desktop editor application is licensed under **GPL-2.0** (or later), while its map-reading library **`libtiled`** is permissively licensed under **BSD-2-Clause**. Crucially, every `.tmx`/`.tmj`/`.tsj` map and tileset you author and export with Tiled is 100% yours to ship in commercial or proprietary games under any license.
