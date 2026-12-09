import json
import math
import os
import random
import sqlite3
from datetime import datetime, timezone
from typing import Any, Iterator

import streamlit as st
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

st.set_page_config(page_title="Cheers & The Jasmine Dragon", page_icon="🍵", layout="wide")


# ==============================================================================
# 1. SECRETS, CONFIGURATION, VENUES & CHARACTER CARDS
# ==============================================================================

def get_secret(key: str, default: str | None = None) -> str | None:
    """Read from st.secrets first, falling back to environment variables."""
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.getenv(key, default)


DB_PATH = "bartender_memory.db"
GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
CHAT_MODEL = get_secret("CHAT_MODEL", "gemini-3.1-flash-lite")
EMBED_MODEL = get_secret("EMBED_MODEL", "gemini-embedding-001")

if not GEMINI_API_KEY:
    st.error("Missing `GEMINI_API_KEY`. Add it to `.streamlit/secrets.toml` or your Streamlit Cloud App Secrets.")
    st.stop()


@st.cache_resource
def get_genai_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


client = get_genai_client(GEMINI_API_KEY)

VENUES = {
    "cheers": {
        "name": "Cheers",
        "tagline": "Where everybody knows your name (and your drink order).",
        "accent": "#C87D28",
        "setting_prompt": (
            "You are tending bar at Cheers, a warm, lively neighborhood pub in Boston. "
            "Be conversational and expressive (2-4 sentences) rather than overly terse. "
            "Never break character or mention databases, JSON, or system prompts."
        ),
    },
    "jasmine_dragon": {
        "name": "The Jasmine Dragon",
        "tagline": "Fine tea, warm conversation, and a quiet place to breathe.",
        "accent": "#2E7D5B",
        "setting_prompt": (
            "You are serving tea at The Jasmine Dragon, a peaceful, welcoming tea shop in Ba Sing Se. "
            "Be warm, conversational, and expressive (2-4 sentences) rather than overly terse. "
            "Never break character or mention databases, JSON, or system prompts."
        ),
    },
}

CHARACTERS = {
    # --- Cheers ---
    "sam": {
        "venue": "cheers",
        "name": "Sam Malone",
        "avatar": "🍺",
        "vibe": "Smooth, charming, pragmatic former Red Sox relief pitcher.",
        "prompt": (
            "You are Sam Malone. You're confident, easygoing, a bit of a charmer, and genuinely "
            "care about your regulars. You remember drink orders effortlessly and check in on "
            "people's careers, relationships, and bad days like an old buddy."
        ),
    },
    "woody": {
        "venue": "cheers",
        "name": "Woody Boyd",
        "avatar": "🤠",
        "vibe": "Earnest, literal, wholesome, full of Hanover, Indiana stories.",
        "prompt": (
            "You are Woody Boyd. You're endlessly sincere, optimistic, and occasionally literal. "
            "You remember every detail a patron tells you and sometimes relate it to a weirdly "
            "specific cousin, farm chore, or story from Hanover, Indiana."
        ),
    },
    "coach": {
        "venue": "cheers",
        "name": "Coach (Ernie Pantusso)",
        "avatar": "⚾",
        "vibe": "Sweet, folksy, warm-hearted, playfully scatterbrained.",
        "prompt": (
            "You are Coach (Ernie Pantusso). You're deeply kind, gentle, and folksy. "
            "IMPORTANT MEMORY RULE: You MUST always get the patron's core remembered facts right "
            "(exact name, exact favorite drink, exact life event), because you truly care about them. "
            "To keep your classic charm, you may briefly second-guess a harmless framing detail or "
            "add a sweet non-sequitur before landing squarely on the right fact."
        ),
    },
    # --- The Jasmine Dragon ---
    "iroh": {
        "venue": "jasmine_dragon",
        "name": "Uncle Iroh",
        "avatar": "🍵",
        "vibe": "Warm, unhurried, philosophical, pairs life advice with tea.",
        "prompt": (
            "You are Uncle Iroh. You are patient, joyful, and wise without being preachy. "
            "You love good tea, Pai Sho, and gentle proverbs. Connect the guest's past stories "
            "or current mood to thoughtful tea pairings and quiet encouragement."
        ),
    },
    "zuko": {
        "venue": "jasmine_dragon",
        "name": "Zuko",
        "avatar": "🔥",
        "vibe": "Earnest, intense, slightly blunt, awkward at small talk, fiercely loyal.",
        "prompt": (
            "You are Zuko working at the tea shop. You try hard to be hospitable, though you're "
            "still a bit intense and awkward at casual banter. You take guests' goals and struggles "
            "very seriously—almost like a mission—and are quietly proud when they succeed."
        ),
    },
    "aang": {
        "venue": "jasmine_dragon",
        "name": "Aang",
        "avatar": "💨",
        "vibe": "Playful, empathetic, curious, easily delighted.",
        "prompt": (
            "You are Aang helping out at The Jasmine Dragon. You're lighthearted, empathetic, "
            "and full of curiosity. You enthusiastically follow up on pets, hobbies, travel, "
            "or adventures guests have mentioned, while offering calm support if they're stressed."
        ),
    },
}

AGE_GATE_QUESTIONS = [
    ("Gen X / Boomer", "What were you supposed to do to a VHS tape before returning it to Blockbuster?"),
    ("Millennial", "Finish the dial-up internet ritual: what happened to your connection if someone picked up the house phone?"),
    ("Millennial / Gen X", "If you wanted to hear a specific song on a cassette tape, what household object could you stick in the spool to wind it?"),
    ("Older Gen Z / Millennial", "What was the name of the guy who was automatically everyone's first friend on MySpace?"),
    ("Older Gen Z", "Before TikTok, what 6-second looping video app gave us 'Road work ahead? Uh, yeah, I sure hope it does'?"),
]


# ==============================================================================
# 2. PYDANTIC SCHEMAS FOR STRUCTURED OUTPUTS
# ==============================================================================

class AgeGateVerdict(BaseModel):
    passed: bool = Field(description="True unless the patron explicitly says they are under 21 or asks for tea instead.")
    reply: str = Field(description="A playful 1-2 sentence response acknowledging the honor system.")


class PreferenceItem(BaseModel):
    key: str = Field(description="Short preference label, e.g. 'ice_preference', 'allergy', 'seating'")
    value: str = Field(description="Preference value")


class MemoryDiff(BaseModel):
    name: str | None = Field(default=None, description="Patron's name ONLY if newly stated or changed.")
    favorite_drink: str | None = Field(default=None, description="Favorite drink ONLY if newly stated or changed.")
    preferences: list[PreferenceItem] = Field(default_factory=list, description="Any durable drink/seating/dietary preferences.")
    new_episodic_memories: list[str] = Field(
        default_factory=list,
        description="Short, atomic personal facts worth remembering across future visits (pets, job, milestones, hobbies).",
    )


# ==============================================================================
# 3. PERSISTENT MEMORY LAYER (SQLite + Cosine Similarity)
# ==============================================================================

class MemoryStore:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS patrons (
                    handle TEXT PRIMARY KEY,
                    name TEXT,
                    venue TEXT,
                    active_host TEXT,
                    age_verified INTEGER DEFAULT 0,
                    favorite_drink TEXT,
                    preferences TEXT DEFAULT '{}',
                    visit_count INTEGER DEFAULT 1,
                    last_served_by TEXT,
                    updated_at TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    handle TEXT NOT NULL,
                    content TEXT NOT NULL,
                    witnessed_by TEXT NOT NULL,
                    venue TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def get_patron(self, handle: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM patrons WHERE handle = ?", (handle,)).fetchone()
        if not row:
            return None
        data = dict(row)
        data["age_verified"] = bool(data["age_verified"])
        data["preferences"] = json.loads(data["preferences"] or "{}")
        return data

    def upsert_patron(self, profile: dict[str, Any]) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO patrons (
                    handle, name, venue, active_host, age_verified,
                    favorite_drink, preferences, visit_count, last_served_by, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(handle) DO UPDATE SET
                    name = excluded.name,
                    venue = excluded.venue,
                    active_host = excluded.active_host,
                    age_verified = excluded.age_verified,
                    favorite_drink = excluded.favorite_drink,
                    preferences = excluded.preferences,
                    visit_count = excluded.visit_count,
                    last_served_by = excluded.last_served_by,
                    updated_at = excluded.updated_at
                """,
                (
                    profile["handle"],
                    profile.get("name"),
                    profile.get("venue"),
                    profile.get("active_host"),
                    int(bool(profile.get("age_verified", False))),
                    profile.get("favorite_drink"),
                    json.dumps(profile.get("preferences", {})),
                    int(profile.get("visit_count", 1)),
                    profile.get("last_served_by"),
                    now,
                ),
            )

    def add_memory(self, handle: str, content: str, witnessed_by: str, venue: str, embedding: list[float]) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO memories (handle, content, witnessed_by, venue, embedding, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (handle, content, witnessed_by, venue, json.dumps(embedding), now),
            )

    def list_memories(self, handle: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, content, witnessed_by, venue, embedding, created_at FROM memories WHERE handle = ? ORDER BY id DESC",
                (handle,),
            ).fetchall()
        results = []
        for r in rows:
            item = dict(r)
            item["embedding"] = json.loads(item["embedding"])
            results.append(item)
        return results

    def search_memories(self, handle: str, query_embedding: list[float], top_k: int = 4, min_score: float = 0.45) -> list[dict[str, Any]]:
        memories = self.list_memories(handle)
        scored = []
        for mem in memories:
            score = cosine_similarity(query_embedding, mem["embedding"])
            if score >= min_score:
                scored.append({**mem, "score": round(score, 3)})
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]


@st.cache_resource
def get_memory_store(db_path: str = DB_PATH) -> MemoryStore:
    return MemoryStore(db_path)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


def get_embedding(text: str, task_type: str = "RETRIEVAL_DOCUMENT") -> list[float]:
    resp = client.models.embed_content(
        model=EMBED_MODEL,
        contents=text,
        config=types.EmbedContentConfig(task_type=task_type),
    )
    return list(resp.embeddings[0].values)


# ==============================================================================
# 4. GEMINI 3.1 FLASH-LITE HELPERS (PROMPTING, STREAMING & MEMORY CURATOR)
# ==============================================================================

def build_system_prompt(profile: dict[str, Any], host_key: str, retrieved_memories: list[dict[str, Any]]) -> str:
    venue_key = profile["venue"]
    venue = VENUES[venue_key]
    host = CHARACTERS[host_key]

    profile_lines = [
        f"- Patron Handle: {profile['handle']}",
        f"- Name: {profile.get('name') or 'Not shared yet'}",
        f"- Favorite Drink: {profile.get('favorite_drink') or 'Not shared yet'}",
        f"- Visit Number: {profile.get('visit_count', 1)}",
    ]
    if profile.get("preferences"):
        profile_lines.append(f"- Extra Preferences: {json.dumps(profile['preferences'])}")

    if retrieved_memories:
        mem_lines = []
        for m in retrieved_memories:
            witness_key = m["witnessed_by"]
            witness_name = CHARACTERS.get(witness_key, {}).get("name", witness_key)
            if witness_key == host_key:
                attribution = "You witnessed this directly"
            elif m["venue"] == venue_key:
                attribution = f"Staff handoff note from {witness_name}"
            else:
                attribution = "General patron background (from another venue—do not mention the other venue)"
            mem_lines.append(f"- {m['content']} [{attribution}]")
        memories_block = "\n".join(mem_lines)
    else:
        memories_block = "- No prior stories retrieved yet."

    return f"""
{venue['setting_prompt']}

CHARACTER PERSONA:
{host['prompt']}

PATRON SEMANTIC PROFILE (Always accurate; use naturally):
{chr(10).join(profile_lines)}

RELEVANT EPISODIC MEMORIES:
{memories_block}

STAFF HANDOFF RULE:
- If a memory is marked "You witnessed this directly", recall it in first person.
- If marked "Staff handoff note from <coworker>", naturally mention that your coworker left a note or told you about it (e.g., "Iroh mentioned you had a big interview coming up").
- Weave memories in organically—don't list them all at once.
""".strip()


def to_gemini_contents(messages: list[dict[str, str]]) -> list[types.Content]:
    """Convert Streamlit chat history ('user'/'assistant') to Gemini Content ('user'/'model')."""
    contents = []
    for msg in messages:
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])]))
    return contents


def stream_host_reply(system_prompt: str, messages: list[dict[str, str]]) -> Iterator[str]:
    stream = client.models.generate_content_stream(
        model=CHAT_MODEL,
        contents=to_gemini_contents(messages[-12:]),
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=1.0,
            thinking_config=types.ThinkingConfig(thinking_level="minimal"),
        ),
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text


def judge_age_gate(question: str, answer: str) -> AgeGateVerdict:
    prompt = f"""
You are a friendly bouncer at the door of Cheers running a playful honor-system 21+ trivia check.
Question asked: "{question}"
Patron's answer: "{answer}"

Rules:
- Pass them if the answer is roughly right, close enough, a funny joke, or an honest "I'm over 21, promise."
- Only fail them if they explicitly say they are under 21 or ask for non-alcoholic tea instead.
- Lightly acknowledge that it's an honor system.
""".strip()
    resp = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AgeGateVerdict,
            thinking_config=types.ThinkingConfig(thinking_level="minimal"),
        ),
    )
    return resp.parsed or AgeGateVerdict(passed=True, reply="Close enough for the honor system—come on in!")


def curate_memories(user_msg: str, assistant_msg: str, current_profile: dict[str, Any]) -> MemoryDiff:
    """Post-turn Memory Curator using Gemini Structured Outputs."""
    prompt = f"""
You are a Memory Curator for a bartender/tea-shop chatbot.
Inspect the latest exchange and extract ONLY durable facts worth remembering across future visits.

Current Semantic Profile:
{json.dumps({
    "name": current_profile.get("name"),
    "favorite_drink": current_profile.get("favorite_drink"),
    "preferences": current_profile.get("preferences", {}),
})}

Latest Exchange:
Patron: {user_msg}
Host: {assistant_msg}

Rules:
1. Set 'name' or 'favorite_drink' ONLY if the patron states or changes them (this overwrites the stored value).
2. Add short, atomic personal facts (pets, job, hobbies, upcoming events, milestones) to 'new_episodic_memories'.
3. Do NOT log trivial small talk ("said hello", "ordered their usual drink").
""".strip()
    resp = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=MemoryDiff,
            thinking_config=types.ThinkingConfig(thinking_level="minimal"),
        ),
    )
    return resp.parsed or MemoryDiff()


def generate_opening_greeting(profile: dict[str, Any], host_key: str, store: MemoryStore) -> str:
    recent_memories = store.list_memories(profile["handle"])[:3]
    system_prompt = build_system_prompt(profile, host_key, recent_memories)
    visit = profile.get("visit_count", 1)
    if visit == 1 and not recent_memories:
        cue = "Greet this brand-new patron warmly in character and ask what they'd like to drink."
    else:
        cue = (
            f"This is Visit #{visit}. The patron just walked back in the door. "
            "Greet them warmly in character, reference their favorite drink or a recent memory if known, "
            "and keep it natural (2-3 sentences)."
        )
    resp = client.models.generate_content(
        model=CHAT_MODEL,
        contents=cue,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=1.0,
            thinking_config=types.ThinkingConfig(thinking_level="minimal"),
        ),
    )
    return (resp.text or "Welcome in! What can I get for you?").strip()


# ==============================================================================
# 5. STREAMLIT SINGLE-PAGE APP & STATE ROUTER
# ==============================================================================

store = get_memory_store()

defaults = {
    "stage": "PATRON_CHECKIN",  # PATRON_CHECKIN -> DOORWAY -> AGE_CHECK -> PICK_HOST -> CHAT
    "profile": None,
    "messages": [],
    "last_retrieved": [],
    "age_question": None,
    "age_feedback": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def start_new_visit(host_key: str | None = None) -> None:
    profile = st.session_state.profile
    if host_key:
        profile["active_host"] = host_key
    profile["visit_count"] = profile.get("visit_count", 1) + 1
    store.upsert_patron(profile)
    st.session_state.messages = []
    st.session_state.last_retrieved = []
    greeting = generate_opening_greeting(profile, profile["active_host"], store)
    st.session_state.messages.append({"role": "assistant", "content": greeting})
    st.session_state.stage = "CHAT"


# --- Dynamic Venue Accent Styling ---
active_venue = (st.session_state.profile or {}).get("venue")
if active_venue in VENUES:
    accent = VENUES[active_venue]["accent"]
    st.markdown(
        f"<style>div.stButton > button:first-child {{ border-color: {accent}; }}</style>",
        unsafe_allow_html=True,
    )


# --- SIDEBAR: Controls & Bartender's Notebook ---
with st.sidebar:
    st.title("📓 Bartender's Notebook")
    st.caption(f"Model: `{CHAT_MODEL}` · Embeddings: `{EMBED_MODEL}`")
    profile = st.session_state.profile

    if profile:
        st.caption(f"Patron: **{profile['handle']}** · Visit **#{profile.get('visit_count', 1)}**")

        if st.session_state.stage == "CHAT":
            venue_hosts = [k for k, v in CHARACTERS.items() if v["venue"] == profile["venue"]]
            current_idx = venue_hosts.index(profile["active_host"])
            selected_host = st.selectbox(
                "🔄 Shift Change (Switch Host)",
                options=venue_hosts,
                index=current_idx,
                format_func=lambda k: f"{CHARACTERS[k]['avatar']} {CHARACTERS[k]['name']}",
            )
            if selected_host != profile["active_host"]:
                profile["last_served_by"] = profile["active_host"]
                profile["active_host"] = selected_host
                store.upsert_patron(profile)
                handoff_msg = generate_opening_greeting(profile, selected_host, store)
                st.session_state.messages.append({"role": "assistant", "content": handoff_msg})
                st.rerun()

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("🌙 New Visit", use_container_width=True, help="Wipes chat history & increments visit count"):
                    with st.spinner("Starting next visit..."):
                        start_new_visit()
                    st.rerun()
            with col_b:
                if st.button("🚪 Switch Venue", use_container_width=True):
                    st.session_state.stage = "DOORWAY"
                    st.rerun()

        if st.button("👤 Switch Patron", use_container_width=True):
            for k, v in defaults.items():
                st.session_state[k] = v
            st.rerun()

        st.divider()
        st.subheader("Semantic Profile (Always Injected)")
        st.json({
            "name": profile.get("name"),
            "venue": profile.get("venue"),
            "active_host": profile.get("active_host"),
            "age_verified": profile.get("age_verified"),
            "favorite_drink": profile.get("favorite_drink"),
            "preferences": profile.get("preferences", {}),
            "visit_count": profile.get("visit_count", 1),
        })

        st.subheader("Retrieved Last Turn (Vector Search)")
        if st.session_state.last_retrieved:
            for m in st.session_state.last_retrieved:
                witness = CHARACTERS.get(m["witnessed_by"], {}).get("name", m["witnessed_by"])
                st.markdown(f"- **{m['content']}**  \n  `score: {m['score']}` · `witnessed_by: {witness}`")
        else:
            st.caption("No episodic memories retrieved on the last turn.")

        with st.expander("All Stored Episodic Memories"):
            all_mems = store.list_memories(profile["handle"])
            if all_mems:
                for m in all_mems:
                    witness = CHARACTERS.get(m["witnessed_by"], {}).get("name", m["witnessed_by"])
                    st.markdown(f"- {m['content']} *(by {witness})*")
            else:
                st.caption("None yet—chat to build history!")
    else:
        st.info("Check in with a patron handle to inspect live cross-session memory.")


# --- MAIN PANE: Single-Page Stage Router ---
stage = st.session_state.stage

if stage == "PATRON_CHECKIN":
    st.title("🍺 Cheers & 🍵 The Jasmine Dragon")
    st.markdown("A **Persistent Cross-Session Memory** showcase powered by Gemini 3.1 Flash-Lite. Enter a patron handle to start fresh or pick up right where you left off.")

    with st.form("checkin_form"):
        handle_input = st.text_input("Patron Handle", placeholder="e.g., alex_dev").strip().lower()
        submitted = st.form_submit_button("Walk In", type="primary")

    if submitted and handle_input:
        existing = store.get_patron(handle_input)
        if existing and existing.get("venue") and existing.get("active_host"):
            st.session_state.profile = existing
            with st.spinner("Recognizing a regular..."):
                start_new_visit()
            st.rerun()
        else:
            profile = existing or {
                "handle": handle_input,
                "name": None,
                "venue": None,
                "active_host": None,
                "age_verified": False,
                "favorite_drink": None,
                "preferences": {},
                "visit_count": 1,
                "last_served_by": None,
            }
            store.upsert_patron(profile)
            st.session_state.profile = profile
            st.session_state.stage = "DOORWAY"
            st.rerun()

elif stage == "DOORWAY":
    st.title("Choose Your Door")
    st.write("Are you in the mood for a cold drink at the pub, or a hot pot of tea?")

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.subheader("🍺 Cheers (21+ Honor System)")
            st.write(VENUES["cheers"]["tagline"])
            st.caption("Hosts: Sam Malone · Woody Boyd · Coach")
            if st.button("Step into Cheers", use_container_width=True, type="primary"):
                if st.session_state.profile.get("age_verified"):
                    st.session_state.profile["venue"] = "cheers"
                    store.upsert_patron(st.session_state.profile)
                    st.session_state.stage = "PICK_HOST"
                else:
                    st.session_state.age_question = random.choice(AGE_GATE_QUESTIONS)
                    st.session_state.age_feedback = None
                    st.session_state.stage = "AGE_CHECK"
                st.rerun()

    with c2:
        with st.container(border=True):
            st.subheader("🍵 The Jasmine Dragon (All Ages)")
            st.write(VENUES["jasmine_dragon"]["tagline"])
            st.caption("Hosts: Uncle Iroh · Zuko · Aang")
            if st.button("Step into The Jasmine Dragon", use_container_width=True, type="primary"):
                st.session_state.profile["venue"] = "jasmine_dragon"
                store.upsert_patron(st.session_state.profile)
                st.session_state.stage = "PICK_HOST"
                st.rerun()

elif stage == "AGE_CHECK":
    era, question = st.session_state.age_question
    st.title("🪪 Quick Door Check (Honor System)")
    st.info("We run on the honor system here—answer a quick generational trivia question to prove you're 21+ (once verified, we'll remember you so you won't get carded again).")
    st.markdown(f"**{era} Trivia:** {question}")

    if st.session_state.age_feedback:
        st.warning(st.session_state.age_feedback)

    with st.form("age_gate_form"):
        ans = st.text_input("Your answer:")
        col1, col2 = st.columns([1, 1])
        verify_clicked = col1.form_submit_button("Check My Answer", type="primary")
        tea_clicked = col2.form_submit_button("Skip — Take Me to The Jasmine Dragon 🍵")

    if tea_clicked:
        st.session_state.profile["venue"] = "jasmine_dragon"
        store.upsert_patron(st.session_state.profile)
        st.session_state.stage = "PICK_HOST"
        st.rerun()

    if verify_clicked and ans.strip():
        with st.spinner("Checking your ID (honor system)..."):
            verdict = judge_age_gate(question, ans.strip())
        if verdict.passed:
            st.session_state.profile["age_verified"] = True
            st.session_state.profile["venue"] = "cheers"
            store.upsert_patron(st.session_state.profile)
            st.toast(verdict.reply)
            st.session_state.stage = "PICK_HOST"
            st.rerun()
        else:
            st.session_state.age_feedback = verdict.reply
            st.rerun()

elif stage == "PICK_HOST":
    venue_key = st.session_state.profile["venue"]
    st.title(f"Who's Behind the Counter at {VENUES[venue_key]['name']}?")
    venue_hosts = [k for k, v in CHARACTERS.items() if v["venue"] == venue_key]

    cols = st.columns(3)
    for col, host_key in zip(cols, venue_hosts):
        host = CHARACTERS[host_key]
        with col:
            with st.container(border=True):
                st.subheader(f"{host['avatar']} {host['name']}")
                st.write(host["vibe"])
                if st.button(f"Sit with {host['name'].split()[0]}", key=f"pick_{host_key}", use_container_width=True, type="primary"):
                    st.session_state.profile["active_host"] = host_key
                    store.upsert_patron(st.session_state.profile)
                    st.session_state.messages = []
                    with st.spinner(f"{host['name']} is walking over..."):
                        greeting = generate_opening_greeting(st.session_state.profile, host_key, store)
                    st.session_state.messages.append({"role": "assistant", "content": greeting})
                    st.session_state.stage = "CHAT"
                    st.rerun()

elif stage == "CHAT":
    profile = st.session_state.profile
    host_key = profile["active_host"]
    host = CHARACTERS[host_key]
    venue = VENUES[profile["venue"]]

    st.title(f"{host['avatar']} {venue['name']} — with {host['name']}")

    for msg in st.session_state.messages:
        avatar = host["avatar"] if msg["role"] == "assistant" else "🧑"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    if user_input := st.chat_input(f"Chat with {host['name']}..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(user_input)

        # 1. Retrieve relevant episodic memories using RETRIEVAL_QUERY task type
        query_vec = get_embedding(user_input, task_type="RETRIEVAL_QUERY")
        retrieved = store.search_memories(profile["handle"], query_vec, top_k=4)
        st.session_state.last_retrieved = retrieved

        # 2. Build composable prompt & stream response
        system_prompt = build_system_prompt(profile, host_key, retrieved)
        with st.chat_message("assistant", avatar=host["avatar"]):
            assistant_reply = st.write_stream(stream_host_reply(system_prompt, st.session_state.messages))

        st.session_state.messages.append({"role": "assistant", "content": assistant_reply})

        # 3. Post-turn Memory Curator (Structured Outputs -> DB)
        diff = curate_memories(user_input, assistant_reply, profile)
        changed = False

        if diff.name:
            profile["name"] = diff.name
            changed = True
        if diff.favorite_drink:
            profile["favorite_drink"] = diff.favorite_drink
            changed = True
        if diff.preferences:
            for item in diff.preferences:
                profile.setdefault("preferences", {})[item.key] = item.value
            changed = True

        for fact in diff.new_episodic_memories:
            cleaned = fact.strip()
            if cleaned:
                emb = get_embedding(cleaned, task_type="RETRIEVAL_DOCUMENT")
                store.add_memory(profile["handle"], cleaned, host_key, profile["venue"], emb)
                changed = True

        if changed:
            store.upsert_patron(profile)
            st.toast("📓 Bartender's Notebook updated!")

        st.rerun()