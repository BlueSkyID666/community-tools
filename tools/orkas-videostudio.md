---
title: OrkasVideoStudio
tagline: Cut gameplay footage, assemble a trailer and render it to MP4 through a local CLI for coding agents.
kind: tool
category: video-storyboard
platforms:
  - universal
tags:
  - video-editing
  - game-trailers
  - ffmpeg
  - cli
license: MIT
repo_url: https://github.com/Orkas-AI/Orkas-VideoStudio
demo_url: https://github.com/Orkas-AI/Orkas-VideoStudio/releases/tag/v2026.12.10
install_cmd: npm install --no-save @orkas-ai/video-studio@2026.12.10
author:
  github: Orkas-AI
  name: Orkas
  url: https://github.com/Orkas-AI
agent_prompt: |
  Help me cut a trailer from gameplay captures I provide. Read the pinned release and the project README first. Explain the local Node.js 22+ and FFmpeg/ffprobe requirements before proposing any installation.

  Keep the editor alongside my game repo. Ask before installing anything, changing my build setup or overwriting files. Work on copies in a new output folder. Use the CLI help to confirm trim and concat options, test with a short sample, and report duration, dimensions and audio/video streams before editing the full trailer.
---

## What it does

OrkasVideoStudio is a local video workflow for coding agents. Use it with existing gameplay captures to trim pauses, join clips, attach captions or render an editable production timeline to MP4. It runs beside the game project and works with gameplay recordings from any engine. Optional generated media uses a separately configured provider and may incur charges there.

## How to use it

1. Read the release and check that Node.js 22 or later, FFmpeg and ffprobe are available. Install the pinned package in a separate tooling directory.
2. Run `npx ovs doctor`. Start with two short gameplay clips and check the options under `npx ovs edit trim --help` and `npx ovs edit concat --help`.
3. Save the preview to a new path. Confirm the clip order, audio and output duration before producing the full trailer.

## Links

- [Official source and README](https://github.com/Orkas-AI/Orkas-VideoStudio)
- [Pinned release](https://github.com/Orkas-AI/Orkas-VideoStudio/releases/tag/v2026.12.10)
