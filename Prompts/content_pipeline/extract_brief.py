#!/usr/bin/env python3
"""Stage 1: deterministic artifact-to-brief extractor.

stdlib + pyyaml only. Zero LLM calls. Fails closed: any manifest or extraction error
prints every problem and exits 2 without writing a brief.

    python extract_brief.py drops/2027/04-w1-vintage-editor.yaml --repo-root ~/JiveRepo
    python extract_brief.py <manifest> --repo-root <root> --online   # also verify links resolve
    python extract_brief.py <manifest> --repo-root <root> --check    # compare against the existing brief

brief.json carries three evidence tiers:
  verified  - measured by this script
  attested  - declared by the author in the manifest (stated as the author's own claim)
  editorial - voice/thesis (never evidence)
Agents may not write numbers: they write {{placeholders}} resolved from brief["facts"] (see checks.py).
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import gzip
import html.parser
import json
import os
import re
import subprocess
import sys
import tomllib
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

import checks

EXTRACTOR_VERSION = "2.0.0"
SCHEMA_VERSION = 2
PILLARS = ("vanilla_web_app", "agentic_app", "philosophy_paper", "system_pipeline", "prompt_spec")
CHANNELS = ("x_thread", "bluesky", "linkedin", "substack", "hacker_news", "reddit")
TOP_KEYS = {"schema_version", "drop_id", "month_theme", "publish_date", "pillar_type",
            "source", "links", "editorial", "attested", "channels"}
SOURCE_KEYS = {"repo_path", "readme_path", "entry_files", "paper_path", "measure_exclude",
               "count_globs", "expected_external_origins"}
LINK_KEYS = {"live_url", "github_url", "hn_submit_url", "zenodo_doi", "zenodo_concept_doi"}
EDITORIAL_KEYS = {"core_thesis", "anti_pattern_attacked", "target_audience"}
CHANNEL_OPTS = {
    "x_thread": {"enabled", "max_posts", "include_demo_script"},
    "bluesky": {"enabled"},
    "linkedin": {"enabled"},
    "substack": {"enabled", "draft_mode"},
    "hacker_news": {"enabled"},
    "reddit": {"enabled", "subreddits"},
}

IGNORE_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache",
               "dist", "build", "dbt_packages", "target", ".terraform", ".harness"}
DEFAULT_EXCLUDE = ["tests/*", "*/tests/*", "test/*", "*/test/*", "docs/*", "*.md", "LICENSE*", ".github/*"]
DEFAULT_IGNORED_HOSTS = {"www.w3.org", "w3.org", "schema.org", "www.schema.org"}
CODE_EXT = {".html", ".htm", ".css", ".js", ".mjs"}
FONT_EXT = {".woff", ".woff2", ".ttf", ".otf", ".eot"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".avif"}
README_CHARS, ENTRY_CHARS, ABSTRACT_CHARS = 6_000, 4_000, 3_000


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    facts: dict[str, str] = field(default_factory=dict)
    literals: set[str] = field(default_factory=set)

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def fmt_kib(n_bytes: float) -> str:
    return f"{n_bytes / 1024:.1f} KiB"


# =============================================================================== manifest

def _is_str_list(v: Any) -> bool:
    return isinstance(v, list) and bool(v) and all(isinstance(x, str) and x.strip() for x in v)


def origin_of(url: str) -> str | None:
    u = url.strip()
    if u.startswith("//"):
        u = "https:" + u
    try:
        p = urlparse(u)
        if p.scheme in ("http", "https") and p.hostname:
            return f"{p.scheme}://{p.hostname}" + (f":{p.port}" if p.port else "")
    except ValueError:
        pass
    return None


def _todo_scan(obj: Any, path: str, rep: Report) -> None:
    if isinstance(obj, str):
        if re.search(r"\bTODO\b", obj):
            rep.err(f"{path}: still contains TODO - fill it in")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _todo_scan(v, f"{path}.{k}" if path else str(k), rep)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _todo_scan(v, f"{path}[{i}]", rep)


def validate_manifest(m: Any, rep: Report) -> None:
    if not isinstance(m, dict):
        rep.err("manifest must be a YAML mapping")
        return
    for k in sorted(set(m) - TOP_KEYS):
        rep.err(f"unknown top-level key '{k}' (typo, or dead config?)")
    if m.get("schema_version") != SCHEMA_VERSION:
        rep.err(f"schema_version must be {SCHEMA_VERSION}")
    did = m.get("drop_id")
    if not (isinstance(did, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", did)):
        rep.err("drop_id must match [a-z0-9][a-z0-9-]{2,63} (it becomes a directory name)")
    if not (isinstance(m.get("month_theme"), str) and m["month_theme"].strip()):
        rep.err("month_theme must be a non-empty string")
    pd = m.get("publish_date")
    pub: date | None = None
    if not isinstance(pd, str):
        rep.err("publish_date must be a quoted 'YYYY-MM-DD' string (unquoted dates parse as date objects)")
    else:
        try:
            pub = date.fromisoformat(pd)
        except ValueError:
            rep.err(f"publish_date '{pd}' is not a valid YYYY-MM-DD date")
    pillar = m.get("pillar_type")
    if pillar not in PILLARS:
        rep.err(f"pillar_type must be one of {PILLARS}")

    src = m.get("source")
    if not isinstance(src, dict):
        rep.err("source must be a mapping")
        src = {}
    for k in sorted(set(src) - SOURCE_KEYS):
        rep.err(f"unknown source key '{k}'")
    if not isinstance(src.get("repo_path"), str) or not src.get("repo_path", "").strip():
        rep.err("source.repo_path is required (relative to --repo-root)")
    for k in ("readme_path", "paper_path"):
        if k in src and src[k] is not None and not isinstance(src[k], str):
            rep.err(f"source.{k} must be a string")
    if "entry_files" in src and not (isinstance(src["entry_files"], list) and all(isinstance(x, str) for x in src["entry_files"])):
        rep.err("source.entry_files must be a list of strings")
    if "measure_exclude" in src and not isinstance(src["measure_exclude"], list):
        rep.err("source.measure_exclude must be a list of glob strings")
    cg = src.get("count_globs", {})
    if not (isinstance(cg, dict) and all(isinstance(k, str) and re.fullmatch(r"[a-z0-9_]+", k) and isinstance(v, str) for k, v in cg.items())):
        rep.err("source.count_globs must map snake_case names to glob strings")
    eo = src.get("expected_external_origins", [])
    if not (isinstance(eo, list) and all(isinstance(x, str) and origin_of(x) == x for x in eo)):
        rep.err("source.expected_external_origins must be bare origins like 'https://cdn.example.com'")
    if pillar == "philosophy_paper" and not src.get("paper_path"):
        rep.err("philosophy_paper requires source.paper_path (the paper's markdown/tex/text source)")
    if pillar == "prompt_spec" and not src.get("entry_files"):
        rep.err("prompt_spec requires source.entry_files (the spec files)")

    links = m.get("links") or {}
    if not isinstance(links, dict):
        rep.err("links must be a mapping")
        links = {}
    for k in sorted(set(links) - LINK_KEYS):
        rep.err(f"unknown links key '{k}'")
    for k in ("live_url", "github_url", "hn_submit_url"):
        v = links.get(k)
        if v is not None and not (isinstance(v, str) and v.startswith("https://")):
            rep.err(f"links.{k} must be an https:// URL or null")
    for k in ("zenodo_doi", "zenodo_concept_doi"):
        v = links.get(k)
        if v is not None and not (isinstance(v, str) and checks.normalize_doi(v)):
            rep.err(f"links.{k} is not a valid DOI")
    if pillar == "philosophy_paper" and not links.get("zenodo_doi"):
        rep.err("philosophy_paper requires links.zenodo_doi")
    for k in ("github_url",):
        if isinstance(links.get(k), str) and re.search(r"/(tree|blob)/(main|master)/", links[k]):
            rep.warn(f"links.{k} points at a moving branch; a commit permalink keeps the evidence and the link in sync")

    ed = m.get("editorial")
    if not isinstance(ed, dict):
        rep.err("editorial must be a mapping")
        ed = {}
    for k in sorted(set(ed) - EDITORIAL_KEYS):
        rep.err(f"unknown editorial key '{k}' (known limits, non-goals, demo steps live under 'attested')")
    if not (isinstance(ed.get("core_thesis"), str) and ed["core_thesis"].strip()):
        rep.err("editorial.core_thesis is required")
    for k in ("core_thesis", "anti_pattern_attacked"):
        v = ed.get(k)
        if isinstance(v, str) and re.search(r"\d", checks.PLACEHOLDER_RE.sub(" ", v)):
            rep.err(f"editorial.{k}: hand-typed digits are not allowed; use a {{{{placeholder}}}} or attested value")
    if "target_audience" in ed and not _is_str_list(ed["target_audience"]):
        rep.err("editorial.target_audience must be a non-empty list of strings")

    att = m.get("attested", {})
    if not isinstance(att, dict):
        rep.err("attested must be a mapping")
        att = {}

    chans = m.get("channels")
    if not isinstance(chans, dict):
        rep.err("channels must be a mapping")
        chans = {}
    enabled: set[str] = set()
    for name, opts in chans.items():
        if name not in CHANNELS:
            rep.err(f"unknown channel '{name}' (no agent exists for it); known: {CHANNELS}")
            continue
        if not isinstance(opts, dict) or not isinstance(opts.get("enabled"), bool):
            rep.err(f"channels.{name}.enabled must be true/false")
            continue
        for k in sorted(set(opts) - CHANNEL_OPTS[name]):
            rep.err(f"channels.{name}.{k} is not read by anything; remove it")
        if opts["enabled"]:
            enabled.add(name)
    if not enabled:
        rep.err("no channel is enabled")
    if "bluesky" in enabled and "x_thread" not in enabled:
        rep.err("bluesky mirrors the X thread; enable x_thread too")
    xt = chans.get("x_thread") if isinstance(chans.get("x_thread"), dict) else {}
    if "x_thread" in enabled:
        mp = xt.get("max_posts", 5)
        if not (isinstance(mp, int) and not isinstance(mp, bool) and 1 <= mp <= 15):
            rep.err("channels.x_thread.max_posts must be an integer 1..15")
        if "include_demo_script" in xt and not isinstance(xt["include_demo_script"], bool):
            rep.err("channels.x_thread.include_demo_script must be true/false")
    if "substack" in enabled and chans["substack"].get("draft_mode", "full") not in ("full", "outline"):
        rep.err("channels.substack.draft_mode must be 'full' or 'outline'")
    if "reddit" in enabled:
        subs = chans["reddit"].get("subreddits")
        if not (_is_str_list(subs) and all(re.fullmatch(r"r/\w+", s) for s in subs)):
            rep.err("channels.reddit.subreddits must be a non-empty list like ['r/webdev']")
    if "hacker_news" in enabled and not (links.get("hn_submit_url") or links.get("live_url") or links.get("github_url")):
        rep.err("hacker_news needs links.hn_submit_url (or live_url/github_url) to submit")
    if "hacker_news" in enabled and pub and pub.weekday() >= 5:
        rep.warn(f"publish_date {pub} is a weekend; Show HN usually performs best on a weekday")

    need = [
        (bool(enabled & {"linkedin", "substack"}), "known_limits", "linkedin/substack"),
        ("hacker_news" in enabled, "non_goals", "hacker_news"),
        ("x_thread" in enabled and bool(xt.get("include_demo_script")), "demo_steps", "x_thread.include_demo_script"),
    ]
    for cond, key, why in need:
        if cond and not _is_str_list(att.get(key)):
            rep.err(f"attested.{key} (non-empty list of strings) is required because of {why}")
    if pillar == "agentic_app":
        for key in ("pattern", "deterministic_boundary"):
            if not (isinstance(att.get(key), str) and att[key].strip()):
                rep.err(f"attested.{key} is required for agentic_app (no extractor can verify an architectural pattern)")
    if "terms" in att and not _is_str_list(att["terms"]):
        rep.err("attested.terms must be a list of strings (proper nouns that contain digits, e.g. 'IBM 5150')")
    _todo_scan(m, "", rep)


# =============================================================================== files & text

def list_files(root: Path) -> tuple[list[str], str]:
    """Sorted POSIX paths relative to root. Prefers git (honours .gitignore); falls back to os.walk."""
    names: list[str] | None = None
    try:
        res = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, check=True, timeout=30)
        names = [n for n in res.stdout.decode("utf-8").split("\0") if n]
        method = "git"
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
        method = "walk"
    if names is None:
        names = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
            names += [(Path(dirpath) / f).relative_to(root).as_posix() for f in sorted(filenames)]
    files = sorted({n for n in names if not (set(n.split("/")) & IGNORE_DIRS) and (root / n).is_file()})
    return files, method


def git_state(root: Path) -> dict[str, Any]:
    def run(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, timeout=30)
    try:
        sha = run("rev-parse", "HEAD")
        if sha.returncode:
            return {"git": False}
        return {"git": True, "sha": sha.stdout.strip(), "dirty": bool(run("status", "--porcelain", "--", ".").stdout.strip())}
    except (OSError, subprocess.SubprocessError):
        return {"git": False}


SECRET_RES = [re.compile(p) for p in (
    r"AIza[0-9A-Za-z_\-]{35}",
    r"\bsk-[A-Za-z0-9_\-]{20,}",
    r"\bgh[pousr]_[A-Za-z0-9]{36,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)",
    r"(?i)\b(?:api[_-]?key|secret|token|passw(?:or)?d)\b\s*[:=]\s*[\"']?[A-Za-z0-9_\-./+=]{16,}",
)]


def scrub(text: str) -> tuple[str, int]:
    total = 0
    for rx in SECRET_RES:
        text, n = rx.subn("[REDACTED]", text)
        total += n
    return text, total


def make_excerpt(path: Path, max_chars: int) -> dict[str, Any]:
    """Head+tail excerpt with explicit truncation metadata (never silent)."""
    raw = path.read_bytes()
    lossy = False
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text, lossy = raw.decode("utf-8", errors="replace"), True
    text = text.replace("\r\n", "\n")
    n = len(text)
    if n <= max_chars:
        kept, truncated = text, False
    else:
        head = int(max_chars * 0.7)
        tail = max_chars - head
        kept = text[:head] + checks.OMIT_MARK.format(n=n - head - tail) + text[-tail:]
        truncated = True
    return {"text": kept, "chars_original": n, "chars_kept": min(n, max_chars), "truncated": truncated, "lossy": lossy}


def excerpt_file(root: Path, rel: str, max_chars: int, rep: Report, label: str) -> dict[str, Any] | None:
    p = (root / rel).resolve()
    if not p.is_relative_to(root):
        rep.err(f"{label}: '{rel}' escapes repo_path")
        return None
    if not p.is_file():
        rep.err(f"{label}: file not found: {rel}")
        return None
    if p.name.startswith(".env") or p.suffix in (".pem", ".key"):
        rep.err(f"{label}: refusing to excerpt a secrets-like file: {rel}")
        return None
    ex = make_excerpt(p, max_chars)
    ex["text"], n = scrub(ex["text"])
    ex["path"] = rel
    if n:
        rep.warn(f"{label}: redacted {n} secret-looking value(s) in {rel}")
    if ex["lossy"]:
        rep.warn(f"{label}: {rel} is not valid UTF-8; decoded lossily")
    if ex["truncated"]:
        rep.warn(f"{label}: {rel} truncated ({ex['chars_original']} -> {ex['chars_kept']} chars); agents only see head+tail")
    return ex


def build_tree(files: list[str], max_depth: int = 2) -> list[str]:
    out: set[str] = set()
    for f in files:
        parts = f.split("/")
        for d in range(1, min(len(parts), max_depth + 1)):
            out.add("/".join(parts[:d]) + "/")
        if len(parts) <= max_depth:
            out.add(f)
    return sorted(out)


# =============================================================================== JS / CSS / HTML scanning

_JS_TOKEN = re.compile(
    r"""("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|(/\*.*?\*/)|(//[^\n]*)""", re.S)
IMPORT_FROM_RE = re.compile(r"""\b(?:import|export)\s+(?:[^'"();]*?\s+from\s+)?["']([^"']+)["']""")
IMPORT_CALL_RE = re.compile(r"""\bimport\s*\(\s*["']([^"']+)["']""")
WORKER_RE = re.compile(r"""\bnew\s+(?:Shared)?Worker\s*\(\s*["']([^"']+)["']""")
IMPORT_SCRIPTS_RE = re.compile(r"\bimportScripts\s*\(([^)]*)\)")
STRING_URL_RE = re.compile(r"""https?://[^\s"'`<>)]+""")
LOADER_ATTR = {"script": "src", "img": "src", "source": "src", "iframe": "src",
               "audio": "src", "video": "src", "embed": "src", "track": "src", "object": "data"}
LOADER_RELS = {"stylesheet", "icon", "apple-touch-icon", "manifest", "preload", "modulepreload",
               "prefetch", "preconnect", "dns-prefetch", "mask-icon"}


def js_strings(src: str) -> list[str]:
    return [m.group(1)[1:-1] for m in _JS_TOKEN.finditer(src) if m.group(1)]


def js_code_no_comments(src: str) -> str:
    return _JS_TOKEN.sub(lambda m: m.group(1) or " ", src)


class _HtmlResources(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.urls: list[str] = []
        self.scripts: list[str] = []
        self.styles: list[str] = []
        self._cur: str | None = None

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = {k: v for k, v in attrs if v is not None}
        if tag in LOADER_ATTR and a.get(LOADER_ATTR[tag]):
            self.urls.append(a[LOADER_ATTR[tag]])
        if tag == "link" and a.get("href") and set(a.get("rel", "").lower().split()) & LOADER_RELS:
            self.urls.append(a["href"])
        if a.get("srcset"):
            self.urls += [c.strip().split()[0] for c in a["srcset"].split(",") if c.strip()]
        if tag in ("script", "style"):
            self._cur = tag

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style"):
            self._cur = None

    def handle_data(self, data: str) -> None:
        if self._cur == "script":
            self.scripts.append(data)
        elif self._cur == "style":
            self.styles.append(data)


def _add(d: dict[str, set[str]], url: str, f: str) -> None:
    o = origin_of(url)
    if o:
        d.setdefault(o, set()).add(f)


def scan_js(text: str, f: str, loaded: dict, referenced: dict) -> None:
    code = js_code_no_comments(text)
    for rx in (IMPORT_FROM_RE, IMPORT_CALL_RE, WORKER_RE):
        for m in rx.finditer(code):
            _add(loaded, m.group(1), f)
    for m in IMPORT_SCRIPTS_RE.finditer(code):
        for s in re.findall(r"""["']([^"']+)["']""", m.group(1)):
            _add(loaded, s, f)
    for s in js_strings(text):
        for u in STRING_URL_RE.findall(s):
            _add(referenced, u, f)


def scan_css(text: str, f: str, loaded: dict) -> None:
    t = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    for m in re.finditer(r"""@import\s+(?:url\(\s*)?["']?([^"')\s;]+)""", t):
        _add(loaded, m.group(1), f)
    for m in re.finditer(r"""url\(\s*["']?([^"')]+?)["']?\s*\)""", t):
        _add(loaded, m.group(1), f)


def scan_html(text: str, f: str, loaded: dict, referenced: dict) -> None:
    p = _HtmlResources()
    p.feed(text)
    p.close()
    for u in p.urls:
        _add(loaded, u, f)
    for s in p.scripts:
        scan_js(s, f, loaded, referenced)
    for s in p.styles:
        scan_css(s, f, loaded)


# =============================================================================== pillar extractors

def count_globs(files: list[str], src: dict, rep: Report) -> dict[str, int]:
    out: dict[str, int] = {}
    for name, pattern in (src.get("count_globs") or {}).items():
        n = sum(1 for f in files if fnmatch.fnmatch(f, pattern))
        if n == 0:
            rep.err(f"source.count_globs.{name}: pattern '{pattern}' matched no files")
        out[name] = n
        rep.facts[f"counts.{name}"] = str(n)
    return out


def extract_vanilla(root: Path, files: list[str], src: dict, rep: Report, first_party: set[str]) -> dict[str, Any]:
    excl = src.get("measure_exclude", DEFAULT_EXCLUDE)
    measured = [f for f in files if not any(fnmatch.fnmatch(f, p) for p in excl)]
    code_raw = code_gz = fonts = imgs = other = 0
    loaded: dict[str, set[str]] = {}
    referenced: dict[str, set[str]] = {}
    registers_sw = False
    for f in measured:
        p = root / f
        ext = p.suffix.lower()
        data = p.read_bytes()
        if ext in CODE_EXT:
            data = data.replace(b"\r\n", b"\n")
            code_raw += len(data)
            code_gz += len(gzip.compress(data, compresslevel=9, mtime=0))
            text = data.decode("utf-8", errors="replace")
            registers_sw = registers_sw or "serviceWorker.register" in text
            if ext in (".html", ".htm"):
                scan_html(text, f, loaded, referenced)
            elif ext == ".css":
                scan_css(text, f, loaded)
            else:
                scan_js(text, f, loaded, referenced)
        elif ext in FONT_EXT:
            fonts += len(data)
        elif ext in IMG_EXT:
            imgs += len(data)
        else:
            other += len(data)

    ignored = DEFAULT_IGNORED_HOSTS | first_party
    keep = lambda d: {o: sorted(v) for o, v in d.items() if urlparse(o).hostname not in ignored}
    loaded_o, ref_o = keep(loaded), keep(referenced)
    ref_only = {o: v for o, v in ref_o.items() if o not in loaded_o}
    allowed = set(src.get("expected_external_origins", []))
    unexpected = sorted(set(loaded_o) - allowed)
    if unexpected:
        rep.err("external origins are loaded but not listed in source.expected_external_origins: "
                + "; ".join(f"{o} (in {', '.join(loaded_o[o][:3])})" for o in unexpected))
    for o in sorted(allowed - set(loaded_o)):
        rep.warn(f"expected_external_origins lists {o} but nothing loads it")
    for o, v in sorted(ref_only.items()):
        rep.warn(f"code references {o} in {', '.join(v[:3])} (not loaded as a dependency; confirm it is just a link or API call)")

    pkg_deps: list[str] = []
    pkg = root / "package.json"
    scripts_build = False
    if pkg.is_file():
        try:
            pj = json.loads(pkg.read_text(encoding="utf-8"))
            pkg_deps = sorted((pj.get("dependencies") or {}).keys())
            scripts_build = "build" in (pj.get("scripts") or {})
        except json.JSONDecodeError as e:
            rep.err(f"package.json is not valid JSON: {e}")
    build_cfg = [f for f in files if "/" not in f and re.match(r"(vite|webpack|rollup|esbuild|parcel|tsconfig)", f)]
    sw = [f for f in files if f.rsplit("/", 1)[-1].lower() in ("sw.js", "service-worker.js", "serviceworker.js")]
    manifest = [f for f in files if f.endswith(".webmanifest") or f.rsplit("/", 1)[-1] == "manifest.json"]

    n_ext = len(loaded_o)
    rep.facts.update({
        "bundle.code_raw": fmt_kib(code_raw),
        "bundle.code_gz": fmt_kib(code_gz),
        "bundle.total": fmt_kib(code_gz + fonts + imgs + other),
        "bundle.assets": fmt_kib(fonts + imgs + other),
        "bundle.files": str(len(measured)),
        "deps.external_loaded": str(n_ext),
        "deps.phrase": "zero external dependencies" if n_ext == 0 else f"{n_ext} external origin{'s' if n_ext != 1 else ''}",
        "deps.npm_runtime": str(len(pkg_deps)),
    })
    return {
        "bundle": {
            "scope": "every file under repo_path except measure_exclude",
            "measure_exclude": excl,
            "method": "KiB (1024 bytes); CRLF normalised; code gzipped per file at level 9; binaries counted raw",
            "files": len(measured), "code_kib_raw": round(code_raw / 1024, 2), "code_kib_gzip": round(code_gz / 1024, 2),
            "fonts_kib": round(fonts / 1024, 2), "images_kib": round(imgs / 1024, 2), "other_kib": round(other / 1024, 2),
            "total_kib_estimate": round((code_gz + fonts + imgs + other) / 1024, 2),
        },
        "dependencies": {
            "external_origins_loaded": sorted(loaded_o), "external_origins_referenced_only": sorted(ref_only),
            "npm_runtime": pkg_deps, "has_package_json": pkg.is_file(),
            "build_step_detected": bool(scripts_build or build_cfg),
        },
        "pwa": {"service_worker_files": sw, "registers_service_worker": registers_sw, "manifest_files": manifest},
    }, {"measured_files": measured}


MODEL_RE = re.compile(r"(?<![\w.-])((?:gemini|gpt|claude)-[a-z0-9][a-z0-9.\-]*[a-z0-9])", re.I)
NON_MODEL = {"claude-code", "gemini-cli", "gpt-researcher"}
ROUTE_ATTRS = {"get", "post", "put", "delete", "patch", "route", "websocket"}


def model_names(s: str) -> list[str]:
    return [m.lower() for m in MODEL_RE.findall(s) if m.lower() not in NON_MODEL]


def _is_test_path(f: str) -> bool:
    return bool(set(f.split("/")) & {"tests", "test", "__tests__"}) or any(r.match(f.rsplit("/", 1)[-1]) for r in TEST_NAME_RES)


def scan_py(text: str, rel: str, defaults: set, mentioned: set, routes: set, errs: list) -> None:
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        errs.append(f"{rel}: {e.msg} (line {e.lineno})")
        return
    docs: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                docs.add(id(first.value))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            mentioned.update(model_names(node.value))
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
            if name in ("getenv", "get") and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                defaults.update(model_names(node.args[1].value))
        elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            if any(isinstance(t, ast.Name) and "MODEL" in t.id.upper() for t in node.targets):
                defaults.update(model_names(node.value.value))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in node.decorator_list:
                if (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) and dec.func.attr in ROUTE_ATTRS
                        and dec.args and isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[0].value, str)):
                    routes.add(f"{dec.func.attr.upper()} {dec.args[0].value}")


def extract_agentic(root: Path, files: list[str], src: dict, rep: Report) -> tuple[dict, dict]:
    defaults: set[str] = set()
    mentioned: set[str] = set()
    routes: set[str] = set()
    errs: list[str] = []
    deps: list[str] = []
    for f in files:
        base, ext = f.rsplit("/", 1)[-1], f.rsplit(".", 1)[-1].lower() if "." in f else ""
        if re.match(r"requirements.*\.txt$", base):
            deps += [re.split(r"[<>=!~\[; ]", ln.strip())[0] for ln in (root / f).read_text(encoding="utf-8", errors="replace").splitlines()
                     if ln.strip() and not ln.strip().startswith(("#", "-"))]
        elif base == "pyproject.toml":
            try:
                deps += [re.split(r"[<>=!~\[; ]", d)[0] for d in tomllib.loads((root / f).read_text(encoding="utf-8")).get("project", {}).get("dependencies", [])]
            except tomllib.TOMLDecodeError as e:
                rep.warn(f"{f}: {e}")
        if _is_test_path(f):
            continue
        if ext == "py":
            scan_py((root / f).read_text(encoding="utf-8", errors="replace"), f, defaults, mentioned, routes, errs)
        elif ext in ("js", "mjs", "ts"):
            for s in js_strings((root / f).read_text(encoding="utf-8", errors="replace")):
                mentioned.update(model_names(s))
    for e in errs:
        rep.warn(f"python parse error: {e}")
    if not (defaults or mentioned):
        rep.warn("no model identifiers found in code (non-Python/JS stack, or model comes from config?)")
    deps = sorted(set(d for d in deps if d))
    rep.literals |= defaults | mentioned
    rep.facts["routes.count"] = str(len(routes))
    rep.facts["deps.python_count"] = str(len(deps))
    if defaults:
        rep.facts["models.default"] = ", ".join(sorted(defaults))
    return {
        "models": {"default": sorted(defaults), "mentioned_in_code": sorted(mentioned - defaults),
                   "method": "ast string constants (python), string literals (js); comments and docstrings ignored"},
        "routes": sorted(routes), "python_dependencies": deps, "parse_errors": errs,
        "unverifiable": ["agentic pattern", "what the deterministic boundary owns (declare under attested)"],
    }, {}


def extract_paper(root: Path, files: list[str], src: dict, rep: Report, links: dict) -> tuple[dict, dict]:
    ex = excerpt_file(root, src["paper_path"], 10 ** 9, rep, "paper_path")
    if not ex:
        return {}, {}
    text = ex["text"]
    is_tex = src["paper_path"].endswith(".tex")
    prose = FENCE_STRIP(text)
    if is_tex:
        headings = re.findall(r"\\(?:sub)*section\*?\{([^}]*)\}", text)
        m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
        abstract = m.group(1).strip() if m else ""
    else:
        headings = re.findall(r"^#{1,3}\s+(.+?)\s*$", prose, flags=re.M)
        m = re.search(r"^#{1,3}\s*abstract\s*$\n(.*?)(?=^#{1,3}\s|\Z)", prose, re.S | re.M | re.I)
        abstract = m.group(1).strip() if m else ""
    words = len(re.findall(r"[^\W_][\w'’-]*", re.sub(r"\\[a-zA-Z]+|[{}$%]", " ", prose) if is_tex else prose))
    if not abstract:
        rep.warn("no abstract section found in paper_path; pull quotes will come from the README only")
    rep.facts["paper.word_count"] = str(words)
    rep.facts["paper.sections"] = str(len(headings))
    abstract_ex = None
    if abstract:
        abstract_ex = {"text": abstract[:ABSTRACT_CHARS], "chars_original": len(abstract), "chars_kept": min(len(abstract), ABSTRACT_CHARS),
                       "truncated": len(abstract) > ABSTRACT_CHARS, "lossy": False, "path": src["paper_path"]}
    return {"paper": {"path": src["paper_path"], "word_count": words, "headings": headings, "has_abstract": bool(abstract),
                      "doi": links.get("doi"), "concept_doi": links.get("doi_concept")}}, {"abstract": abstract_ex}


COMPOSE_NAMES = {"compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml"}
TEST_NAME_RES = [re.compile(p) for p in (
    r"^test_.*\.py$", r".*_test\.py$", r".*\.(test|spec)\.(js|mjs|cjs|ts|tsx|jsx)$", r".*_test\.go$",
    r".*Tests?\.(cs|java|kt)$", r".*_test\.rs$", r".*_spec\.rb$",
)]
LANG_BY_EXT = {".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".ts": "TypeScript", ".go": "Go", ".rs": "Rust",
               ".java": "Java", ".kt": "Kotlin", ".scala": "Scala", ".cs": "C#", ".rb": "Ruby", ".c": "C", ".cpp": "C++",
               ".sql": "SQL", ".sh": "Shell", ".tf": "HCL (Terraform)"}
NOT_GENERAL_PURPOSE = {"SQL", "Shell", "HCL (Terraform)"}


def mermaid_topology(services: list[str], edges: list[tuple[str, str]]) -> str:
    nid = lambda s: "n_" + re.sub(r"\W", "_", s)
    lines = ["flowchart LR"] + [f'  {nid(s)}["{s}"]' for s in services] + [f"  {nid(a)} --> {nid(b)}" for a, b in edges]
    return "```mermaid\n" + "\n".join(lines) + "\n```"


def extract_pipeline(root: Path, files: list[str], src: dict, rep: Report) -> tuple[dict, dict]:
    services: set[str] = set()
    edges: set[tuple[str, str]] = set()
    compose_files = [f for f in files if f.rsplit("/", 1)[-1] in COMPOSE_NAMES and f.count("/") <= 2]
    for f in compose_files:
        try:
            doc = yaml.safe_load((root / f).read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            rep.warn(f"{f}: invalid YAML ({e.__class__.__name__})")
            continue
        svc = doc.get("services") if isinstance(doc, dict) else None
        if not isinstance(svc, dict):
            continue
        for name, spec in svc.items():
            services.add(str(name))
            dep = (spec or {}).get("depends_on") if isinstance(spec, dict) else None
            for d in (dep if isinstance(dep, list) else list(dep or {})):
                edges.add((str(name), str(d)))
    test_files = [f for f in files if any(r.match(f.rsplit("/", 1)[-1]) for r in TEST_NAME_RES)]
    dbt_projects = [f for f in files if f.rsplit("/", 1)[-1] == "dbt_project.yml"]
    dbt_models = [f for f in files if f.endswith(".sql") and "/models/" in "/" + f]
    dbt_test_sql = [f for f in files if dbt_projects and f.endswith(".sql") and "/tests/" in "/" + f]
    tf_files = [f for f in files if f.endswith(".tf")]
    tf_resources = 0
    for f in tf_files:
        for ln in (root / f).read_text(encoding="utf-8", errors="replace").splitlines():
            if re.match(r'\s*resource\s+"', ln):
                tf_resources += 1
    nb_re = re.compile(r"^(#|--|//)\s*Databricks notebook source")
    notebooks = []
    for f in files:
        if f.rsplit(".", 1)[-1].lower() in ("py", "sql", "scala", "r"):
            with open(root / f, "rb") as fh:
                if nb_re.match(fh.read(200).decode("utf-8", errors="ignore")):
                    notebooks.append(f)
    medallion = sorted({p.lower() for f in files for p in f.split("/") if p.lower() in ("bronze", "silver", "gold")})
    langs: dict[str, int] = {}
    for f in files:
        lang = LANG_BY_EXT.get(Path(f).suffix.lower())
        if lang:
            langs[lang] = langs.get(lang, 0) + 1
    general = sorted(l for l in langs if l not in NOT_GENERAL_PURPOSE)
    topo = mermaid_topology(sorted(services), sorted(edges)) if services else None
    rep.facts.update({
        "services.count": str(len(services)), "tests.files": str(len(test_files)),
        "dbt.models": str(len(dbt_models)), "tf.resources": str(tf_resources),
        "notebooks.count": str(len(notebooks)), "languages.count": str(len(general)),
    })
    if topo:
        rep.facts["diagram.topology"] = topo
    return {
        "compose": {"files": compose_files, "services": sorted(services), "depends_on_edges": sorted(edges)},
        "tests": {"test_files": len(test_files), "method": "file-name conventions (test_*.py, *_test.go, *.test.js, ...); counts files, not test cases"},
        "dbt": {"project_files": dbt_projects, "model_sql_files": len(dbt_models), "test_sql_files": len(dbt_test_sql)},
        "terraform": {"tf_files": len(tf_files), "resource_blocks": tf_resources, "method": "regex over 'resource \"...\"' lines"},
        "databricks": {"notebook_files": len(notebooks), "medallion_dir_names": medallion, "method": "'Databricks notebook source' header; layers inferred from directory names"},
        "languages_by_extension": dict(sorted(langs.items())),
        "general_purpose_languages": general,
        "has_makefile": "Makefile" in files, "dockerfiles": sum(1 for f in files if f.rsplit("/", 1)[-1] == "Dockerfile"),
        "unverifiable": ["failure recovery", "throughput/latency", "outage behavior (declare under attested if true)"],
    }, {"compose_edges": sorted(edges)}


ATTR_RE = re.compile(r"""([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")


def extract_prompt_spec(root: Path, files: list[str], src: dict, rep: Report) -> tuple[dict, dict]:
    specs, all_rules, section_names = [], [], set()
    for rel in src.get("entry_files", []):
        ex = excerpt_file(root, rel, 10 ** 9, rep, "entry_files")
        if not ex:
            continue
        text = checks.FENCE_RE.sub(" ", ex["text"])  # examples inside code fences are not rules
        rules = []
        for m in re.finditer(r"<rule\b([^>]*)>(.*?)</rule>", text, re.S):
            attrs = {k: a or b for k, a, b in ATTR_RE.findall(m.group(1))}
            if "id" not in attrs:
                rep.warn(f"{rel}: <rule> without id attribute")
            rules.append({"id": attrs.get("id"), "level": attrs.get("level"), "text": " ".join(m.group(2).split())[:300]})
        phases = [{k: a or b for k, a, b in ATTR_RE.findall(m)} for m in re.findall(r"<phase\b([^>]*)>", text)]
        opens = re.findall(r"^\s*<([A-Za-z_][\w.:-]*)\b[^>]*[^/]>\s*$", text, re.M)
        closes = re.findall(r"^\s*</([A-Za-z_][\w.:-]*)>\s*$", text, re.M)
        unbalanced = sorted({t for t in set(opens) | set(closes) if opens.count(t) != closes.count(t)})
        if unbalanced:
            rep.warn(f"{rel}: unbalanced tags {unbalanced}")
        section_names |= set(opens)
        all_rules += rules
        specs.append({"file": rel, "rule_count": len(rules), "sections": sorted(set(opens)), "phases": phases,
                      "unbalanced_tags": unbalanced})
        rep.literals |= {r["id"] for r in rules if r["id"]}
    by_level: dict[str, int] = {}
    for r in all_rules:
        by_level[r["level"] or "?"] = by_level.get(r["level"] or "?", 0) + 1
    rep.facts.update({"spec.rule_count": str(len(all_rules)), "spec.section_count": str(len(section_names)),
                      "spec.files": str(len(specs))})
    return {"specs": specs, "rules": all_rules, "rules_by_level": by_level}, {}


def FENCE_STRIP(text: str) -> str:
    return checks.FENCE_RE.sub(" ", text)


# =============================================================================== orchestration

def load_manifest(path: Path) -> tuple[Any, str]:
    raw = path.read_bytes()
    return yaml.safe_load(raw.decode("utf-8")), checks.sha256_bytes(raw)


def build_brief(manifest_path: Path, repo_root: Path) -> tuple[dict | None, Report]:
    rep = Report()
    m, man_sha = load_manifest(manifest_path)
    validate_manifest(m, rep)
    if rep.errors:
        return None, rep
    repo_root = repo_root.resolve()
    src, ed, att = m["source"], m["editorial"], m.get("attested", {}) or {}
    pillar = m["pillar_type"]
    root = (repo_root / src["repo_path"]).resolve()
    if not root.is_relative_to(repo_root):
        rep.err("source.repo_path escapes --repo-root")
    elif not root.is_dir():
        rep.err(f"source.repo_path not found: {root}  (is --repo-root right?)")
    if rep.errors:
        return None, rep

    files, method = list_files(root)
    gs = git_state(root)
    if gs.get("dirty"):
        rep.warn("working tree has uncommitted changes; the brief measures the working tree, not a commit")

    raw_links = m.get("links") or {}
    links: dict[str, str | None] = {k: raw_links.get(k) for k in ("live_url", "github_url", "hn_submit_url")}
    links["doi"] = checks.normalize_doi(raw_links["zenodo_doi"]) if raw_links.get("zenodo_doi") else None
    links["doi_concept"] = checks.normalize_doi(raw_links["zenodo_concept_doi"]) if raw_links.get("zenodo_concept_doi") else None
    out_links = {
        "live_url": links["live_url"], "github_url": links["github_url"],
        "doi_url": f"https://doi.org/{links['doi']}" if links["doi"] else None,
        "doi_concept_url": f"https://doi.org/{links['doi_concept']}" if links["doi_concept"] else None,
        "hn_submit_url": links["hn_submit_url"] or links["live_url"] or links["github_url"],
    }
    for k, v in out_links.items():
        if v:
            rep.facts[f"links.{k}"] = v
    first_party = {urlparse(links["live_url"]).hostname} if links["live_url"] else set()

    counts = count_globs(files, src, rep)
    artifacts: dict[str, Any] = {"tree": build_tree(files), "file_list_method": method}
    sc: dict[str, Any] = {}
    if pillar == "vanilla_web_app":
        verified, extra = extract_vanilla(root, files, src, rep, first_party)
    elif pillar == "agentic_app":
        verified, extra = extract_agentic(root, files, src, rep)
    elif pillar == "philosophy_paper":
        verified, extra = extract_paper(root, files, src, rep, links)
    elif pillar == "system_pipeline":
        verified, extra = extract_pipeline(root, files, src, rep)
    else:
        verified, extra = extract_prompt_spec(root, files, src, rep)
    if "measured_files" in extra:
        artifacts["measured_files"] = extra["measured_files"]
    if extra.get("abstract"):
        sc["abstract"] = extra["abstract"]
    if counts:
        verified["counts"] = counts

    if src.get("readme_path"):
        ex = excerpt_file(root, src["readme_path"], README_CHARS, rep, "readme_path")
        if ex:
            sc["readme"] = ex
    entry = {}
    for rel in src.get("entry_files", []):
        ex = excerpt_file(root, rel, ENTRY_CHARS, rep, "entry_files")
        if ex:
            entry[rel] = ex
    if entry:
        sc["entry_files"] = entry

    for k, v in att.items():
        if isinstance(v, (str, int, float)) and not isinstance(v, bool) and re.fullmatch(r"\w+", k):
            rep.facts[f"attested.{k}"] = str(v)
    for s in checks.flatten_strings(att):
        rep.literals |= checks.digit_tokens(s)
    rep.literals |= set(att.get("terms", []) or [])

    for key in ("core_thesis", "anti_pattern_attacked"):
        if isinstance(ed.get(key), str):
            _, unknown = checks.render(ed[key], rep.facts)
            for u in unknown:
                rep.err(f"editorial.{key}: {{{{{u}}}}} is not a known fact for this drop (declare a count_glob or attest it)")
    if rep.errors:
        return None, rep

    chans: dict[str, Any] = {}
    for name, opts in m["channels"].items():
        if not opts["enabled"]:
            continue
        o = {k: v for k, v in opts.items() if k != "enabled"}
        if name == "x_thread":
            o.setdefault("max_posts", 5)
            o.setdefault("include_demo_script", False)
        if name == "substack":
            o.setdefault("draft_mode", "outline" if pillar == "philosophy_paper" else "full")
        chans[name] = o

    brief = {
        "schema_version": SCHEMA_VERSION,
        "meta": {
            "generated_at_utc": checks.utc_now(), "extractor_version": EXTRACTOR_VERSION, "manifest_sha256": man_sha,
            "repo": {"path": src["repo_path"], **gs}, "publish_weekday": date.fromisoformat(m["publish_date"]).strftime("%A"),
        },
        "drop": {"drop_id": m["drop_id"], "month_theme": m["month_theme"], "publish_date": m["publish_date"], "pillar_type": pillar},
        "links": out_links,
        "channels": chans,
        "editorial": {k: ed[k] for k in EDITORIAL_KEYS if k in ed},
        "attested": att,
        "verified": verified,
        "facts": dict(sorted(rep.facts.items())),
        "allowed_literals": sorted(rep.literals),
        "source_context": sc,
        "artifacts": artifacts,
        "warnings": rep.warnings,
    }
    return brief, rep


def check_online(urls: dict[str, str], rep: Report) -> None:
    for name, url in urls.items():
        ok = False
        for method in ("HEAD", "GET"):
            try:
                req = urllib.request.Request(url, method=method, headers={"User-Agent": "content-pipeline-linkcheck"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    ok = resp.status < 400
                break
            except urllib.error.HTTPError as e:
                if method == "HEAD" and e.code in (403, 405, 501):
                    continue
                rep.err(f"--online: {name} {url} returned HTTP {e.code}")
                ok = True  # error already recorded
                break
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                rep.err(f"--online: {name} {url} unreachable ({getattr(e, 'reason', e)})")
                ok = True
                break
        if not ok:
            rep.err(f"--online: {name} {url} did not return a 2xx/3xx status")


def diff_briefs(old: dict, new: dict) -> list[str]:
    out = []
    for k in ("verified", "facts", "links", "attested", "editorial", "channels", "allowed_literals"):
        if old.get(k) != new.get(k):
            if isinstance(old.get(k), dict) and isinstance(new.get(k), dict):
                keys = sorted(x for x in set(old[k]) | set(new[k]) if old[k].get(x) != new[k].get(x))
                out.append(f"{k}: changed keys {keys}")
            else:
                out.append(f"{k}: changed")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build staging/<drop_id>/brief.json from a drop manifest.")
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--repo-root", type=Path, default=os.environ.get("JIVE_REPO_ROOT"),
                    help="Root of the portfolio repo (or set JIVE_REPO_ROOT). No default: a wrong root must not pass silently.")
    ap.add_argument("--staging-dir", type=Path, help="default: <this script's folder>/staging/<drop_id>")
    ap.add_argument("--online", action="store_true", help="also verify live/github/doi links resolve (publish-day check)")
    ap.add_argument("--check", action="store_true", help="re-extract and diff against the existing brief; write nothing")
    args = ap.parse_args(argv)
    if not args.repo_root:
        print("[ERROR] --repo-root (or JIVE_REPO_ROOT) is required", file=sys.stderr)
        return 2

    brief, rep = build_brief(args.manifest.resolve(), Path(args.repo_root))
    if brief is not None and args.online:
        check_online({k: v for k, v in brief["links"].items() if v and k != "hn_submit_url"}, rep)
    for w in rep.warnings:
        print(f"[WARN] {w}", file=sys.stderr)
    if rep.errors or brief is None:
        for e in rep.errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        print(f"[FAIL] {len(rep.errors)} error(s); nothing written", file=sys.stderr)
        return 2

    staging = (args.staging_dir or Path(__file__).resolve().parent / "staging" / brief["drop"]["drop_id"]).resolve()
    out_path = staging / "brief.json"
    if args.check:
        old = checks.load_json(out_path)
        if old is None:
            print(f"[ERROR] no existing brief at {out_path}", file=sys.stderr)
            return 2
        drift = diff_briefs(old, brief)
        print("[OK] evidence unchanged since the brief was built" if not drift else "[DRIFT] " + "; ".join(drift))
        return 0 if not drift else 1

    checks.write_json_atomic(out_path, brief)
    checks.update_status(staging, lambda st: (st.update({"drop_id": brief["drop"]["drop_id"], "state": "extracted",
                                                         "brief_sha256": checks.sha256_bytes(out_path.read_bytes())}),
                                              st["history"].append({"at": checks.utc_now(), "event": "extracted"})))
    thesis, _ = checks.render(brief["editorial"]["core_thesis"], brief["facts"])
    print(f"[OK] wrote {out_path}  ({brief['drop']['pillar_type']}, {len(brief['facts'])} facts, {len(rep.warnings)} warning(s))")
    print(f"     thesis as it will read: {thesis}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
