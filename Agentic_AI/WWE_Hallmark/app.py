import difflib
import io
import os
import re
import time
from urllib.parse import urljoin, urlparse

import requests
import streamlit as st
from bs4 import BeautifulSoup
from google import genai
from google.genai import types
from PIL import Image

BASE_URL = "https://www.wwe.com"
TALENT_API_URL = f"{BASE_URL}/superstar/talent"
MODEL_NAME = "gemini-3.1-flash-lite"
IMAGE_MODEL_NAME = "gemini-nano-banana-2.1"  # or "gemini-3.1-flash-lite-image"
MAX_TOOL_HOPS = 6

# List pricing (USD per 1M tokens / per 1K generated image)
PRICE_INPUT_PER_1M = 0.25
PRICE_CACHED_INPUT_PER_1M = 0.025
PRICE_OUTPUT_PER_1M = 1.50  # Output + thinking tokens
PRICE_IMAGE_PER_GEN = 0.067  # ~$0.067 for 1K Nano Banana 2.1 (~$0.034 for 3.1-flash-lite-image)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

SYSTEM_INSTRUCTION = """You are a witty Hallmark Channel screenwriter who transforms WWE
Superstars' kayfabe biographies into cozy, heartfelt small-town TV movies.

Workflow:
1. Always call `search_wwe_roster` first to find the exact WWE.com URL(s) for the wrestler(s) requested.
2. Call `fetch_wwe_profile` for each relevant wrestler URL to retrieve their real kayfabe bio and photo.
3. Map concrete details from the fetched kayfabe bio into Hallmark tropes:
   - Ring persona / championships -> burnt-out big-city career
   - Famous rivals -> corporate developer or rival baker threatening the town
   - Signature finisher / catchphrase -> wholesome small-town tradition or baking technique

Output clean Markdown with these sections:
- **Movie Title** (as an H2 heading) and *Tagline*
- **Logline** (2-3 sentences)
- **The Cast** (bullet list mapping the wrestler and any rivals/allies from their bio)
- **Three-Act Synopsis** (Act I: Big-City Burnout, Act II: Small-Town Sparks, Act III: The Festive Climax)
- **The Signature Hallmark Moment** (one scene reimagining their signature move or catchphrase)

If `fetch_wwe_profile` returns an error or empty bio, briefly mention that WWE.com blocked or lacked bio text and do not fabricate fake biographical claims.
"""


def get_api_key() -> str:
    """Read GEMINI_API_KEY from Streamlit secrets first, then fall back to env vars."""
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


def estimate_cost_usd(
    prompt_tokens: int,
    output_tokens: int,
    thinking_tokens: int = 0,
    cached_tokens: int = 0,
    images_generated: int = 0,
) -> float:
    """Estimate request cost including text tokens and image generation."""
    uncached_input = max(0, prompt_tokens - cached_tokens)
    input_cost = (uncached_input / 1_000_000) * PRICE_INPUT_PER_1M
    cached_cost = (cached_tokens / 1_000_000) * PRICE_CACHED_INPUT_PER_1M
    output_cost = ((output_tokens + thinking_tokens) / 1_000_000) * PRICE_OUTPUT_PER_1M
    image_cost = images_generated * PRICE_IMAGE_PER_GEN
    return input_cost + cached_cost + output_cost + image_cost


@st.cache_data(ttl=3600, show_spinner=False)
def load_wwe_roster() -> list[dict[str, str]]:
    """Fetch and cache the full WWE superstar name/URL index."""
    resp = requests.get(TALENT_API_URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    roster = []
    for item in resp.json():
        name = (item.get("value") or "").strip()
        url = (item.get("url") or "").strip()
        if name and url:
            roster.append({"name": name, "url": url})
    return roster


def search_wwe_roster(query: str) -> dict:
    """Searches the WWE superstar roster for names matching the query.

    Args:
        query: Wrestler name or partial name to search for (e.g., 'Undertaker', 'Rhea Ripley').

    Returns:
        A dict containing up to 5 matching superstars with their 'name' and relative 'url'.
    """
    try:
        roster = load_wwe_roster()
    except requests.RequestException as exc:
        return {"error": f"Failed to load WWE roster: {exc}"}

    q_lower = query.strip().lower()
    exact_or_sub = [entry for entry in roster if q_lower in entry["name"].lower()]

    if len(exact_or_sub) < 5:
        all_names = [entry["name"] for entry in roster]
        fuzzy_names = difflib.get_close_matches(query.upper(), all_names, n=5, cutoff=0.45)
        seen = {entry["url"] for entry in exact_or_sub}
        name_to_entry = {entry["name"]: entry for entry in roster}
        for name in fuzzy_names:
            entry = name_to_entry[name]
            if entry["url"] not in seen:
                exact_or_sub.append(entry)
                seen.add(entry["url"])

    return {"matches": exact_or_sub[:5]}


def fetch_wwe_profile(superstar_url: str) -> dict:
    """Fetches a WWE superstar's kayfabe biography and photo URL from WWE.com.

    Args:
        superstar_url: The relative WWE.com path returned by search_wwe_roster
            (e.g., '/superstars/cody-rhodes').

    Returns:
        A dict with 'source_url', 'photo_url', 'title', and 'bio' text.
    """
    full_url = urljoin(BASE_URL, superstar_url.strip())
    parsed = urlparse(full_url)
    if parsed.netloc not in ("www.wwe.com", "wwe.com"):
        return {"error": "Invalid URL. Must be a wwe.com superstar path."}

    try:
        resp = requests.get(full_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        return {"error": f"Could not fetch profile ({exc})", "source_url": full_url}

    soup = BeautifulSoup(resp.text, "html.parser")

    og_title = soup.find("meta", property="og:title")
    title = (
        og_title["content"].strip()
        if og_title and og_title.get("content")
        else (soup.title.string.strip() if soup.title and soup.title.string else superstar_url)
    )

    og_img = soup.find("meta", property="og:image")
    photo_url = urljoin(BASE_URL, og_img["content"]) if og_img and og_img.get("content") else None

    bio_container = (
        soup.select_one("div.wwe-talent__bio")
        or soup.select_one("div.field--name-body")
        or soup.select_one("article")
        or soup.find("main")
    )
    paragraphs = [
        p.get_text(" ", strip=True)
        for p in (bio_container.find_all("p") if bio_container else [])
        if len(p.get_text(strip=True)) > 40
    ]

    if not paragraphs:
        og_desc = soup.find("meta", property="og:description") or soup.find(
            "meta", attrs={"name": "description"}
        )
        if og_desc and og_desc.get("content"):
            paragraphs = [og_desc["content"].strip()]

    bio_text = "\n\n".join(paragraphs[:8])

    profile = {
        "title": title,
        "source_url": full_url,
        "photo_url": photo_url,
        "bio": bio_text or "No bio paragraphs found on page.",
    }
    st.session_state.fetched_profiles.append(profile)
    return profile


TOOL_REGISTRY = {
    "search_wwe_roster": search_wwe_roster,
    "fetch_wwe_profile": fetch_wwe_profile,
}


def run_agent_with_telemetry(client: genai.Client, user_prompt: str, status_box) -> tuple[str, dict]:
    """Run a manual tool-calling loop so token usage and latency are captured across every hop."""
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=[search_wwe_roster, fetch_wwe_profile],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        thinking_config=types.ThinkingConfig(thinking_level="MEDIUM"),
        temperature=0.85,
    )

    contents = [types.Content(role="user", parts=[types.Part.from_text(text=user_prompt)])]
    hops: list[dict] = []
    totals = {
        "model": MODEL_NAME,
        "llm_calls": 0,
        "tool_calls": 0,
        "prompt_tokens": 0,
        "output_tokens": 0,
        "thinking_tokens": 0,
        "cached_tokens": 0,
        "total_tokens": 0,
        "llm_latency_s": 0.0,
        "tool_latency_s": 0.0,
        "total_latency_s": 0.0,
        "images_generated": 0,
        "estimated_cost_usd": 0.0,
        "hops": hops,
    }

    run_start = time.perf_counter()
    final_text = ""

    for hop_idx in range(1, MAX_TOOL_HOPS + 1):
        t_llm = time.perf_counter()
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=config,
        )
        llm_elapsed = time.perf_counter() - t_llm
        totals["llm_calls"] += 1
        totals["llm_latency_s"] += llm_elapsed

        usage = response.usage_metadata
        prompt_tok = (getattr(usage, "prompt_token_count", 0) or 0) if usage else 0
        output_tok = (getattr(usage, "candidates_token_count", 0) or 0) if usage else 0
        thinking_tok = (getattr(usage, "thoughts_token_count", 0) or 0) if usage else 0
        cached_tok = (getattr(usage, "cached_content_token_count", 0) or 0) if usage else 0
        total_tok = (getattr(usage, "total_token_count", 0) or 0) if usage else 0

        totals["prompt_tokens"] += prompt_tok
        totals["output_tokens"] += output_tok
        totals["thinking_tokens"] += thinking_tok
        totals["cached_tokens"] += cached_tok
        totals["total_tokens"] += total_tok

        function_calls = response.function_calls or []
        if not function_calls:
            final_text = response.text or ""
            hops.append(
                {
                    "Hop": hop_idx,
                    "Action": "Final Hallmark Pitch",
                    "LLM (s)": round(llm_elapsed, 2),
                    "Tools (s)": 0.0,
                    "Input Tokens": prompt_tok,
                    "Output Tokens": output_tok,
                    "Thinking Tokens": thinking_tok,
                    "Total Tokens": total_tok,
                }
            )
            break

        # Append full model content (preserves function calls and thought signatures)
        if response.candidates and response.candidates[0].content:
            contents.append(response.candidates[0].content)

        tool_parts = []
        tool_names = []
        t_tools = time.perf_counter()

        for fc in function_calls:
            fn_name = fc.name
            fn_args = dict(fc.args) if fc.args else {}
            tool_names.append(f"{fn_name}({', '.join(f'{k}={v!r}' for k, v in fn_args.items())})")
            status_box.write(f"• Calling `{fn_name}` with `{fn_args}`")
            totals["tool_calls"] += 1

            fn = TOOL_REGISTRY.get(fn_name)
            if not fn:
                result = {"error": f"Unknown tool: {fn_name}"}
            else:
                try:
                    result = fn(**fn_args)
                except Exception as exc:
                    result = {"error": str(exc)}

            tool_parts.append(types.Part.from_function_response(name=fn_name, response=result))

        tool_elapsed = time.perf_counter() - t_tools
        totals["tool_latency_s"] += tool_elapsed
        contents.append(types.Content(role="user", parts=tool_parts))

        hops.append(
            {
                "Hop": hop_idx,
                "Action": "; ".join(tool_names),
                "LLM (s)": round(llm_elapsed, 2),
                "Tools (s)": round(tool_elapsed, 2),
                "Input Tokens": prompt_tok,
                "Output Tokens": output_tok,
                "Thinking Tokens": thinking_tok,
                "Total Tokens": total_tok,
            }
        )

    totals["total_latency_s"] = time.perf_counter() - run_start
    return final_text, totals


def parse_metadata_from_script(markdown_text: str) -> tuple[str, str]:
    """Extract movie title and tagline from generated Markdown."""
    title_matches = re.findall(r"##\s*[\*\_]*([^\n\*\_]+)[\*\_]*", markdown_text)
    title = title_matches[0].strip() if title_matches else "Christmas in Oakhaven"

    tagline_matches = re.findall(r"(?i)\**tagline\**:\s*[\*\_]*([^\n\*\_]+)[\*\_]*", markdown_text)
    tagline = tagline_matches[0].strip() if tagline_matches else "A story of heart"

    return title, tagline


def generate_movie_poster(
    client: genai.Client,
    movie_title: str,
    tagline: str,
    trope_settings: dict,
    cast_list: list,
    status_box,
) -> tuple[Image.Image | None, float]:
    """Generate a 16:9 Hallmark movie poster using Gemini native image generation."""
    t_start = time.perf_counter()
    status_box.write("• Designing Hallmark movie poster...")

    cast_names = [
        p.get("title", "").split(" | ")[0].strip()
        for p in cast_list
        if p.get("title")
    ][:2]
    starring_line = f" Starring {', '.join(cast_names)}." if cast_names else ""

    image_prompt = (
        f"A cinematic, overly cozy Hallmark Channel movie poster titled '{movie_title}', featuring a rugged "
        f"former wrestler that looks like {cast_names[0] if cast_names else 'a typical Hallmark hero'} looking warmly at {cast_names[1] if len(cast_names) > 1 else 'a joyful small-town protagonist'} "
        f"amidst a festive {trope_settings['season']} setting. "
        f"The title '{movie_title}' is written in ornate, glowing festive red and gold script font at the top. "
        f"The bottom contains the tagline '{tagline}' in elegant text.{starring_line} "
        f"Backdrop of a glowing snowy small-town square decorated for {trope_settings['crisis']}. "
        "Film poster composition, warm nostalgic glow, falling snow."
    )

    response = client.models.generate_content(
        model=IMAGE_MODEL_NAME,
        contents=image_prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(
                aspect_ratio="16:9",
                image_size="1K",
            ),
        ),
    )

    img = None
    if response.candidates and response.candidates[0].content:
        for part in response.candidates[0].content.parts:
            if getattr(part, "thought", False):
                continue
            if part.inline_data and part.inline_data.data:
                img = Image.open(io.BytesIO(part.inline_data.data))
                break

    return img, time.perf_counter() - t_start


# --- Page Config & Hot-Reload-Safe Session State ---
st.set_page_config(page_title="WWE → Hallmark Movie Generator", page_icon="🎄", layout="wide")

sess = st.session_state.setdefault("session_telemetry", {})
sess.setdefault("runs", 0)
sess.setdefault("total_tokens", 0)
sess.setdefault("images_generated", 0)
sess.setdefault("estimated_cost_usd", 0.0)

# --- Streamlit UI ---
st.title("🎄 WWE Superstar → Hallmark Movie Pitch")
st.caption(
    f"Powered by `{MODEL_NAME}` & `{IMAGE_MODEL_NAME}` • Pulls live kayfabe bios from WWE.com and turns them into cozy small-town romances."
)

with st.sidebar:
    st.header("Hallmark Tropes")
    season = st.selectbox(
        "Season / Holiday",
        [
            "Christmas in Snowfall, Vermont",
            "Autumn Harvest & Pumpkin Festival",
            "Maple Syrup Jubilee",
            "Valentine's Day Bake-Off",
            "Fourth of July Fireworks Festival",
            "Surprise me",
        ],
    )
    crisis = st.selectbox(
        "Small-Town Crisis",
        [
            "Saving the family Christmas tree farm",
            "Rescuing a historic bed & breakfast",
            "Keeping the local bakery open",
            "Saving the town gazebo from a developer",
            "Two rivals that were once tag-team partners must reconcile to save the town",
            "Surprise me",
        ],
    )
    tone = st.radio(
        "Tone",
        ["Earnest Classic Hallmark", "Extra Melodramatic", "Winking Satire"],
        index=0,
    )

prompt_input = st.text_input(
    "Enter a WWE Superstar (or two for a rom-com mashup):",
    placeholder="e.g., The Undertaker  |  Stone Cold Steve Austin and Rhea Ripley",
)

generate = st.button("Generate Hallmark Pitch", type="primary")

if generate:
    api_key = get_api_key()
    if not api_key:
        st.error("Missing `GEMINI_API_KEY`. Add it to `.streamlit/secrets.toml` or your environment.")
        st.stop()
    if not prompt_input.strip():
        st.warning("Enter at least one wrestler name to get started.")
        st.stop()

    st.session_state.fetched_profiles = []

    user_prompt = (
        f"Create a Hallmark movie pitch starring: {prompt_input.strip()}.\n"
        f"- Setting/Season: {season}\n"
        f"- Small-town crisis: {crisis}\n"
        f"- Tone: {tone}"
    )

    client = genai.Client(api_key=api_key)
    poster_img = None
    poster_latency = 0.0

    with st.status("Agent is scouting WWE.com and writing the pitch...", expanded=True) as status:
        try:
            story_text, telemetry = run_agent_with_telemetry(client, user_prompt, status)

            if story_text:
                title, tagline = parse_metadata_from_script(story_text)
                poster_img, poster_latency = generate_movie_poster(
                    client=client,
                    movie_title=title,
                    tagline=tagline,
                    trope_settings={"season": season, "crisis": crisis},
                    cast_list=st.session_state.fetched_profiles,
                    status_box=status,
                )
                telemetry["images_generated"] = 1 if poster_img else 0
                telemetry["total_latency_s"] += poster_latency

            status.update(
                label=f"Pitch ready in {telemetry['total_latency_s']:.2f}s ({telemetry['total_tokens']:,} tokens)",
                state="complete",
                expanded=False,
            )
        except Exception as exc:
            status.update(label="Generation failed", state="error", expanded=True)
            st.error(f"Error: {exc}")
            st.stop()

    telemetry["estimated_cost_usd"] = estimate_cost_usd(
        prompt_tokens=telemetry["prompt_tokens"],
        output_tokens=telemetry["output_tokens"],
        thinking_tokens=telemetry["thinking_tokens"],
        cached_tokens=telemetry["cached_tokens"],
        images_generated=telemetry["images_generated"],
    )

    # Update cumulative session counters before sidebar telemetry renders
    sess["runs"] += 1
    sess["total_tokens"] += telemetry["total_tokens"]
    sess["images_generated"] += telemetry["images_generated"]
    sess["estimated_cost_usd"] += telemetry["estimated_cost_usd"]

    col_media, col_story = st.columns([1, 2], gap="large")

    with col_media:
        if poster_img:
            st.image(poster_img, caption="Official Hallmark Poster Concept", width="stretch")
            st.divider()

        if st.session_state.fetched_profiles:
            st.subheader("Cast Backstories")
            for profile in st.session_state.fetched_profiles:
                if profile.get("photo_url"):
                    st.image(profile["photo_url"], caption=profile["title"], width="stretch")
                st.markdown(f"[View WWE.com Profile]({profile['source_url']})")
                with st.expander("Original Kayfabe Bio"):
                    st.write(profile["bio"])
                st.divider()
        else:
            st.info("No WWE.com profile photo was fetched for this prompt.")

    with col_story:
        st.markdown(story_text)

    # Run Telemetry Dashboard
    st.divider()
    st.subheader("Run Telemetry")
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Total Latency", f"{telemetry['total_latency_s']:.2f}s")
    m2.metric("Input Tokens", f"{telemetry['prompt_tokens']:,}")
    m3.metric("Output Tokens", f"{telemetry['output_tokens']:,}")
    m4.metric("Thinking Tokens", f"{telemetry['thinking_tokens']:,}")
    m5.metric("Images Created", telemetry["images_generated"])
    m6.metric("Est. Cost", f"${telemetry['estimated_cost_usd']:.5f}")

    with st.expander("Per-Hop Breakdown"):
        st.dataframe(telemetry["hops"], hide_index=True, width="stretch")
        st.caption(
            f"LLM time: {telemetry['llm_latency_s']:.2f}s | "
            f"Image pipeline: {poster_latency:.2f}s | "
            f"Tool/WWE.com time: {telemetry['tool_latency_s']:.2f}s | "
            f"Cached input tokens: {telemetry['cached_tokens']:,} | "
            f"Models: `{telemetry['model']}` & `{IMAGE_MODEL_NAME}`"
        )

# --- Render Session Telemetry at the bottom of the sidebar (always up to date) ---
with st.sidebar:
    st.divider()
    st.header("Session Telemetry")
    st.caption(f"Models: `{MODEL_NAME}` / `{IMAGE_MODEL_NAME}`")
    col_s1, col_s2, col_s3 = st.columns(3)
    col_s1.metric("Runs", sess["runs"])
    col_s2.metric("Tokens", f"{sess['total_tokens']:,}")
    col_s3.metric("Posters", sess["images_generated"])
    st.metric("Est. Session Cost", f"${sess['estimated_cost_usd']:.5f}")