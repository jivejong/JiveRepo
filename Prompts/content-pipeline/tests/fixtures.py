"""Shared test fixtures: a tiny vanilla-app repo, a valid manifest, and a stub Gemini client."""

from __future__ import annotations

import copy
import json
import sys
import threading
import tomllib
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import extract_brief  # noqa: E402

CFG = tomllib.loads((ROOT / "channels.toml").read_text(encoding="utf-8"))

FILES = {
    "index.html": (
        '<!doctype html><html><head><link rel="stylesheet" href="css/style.css">'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<!-- <script src="https://commented.example.com/x.js"></script> -->\n'
        '<script src="js/main.js" type="module"></script></head><body>'
        '<svg xmlns="http://www.w3.org/2000/svg"></svg></body></html>'
    ),
    "css/style.css": '/* @import url(https://commented.example.com/a.css); */\nbody{background:url("../fonts/a.woff2")}\n',
    "css/skins/c64.css": "body.c64{color:#7b71d5}\n",
    "css/skins/amiga.css": "body.amiga{color:#ff8800}\n",
    "js/main.js": (
        "// docs: https://comment.example.com/page\n"
        "const repo = 'https://github.com/jivejong/JiveRepo';\n"
        "if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js');\n"
        "export function renderSkin(name) { document.body.className = name; }\n"
    ),
    "sw.js": "self.addEventListener('install', e => e.waitUntil(caches.open('v1')));\n",
    "manifest.webmanifest": '{"name":"Vintage Editor"}',
    "README.md": "# Vintage Editor\n\nA notepad PWA with retro skins. Notes stay in the browser.\n",
    "tests/test_main.js": "console.log('not shipped');\n",
}


def write_files(base: Path, files: dict[str, str | bytes]) -> None:
    for rel, content in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))


def make_repo(tmp: Path, extra: dict | None = None) -> Path:
    """Returns repo_root; app lives in <root>/Websites/vintage_editor."""
    root = tmp / "repo"
    app = root / "Websites" / "vintage_editor"
    write_files(app, {**FILES, **(extra or {})})
    (app / "fonts").mkdir(exist_ok=True)
    (app / "fonts" / "a.woff2").write_bytes(b"\0" * 4096)
    return root


MANIFEST = {
    "schema_version": 2,
    "drop_id": "2027-04-w1-vintage-editor",
    "month_theme": "Modernization Without Replacement",
    "publish_date": "2027-04-06",
    "pillar_type": "vanilla_web_app",
    "source": {
        "repo_path": "Websites/vintage_editor",
        "readme_path": "README.md",
        "entry_files": ["js/main.js", "sw.js"],
        "count_globs": {"skins": "css/skins/*.css"},
        "expected_external_origins": [],
    },
    "links": {
        "live_url": "https://jivejong.github.io/JiveRepo/Websites/vintage_editor/",
        "github_url": "https://github.com/jivejong/JiveRepo/tree/abc1234/Websites/vintage_editor",
        "hn_submit_url": None,
        "zenodo_doi": None,
    },
    "editorial": {
        "core_thesis": "The browser is already a framework: a {{counts.skins}}-skin offline PWA notepad in {{bundle.code_gz}} of gzipped code with {{deps.phrase}}.",
        "anti_pattern_attacked": "Reaching for a framework and a build toolchain for a plain-text utility.",
        "target_audience": ["Frontend engineers"],
    },
    "attested": {
        "terms": ["C64", "Amiga"],
        "known_limits": ["Notes live only in this browser's storage"],
        "non_goals": ["No cloud sync"],
        "demo_steps": ["Open the page and type a few lines", "Switch skins", "Go offline and reload"],
    },
    "channels": {
        "x_thread": {"enabled": True, "max_posts": 5, "include_demo_script": True},
        "bluesky": {"enabled": True},
        "linkedin": {"enabled": True},
        "substack": {"enabled": False},
        "hacker_news": {"enabled": True},
        "reddit": {"enabled": True, "subreddits": ["r/webdev", "r/javascript"]},
    },
}


def manifest(**overrides) -> dict:
    m = copy.deepcopy(MANIFEST)
    for path, value in overrides.items():  # path like "source.count_globs"
        keys = path.split("__")
        d = m
        for k in keys[:-1]:
            d = d[k]
        if value is DELETE:
            d.pop(keys[-1], None)
        else:
            d[keys[-1]] = value
    return m


DELETE = object()


def write_manifest(tmp: Path, m: dict) -> Path:
    import yaml
    p = tmp / "drop.yaml"
    p.write_text(yaml.safe_dump(m, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return p


def make_brief(tmp: Path, m: dict | None = None, extra: dict | None = None):
    root = make_repo(tmp, extra)
    path = write_manifest(tmp, m or MANIFEST)
    brief, rep = extract_brief.build_brief(path, root)
    return brief, rep, root, path


# --------------------------------------------------------------------------- clean drafts for the fixture brief

def _linkedin_post() -> str:
    paras = [
        "A notepad does not need a toolchain to be useful. This one ships {{bundle.code_gz}} of gzipped code and {{deps.phrase}}, "
        "which makes every part of it readable in an afternoon. The constraint shaped each decision that followed.",
        "The skins are plain stylesheets that swap a single class on the body element. Nothing is compiled, bundled or transformed before it reaches the browser. "
        "That keeps the failure modes small and easy to reason about when something breaks.",
        "The trade-offs are real and worth stating up front:\n- Notes live only in this browser's storage\n- There is no sync between devices\n- Every new skin is another stylesheet to maintain",
        "Offline support comes from a service worker that caches the shell on first load. The code alone measures {{bundle.code_raw}} before compression, "
        "and the full payload including fonts is {{bundle.total}}. Both figures are measured by a script rather than estimated by hand.",
        "The point is not that frameworks are wrong. The point is that for a small utility the cost of a toolchain should be a deliberate decision, "
        "made with the numbers in front of you rather than inherited from habit and habit alone.",
        "Where would you draw the line between a utility and an application that justifies a build step?",
    ]
    return "\n\n".join(paras)


CLEAN = {
    "x_thread": {"posts": [
        "A {{counts.skins}}-skin offline notepad in {{bundle.code_gz}} of gzipped code, with {{deps.phrase}}.",
        "That figure is code only. Fonts and images bring the full payload to {{bundle.total}}.",
        "No build step. `sw.js` handles the offline cache.",
        "Try it: {{links.live_url}}",
    ]},
    "linkedin": {"post": _linkedin_post()},
    "hacker_news": {
        "title_candidates": [
            "Retro notepad PWA with {{counts.skins}} computer skins",
            "Offline notepad PWA, {{deps.phrase}}",
            "A notepad that keeps its code to {{bundle.code_gz}} gzipped",
        ],
        "comment_outline": [
            "What it is: an offline notepad PWA with skins modelled on early home computers",
            "The constraint: no build step and {{deps.phrase}}",
            "What it leaves out: no cloud sync",
            "Feedback wanted: where the vanilla approach starts to hurt",
        ],
    },
    "reddit": {"posts": [
        {"subreddit": "r/webdev", "title": "A vanilla JS notepad PWA with retro skins",
         "body": "I built an offline notepad with {{counts.skins}} skins and {{deps.phrase}}. The code is {{bundle.code_gz}} gzipped. Source: {{links.github_url}}. Where would you expect this approach to break down first?"},
        {"subreddit": "r/javascript", "title": "Notepad PWA with no framework and no build step",
         "body": "A small offline editor written without a framework. Gzipped code measures {{bundle.code_gz}}. Source: {{links.github_url}}. What would you check first in the service worker?"},
    ]},
}


# --------------------------------------------------------------------------- stub client

class _Models:
    def __init__(self, script):
        self.script, self.lock, self.calls = script, threading.Lock(), []

    def generate_content(self, *, model, contents, config):
        with self.lock:
            self.calls.append({"model": model, "schema": config.response_schema, "contents": contents})
            queue = self.script.get(config.response_schema)
            if not queue:
                raise AssertionError(f"no scripted response left for {config.response_schema}")
            item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        text, finish = item if isinstance(item, tuple) else (item, "STOP")
        if not isinstance(text, str):
            text = json.dumps(text)
        return SimpleNamespace(
            text=text, candidates=[SimpleNamespace(finish_reason=SimpleNamespace(name=finish))],
            usage_metadata=SimpleNamespace(prompt_token_count=100, candidates_token_count=50, total_token_count=150))


class FakeClient:
    def __init__(self, script: dict):
        self.models = _Models(script)
