#!/usr/bin/env python3
"""Fetch live upstream metadata (last push date, archive status, SPDX license,
latest release, and engine/runtime version compatibility) for every tool in
tools/*.md and write dist/upstream-meta.json + dist/upstream-audit.md.

Designed to run fast in scheduled GitHub Actions (weekly cron), on website
updates, or locally:
- Batches GitHub repositories via GraphQL (15 repos/request -> ~15 requests for
  210+ tools, finishing in seconds) with REST fallback for GitLab/Codeberg/
  Bitbucket or unauthenticated runs.
- Deterministically extracts engine/runtime compatibility from package.json,
  Cargo.toml, project.godot, CMakeLists.txt, pyproject.toml, and README headers.
- Optionally runs an agentic LLM verification pass (--agentic) on tools missing
  an engine_version or showing license/archive drift when OPENAI_API_KEY or
  ANTHROPIC_API_KEY is available.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import validate_and_build as vb  # noqa: E402


PERMISSIVE_TOKENS = (
    "mit",
    "apache",
    "bsd",
    "0bsd",
    "isc",
    "zlib",
    "cc0",
    "unlicense",
    "wtfpl",
    "bsl-1.0",
    "boost",
    "artistic",
    "ncsa",
    "postgresql",
    "public domain",
    "blueoak",
)
WEAK_COPYLEFT_TOKENS = ("lgpl", "mpl", "epl", "cddl", "eupl", "cpl", "osl")
COPYLEFT_TOKENS = ("agpl", "gpl")


def classify_license_tier(license_str: str) -> str:
    raw = (license_str or "").strip().lower()
    if not raw or raw in {"noassertion", "unknown", "other", "none", "unspecified"}:
        return "custom"
    # Check weak copyleft before copyleft because "lgpl" contains "gpl".
    if any(tok in raw for tok in WEAK_COPYLEFT_TOKENS):
        # Dual-licensed permissive OR weak-copyleft counts as permissive.
        if " or " in raw and any(tok in raw for tok in PERMISSIVE_TOKENS):
            return "permissive"
        return "weak_copyleft"
    if any(tok in raw for tok in COPYLEFT_TOKENS):
        if " or " in raw and any(tok in raw for tok in PERMISSIVE_TOKENS):
            return "permissive"
        return "copyleft"
    if any(tok in raw for tok in PERMISSIVE_TOKENS):
        return "permissive"
    return "custom"


def normalize_iso_to_mysql(iso_str: str | None) -> str:
    if not iso_str:
        return ""
    s = iso_str.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(s)
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(dt.timezone.utc)
        return parsed.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return ""


def parse_repo_coordinates(repo_url: str) -> tuple[str, str, str]:
    parsed = urllib.parse.urlparse(repo_url)
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    segs = [s for s in parsed.path.strip("/").split("/") if s]
    if len(segs) < 2:
        return host, "", ""
    return host, segs[0], segs[1]


def detect_github_token() -> str:
    for env_key in ("GITHUB_TOKEN", "GH_TOKEN"):
        val = os.environ.get(env_key, "").strip()
        if val:
            return val
    try:
        res = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    return ""


def http_json(url: str, headers: dict[str, str], payload: dict | None = None, timeout: int = 25) -> dict | list | None:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        if e.code in {404, 451}:
            return None
        raise
    except Exception:
        return None


def clean_semver_range(spec: str) -> str:
    s = spec.strip().strip("\"'")
    s = re.sub(r"\s+", " ", s)
    if len(s) > 28:
        s = s[:28].rstrip()
    return s


def extract_engine_version(
    platforms: list[str],
    pkg_json: str | None,
    cargo_toml: str | None,
    project_godot: str | None,
    cmake_txt: str | None,
    pyproject_toml: str | None,
    readme_text: str | None,
) -> str:
    """Deterministically infer concise engine/runtime version compatibility."""
    found: list[str] = []

    # 1. package.json (Three.js, Unity UPM, WebGPU, TypeScript/Node)
    if pkg_json:
        try:
            pkg = json.loads(pkg_json)
            if isinstance(pkg, dict):
                unity_v = pkg.get("unity")
                if isinstance(unity_v, str) and unity_v.strip():
                    found.append(f"Unity {unity_v.strip()}+")
                for dep_key in ("peerDependencies", "dependencies", "devDependencies"):
                    deps = pkg.get(dep_key)
                    if not isinstance(deps, dict):
                        continue
                    if "three" in deps and not any(x.startswith("Three.js") for x in found):
                        ver = clean_semver_range(str(deps["three"]))
                        if ver and ver != "*":
                            found.append(f"Three.js {ver}")
                    if "@react-three/fiber" in deps and not any(x.startswith("R3F") for x in found):
                        ver = clean_semver_range(str(deps["@react-three/fiber"]))
                        if ver and ver != "*":
                            found.append(f"R3F {ver}")
                    if "babylonjs" in deps or "@babylonjs/core" in deps:
                        ver = clean_semver_range(str(deps.get("@babylonjs/core") or deps.get("babylonjs") or ""))
                        if ver and ver != "*":
                            found.append(f"Babylon.js {ver}")
                    if "pixi.js" in deps:
                        ver = clean_semver_range(str(deps["pixi.js"]))
                        if ver and ver != "*":
                            found.append(f"PixiJS {ver}")
                engines = pkg.get("engines")
                if not found and isinstance(engines, dict) and engines.get("node"):
                    found.append(f"Node {clean_semver_range(str(engines['node']))}")
        except Exception:
            pass

    # 2. project.godot (Godot 3.x / 4.x)
    if project_godot:
        m = re.search(r'config/features\s*=\s*PackedStringArray\(([^)]+)\)', project_godot)
        if m:
            vers = re.findall(r'"(\d+\.\d+)"', m.group(1))
            if vers:
                found.append(f"Godot {vers[0]}+")
        elif "config_version=5" in project_godot:
            found.append("Godot 4.x")
        elif "config_version=4" in project_godot:
            found.append("Godot 3.x")

    # 3. Cargo.toml (Bevy / Rust)
    if cargo_toml:
        m_bevy = re.search(r'(?m)^\s*bevy\s*=\s*(?:"([^"]+)"|\{[^}\n]*version\s*=\s*"([^"]+)")', cargo_toml)
        if m_bevy:
            bv = clean_semver_range(m_bevy.group(1) or m_bevy.group(2) or "")
            if bv:
                found.append(f"Bevy {bv}")
        m_rust = re.search(r'(?m)^\s*rust-version\s*=\s*"([^"]+)"', cargo_toml)
        if m_rust:
            found.append(f"Rust {m_rust.group(1)}+")
        elif not any(x.startswith(("Bevy", "Rust")) for x in found):
            m_ed = re.search(r'(?m)^\s*edition\s*=\s*"(\d{4})"', cargo_toml)
            if m_ed:
                found.append(f"Rust {m_ed.group(1)}")

    # 4. CMakeLists.txt (C++ standard)
    if cmake_txt:
        m_cxx = re.search(r'CMAKE_CXX_STANDARD\s+(\d{2})', cmake_txt)
        if m_cxx:
            found.append(f"C++{m_cxx.group(1)}")
        else:
            m_feat = re.search(r'cxx_std_(\d{2})', cmake_txt)
            if m_feat:
                found.append(f"C++{m_feat.group(1)}")

    # 5. pyproject.toml (Python / PyTorch)
    if pyproject_toml:
        m_py = re.search(r'requires-python\s*=\s*"([^"]+)"', pyproject_toml)
        if m_py:
            found.append(f"Python {clean_semver_range(m_py.group(1))}")

    # 6. README header fallback for Godot / Unity / Unreal / Three.js / WebGPU / PyTorch / C++
    if readme_text and not found:
        head = readme_text[:5000]
        patterns = [
            (r'\bGodot\s+(4(?:\.\d+)?(?:\+|(?:\.x))?|3(?:\.\d+)?(?:\+|(?:\.x))?)', lambda m: f"Godot {m.group(1)}"),
            (r'\bUnreal(?:\s+Engine)?\s+(5(?:\.\d+)?(?:\+|(?:\.x))?|4(?:\.\d+)?)', lambda m: f"Unreal {m.group(1)}"),
            (r'\bUE\s*(5(?:\.\d+)?(?:\+)?)', lambda m: f"Unreal {m.group(1)}"),
            (r'\bUnity\s+(6000(?:\.\d+)?|6(?:\.\d+)?|202\d(?:\.\d+)?(?:\+)?)', lambda m: f"Unity {m.group(1)}"),
            (r'\bThree\.?js\s+(r\d{2,3}\+?|0\.\d{2,3}(?:\.\d+)?\+?)', lambda m: f"Three.js {m.group(1)}"),
            (r'\bBevy\s+(0\.\d{1,2}(?:\.\d+)?\+?)', lambda m: f"Bevy {m.group(1)}"),
            (r'\bC\+\+(23|20|17|14|11)\b', lambda m: f"C++{m.group(1)}"),
            (r'\bPython\s+(3\.\d{1,2}\+?)', lambda m: f"Python {m.group(1)}"),
            (r'\bVulkan\s+(1\.[0-4])', lambda m: f"Vulkan {m.group(1)}"),
        ]
        for pat, fmt in patterns:
            m = re.search(pat, head, re.IGNORECASE)
            if m:
                val = fmt(m)
                if val not in found:
                    found.append(val)
                if len(found) >= 2:
                    break

    # Deduplicate and cap at 120 chars.
    deduped: list[str] = []
    for item in found:
        if item not in deduped:
            deduped.append(item)
    if deduped:
        return ", ".join(deduped)[:120]

    # Gentle runtime fallback when repo explicitly targets WebGPU/WebGL/Three.js.
    if "webgpu" in platforms and "threejs" in platforms:
        return "Three.js / WebGPU"
    if "webgpu" in platforms:
        return "WebGPU"
    return ""


def fetch_github_graphql_batch(repos: list[tuple[str, str, str]], token: str) -> dict[str, dict]:
    """Fetch up to 15 GitHub repos in one GraphQL call.
    repos: list of (slug, owner, name)
    Returns mapping slug -> raw GraphQL repository dict.
    """
    fragments = []
    alias_to_slug: dict[str, str] = {}
    for idx, (slug, owner, name) in enumerate(repos):
        alias = f"r{idx}"
        alias_to_slug[alias] = slug
        o_esc = json.dumps(owner)
        n_esc = json.dumps(name)
        fragments.append(
            f"""{alias}: repository(owner: {o_esc}, name: {n_esc}) {{
              pushedAt
              isArchived
              stargazerCount
              licenseInfo {{ spdxId name }}
              latestRelease {{ tagName }}
              refs(refPrefix: "refs/tags/", first: 1, orderBy: {{field: TAG_COMMIT_DATE, direction: DESC}}) {{
                nodes {{ name }}
              }}
              pkg: object(expression: "HEAD:package.json") {{ ... on Blob {{ text }} }}
              cargo: object(expression: "HEAD:Cargo.toml") {{ ... on Blob {{ text }} }}
              godot: object(expression: "HEAD:project.godot") {{ ... on Blob {{ text }} }}
              cmake: object(expression: "HEAD:CMakeLists.txt") {{ ... on Blob {{ text }} }}
              pyproj: object(expression: "HEAD:pyproject.toml") {{ ... on Blob {{ text }} }}
              readme1: object(expression: "HEAD:README.md") {{ ... on Blob {{ text }} }}
              readme2: object(expression: "HEAD:readme.md") {{ ... on Blob {{ text }} }}
            }}"""
        )

    query = "query {\n" + "\n".join(fragments) + "\n}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "DirectedGames-UpstreamRefresh/1.0",
    }
    resp = http_json("https://api.github.com/graphql", headers=headers, payload={"query": query}, timeout=35)
    out: dict[str, dict] = {}
    if isinstance(resp, dict) and isinstance(resp.get("data"), dict):
        for alias, slug in alias_to_slug.items():
            node = resp["data"].get(alias)
            if isinstance(node, dict):
                out[slug] = node
    return out


def fetch_github_rest_single(owner: str, name: str, token: str) -> dict | None:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "DirectedGames-UpstreamRefresh/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    repo = http_json(f"https://api.github.com/repos/{owner}/{name}", headers=headers)
    if not isinstance(repo, dict):
        return None
    rel = http_json(f"https://api.github.com/repos/{owner}/{name}/releases/latest", headers=headers)
    latest_tag = rel.get("tag_name", "") if isinstance(rel, dict) else ""
    lic = repo.get("license") if isinstance(repo.get("license"), dict) else {}
    return {
        "pushedAt": repo.get("pushed_at"),
        "isArchived": bool(repo.get("archived")),
        "stargazerCount": int(repo.get("stargazers_count") or 0),
        "licenseInfo": {"spdxId": lic.get("spdx_id") or ""},
        "latestRelease": {"tagName": latest_tag} if latest_tag else None,
    }


def fetch_other_host_single(host: str, owner: str, name: str) -> dict | None:
    headers = {"User-Agent": "DirectedGames-UpstreamRefresh/1.0", "Accept": "application/json"}
    if host == "gitlab.com":
        proj_id = urllib.parse.quote(f"{owner}/{name}", safe="")
        data = http_json(f"https://gitlab.com/api/v4/projects/{proj_id}?license=true", headers=headers)
        if not isinstance(data, dict):
            return None
        lic = data.get("license") if isinstance(data.get("license"), dict) else {}
        return {
            "pushedAt": data.get("last_activity_at"),
            "isArchived": bool(data.get("archived")),
            "licenseInfo": {"spdxId": lic.get("nickname") or lic.get("name") or ""},
            "latestRelease": None,
        }
    if host == "codeberg.org":
        data = http_json(f"https://codeberg.org/api/v1/repos/{owner}/{name}", headers=headers)
        if not isinstance(data, dict):
            return None
        return {
            "pushedAt": data.get("updated_at"),
            "isArchived": bool(data.get("archived")),
            "licenseInfo": {"spdxId": ""},
            "latestRelease": None,
        }
    if host == "bitbucket.org":
        data = http_json(f"https://api.bitbucket.org/2.0/repositories/{owner}/{name}", headers=headers)
        if not isinstance(data, dict):
            return None
        return {
            "pushedAt": data.get("updated_on"),
            "isArchived": False,
            "licenseInfo": {"spdxId": ""},
            "latestRelease": None,
        }
    return None


def agentic_infer_metadata(tool: dict, readme_snippet: str, upstream_license: str) -> dict | None:
    """Optional agentic LLM lookup for tools lacking deterministic engine_version
    or needing license/compatibility clarification."""
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not anthropic_key and not openai_key:
        return None

    prompt = (
        "Extract concise, factual game-engine compatibility metadata for this open-source tool.\n"
        f"Tool: {tool['title']} ({tool['repo_url']})\n"
        f"Platforms: {', '.join(tool.get('platforms') or [])}\n"
        f"Declared license: {tool.get('license') or 'unknown'}\n"
        f"Upstream SPDX license: {upstream_license or 'unknown'}\n"
        f"README excerpt:\n{readme_snippet[:3000]}\n\n"
        "Respond with ONLY a compact JSON object with keys:\n"
        '- "engine_version": concise compatibility string (e.g. "Godot 4.2+", "Three.js >=0.160", "Unity 2022.3+", "C++17", "Python 3.10+", or "" if engine-agnostic/unknown; max 80 chars)\n'
        '- "license": SPDX identifier if clearly stated in README else ""\n'
    )

    try:
        if openai_key:
            base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
            model = os.environ.get("AGENT_LLM_MODEL", "gpt-4o-mini")
            resp = http_json(
                f"{base}/chat/completions",
                headers={
                    "Authorization": f"Bearer {openai_key}",
                    "Content-Type": "application/json",
                },
                payload={
                    "model": model,
                    "temperature": 0,
                    "response_format": {"type": "json_object"},
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=30,
            )
            if isinstance(resp, dict):
                content = resp["choices"][0]["message"]["content"]
                return json.loads(content)
        elif anthropic_key:
            model = os.environ.get("AGENT_LLM_MODEL", "claude-3-5-haiku-latest")
            resp = http_json(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": anthropic_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                payload={
                    "model": model,
                    "max_tokens": 256,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=30,
            )
            if isinstance(resp, dict):
                text = resp["content"][0]["text"]
                m = re.search(r"\{.*\}", text, re.S)
                if m:
                    return json.loads(m.group(0))
    except Exception:
        return None
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Refresh upstream freshness, license, and engine compatibility metadata.")
    ap.add_argument("--tools-dir", default="tools", help="Directory containing *.md tool definitions")
    ap.add_argument("--out", default="dist/upstream-meta.json", help="Output JSON cache path")
    ap.add_argument("--audit-out", default="dist/upstream-audit.md", help="Output Markdown drift/freshness audit report")
    ap.add_argument("--batch-size", type=int, default=12, help="GitHub GraphQL batch size (default 12)")
    ap.add_argument("--agentic", action="store_true", help="Enable LLM fallback for tools missing engine_version")
    ap.add_argument("--agentic-limit", type=int, default=25, help="Max LLM calls per run when --agentic is enabled")
    args = ap.parse_args()

    tools_dir = Path(args.tools_dir)
    files = sorted(tools_dir.glob("*.md"))
    if not files:
        print(f"ERROR: No tool files found in {tools_dir}", file=sys.stderr)
        return 1

    tools: list[dict] = []
    for path in files:
        entry, _ = vb.validate_tool(path)
        tools.append(entry)

    token = detect_github_token()
    checked_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    now_utc = dt.datetime.now(dt.timezone.utc)

    gh_items: list[tuple[str, str, str]] = []
    other_items: list[tuple[str, str, str, str]] = []
    by_slug = {t["slug"]: t for t in tools}

    for t in tools:
        host, owner, name = parse_repo_coordinates(t["repo_url"])
        if host == "github.com" and owner and name:
            gh_items.append((t["slug"], owner, name))
        elif owner and name:
            other_items.append((t["slug"], host, owner, name))

    raw_results: dict[str, dict] = {}

    # Fetch GitHub repos via batched GraphQL when token is present; else REST fallback.
    if gh_items and token:
        batches = [gh_items[i : i + args.batch_size] for i in range(0, len(gh_items), args.batch_size)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(fetch_github_graphql_batch, b, token) for b in batches]
            for fut in concurrent.futures.as_completed(futs):
                try:
                    raw_results.update(fut.result())
                except Exception as e:
                    print(f"WARN: GraphQL batch error: {e}", file=sys.stderr)
    elif gh_items:
        print("WARN: No GITHUB_TOKEN / GH_TOKEN found; using unauthenticated REST (rate limited).", file=sys.stderr)
        for slug, owner, name in gh_items:
            node = fetch_github_rest_single(owner, name, "")
            if node:
                raw_results[slug] = node

    # Fetch non-GitHub repos concurrently.
    if other_items:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            fut_map = {ex.submit(fetch_other_host_single, h, o, n): s for s, h, o, n in other_items}
            for fut, slug in fut_map.items():
                try:
                    node = fut.result()
                    if node:
                        raw_results[slug] = node
                except Exception as e:
                    print(f"WARN: Upstream fetch error for {slug}: {e}", file=sys.stderr)

    # Load previous cache so transient network misses preserve prior good data.
    out_path = Path(args.out)
    prev_meta: dict[str, dict] = {}
    if out_path.is_file():
        try:
            loaded = json.loads(out_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("tools"), dict):
                prev_meta = loaded["tools"]
        except Exception:
            pass

    meta_by_slug: dict[str, dict] = {}
    archived_list: list[tuple[str, str, str]] = []
    stale_list: list[tuple[str, str, str]] = []
    license_drift: list[tuple[str, str, str]] = []
    unreachable_list: list[str] = []
    agentic_calls = 0

    for t in tools:
        slug = t["slug"]
        node = raw_results.get(slug)
        if not node:
            unreachable_list.append(slug)
            if slug in prev_meta:
                meta_by_slug[slug] = prev_meta[slug]
            continue

        pushed_at = normalize_iso_to_mysql(node.get("pushedAt"))
        archived = bool(node.get("isArchived"))
        lic_info = node.get("licenseInfo") if isinstance(node.get("licenseInfo"), dict) else {}
        up_spdx = str(lic_info.get("spdxId") or "").strip()
        if up_spdx.upper() in {"NONE", "NOASSERTION"}:
            up_spdx = ""

        latest_rel = ""
        if isinstance(node.get("latestRelease"), dict):
            latest_rel = str(node["latestRelease"].get("tagName") or "").strip()[:60]
        if not latest_rel and isinstance(node.get("refs"), dict):
            nodes = node["refs"].get("nodes") or []
            if nodes and isinstance(nodes[0], dict):
                latest_rel = str(nodes[0].get("name") or "").strip()[:60]

        def blob_text(key: str) -> str | None:
            obj = node.get(key)
            return obj.get("text") if isinstance(obj, dict) and isinstance(obj.get("text"), str) else None

        readme_text = blob_text("readme1") or blob_text("readme2")
        engine_version = str(t.get("engine_version") or "").strip()
        if not engine_version:
            engine_version = extract_engine_version(
                t.get("platforms") or [],
                blob_text("pkg"),
                blob_text("cargo"),
                blob_text("godot"),
                blob_text("cmake"),
                blob_text("pyproj"),
                readme_text,
            )

        if args.agentic and not engine_version and readme_text and agentic_calls < args.agentic_limit:
            inferred = agentic_infer_metadata(t, readme_text, up_spdx)
            agentic_calls += 1
            if isinstance(inferred, dict):
                ev = str(inferred.get("engine_version") or "").strip()[:120]
                if ev:
                    engine_version = ev
                if not up_spdx and inferred.get("license"):
                    up_spdx = str(inferred["license"]).strip()[:60]

        declared_lic = (t.get("license") or "").strip()
        effective_lic = up_spdx or declared_lic
        lic_tier = classify_license_tier(effective_lic)

        if declared_lic and up_spdx and declared_lic.lower() != up_spdx.lower():
            # Ignore harmless formatting differences like "MIT" vs "MIT" or "Apache 2.0" vs "Apache-2.0".
            norm_d = re.sub(r"[^a-z0-9]", "", declared_lic.lower())
            norm_u = re.sub(r"[^a-z0-9]", "", up_spdx.lower())
            if norm_d != norm_u and not (norm_u in norm_d or norm_d in norm_u):
                license_drift.append((slug, declared_lic, up_spdx))

        if archived:
            archived_list.append((slug, t["title"], pushed_at[:10]))
        elif pushed_at:
            try:
                p_dt = dt.datetime.strptime(pushed_at, "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
                if (now_utc - p_dt).days > 365:
                    stale_list.append((slug, t["title"], pushed_at[:10]))
            except ValueError:
                pass

        meta_by_slug[slug] = {
            "repo_pushed_at": pushed_at,
            "repo_archived": archived,
            "upstream_license": up_spdx[:60],
            "license_tier": lic_tier,
            "engine_version": engine_version[:120],
            "latest_release": latest_rel,
            "upstream_checked_at": checked_at,
        }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": 1,
        "checked_at": checked_at,
        "total_checked": len(meta_by_slug),
        "tools": meta_by_slug,
    }
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")

    # Write concise audit report for maintainers / GitHub Actions summary / agents.
    tier_counts: dict[str, int] = {}
    with_engine = 0
    active_90d = 0
    for m in meta_by_slug.values():
        tier = m.get("license_tier") or "custom"
        tier_counts[tier] = tier_counts.get(tier, 0) + 1
        if m.get("engine_version"):
            with_engine += 1
        if not m.get("repo_archived") and m.get("repo_pushed_at"):
            try:
                p_dt = dt.datetime.strptime(m["repo_pushed_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
                if (now_utc - p_dt).days <= 90:
                    active_90d += 1
            except ValueError:
                pass

    audit_lines = [
        f"# Upstream Freshness & Compatibility Audit ({checked_at} UTC)",
        "",
        f"- **Tools checked:** {len(meta_by_slug)} / {len(tools)}",
        f"- **Active (< 90 days):** {active_90d}",
        f"- **Engine/runtime version detected:** {with_engine} / {len(meta_by_slug)}",
        f"- **Archived upstream:** {len(archived_list)}",
        f"- **Stale (> 1 year, not archived):** {len(stale_list)}",
        f"- **License drift flags:** {len(license_drift)}",
        f"- **License tiers:** " + ", ".join(f"`{k}`={v}" for k, v in sorted(tier_counts.items())),
        "",
    ]
    if archived_list:
        audit_lines += ["## Archived Repositories", ""]
        for slug, title, pushed in archived_list:
            audit_lines.append(f"- `{slug}` ({title}) — last push `{pushed or 'unknown'}`")
        audit_lines.append("")
    if license_drift:
        audit_lines += ["## License Drift (Declared vs Upstream SPDX)", ""]
        for slug, decl, up in license_drift:
            audit_lines.append(f"- `{slug}`: declared `{decl}` vs upstream `{up}`")
        audit_lines.append("")
    if stale_list:
        audit_lines += ["## Inactive > 1 Year", ""]
        for slug, title, pushed in sorted(stale_list, key=lambda x: x[2]):
            audit_lines.append(f"- `{slug}` ({title}) — last push `{pushed}`")
        audit_lines.append("")
    if unreachable_list:
        audit_lines += ["## Unreachable / Skipped", ""]
        for slug in unreachable_list:
            audit_lines.append(f"- `{slug}`")
        audit_lines.append("")

    audit_path = Path(args.audit_out)
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text("\n".join(audit_lines), encoding="utf-8")

    print(
        f"Refreshed {len(meta_by_slug)}/{len(tools)} tools "
        f"(active_90d={active_90d}, archived={len(archived_list)}, stale_1y={len(stale_list)}, "
        f"engine_version={with_engine}, license_drift={len(license_drift)}, agentic_calls={agentic_calls})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
