---
title: "Azgaar's Fantasy Map Generator"
tagline: "Cultural Markov name synthesis and grammar-aware geographic toponym engine for procedural worlds and settlements."
kind: tool
category: worlds-terrain
platforms:
  - universal
tags:
  - procedural-generation
  - toponyms
  - markov-chains
  - worldbuilding
  - typescript
  - fantasy-maps
  - naming
license: ""
repo_url: "https://github.com/Azgaar/Fantasy-Map-Generator"
demo_url: "https://azgaar.github.io/Fantasy-Map-Generator"
image_url: https://github.com/Azgaar/Fantasy-Map-Generator/assets/26469650/9502eae9-92e0-4d0d-9f17-a2ba4a565c01
install_cmd: "git clone https://github.com/Azgaar/Fantasy-Map-Generator.git"
author:
  github: "Azgaar"
  name: "Azgaar"
  url: "https://github.com/Azgaar"
agent_prompt: |
  Before integrating or porting naming code from `Azgaar/Fantasy-Map-Generator`, read the upstream `README.md` and check the repository's current license terms before using code or corpora in commercial projects.

  Inspect these key source files in the naming subsystem:
  - `src/model/society/names/corpora.ts` (`chainOf`, `strangeness`, `walkChain`, `mineEndings`, `syllables`)
  - `src/model/society/names/names-generator.ts` (`WORD_TRIES`, `getWord`)
  - `src/model/society/names/lexicon.ts` (`formsOf`, `templatesOf`, `coin`)
  - `src/model/society/names/meanings.ts` (`CLIPPED`, `compose`, `isStub`, `layoutsOf`, `agrees`, `fitsBase`, `wordsOf`, `isRoot`)
  - `src/model/society/names/toponyms-generator.ts` (`TRIES`, `nameBurgs`, `pickBurg`, `fillBurg`, `accept`, `getNeighbor`, `proper`)

  Then port or adapt the cultural Markov and semantic toponym pipeline into the target game repository:
  1. Ask the user before adding dependencies, copying corpora, or overwriting existing worldbuilding modules.
  2. Supply explicit local adapters for `NameBases`, capitalization, seeded RNG, and site descriptors rather than assuming unseen upstream tables.
  3. Preserve immutable corpus arrays (since caches key on array/object identity), UTF-16 length accounting, boundary-padded trigram strangeness scoring, strict-to-unrestricted template layout relaxation, and batch collision tracking.
  4. Verify with deterministic tests covering one-entry Markov chains, part-length and total-length fit checks (`total <= 2 * max` and each part `<= max`), collision-driven salt advancement, and bounded 12-attempt proper-name fallback.
verify_note: "Reviewed Azgaar/Fantasy-Map-Generator society naming, Markov corpora, lexicon, and toponym modules at commit 65c74ff."
capabilities:
  - procedural-terrain
  - worlds-terrain
  - weather-precipitation
  - wind-simulation
  - hydraulic-erosion
  - character-realism
  - skeletal-rigging
  - procedural-cities
search_terms:
  - open world terrain
  - procedural environments
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - TypeScript
threejs_integration: ready
related:
  - solar-system
  - scatter
  - ecctrl
  - crest
---

> Open-source project by **[Azgaar](https://github.com/Azgaar)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural worlds lose believability the moment every town sounds like random syllable soup—or worse, when a desert outpost is randomly named "Greenbay." **Azgaar's Fantasy Map Generator** goes well beyond basic character Markov chains by pairing a phonotactically aware pseudo-syllable generator with a structured **semantic toponym engine** that turns geography, terrain elevation, nearby settlements, and cultural grammar rules into grounded place names.

For Directed Games teams building expansive procedural worlds, strategy maps, or terrain sandboxes in TypeScript and the browser, extracting this naming pipeline delivers two clear wins: consistent regional linguistics across hundreds of settlements, and structured meaning metadata (`pattern`, `tokens`, `originBase`, `sourcePlace`) that lets UI inspectors, quest generators, and LLM narrative agents know *why* a town is named what it is.

## Technical Architecture & Key Source Files

The naming subsystem divides responsibilities cleanly across corpus training, word generation, lexical coining, morphological composition, and map-wide settlement naming.

- **Pseudo-syllable splitting & Markov corpora**: [`corpora.ts#L16-L39`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/corpora.ts#L16-L39) (`chainOf`) and [`corpora.ts#L169-L219`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/corpora.ts#L169-L219) (`syllables`) normalize corpus words and segment them into chunks up to 5 UTF-16 code units, isolating spaces/hyphens and respecting script boundaries, vowel lookahead, and protected digraphs (like `oo` and `ch`). Transitions index each chunk by the preceding chunk's final code unit (preserving duplicate frequencies and explicit empty terminal entries).
- **Bounded walks, strangeness ranking & suffix mining**: [`corpora.ts#L85-L126`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/corpora.ts#L85-L126) (`walkChain`) caps walks at 20 steps, restarting on premature terminals and trimming a single trailing separator. [`corpora.ts#L43-L83`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/corpora.ts#L43-L83) (`strangeness`) scores draws by counting unseen `^...$`-padded trigrams plus a duplicate-word penalty, while [`names-generator.ts#L11-L16`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/names-generator.ts#L11-L16) and [`names-generator.ts#L69-L115`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/names-generator.ts#L69-L115) (`getWord`) run up to 12 seeded redraws seeking strictly better scores (bypassing scoring on syllabic scripts). [`corpora.ts#L129-L166`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/corpora.ts#L129-L166) (`mineEndings`) extracts frequent 3–5 letter corpus suffixes for lexical coining.
- **Cultural lexicon & coined vocabulary**: [`lexicon.ts#L47-L88`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/lexicon.ts#L47-L88) (`formsOf`), [`lexicon.ts#L113-L130`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/lexicon.ts#L113-L130) (`templatesOf`), and [`lexicon.ts#L165-L208`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/lexicon.ts#L165-L208) (`coin`) resolve forms in precedence order (authored → inherited → shared, falling back to generic land forms when needed) and synthesize missing settlement words via mined suffixes or a 60-attempt relaxed Markov loop.
- **Grammar-aware layout composition & clipping**: [`meanings.ts#L114-L443`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/meanings.ts#L114-L443) (`compose`, `isStub`, `layoutsOf`, `agrees`, `fitsBase`, `wordsOf`, `isRoot`) enumerates slot-filling layouts across strict, loose, and unrestricted agreement passes, samples a template by weight first (so templates with combinatorially many form matches do not skew probabilities), and progressively shortens long candidates—trying short forms, 3/2/1-chunk clipping, or dropping modifiers—while tracking a `whole` quality flag.
- **Batch settlement naming & relative proximity**: [`toponyms-generator.ts#L235-L359`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/toponyms-generator.ts#L235-L359) (`nameBurgs`, `pickBurg`, `fillBurg`) and [`toponyms-generator.ts#L716-L882`](https://github.com/Azgaar/Fantasy-Map-Generator/blob/65c74ff299b54c144b6aa0b4d66ac37285fd8abc/src/model/society/names/toponyms-generator.ts#L716-L882) (`accept`, `getNeighbor`, `proper`) iterate settlements deterministically, discover same-culture neighbors within `(width + height) / 40` (enabling upper/lower modifiers when cell elevation differs by at least 8), try up to 12 semantic meanings across salts `0, 1, 2`, maintain an exact-string collision set, and fall back to up to 12 proper Markov draws if semantic acceptance fails.

## Integration & Implementation Playbook

Key contracts to uphold when porting this system into a standalone game or world generator:

- **Immutability for cache safety**: Corpus transition caches and parsed templates key on array/object identity. Whenever a tool or designer edits a culture's word list, replace the entire array reference rather than mutating in place.
- **Units & meaning separation**: Length limits count UTF-16 code units (not grapheme clusters). Neighbor radii use shared map `x/y` coordinates and elevation deltas use raw cell height units. Always persist the structured meaning record (`pattern`, ordered `tokens`, `originBase`, optional `salt`, `~` prefix for proper roots) alongside display strings so lore UI and rename tools never need to reverse-parse rendered text.

Implementation roadmap:

1. **Build the syllable splitter and transition multimap**: Preserve multiplicity in transition buckets, store explicit terminal tokens, precompute boundary-padded corpus trigrams (`^`/`$`), and record trailing consonant runs for clean clipping.
2. **Wire bounded walking, strangeness ranking, and lexical coining**: Implement the 20-step chain walker and 12-redraw strangeness selector. For coined lexicon terms, build the 60-attempt loop that relaxes the max length by +1 every 12 tries, filters out words below min or above `currentMax + 2`, and checks phonotactic familiarity before accepting.
3. **Add suffix mining and cultural form resolution**: Mine letter-only suffixes of length 3–5 with at least 2 leading characters and 3 corpus hits, suppressing nested sub-suffixes with higher frequency or equal frequency and longer span. Allocate three forms per settlement category round-robin, filling gaps with generated 3–4 unit stems.
4. **Implement template parsing and progressive fit reduction**: Enumerate candidate layouts at strict → loose → unrestricted levels checking positional rules, suffix adjacency, and grammatical class agreement. Sample the template by template weight, then sample a layout by the product of form weights (default weight `1`). Validate fit (`total <= 2 * max` and every space/hyphen token `<= max`), marking `whole = false` if constraints were relaxed, a modifier was dropped, a repeated join occurred, or a root was clipped below two-thirds.
5. **Drive deterministic settlement batches with explicit local adapters**: Provide your own `NameBases`, capitalization, seeded PRNG, and site-tag adapters (since upstream default tables are separate). Seed each draw from `(mapSeed, entityType, entityId, roll)`, pre-populate collisions from existing active settlements, and update the collision set and per-culture neighbor index immediately upon accepting each name.

## Performance Budget, Trade-offs & Verification

- **Memory & CPU scaling**: Storing `S` pseudo-syllables from `N` training words holds `S + N` transition entries plus trigram sets. Each ranked Markov draw executes at most `13 * 20 = 260` walk steps. During semantic composition with `T` templates, `K` slots, and up to `F` forms per slot, a single strictness pass can generate up to `T * F^K` layouts (e.g., `4 * 5^3 = 500` layouts) before pruning. Profile cold corpus cache builds, layout counts per strictness tier, and collision retries on both sparse and dense maps.
- **Common failure modes**:
  - *Stale phonetics after editing*: Caused by mutating a corpus array in place; always swap array references.
  - *Order-dependent renames*: Even with per-ID seeds, changing settlement processing order alters collision sets and same-culture neighbor pools; enforce stable input sorting.
  - *Silent collisions on fallback*: After 12 proper-name retries fail to find an unused string, fallback intentionally returns the last draw; log fallback exhaustion separately from semantic acceptance so designers can expand thin corpora.
- **Verification checks**:
  - *Single-word corpus check*: Train on `["ba"]`, assert the empty-key bucket contains `"ba"` and the `"a"` bucket holds a terminal, and confirm `walk(2, 2)` returns `"ba"`.
  - *Exact fit & whole-flag fixture*: Configure bounds `[3, 4]` with one strict `modifier + " " + generic` template using `"red"` and `"ford"` and a local capitalizer producing `"Red Ford"`. Verify part lengths `(3, 4)` and total `8 = 2 * 4` return `{ name: "Red Ford", whole: true }`, whereas `"Red Fords"` fails the part-length limit.
  - *Batch collision & fallback tests*: Seed an existing settlement to collide with salt `0`, assert salt `1` wins and blocks reuse by the next settlement, and verify forced full collisions cap proper fallback at exactly 12 attempts.

## Source & Licensing

- **Repository**: [https://github.com/Azgaar/Fantasy-Map-Generator](https://github.com/Azgaar/Fantasy-Map-Generator)
- **Live Demo**: [https://azgaar.github.io/Fantasy-Map-Generator](https://azgaar.github.io/Fantasy-Map-Generator)
- **License**: Not specified in registry metadata — verify the upstream repository's license file and any included name-base data terms directly on GitHub before redistributing code or corpora in a commercial game.
