#!/usr/bin/env python3
"""Deterministic checks shared by Stage 1, Stage 2 and approve.py.

Standard library only. Everything here is a pure function (or a thin JSON helper)
so it can be unit-tested without an API key.

Design rule: the LLM never types a fact. Agents write {{placeholders}}; Python
substitutes verified values, then enforces every mechanical rule (length, URLs,
numbers, hashtags, banned words, verbatim code quotes) on the rendered text.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse

PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z0-9_.\-]+)\s*\}\}")
# Marker Stage 1 inserts where an excerpt was cut (keep in sync with extract_brief.make_excerpt).
OMIT_MARK = "\n⟪… {n} chars omitted …⟫\n"
OMIT_RE = re.compile(r"\n⟪… \d+ chars omitted …⟫\n")
FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
URL_RE = re.compile(r"https?://[^\s<>\"'`]+")
TIMESTAMP_RE = re.compile(r"\b\d{1,2}:\d{2}\b")
LINE_NUMBER_RE = re.compile(r"(?m)^\s*\d+[.)/]\s*")
BARE_DOMAIN_RE = re.compile(
    r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|io|dev|org|net|ai|app|co|me|xyz|gg|sh)\b(?:/\S*)?", re.I
)
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


# --------------------------------------------------------------------------- small utils

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def norm_ws(text: str) -> str:
    return " ".join(text.split())


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def clean_url(url: str) -> str:
    return url.rstrip(".,;:!?)]}>*_")


def extract_urls(text: str) -> list[str]:
    return [clean_url(m.group(0)) for m in URL_RE.finditer(text)]


def norm_url(url: str) -> str:
    return url.rstrip("/")


def normalize_doi(value: str) -> str | None:
    """Accept '10.5281/zenodo.1', 'doi:10.…' or 'https://doi.org/10.…'; return the bare DOI."""
    v = value.strip()
    v = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", v, flags=re.I)
    return v if DOI_RE.match(v) else None


def flatten_strings(obj: Any) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [s for v in obj.values() for s in flatten_strings(v)]
    if isinstance(obj, (list, tuple, set)):
        return [s for v in obj for s in flatten_strings(v)]
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        return [str(obj)]
    return []


# --------------------------------------------------------------------------- JSON / status

def load_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def write_json_atomic(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def update_status(staging: Path, mutate) -> dict:
    """Read-modify-write staging/status.json (main thread only)."""
    path = staging / "status.json"
    st = load_json(path, {}) or {}
    st.setdefault("channels", {})
    st.setdefault("history", [])
    mutate(st)
    st["updated_at_utc"] = utc_now()
    write_json_atomic(path, st)
    return st


# --------------------------------------------------------------------------- placeholders

def render(raw: str, facts: dict[str, str]) -> tuple[str, list[str]]:
    """Substitute {{key}} with facts[key]. Returns (text, unknown_keys)."""
    unknown: list[str] = []

    def sub(m: re.Match) -> str:
        key = m.group(1)
        if key in facts:
            return facts[key]
        unknown.append(key)
        return m.group(0)

    return PLACEHOLDER_RE.sub(sub, raw), unknown


# --------------------------------------------------------------------------- length counters

def _x_light(cp: int) -> bool:
    return cp <= 4351 or 8192 <= cp <= 8205 or 8208 <= cp <= 8223 or 8242 <= cp <= 8247


def weighted_len(text: str, url_weight: int = 23) -> int:
    """X/Twitter weighted length: URLs = url_weight, most Latin = 1, everything else = 2.

    Conservative: ZWJ emoji sequences are counted per code point (over-counts, never under-counts).
    """
    def seg(s: str) -> int:
        return sum(1 if _x_light(ord(c)) else 2 for c in s)

    total, pos = 0, 0
    for m in URL_RE.finditer(text):
        total += seg(text[pos:m.start()]) + url_weight
        pos = m.end()
    return total + seg(text[pos:])


def grapheme_len(text: str) -> int:
    """Approximate grapheme-cluster count (Bluesky limits graphemes, not code points).

    Handles combining marks, variation selectors, skin-tone modifiers, ZWJ sequences,
    regional-indicator flag pairs and CRLF. Not a full UAX #29 implementation.
    """
    n, prev, zwj, ri_open = 0, "", False, False
    for ch in text:
        o = ord(ch)
        if ch == "\n" and prev == "\r":
            prev = ch
            continue
        prev = ch
        if o == 0x200D:
            zwj = True
            continue
        if (
            unicodedata.category(ch) in ("Mn", "Me", "Mc")
            or 0xFE00 <= o <= 0xFE0F
            or 0x1F3FB <= o <= 0x1F3FF
            or 0xE0020 <= o <= 0xE007F
        ):
            continue
        if zwj:
            zwj = False
            continue
        if 0x1F1E6 <= o <= 0x1F1FF:
            if ri_open:
                ri_open = False
                continue
            ri_open = True
            n += 1
            continue
        ri_open = False
        n += 1
    return n


def word_count(text: str) -> int:
    return len(re.findall(r"[^\W_][\w'’-]*", FENCE_RE.sub(" ", text)))


def has_emoji(text: str) -> bool:
    return any(
        0x1F000 <= ord(c) <= 0x1FAFF or 0x2600 <= ord(c) <= 0x27BF or 0x2B00 <= ord(c) <= 0x2BFF
        for c in text
    )


def _strip_code(text: str) -> str:
    return INLINE_CODE_RE.sub(" ", FENCE_RE.sub(" ", text))


def count_hashtags(text: str) -> int:
    return len(re.findall(r"(?<![\w&/#])#[A-Za-z]\w*", _strip_code(text)))


def find_banned(text: str, phrases: Iterable[str]) -> list[str]:
    t = _strip_code(text)
    return [p for p in phrases if re.search(rf"(?<!\w){re.escape(p)}(?!\w)", t, re.I)]


# --------------------------------------------------------------------------- number lint

def find_unplaced_numbers(raw: str, allowed_literals: Iterable[str]) -> list[str]:
    """Digits an agent wrote by hand. Allowed: placeholders, backticked/fenced code (verified
    separately), thread/list markers, mm:ss timestamps, and literals the brief declares
    (rule IDs, model names, terms, digit tokens from attested text)."""
    t = FENCE_RE.sub(" ", raw)
    t = INLINE_CODE_RE.sub(" ", t)
    t = PLACEHOLDER_RE.sub(" ", t)
    t = URL_RE.sub(" ", t)
    for lit in sorted({x for x in allowed_literals if x and re.search(r"\d", x)}, key=len, reverse=True):
        t = re.sub(rf"(?<![\w.]){re.escape(lit)}(?!\w)", " ", t)
    t = LINE_NUMBER_RE.sub(" ", t)
    t = TIMESTAMP_RE.sub(" ", t)
    return [m.group(0) for m in re.finditer(r"\d[\d.,]*\d|\d", t)]


def digit_tokens(text: str) -> set[str]:
    """Digit-bearing tokens in human-attested text; these become allowed literals."""
    return {t.strip(".,;:()[]\"'") for t in re.findall(r"\S*\d\S*", text)} - {""}


# --------------------------------------------------------------------------- corpus / verbatim

def build_corpus(brief: dict) -> tuple[str, str]:
    """Everything an agent may quote verbatim: source excerpts, tree, literals, facts, attested, verified."""
    parts: list[str] = []
    sc = brief.get("source_context") or {}
    excerpts = [sc.get("readme"), sc.get("abstract")] + list((sc.get("entry_files") or {}).values())
    for ex in excerpts:
        if ex:
            parts.extend(OMIT_RE.split(ex["text"]))
    parts += (brief.get("artifacts") or {}).get("tree", [])
    parts += brief.get("allowed_literals", [])
    parts += list((brief.get("facts") or {}).values())
    parts += flatten_strings(brief.get("attested"))
    parts += flatten_strings(brief.get("verified"))
    parts += [v for v in (brief.get("links") or {}).values() if v]
    text = "\n".join(parts)
    return text, norm_ws(text)


def verify_code(rendered: str, corpus_text: str, corpus_norm: str) -> list[str]:
    """Fenced blocks and `inline code` must appear verbatim in the corpus."""
    bad: list[str] = []
    for m in FENCE_RE.finditer(rendered):
        block = norm_ws(m.group(1))
        if block and block not in corpus_norm:
            bad.append(block[:80])
    rest = FENCE_RE.sub(" ", rendered)
    for m in INLINE_CODE_RE.finditer(rest):
        tok = m.group(1).strip()
        if tok and tok not in corpus_text:
            bad.append(tok)
    return bad


# --------------------------------------------------------------------------- channel validators

def viol(rule: str, detail: str) -> dict:
    return {"rule": rule, "detail": detail}


class _Validator:
    def __init__(self, brief: dict, cfg: dict):
        self.brief, self.cfg = brief, cfg
        self.out: list[dict] = []
        self.corpus_text, self.corpus_norm = build_corpus(brief)
        self.hosts = {urlparse(v).hostname for v in brief["links"].values() if v}

    def v(self, rule: str, detail: str) -> None:
        self.out.append(viol(rule, detail))

    def text(self, label: str, raw: str, c: dict) -> str:
        """Check agent-written text; return the rendered text."""
        b = self.brief
        for tok in find_unplaced_numbers(raw, b["allowed_literals"]):
            self.v("unplaced_number", f"{label}: digit '{tok}' written by hand - use a {{{{placeholder}}}}")
        for u in extract_urls(raw):
            self.v("literal_url", f"{label}: literal URL {u} - use {{{{links.<key>}}}}")
        scrub = URL_RE.sub(" ", PLACEHOLDER_RE.sub(" ", _strip_code(raw)))
        for m in BARE_DOMAIN_RE.finditer(scrub):
            host = m.group(0).split("/")[0].lower()
            if host not in self.hosts:
                self.v("bare_domain", f"{label}: '{m.group(0)}' is not one of the brief's links")
        rendered, unknown = render(raw, b["facts"])
        for k in unknown:
            self.v("unknown_placeholder", f"{label}: {{{{{k}}}}} is not a key in brief.facts")
        banned = self.cfg["global"].get("banned_phrases", []) + c.get("extra_banned", [])
        for p in find_banned(raw, banned):
            self.v("banned_phrase", f"{label}: '{p}'")
        n_tags = count_hashtags(raw)
        if n_tags > c.get("max_hashtags", 0):
            self.v("hashtags", f"{label}: {n_tags} hashtags (max {c.get('max_hashtags', 0)})")
        if not c.get("emoji_allowed", True) and has_emoji(raw):
            self.v("emoji", f"{label}: emoji not allowed on this channel")
        for tok in verify_code(rendered, self.corpus_text, self.corpus_norm):
            self.v("unverified_code", f"{label}: `{tok}` does not appear verbatim in the source/brief")
        return rendered

    def link_present(self, label: str, rendered: str, keys: list[str]) -> None:
        urls = {norm_url(u) for u in extract_urls(rendered)}
        wanted = {norm_url(self.brief["links"][k]) for k in keys if self.brief["links"].get(k)}
        if wanted and not (wanted & urls):
            self.v("missing_link", f"{label}: must contain one of {sorted(keys)}")


def demo_shot_list(steps: list[str], total_seconds: int = 25) -> list[str]:
    n = len(steps)
    lines = []
    for i, step in enumerate(steps):
        a, b = round(total_seconds * i / n), round(total_seconds * (i + 1) / n)
        lines.append(f"- {a // 60}:{a % 60:02d}–{b // 60}:{b % 60:02d}  {step}")
    return lines


def _validate_x(vz: _Validator, draft: dict) -> dict[str, str]:
    b, cfg = vz.brief, vz.cfg
    chan, c = b["channels"]["x_thread"], cfg["x_thread"]
    mirror = "bluesky" in b["channels"]
    posts = [p.strip() for p in draft.get("posts", []) if p and p.strip()]
    n = len(posts)
    if not 1 <= n <= chan["max_posts"]:
        vz.v("post_count", f"{n} posts; allowed 1..{chan['max_posts']}")
    rendered: list[str] = []
    for i, raw in enumerate(posts, 1):
        r = vz.text(f"x post {i}", raw, c)
        full = f"{i}/{n} {r}"
        w = weighted_len(full, c.get("url_weight", 23))
        if w > c["max_weighted_chars"]:
            vz.v("length_x", f"post {i}: {w} > {c['max_weighted_chars']} weighted chars (includes '{i}/{n} ' prefix)")
        if mirror:
            g = grapheme_len(full)
            if g > cfg["bluesky"]["max_graphemes"]:
                vz.v("length_bluesky_mirror", f"post {i}: {g} > {cfg['bluesky']['max_graphemes']} graphemes once links are expanded")
        rendered.append(full)
    vz.link_present("x thread", "\n".join(rendered), c.get("required_links_any", ["live_url", "github_url"]))

    md = [f"# X thread - {b['drop']['drop_id']}", "", "\n\n---\n\n".join(rendered)]
    if chan.get("include_demo_script"):
        md += ["", "## Demo recording shot list (generated from attested.demo_steps)", "",
               *demo_shot_list(b["attested"]["demo_steps"], c.get("demo_seconds", 25))]
    files = {"x_thread.md": "\n".join(md) + "\n"}
    if mirror:
        files["bluesky.md"] = (
            f"# Bluesky mirror - {b['drop']['drop_id']}\n\n(Generated by Python from the X thread; no LLM call.)\n\n"
            + "\n\n---\n\n".join(rendered) + "\n"
        )
    return files


def _link_lines(b: dict) -> list[str]:
    names = [("github_url", "GitHub"), ("live_url", "Live demo"), ("doi_url", "Paper (DOI)")]
    return [f"- {label}: {b['links'][k]}" for k, label in names if b["links"].get(k)]


def _validate_linkedin(vz: _Validator, draft: dict) -> dict[str, str]:
    b, c = vz.brief, vz.cfg["linkedin"]
    raw = (draft.get("post") or "").strip()
    r = vz.text("linkedin post", raw, c)
    words = word_count(r)
    if not c["min_words"] <= words <= c["max_words"]:
        vz.v("word_count", f"{words} words; required {c['min_words']}..{c['max_words']}")
    lines = [ln for ln in r.splitlines() if ln.strip()]
    last = lines[-1].strip() if lines else ""
    first = re.split(r"(?<=[.!?])\s", r.strip(), maxsplit=1)[0]  # the hook is the first sentence
    if len(first) > c["hook_max_chars"]:
        vz.v("hook_length", f"first sentence is {len(first)} chars; the feed truncates near {c['hook_max_chars']}")
    for pat in c.get("forbidden_openers", []):
        if re.search(pat, first, re.I):
            vz.v("forbidden_opener", f"opener matches /{pat}/")
    if c.get("must_end_with_question") and not last.endswith("?"):
        vz.v("must_end_with_question", "last line must be a single direct question")
    paras = [p.strip() for p in re.split(r"\n\s*\n", r) if p.strip()]
    single = [p for p in paras if not re.match(r"[-*•]\s", p) and len(re.findall(r"[.!?](?:\s|$)", p)) <= 1]
    if len(single) > c.get("max_single_sentence_paragraphs", 2):
        vz.v("broetry_formatting", f"{len(single)} single-sentence paragraphs (max {c.get('max_single_sentence_paragraphs', 2)})")
    md = f"# LinkedIn - {b['drop']['drop_id']}\n\n## Post\n\n{r}\n\n## First comment (generated from brief.links)\n\n" + "\n".join(_link_lines(b)) + "\n"
    return {"linkedin.md": md}


def _validate_substack(vz: _Validator, draft: dict) -> dict[str, str]:
    b, c = vz.brief, vz.cfg["substack"]
    mode = b["channels"]["substack"]["draft_mode"]
    sections = draft.get("sections", [])
    if len(sections) != c["sections"]:
        vz.v("section_count", f"{len(sections)} sections; required {c['sections']}")
    parts, total, raws = [], 0, []
    title = vz.text("substack title", draft.get("title", ""), c)
    subtitle = vz.text("substack subtitle", draft.get("subtitle", ""), c)
    for i, s in enumerate(sections, 1):
        raw = s.get("body_markdown", "")
        raws.append(raw)
        r = vz.text(f"substack section {i}", raw, c)
        total += word_count(r)
        parts.append(f"## {s.get('heading', '').strip()}\n\n{r.strip()}\n")
    lo, hi = (c["full_min_words"], c["full_max_words"]) if mode == "full" else (0, c["outline_max_words"])
    if not lo <= total <= hi:
        vz.v("word_count", f"{total} words in {mode} mode; required {lo}..{hi}")
    if b["drop"]["pillar_type"] in ("agentic_app", "system_pipeline") and "diagram.topology" in b["facts"]:
        if not re.search(r"\{\{\s*diagram\.topology\s*\}\}", "\n".join(raws)):
            vz.v("missing_diagram", "include {{diagram.topology}} (Python-generated from compose depends_on)")
    quotes = []
    for q in draft.get("pull_quotes", []):
        if norm_ws(q) in vz.corpus_norm:
            quotes.append(f"> {q.strip()}")
        else:
            vz.v("quote_not_verbatim", f"pull quote is not verbatim in the source: '{q[:60]}'")
    note = "OUTLINE ONLY - write the body yourself." if mode == "outline" else "DRAFT - edit heavily; check every claim."
    md = f"# {title}\n*{subtitle}*\n\n<!-- {note} -->\n\n" + "\n".join(parts)
    if quotes:
        md += "\n## Verified pull quotes\n\n" + "\n\n".join(quotes) + "\n"
    return {"substack.md": md}


def _validate_hn(vz: _Validator, draft: dict) -> dict[str, str]:
    b, c = vz.brief, vz.cfg["hacker_news"]
    good, bad = [], []
    for i, raw in enumerate(draft.get("title_candidates", []), 1):
        before = len(vz.out)
        r = vz.text(f"hn title {i}", raw.strip(), c)
        full = c["prefix"] + r.strip()
        if len(full) > c["title_max_chars"]:
            vz.v("title_length", f"hn title {i}: {len(full)} > {c['title_max_chars']} chars including '{c['prefix']}'")
        (good if len(vz.out) == before else bad).append(full)
    if not good:
        vz.v("no_valid_title", "no title candidate passed all checks")
    else:  # invalid candidates are dropped, not blocking, once one candidate is clean
        vz.out[:] = [x for x in vz.out if not x["detail"].startswith("hn title")]
    bullets = [vz.text(f"hn outline {i}", s, c) for i, s in enumerate(draft.get("comment_outline", []), 1)]
    if len(bullets) < c["outline_min_bullets"]:
        vz.v("outline_bullets", f"{len(bullets)} bullets; need at least {c['outline_min_bullets']}")
    submit = b["links"].get("hn_submit_url")
    md = (f"# Hacker News - {b['drop']['drop_id']}\n\n## Submit URL (generated)\n\n{submit}\n\n## Title candidates\n\n"
          + "\n".join(f"- {t}" for t in good)
          + "\n\n## Maker comment OUTLINE - write the comment yourself in your own words\n\n"
          + "\n".join(f"- {t}" for t in bullets) + "\n")
    return {"hacker_news.md": md}


def _validate_reddit(vz: _Validator, draft: dict) -> dict[str, str]:
    b, c = vz.brief, vz.cfg["reddit"]
    wanted = b["channels"]["reddit"]["subreddits"]
    by_sub = {p.get("subreddit", "").strip().lower(): p for p in draft.get("posts", [])}
    parts = [f"# Reddit - {b['drop']['drop_id']}", ""]
    for sub in wanted:
        post = by_sub.get(sub.lower())
        if not post:
            vz.v("missing_subreddit", f"no post for {sub}")
            continue
        title = vz.text(f"{sub} title", post.get("title", ""), c)
        body = vz.text(f"{sub} body", post.get("body", ""), c)
        if len(title) > c["title_max_chars"]:
            vz.v("title_length", f"{sub}: title {len(title)} > {c['title_max_chars']}")
        vz.link_present(f"{sub} body", body, c.get("required_links_any", ["github_url", "live_url"]))
        note = c.get("subs", {}).get(sub, {}).get("note", "Read the sidebar rules before posting.")
        parts += [f"## {sub}", f"**Checklist:** {note}", "", f"**Title:** {title}", "", body.strip(), ""]
    return {"reddit.md": "\n".join(parts)}


VALIDATORS = {
    "x_thread": _validate_x,
    "linkedin": _validate_linkedin,
    "substack": _validate_substack,
    "hacker_news": _validate_hn,
    "reddit": _validate_reddit,
}


def validate_channel(channel: str, draft: dict, brief: dict, cfg: dict) -> tuple[dict[str, str], list[dict]]:
    """Return ({filename: rendered markdown}, violations)."""
    vz = _Validator(brief, cfg)
    files = VALIDATORS[channel](vz, draft)
    return files, vz.out


# --------------------------------------------------------------------------- final-text lint (approve.py)

def split_posts(md: str) -> list[str]:
    body = md.split("\n## ", 1)[0]
    chunks = [c.strip() for c in body.split("\n---\n")]
    return [c for c in chunks if re.match(r"\d+/\d+ ", c)]


def lint_final(channel: str, text: str, brief: dict, cfg: dict) -> list[dict]:
    """Mechanical re-check of the human-edited file before it is stamped approved."""
    out: list[dict] = []
    allowed = {norm_url(v) for v in brief["links"].values() if v}
    for u in extract_urls(text):
        if norm_url(u) not in allowed:
            out.append(viol("foreign_url", f"{u} is not one of the brief's links"))
    banned = cfg["global"].get("banned_phrases", []) + cfg.get(channel, {}).get("extra_banned", [])
    for p in find_banned(text, banned):
        out.append(viol("banned_phrase", f"'{p}'"))
    if channel in ("x_thread", "bluesky"):
        for i, post in enumerate(split_posts(text), 1):
            if channel == "x_thread":
                w = weighted_len(post, cfg["x_thread"].get("url_weight", 23))
                if w > cfg["x_thread"]["max_weighted_chars"]:
                    out.append(viol("length_x", f"post {i}: {w} > {cfg['x_thread']['max_weighted_chars']}"))
            else:
                g = grapheme_len(post)
                if g > cfg["bluesky"]["max_graphemes"]:
                    out.append(viol("length_bluesky", f"post {i}: {g} > {cfg['bluesky']['max_graphemes']}"))
    if channel == "hacker_news":
        limit = cfg["hacker_news"]["title_max_chars"]
        for line in text.splitlines():
            if line.startswith("- " + cfg["hacker_news"]["prefix"]) and len(line) - 2 > limit:
                out.append(viol("title_length", f"{len(line) - 2} > {limit}: {line[2:60]}…"))
    return out
