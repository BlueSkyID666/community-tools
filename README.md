# Directed Games — Community Tools Registry

This repository powers the verified community tools directory on **[directedgames.com/build/](https://directedgames.com/build/)**.

Every file in [`tools/`](tools/) becomes:
- A searchable, categorized card on **https://directedgames.com/build/**
- A dedicated showcase page at **https://directedgames.com/tools/\<slug\>/** with your Markdown guide, repository link, install command, and a copyable **"Set it up with your coding agent"** prompt.
- A clean LLM-readable Markdown spec at **https://directedgames.com/tools/\<slug\>.md** indexed automatically in **https://directedgames.com/llms.txt** and **https://directedgames.com/wp-sitemap.xml**.

### Using this library with an AI coding agent (`SKILL.md`)

Install [`SKILL.md`](SKILL.md) (also served live at **https://directedgames.com/tools-skill.md**) into Claude Code, Codex, Cursor, or another coding agent so it can search `dist/manifest.json` or `/llms.txt`, audit upstream licenses, inspect pinned source files, and cleanly integrate or port open-source game-engine techniques into your project.

When a pull request is reviewed and merged into `main`, GitHub Actions automatically syncs it to `directedgames.com` as **Verified**.

> **Registry only — no third-party code is hosted here.** Submit a Markdown entry pointing to your public repository (`github.com`, `gitlab.com`, `codeberg.org`, or `bitbucket.org`). You keep full ownership of your code, releases, and license.

---

## How to add your tool (3 steps)

1. **Fork this repo** and copy [`TEMPLATE.md`](TEMPLATE.md) to `tools/<your-tool-slug>.md` (lowercase letters, digits, hyphens only, e.g. `tools/my-mesh-tool.md`).
2. **Fill in the frontmatter and Markdown guide**, including a clear `agent_prompt` so developers can paste it into Claude Code, Codex, or another coding agent to set up your tool in their game project.
3. **Open a Pull Request.** CI will validate your file and check links automatically. Once a maintainer reviews and merges it, your tool goes live on `directedgames.com/build/` and `directedgames.com/tools/<your-tool-slug>/` within seconds.

Prefer not to use GitHub? You can also submit directly at **[directedgames.com/tools/new/](https://directedgames.com/tools/new/)** (web submissions go live immediately as *Unverified* until a moderator reviews them).

---

## Field reference

| Field | Required | Rules |
|---|---|---|
| `title` | Yes | 3–80 characters |
| `tagline` | Yes | 10–160 characters (shown on cards at `/build/`) |
| `kind` | Yes | `skill`, `workflow`, `tool`, `plugin`, `library`, or `other` |
| `category` | Yes | One of the category slugs listed below |
| `platforms` | No | Target engines/APIs: `threejs`, `webgpu`, `webgl`, `universal`, `godot`, `unity`, `unreal`, `rust`, `cpp` |
| `repo_url` | Yes | Public `https://` repo on `github.com`, `gitlab.com`, `codeberg.org`, or `bitbucket.org` (subdirectory links like `…/tree/main/skills/foo` are allowed) |
| `author.github` | Yes | Author's GitHub handle (without `@`) |
| `author.name` | No | Display name shown on the tool page (defaults to `author.github`) |
| `author.url` | No | Author website or profile (`https://`, defaults to GitHub profile) |
| `tags` | No | Up to 8 lowercase tags (max 30 chars each) |
| `license` | No | SPDX identifier or short license name (max 60 chars, e.g. `MIT`, `Apache-2.0`) |
| `install_cmd` | No | Single-line install or clone command (max 300 chars) |
| `agent_prompt` | No | Copyable setup instructions for coding agents (max 3,000 chars). Recommended! If omitted, Directed generates a default prompt from your `kind`, `repo_url`, and `install_cmd`. |
| `demo_url` | No | Live demo or documentation URL (`https://`, max 255 chars) |
| `image_url` | No | 16:9 preview screenshot (`https://` PNG/JPG/WebP/SVG, max 255 chars) |
| *Markdown body* | No | Tool page readme (up to 20,000 chars). Headings, lists, links, images, and code blocks are supported. |

### Valid `category` slugs

- **3D & Modeling:** `modeling-cad`, `mesh-processing`, `rigging-animation`, `textures-materials`
- **Characters & Avatars:** `clothing`, `hair-groom`
- **Worlds & Rendering:** `worlds-terrain`, `level-design`, `rendering-lighting`, `shaders-vfx`
- **2D, UI & Video:** `vector-2d`, `ui-hud`, `video-storyboard`
- **Narrative & Audio:** `narrative-dialogue`, `audio-sfx`
- **Agents, CLI & Engineering:** `agent-guardrails`, `cli-pipeline`, `gameplay-physics`

---

## Writing a great `agent_prompt`

The `agent_prompt` appears in the **"Set it up with your coding agent"** box on your tool's page. Good prompts:
- Tell the agent to **read the README first** before running commands.
- State clearly whether the tool lives **inside** the game repo (e.g. a library or `.claude/skills/` skill) or **alongside** it (e.g. a standalone CLI or Blender/ComfyUI pipeline).
- Ask the user before installing global packages, modifying build configs, or overwriting files.
- Never pipe remote scripts into a shell (`curl ... | sh`), hide obfuscated commands, or touch credentials.

---

## Local validation

```bash
python3 scripts/validate_and_build.py --check-urls
```
