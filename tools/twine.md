---
title: Twine
tagline: Visual node-graph editor for nonlinear interactive stories and branching game dialogue, publishing standalone HTML or Git-friendly Twee 3 data.
kind: tool
category: narrative-dialogue
platforms:
  - universal
  - threejs
tags:
  - interactive-fiction
  - narrative
  - dialogue
  - branching-story
  - twee
  - story-graph
  - prototyping
  - visual-editor
license: GPL-3.0
repo_url: https://github.com/klembot/twinejs
demo_url: https://twinery.org/
image_url: ""
install_cmd: git clone https://github.com/klembot/twinejs.git
author:
  github: klembot
  name: Chris Klimas (klembot)
  url: https://github.com/klembot
verify_note: Reviewed klembot/twinejs passage graph architecture, Story Formats (Harlowe/SugarCube/Snowman/Chapbook), Twee 3 text interchange, and GPL-3.0 scope.
agent_prompt: |
  You are helping a game developer use Twine (https://github.com/klembot/twinejs) to prototype branching narratives or export structured Twee 3 / JSON story graphs into a Three.js, WebGL/WebGPU, or web game.
  1. Read the repository README and GPL-3.0 LICENSE first—remember that stories, Twee 3 source files, JSON exports, and published HTML games created with Twine belong 100% to the creator under any commercial or proprietary license (subject to the chosen Story Format's own permissive license), whereas modifying or redistributing Twine's own editor source code falls under GPL-3.0.
  2. Ask the user which integration pattern they want: authoring standalone browser interactive fiction (using SugarCube, Harlowe, Chapbook, or Snowman), or using Twine purely as a visual node-graph editor that exports Twee 3 (`.tw`/`.twee`) or JSON into a custom Three.js / React Three Fiber dialogue UI.
  3. Ask before installing Twee CLI parsers/compilers (such as `extwee` or Tweego) or adding custom narrative loaders to the project.
  4. For Three.js/game-engine integration, standardize on Twee 3 plain-text exports (`:: PassageName [tag1 tag2] {"position":"100,200"}`) so narratives diff cleanly in Git, parse passage links (`[[Label->Target]]` / `[[Target]]`) and tags into a typed TypeScript graph, and validate unreachable passages or broken links in CI.
  5. Keep presentation cleanly separated from story logic: avoid embedding raw DOM/CSS hacks inside passages that are meant to be rendered inside a React/Three.js HUD.
  6. Verify by running a graph-integrity check (no dead links, reachable start passage, valid tag metadata) and stepping through a multi-branch passage tree inside the game UI with save/load state restoration.
capabilities:
  - narrative-dialogue
  - crowd-npcs
  - procedural-cities
  - living-cities
search_terms:
  - branching dialogue
  - game narrative
  - procedural cities
  - urban environments
  - interactive fiction
  - narrative
  - dialogue
  - branching story
  - twee
  - story graph
technology:
  - Three.js
threejs_integration: ready
related:
  - ink
  - tracery
  - yarn-spinner
  - ai-town
---

> Open-source project by **[klembot](https://github.com/klembot)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

When designing a branching RPG questline, detective mystery, or interactive visual novel, linear text files make it hard to *see* structural bottlenecks, dead-end branches, or pacing loops at a glance.

**Twine** (`twinejs`, created by Chris Klimas) is the world's most widely adopted open-source **visual nonlinear story editor**—running zero-install in any browser (`twinery.org`) or as a cross-platform desktop app. Designers lay out passages as sticky-note cards connected by live link arrows, rapidly playtest branching choices in seconds, and either ship standalone HTML5 interactive fiction or export clean **Twee 3** plain-text / JSON passage graphs directly into a Three.js, React Three Fiber, or custom game dialogue engine.

## Key Capabilities & Technical Architecture

- **Visual Passage Graph Canvas**: Drag-and-drop 2D corkboard of passages with live incoming/outgoing link arrows, automatic broken-link highlighting, tag color-coding, search/replace across entire narratives, and instant one-click playtesting.
- **Pluggable Story Formats**: Decouples the editor from runtime semantics through swappable Story Formats—**Harlowe** (beginner-friendly macros), **SugarCube** (deep JS/CSS game-system power with saves, audio, and widgets), **Chapbook** (clean modern prose + modifiers), and **Snowman** (minimal JS/Markdown shell ideal for custom Three.js/WebGL hybrids)—plus JSON-exporting formats like **Twison** for engine ingestion.
- **Twee 3 Plain-Text Interchange**: Import and export standard `.twee`/`.tw` text files (`:: PassageTitle [tags] {"position":"x,y"}`), enabling clean Git version control, code review, CI link-checking, and seamless collaboration between visual writers in Twine and coding agents editing text files.
- **Zero-Dependency HTML5 Publishing**: Compiles an entire playable narrative into a single self-contained `.html` file (`<tw-storydata>` + `<tw-passagedata>`) that runs offline anywhere, ideal for rapid stakeholder playtests and itch.io narrative prototypes.
- **Extensible Web & Desktop App**: Built in React/TypeScript (with Electron desktop wrappers), storing projects locally in browser IndexedDB (web) or plain `.html` files on disk (desktop) with automatic backups.

## Integration & Implementation Playbook

1. **Choose Authoring Workflow (Visual + Twee 3)**:
   Use Twine in the browser at [https://twinery.org/](https://twinery.org/) or download the desktop app from the GitHub Releases page (or clone `https://github.com/klembot/twinejs.git` to build locally). For team game repositories, export to **Twee 3** (`.twee`) so every passage edit produces readable Git diffs.
2. **Structure Passages Cleanly for Engine Ingestion**:
   ```twee
   :: StoryTitle
   Station Nine

   :: Start [location:airlock] {"position":"100,100"}
   Emergency lights strobe across the frosted viewport.
   [[Override the airlock seal->Airlock_Force]]
   [[Radio the bridge->Bridge_Call]]

   :: Airlock_Force [sfx:alarm_loop] {"position":"300,50"}
   Klaxons wail as pressure equalizes.
   [[Step onto the hull->Hull_Walk]]
   ```
3. **Parse Twee 3 / Twine HTML Directly into Three.js / React UI**:
   ```ts
   export interface Passage {
     title: string;
     tags: string[];
     body: string;
     links: { label: string; target: string }[];
   }

   export function parseTwee(source: string): Map<string, Passage> {
     const passages = new Map<string, Passage>();
     const blocks = source.split(/^::\s+/m).slice(1);

     for (const block of blocks) {
       const [header, ...rest] = block.split(/\r?\n/);
       const title = header.replace(/\s*(\[.*?\]|\{.*?\})\s*/g, '').trim();
       const tagMatch = header.match(/\[([^\]]+)\]/);
       const tags = tagMatch ? tagMatch[1].trim().split(/\s+/) : [];
       const rawBody = rest.join('\n').trim();

       const links: { label: string; target: string }[] = [];
       const body = rawBody
         .replace(/\[\[([^\]]+)\]\]/g, (_, inner: string) => {
           const [left, right] = inner.split(/->|\|/);
           const label = left.trim();
           const target = (right ?? left).trim();
           links.push({ label, target });
           return '';
         })
         .trim();

       passages.set(title, { title, tags, body, links });
     }
     return passages;
   }
   ```
   Use passage `tags` (e.g., `location:airlock`, `sfx:alarm_loop`, `cam:closeup`) as clean declarative hooks that trigger Three.js camera cuts, lighting presets, and audio cues whenever the player enters a passage.
4. **Validate Narrative Graphs Automatically**:
   Add a lightweight Node/Vitest check in CI that parses every `.twee` file and asserts every `link.target` resolves to an existing passage key and no unintended orphan nodes exist.

## Performance Budget, Trade-offs & Verification

- **Engine Integration vs. Story Format Lock-In**: If you use Harlowe or SugarCube macros heavily (`(set: $x to 1)`, `<<if>>`), those scripts require the corresponding Story Format runtime inside HTML/DOM. If your end target is a Three.js/WebGL/WebGPU 3D game HUD, either embed Three.js behind a **Snowman/SugarCube** overlay or keep Twine passages macro-light (using tags + Twee 3/JSON export) so your game's own TypeScript state machine owns inventory, flags, and saves.
- **Web App Storage Caution**: The browser version of Twine stores stories in local browser storage (which can be cleared by browser cache resets). Always archive/export `.twee` or `.html` files into your Git repository regularly, or use the desktop app backed directly by filesystem files.
- **Scale & Modularity**: Very large RPGs with 1,000+ passages become visually dense on a single Twine board; split acts or chapters into separate `.twee` story files and stitch them cleanly in your game's narrative loader.
- **Verification Checklist**:
  - Run automated graph validation over exported `.twee` files to confirm zero broken `[[Target]]` links and a valid `Start` passage.
  - Playtest a branching loop end-to-end inside your Three.js/React HUD, verifying tag-driven scene transitions (`cam:`, `sfx:`) fire reliably and back/save/load restores the exact passage ID and visited set.
  - Verify special characters, Markdown formatting, and multi-line paragraphs render cleanly without raw `[[link]]` artifacts leaking into player-visible text.

## Source & Licensing

- **Repository**: [https://github.com/klembot/twinejs](https://github.com/klembot/twinejs)
- **Web App & Downloads**: [https://twinery.org/](https://twinery.org/)
- **License**: GPL-3.0 — **Important distinction**: every story, `.twee` file, JSON export, and compiled HTML interactive game you create with Twine is 100% yours to publish and sell under any commercial or proprietary license (individual built-in Story Formats like Harlowe, SugarCube, Snowman, and Chapbook carry permissive licenses for published output). GPL-3.0 applies strictly if you modify or redistribute Twine's own editor source code.
