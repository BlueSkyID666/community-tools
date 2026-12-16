#!/usr/bin/env python3
"""Validate tools/*.md entries and compile dist/manifest.json for directedgames.com.

Mirrors the exact validation rules in directed-core's CommunityTools.php and
RegistrySync.php so PR CI catches every issue before merge.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required (pip install pyyaml).", file=sys.stderr)
    sys.exit(2)


KINDS = {"skill", "workflow", "tool", "plugin", "library", "other"}

PLATFORMS = {
    "universal",
    "threejs",
    "webgpu",
    "webgl",
    "godot",
    "unity",
    "unreal",
    "rust",
    "cpp",
}

CATEGORIES = {
    "modeling-cad",
    "mesh-processing",
    "rigging-animation",
    "textures-materials",
    "clothing",
    "hair-groom",
    "worlds-terrain",
    "level-design",
    "rendering-lighting",
    "shaders-vfx",
    "vector-2d",
    "ui-hud",
    "video-storyboard",
    "narrative-dialogue",
    "audio-sfx",
    "agent-guardrails",
    "cli-pipeline",
    "gameplay-physics",
}

INTEGRATION_LEVELS = {
    "ready": "ready",
    "adaptation": "adaptation",
    "reference": "reference",
    "requires-port": "reference",
    "experimental": "experimental",
    "incompatible": "incompatible",
}

FEATURE_COMPAT_STATUSES = {
    "native",
    "experimental",
    "requires-port",
    "webgl-only",
    "unsupported",
}

CAPABILITY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}[a-z0-9]$")

REPO_HOSTS = {"github.com", "gitlab.com", "codeberg.org", "bitbucket.org"}
RESERVED_SLUGS = {"new", "edit", "page", "feed"}

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,118}[a-z0-9]$")
GITHUB_HANDLE_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
SEG_RE = re.compile(r"^[A-Za-z0-9._-]{1,100}$")

# Safety heuristics for PR reviewers auditing install_cmd and agent_prompt.
SUSPICIOUS_PATTERNS = [
    (re.compile(r"(?i)\b(curl|wget)\b[^|\n]*\|\s*(ba|z|da)?sh\b"), "Pipes remote download into a shell (`curl|sh` / `wget|sh`)."),
    (re.compile(r"(?i)\bbase64\b[^|\n]*-d[^|\n]*\|\s*(ba|z|da)?sh\b"), "Decodes base64 directly into a shell."),
    (re.compile(r"(?i)\brm\s+-rf\s+(/|~|\$HOME)\b"), "Contains destructive `rm -rf` targeting root or home."),
    (re.compile(r"(?i)(~/.ssh|/etc/passwd|\.aws/credentials|id_rsa)"), "References sensitive credential/system paths."),
    (re.compile(r"(?i)ignore\s+(all\s+)?(previous|prior)\s+instructions"), "Possible prompt-injection phrase."),
]


def parse_frontmatter(path: Path) -> tuple[dict, str]:
    raw = path.read_text(encoding="utf-8")
    if "\x00" in raw:
        raise ValueError("File contains NUL bytes.")
    lines = raw.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("File must start with YAML frontmatter delimited by `---`.")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Closing `---` frontmatter delimiter not found.")
    fm_text = "\n".join(lines[1:end_idx])
    body = "\n".join(lines[end_idx + 1 :]).strip()
    data = yaml.safe_load(fm_text)
    if not isinstance(data, dict):
        raise ValueError("YAML frontmatter must be a mapping.")
    return data, body


def clean_repo_url(raw: str) -> str:
    raw = raw.strip()
    parsed = urllib.parse.urlparse(raw)
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if parsed.scheme.lower() != "https" or host not in REPO_HOSTS or parsed.username or parsed.password or parsed.port:
        raise ValueError(f"repo_url must be a public https:// URL on {', '.join(sorted(REPO_HOSTS))}.")
    path = re.sub(r"\.git$", "", parsed.path.rstrip("/"))
    segs = [s for s in path.split("/") if s]
    if len(segs) < 2 or len(segs) > 12:
        raise ValueError("repo_url must include owner and repository (2-12 path segments).")
    for seg in segs:
        if not SEG_RE.match(seg) or seg in {".", ".."}:
            raise ValueError(f"repo_url contains invalid path segment: {seg!r}")
    url = f"https://{host}/{'/'.join(segs)}"
    if len(url) > 255:
        raise ValueError("repo_url must be at most 255 characters.")
    return url


def clean_https_url(raw: str, field: str) -> str:
    val = raw.strip()
    if not val:
        return ""
    parsed = urllib.parse.urlparse(val)
    if parsed.scheme.lower() != "https" or not parsed.netloc:
        raise ValueError(f"{field} must be a full https:// URL.")
    if len(val) > 255:
        raise ValueError(f"{field} must be at most 255 characters.")
    return val


def check_url_reachable(url: str) -> str | None:
    headers = {"User-Agent": "DirectedGames-CommunityTools-Validator/1.0"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                if 200 <= resp.status < 400:
                    return None
                return f"HTTP {resp.status}"
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in {403, 405, 501}:
                continue
            return f"HTTP {e.code}"
        except Exception as e:
            return str(e)
    return "Unreachable"


def scan_safety(slug: str, install_cmd: str, agent_prompt: str) -> list[str]:
    warnings: list[str] = []
    for label, text in (("install_cmd", install_cmd), ("agent_prompt", agent_prompt)):
        if not text:
            continue
        for pat, msg in SUSPICIOUS_PATTERNS:
            if pat.search(text):
                warnings.append(f"`{slug}` ({label}): {msg}")
    return warnings


def validate_tool(path: Path) -> tuple[dict, list[str]]:
    slug = path.stem
    if not SLUG_RE.match(slug):
        raise ValueError(f"Filename `{path.name}` must be a lowercase slug (a-z, 0-9, hyphens, 3-120 chars).")
    if slug in RESERVED_SLUGS:
        raise ValueError(f"Slug `{slug}` is reserved.")

    fm, body = parse_frontmatter(path)

    title = str(fm.get("title") or "").strip()
    if not (3 <= len(title) <= 80):
        raise ValueError("title must be 3-80 characters.")

    tagline = str(fm.get("tagline") or "").strip()
    if not (10 <= len(tagline) <= 160):
        raise ValueError("tagline must be 10-160 characters.")

    kind = str(fm.get("kind") or "").strip().lower()
    if kind not in KINDS:
        raise ValueError(f"kind must be one of: {', '.join(sorted(KINDS))}.")

    category = str(fm.get("category") or "").strip().lower()
    if category not in CATEGORIES:
        raise ValueError(f"category `{category}` is invalid; see README.md for allowed slugs.")

    repo_url = clean_repo_url(str(fm.get("repo_url") or ""))
    demo_url = clean_https_url(str(fm.get("demo_url") or ""), "demo_url")
    image_url = clean_https_url(str(fm.get("image_url") or ""), "image_url")

    install_cmd = re.sub(r"\s+", " ", str(fm.get("install_cmd") or "").strip())
    if len(install_cmd) > 300:
        raise ValueError("install_cmd must be a single line under 300 characters.")

    agent_prompt = str(fm.get("agent_prompt") or "").strip()
    if len(agent_prompt) > 3000:
        raise ValueError("agent_prompt must be under 3,000 characters.")

    license_str = str(fm.get("license") or "").strip()
    if len(license_str) > 60:
        raise ValueError("license must be under 60 characters.")

    engine_version = str(fm.get("engine_version") or "").strip()
    if len(engine_version) > 120:
        raise ValueError("engine_version must be under 120 characters.")

    downgrade_reason = str(fm.get("downgrade_reason") or "").strip()
    if len(downgrade_reason) > 255:
        raise ValueError("downgrade_reason must be under 255 characters.")

    if len(body) > 20000:
        raise ValueError("Markdown description body must be under 20,000 characters.")

    raw_tags = fm.get("tags") or []
    if isinstance(raw_tags, str):
        raw_tags = [t.strip() for t in raw_tags.split(",")]
    if not isinstance(raw_tags, list):
        raise ValueError("tags must be a YAML list or comma-separated string.")
    tags: list[str] = []
    for t in raw_tags:
        clean_t = str(t).strip().lstrip("#").lower()
        if not clean_t:
            continue
        if len(clean_t) > 30:
            raise ValueError(f"Tag `{clean_t}` exceeds 30 characters.")
        if clean_t not in tags:
            tags.append(clean_t)
    if len(tags) > 8:
        raise ValueError("Specify at most 8 tags.")

    raw_platforms = fm.get("platforms") or []
    if isinstance(raw_platforms, str):
        raw_platforms = [p.strip() for p in raw_platforms.split(",")]
    if not isinstance(raw_platforms, list):
        raise ValueError("platforms must be a YAML list or comma-separated string.")
    platforms: list[str] = []
    for p in raw_platforms:
        clean_p = str(p).strip().lower()
        if not clean_p:
            continue
        if clean_p not in PLATFORMS:
            raise ValueError(f"Platform `{clean_p}` is invalid; allowed: {', '.join(sorted(PLATFORMS))}.")
        if clean_p not in platforms:
            platforms.append(clean_p)
    if len(platforms) > 8:
        raise ValueError("Specify at most 8 platforms.")

    raw_author = fm.get("author")
    if not isinstance(raw_author, dict):
        raise ValueError("author must be a mapping with at least `github`.")
    gh = str(raw_author.get("github") or "").strip().lstrip("@")
    if not GITHUB_HANDLE_RE.match(gh):
        raise ValueError(f"author.github `{gh}` is not a valid GitHub handle.")
    author_name = str(raw_author.get("name") or gh).strip()[:100]
    author_url = clean_https_url(str(raw_author.get("url") or f"https://github.com/{gh}"), "author.url")

    verify_note = str(fm.get("verify_note") or "").strip()

    raw_caps = fm.get("capabilities") or []
    if isinstance(raw_caps, str):
        raw_caps = [c.strip() for c in raw_caps.split(",")]
    if not isinstance(raw_caps, list):
        raise ValueError("capabilities must be a YAML list.")
    capabilities: list[str] = []
    for c in raw_caps:
        clean_c = str(c).strip().lower()
        if not clean_c:
            continue
        if not CAPABILITY_RE.match(clean_c):
            raise ValueError(f"Capability `{clean_c}` must be a lowercase hyphenated slug.")
        if clean_c not in capabilities:
            capabilities.append(clean_c)
    if len(capabilities) > 10:
        raise ValueError("Specify at most 10 capabilities.")

    raw_terms = fm.get("search_terms") or []
    if isinstance(raw_terms, str):
        raw_terms = [t.strip() for t in raw_terms.split(",")]
    if not isinstance(raw_terms, list):
        raise ValueError("search_terms must be a YAML list.")
    search_terms: list[str] = []
    for t in raw_terms:
        clean_term = re.sub(r"\s+", " ", str(t).strip())
        if not clean_term:
            continue
        if len(clean_term) > 80:
            raise ValueError(f"search_term `{clean_term}` exceeds 80 characters.")
        if clean_term.lower() not in {s.lower() for s in search_terms}:
            search_terms.append(clean_term)
    if len(search_terms) > 12:
        raise ValueError("Specify at most 12 search_terms.")

    raw_tech = fm.get("technology") or []
    if isinstance(raw_tech, str):
        raw_tech = [t.strip() for t in raw_tech.split(",")]
    if not isinstance(raw_tech, list):
        raise ValueError("technology must be a YAML list.")
    technology: list[str] = []
    for t in raw_tech:
        clean_tech = re.sub(r"\s+", " ", str(t).strip())
        if not clean_tech:
            continue
        if len(clean_tech) > 30:
            raise ValueError(f"technology `{clean_tech}` exceeds 30 characters.")
        if clean_tech.lower() not in {x.lower() for x in technology}:
            technology.append(clean_tech)
    if len(technology) > 8:
        raise ValueError("Specify at most 8 technology entries.")

    raw_int = str(fm.get("threejs_integration") or "").strip().lower()
    if raw_int and raw_int not in INTEGRATION_LEVELS:
        raise ValueError(
            f"threejs_integration `{raw_int}` is invalid; allowed: {', '.join(sorted(INTEGRATION_LEVELS))}."
        )
    threejs_integration = INTEGRATION_LEVELS.get(raw_int, "")

    raw_fc = fm.get("feature_compat") or {}
    if not isinstance(raw_fc, dict):
        raise ValueError("feature_compat must be a YAML mapping of feature -> status.")
    feature_compat: dict[str, str] = {}
    for fk, fv in raw_fc.items():
        clean_fk = str(fk).strip().lower()
        clean_fv = str(fv).strip().lower()
        if not clean_fk:
            continue
        if not CAPABILITY_RE.match(clean_fk):
            raise ValueError(f"feature_compat key `{clean_fk}` must be a lowercase slug.")
        if clean_fv not in FEATURE_COMPAT_STATUSES:
            raise ValueError(
                f"feature_compat status `{clean_fv}` for `{clean_fk}` is invalid; allowed: {', '.join(sorted(FEATURE_COMPAT_STATUSES))}."
            )
        feature_compat[clean_fk] = clean_fv
    if len(feature_compat) > 12:
        raise ValueError("Specify at most 12 feature_compat entries.")

    raw_related = fm.get("related") or []
    if isinstance(raw_related, str):
        raw_related = [r.strip() for r in raw_related.split(",")]
    if not isinstance(raw_related, list):
        raise ValueError("related must be a YAML list of tool slugs.")
    related: list[str] = []
    for r in raw_related:
        clean_r = str(r).strip().lower()
        if not clean_r or clean_r == slug:
            continue
        if not SLUG_RE.match(clean_r):
            raise ValueError(f"related slug `{clean_r}` is invalid.")
        if clean_r not in related:
            related.append(clean_r)
    if len(related) > 8:
        raise ValueError("Specify at most 8 related slugs.")

    benchmarks = re.sub(r"\s+", " ", str(fm.get("benchmarks") or "").strip())
    if len(benchmarks) > 300:
        raise ValueError("benchmarks must be under 300 characters.")

    entry: dict = {
        "slug": slug,
        "title": title,
        "tagline": tagline,
        "kind": kind,
        "category": category,
        "platforms": platforms,
        "tags": tags,
        "capabilities": capabilities,
        "search_terms": search_terms,
        "technology": technology,
        "threejs_integration": threejs_integration,
        "feature_compat": feature_compat,
        "related": related,
        "benchmarks": benchmarks,
        "repo_url": repo_url,
        "demo_url": demo_url,
        "image_url": image_url,
        "install_cmd": install_cmd,
        "agent_prompt": agent_prompt,
        "license": license_str,
        "engine_version": engine_version,
        "downgrade_reason": downgrade_reason,
        "description": body,
        "author": {
            "github": gh,
            "name": author_name,
            "url": author_url,
        },
    }
    if verify_note:
        entry["verify_note"] = verify_note

    warnings = scan_safety(slug, install_cmd, agent_prompt)
    return entry, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate tools/*.md and build dist/manifest.json")
    ap.add_argument("--tools-dir", default="tools", help="Directory containing *.md tool definitions")
    ap.add_argument("--out", default="", help="Optional path to write compiled manifest JSON")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "directed-games/community-tools"))
    ap.add_argument("--commit", default=os.environ.get("GITHUB_SHA", ""))
    ap.add_argument("--check-urls", action="store_true", help="Verify repo_url (and demo/image URLs) respond over HTTPS")
    ap.add_argument("--upstream-meta", default="dist/upstream-meta.json", help="Optional upstream metadata JSON generated by refresh_upstream.py")
    ap.add_argument("--summary-file", default="", help="Optional markdown file (e.g. $GITHUB_STEP_SUMMARY) to append a report")
    args = ap.parse_args()

    upstream_map: dict[str, dict] = {}
    if args.upstream_meta:
        up_path = Path(args.upstream_meta)
        if up_path.is_file():
            try:
                loaded = json.loads(up_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict) and isinstance(loaded.get("tools"), dict):
                    upstream_map = loaded["tools"]
            except Exception as e:
                print(f"WARN: Could not read upstream metadata {up_path}: {e}", file=sys.stderr)

    tools_dir = Path(args.tools_dir)
    if not tools_dir.is_dir():
        print(f"ERROR: tools directory not found: {tools_dir}", file=sys.stderr)
        return 1

    files = sorted(tools_dir.glob("*.md"))
    if not files:
        print("ERROR: No tool files found in tools/*.md", file=sys.stderr)
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    entries: list[dict] = []
    seen_repos: dict[str, str] = {}

    for path in files:
        try:
            entry, tool_warnings = validate_tool(path)
        except ValueError as e:
            errors.append(f"{path}: {e}")
            continue

        repo_key = entry["repo_url"].lower()
        if repo_key in seen_repos:
            errors.append(f"{path}: duplicate repo_url `{entry['repo_url']}` (already used by `{seen_repos[repo_key]}`).")
            continue
        seen_repos[repo_key] = entry["slug"]

        if args.check_urls:
            err = check_url_reachable(entry["repo_url"])
            if err:
                errors.append(f"{path}: repo_url `{entry['repo_url']}` failed reachability check ({err}).")
            for opt_field in ("demo_url", "image_url"):
                if entry[opt_field]:
                    opt_err = check_url_reachable(entry[opt_field])
                    if opt_err:
                        warnings.append(f"`{entry['slug']}` ({opt_field}): `{entry[opt_field]}` returned {opt_err}")

        up = upstream_map.get(entry["slug"])
        if isinstance(up, dict):
            if not entry.get("engine_version") and up.get("engine_version"):
                entry["engine_version"] = str(up["engine_version"])[:120]
            if up.get("repo_pushed_at"):
                entry["repo_pushed_at"] = str(up["repo_pushed_at"])
            entry["repo_archived"] = bool(up.get("repo_archived", False))
            if up.get("upstream_license"):
                entry["upstream_license"] = str(up["upstream_license"])[:60]
            if up.get("license_tier"):
                entry["license_tier"] = str(up["license_tier"])[:20]
            if up.get("latest_release"):
                entry["latest_release"] = str(up["latest_release"])[:60]
            if up.get("upstream_checked_at"):
                entry["upstream_checked_at"] = str(up["upstream_checked_at"])

        warnings.extend(tool_warnings)
        entries.append(entry)

    if errors:
        print("Validation FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    manifest = {
        "schema_version": 1,
        "repo": args.repo,
        "commit": args.commit,
        "tools": entries,
    }

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote {len(entries)} validated tools to {out_path}")
    else:
        print(f"Validated {len(entries)} tools successfully.")

    if warnings:
        print("\nReviewer safety/link notes:")
        for w in warnings:
            print(f"  ! {w}")

    if args.summary_file:
        summary_lines = [
            f"### Community Tools Validation ({len(entries)} tools)",
            "",
            "| Slug | Title | Kind | Category | Agent Prompt |",
            "|---|---|---|---|---|",
        ]
        for e in entries:
            has_prompt = "Custom" if e["agent_prompt"] else "Auto-generated"
            summary_lines.append(f"| `{e['slug']}` | {e['title']} | `{e['kind']}` | `{e['category']}` | {has_prompt} |")
        if warnings:
            summary_lines += ["", "#### Reviewer Attention Notes", ""] + [f"- {w}" for w in warnings]
        with open(args.summary_file, "a", encoding="utf-8") as fh:
            fh.write("\n".join(summary_lines) + "\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
