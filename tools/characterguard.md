---
title: CharacterGuard
tagline: 'Offline Python voice checker for game writers and AI assistants: catches lines where a character''s dialogue drifts out of voice.'
kind: tool
category: narrative-dialogue
platforms:
  - universal
  - unreal
tags:
- writing
- narrative
- dialogue
- yarn-spinner
- ink
- unreal
- python
license: MIT
repo_url: https://github.com/khelevaster-ship-it/Characterguard
demo_url: ''
image_url: https://raw.githubusercontent.com/khelevaster-ship-it/Characterguard/claude/project-thread-9wsxes/docs/img/hero.svg
install_cmd: python -m characterguard path/to/your_script.csv
author:
  github: khelevaster-ship-it
  name: khelevaster-ship-it (@ParadigmFoundry)
  url: https://github.com/khelevaster-ship-it/
verify_note: Reviewed repository; listed with @ParadigmFoundry / khelevaster-ship-it permission.
capabilities:
  - narrative-dialogue
  - crowd-npcs
  - character-realism
  - skeletal-rigging
  - spatial-audio
  - procedural-audio
search_terms:
  - branching dialogue
  - game narrative
  - realistic characters
  - 3D avatars
  - spatial audio
  - procedural SFX
  - writing
  - narrative
  - dialogue
  - yarn spinner
technology:
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - ink
  - tracery
  - clipen
  - recastnavigation
---

> Created by **[@ParadigmFoundry](https://x.com/ParadigmFoundry)** ([github.com/khelevaster-ship-it](https://github.com/khelevaster-ship-it/)). Listed on Directed Games with the author's permission — this is a community tool, not built by Directed Games.

## What it is for (and when you need it)

In story-heavy games—especially RPGs, adventures, or narrative games written with help from AI—it is painfully easy for characters to slowly blend together until your gruff blacksmith sounds just like your sarcastic rogue, or a character suddenly slips into generic "AI narrator" phrasing mid-quest.

**CharacterGuard** is an offline, zero-dependency Python tool that reads your game's dialogue script, learns each character's actual speech patterns from their own lines, and writes a plain-English report pointing out the exact passages where someone stops sounding like themselves.

## How it is used (step by step)

1. **Install Python 3.8+ and grab the repo:** No internet connection and no external packages are needed.
2. **Run one command on your script:**
   ```
   python -m characterguard path/to/your_script.csv
   ```
   It works directly with **CSV/spreadsheets**, **Unreal Engine Data Tables**, **Yarn Spinner**, **Ink**, and plain `NAME: line` text files. (Non-coders can simply hand the folder to Claude Code/Cursor and say *"Set up CharacterGuard on my script by following AGENT_SETUP.md."*)
3. **Read `voice_report.md`:** For every flagged section (~250-word windows), CharacterGuard names which other cast member the lines sound closer to, lists the specific writing habits that differ in plain counts, and quotes a few of that character's most typical lines so you can judge by ear.
4. **Optional AI-habit & story continuity checks:** Pass `--ai-habits` to highlight overused AI phrasing (like *"it's not X, it's Y"*), or try the beta **agent story-writing kit** (`AGENT_WRITE.md`) which checks continuity rules like dead speakers talking, impossible travel times, wrong item holders, and forgotten plot setups.

## Quick start & links

- **Try on the bundled example:** `python -m characterguard examples/school_for_scandal.csv`
- **Source:** https://github.com/khelevaster-ship-it/Characterguard
