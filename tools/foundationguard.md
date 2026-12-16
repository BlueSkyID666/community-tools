---
title: FoundationGuard
tagline: 'Deterministic guard rails for AI coding agents: blocks force-pushes, weakened tests, and disabled checks before they happen.'
kind: tool
category: agent-guardrails
platforms:
  - universal
tags:
- ai-agents
- claude-code
- guardrails
- testing
- git
- python
- safety
license: MIT
repo_url: https://github.com/khelevaster-ship-it/Foundation_Guard
demo_url: https://github.com/khelevaster-ship-it/Foundation_Guard/blob/main/docs/GUIDE.md
image_url: https://raw.githubusercontent.com/khelevaster-ship-it/Foundation_Guard/main/docs/img/hero.svg
install_cmd: git clone https://github.com/khelevaster-ship-it/Foundation_Guard.git
author:
  github: khelevaster-ship-it
  name: khelevaster-ship-it (@ParadigmFoundry)
  url: https://github.com/khelevaster-ship-it/
verify_note: Reviewed repository; listed with @ParadigmFoundry / khelevaster-ship-it permission.
capabilities:
  - agent-skills
  - agent-guardrails
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - coding agent skills
  - AI game dev
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - ai agents
  - claude code
  - guardrails
  - testing
technology:
  - Python
threejs_integration: ready
related:
  - bgfx
  - comfyui-trellis2
  - gameplay-ability-system-for-unity
  - ggrs
---

> Created by **[@ParadigmFoundry](https://x.com/ParadigmFoundry)** ([github.com/khelevaster-ship-it](https://github.com/khelevaster-ship-it/)). Listed on Directed Games with the author's permission — this is a community tool, not built by Directed Games.

## What it is for (and when you need it)

If you are building a game with an AI coding assistant like **Claude Code**—especially if you are not a full-time software engineer—you have probably seen an agent try to "fix" a failing test by quietly deleting the assertion, replacing it with `assert True`, turning off a linter, or force-pushing broken code to Git.

Prompt instructions ("please don't break tests") only *ask* the AI to behave. **FoundationGuard** is a real, deterministic safety harness that runs **outside** the AI agent so your helper literally cannot mark its own homework. Built while developing a real Unreal Engine game (where it blocked 41 risky agent steps in 10 days), it catches destructive actions *before* they execute.

## How it is used (step by step)

1. **Install Python 3.10+ and grab the repo:** Zero third-party Python packages are required—it runs entirely on Python's standard library.
2. **Pick full kit or Lean mode:** Use the full harness (592 fault-injection-tested rules) or **FoundationGuard lean** (~1/10th the size, designed to ask the owner almost nothing while refusing irreversible actions, allowing only tested pushes, and flagging weakened checks in plain English at merge).
3. **Wire it into your project & coding agent:** Follow `docs/GUIDE.md` (and switch on GitHub branch protection per `docs/GITHUB_PROTECTION.md`).
4. **Stay in control in plain English:** Whenever the AI tries to weaken a test, alter a guard file, or run an unsafe Git command, FoundationGuard blocks the step and puts a short, plain-English yes/no question in front of *you*—the agent cannot answer for you.

## Key capabilities

- **Deterministic, not another LLM's opinion:** Runs locally on your machine before each tool step executes.
- **592 proven rules:** Every single rule is verified by switching it off on purpose and proving its check fails.
- **Pairs well with AI code review:** FoundationGuard prevents bad steps up front while AI reviewers inspect design quality afterward.

## Quick start & links

- **Setup guide:** https://github.com/khelevaster-ship-it/Foundation_Guard/blob/main/docs/GUIDE.md
- **Source:** https://github.com/khelevaster-ship-it/Foundation_Guard
