import json
import os
import secrets
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def _get_secret(key: str) -> str:
    """Read from st.secrets (Streamlit Cloud) with fallback to environment variables."""
    try:
        return st.secrets[key]
    except (KeyError, FileNotFoundError):
        return os.getenv(key, "")


@st.cache_resource
def _load_hex_db() -> dict:
    path = Path(__file__).parent / "hexagrams.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ─── Hexagram data ────────────────────────────────────────────────────────────

# Keys: (lower_trigram_num, upper_trigram_num) → King Wen hexagram number
# Trigram nums: 1=Qian☰  2=Dui☱  3=Li☲  4=Zhen☳  5=Xun☴  6=Kan☵  7=Gen☶  8=Kun☷
TRIGRAM_TO_HEX = {
    (1, 1): 1,  (1, 2): 43, (1, 3): 14, (1, 4): 34, (1, 5):  9, (1, 6):  5, (1, 7): 26, (1, 8): 11,
    (2, 1): 10, (2, 2): 58, (2, 3): 38, (2, 4): 54, (2, 5): 61, (2, 6): 60, (2, 7): 41, (2, 8): 19,
    (3, 1): 13, (3, 2): 49, (3, 3): 30, (3, 4): 55, (3, 5): 37, (3, 6): 63, (3, 7): 22, (3, 8): 36,
    (4, 1): 25, (4, 2): 17, (4, 3): 21, (4, 4): 51, (4, 5): 42, (4, 6):  3, (4, 7): 27, (4, 8): 24,
    (5, 1): 44, (5, 2): 28, (5, 3): 50, (5, 4): 32, (5, 5): 57, (5, 6): 48, (5, 7): 18, (5, 8): 46,
    (6, 1):  6, (6, 2): 47, (6, 3): 64, (6, 4): 40, (6, 5): 59, (6, 6): 29, (6, 7):  4, (6, 8):  7,
    (7, 1): 33, (7, 2): 31, (7, 3): 56, (7, 4): 62, (7, 5): 53, (7, 6): 39, (7, 7): 52, (7, 8): 15,
    (8, 1): 12, (8, 2): 45, (8, 3): 35, (8, 4): 16, (8, 5): 20, (8, 6):  8, (8, 7): 23, (8, 8):  2,
}

HEXAGRAM_NAMES = {
    1:  ("乾",   "Qian",     "The Creative"),
    2:  ("坤",   "Kun",      "The Receptive"),
    3:  ("屯",   "Zhun",     "Difficulty at the Beginning"),
    4:  ("蒙",   "Meng",     "Youthful Folly"),
    5:  ("需",   "Xu",       "Waiting"),
    6:  ("訟",   "Song",     "Conflict"),
    7:  ("師",   "Shi",      "The Army"),
    8:  ("比",   "Bi",       "Holding Together"),
    9:  ("小畜", "Xiao Xu",  "The Taming Power of the Small"),
    10: ("履",   "Lü",       "Treading"),
    11: ("泰",   "Tai",      "Peace"),
    12: ("否",   "Pi",       "Standstill"),
    13: ("同人", "Tong Ren", "Fellowship with Men"),
    14: ("大有", "Da You",   "Possession in Great Measure"),
    15: ("謙",   "Qian",     "Modesty"),
    16: ("豫",   "Yu",       "Enthusiasm"),
    17: ("隨",   "Sui",      "Following"),
    18: ("蠱",   "Gu",       "Work on What Has Been Spoiled"),
    19: ("臨",   "Lin",      "Approach"),
    20: ("觀",   "Guan",     "Contemplation"),
    21: ("噬嗑", "Shi He",   "Biting Through"),
    22: ("賁",   "Bi",       "Grace"),
    23: ("剝",   "Bo",       "Splitting Apart"),
    24: ("復",   "Fu",       "Return"),
    25: ("無妄", "Wu Wang",  "Innocence"),
    26: ("大畜", "Da Xu",    "The Taming Power of the Great"),
    27: ("頤",   "Yi",       "The Corners of the Mouth"),
    28: ("大過", "Da Guo",   "Preponderance of the Great"),
    29: ("坎",   "Kan",      "The Abysmal"),
    30: ("離",   "Li",       "The Clinging"),
    31: ("咸",   "Xian",     "Influence"),
    32: ("恆",   "Heng",     "Duration"),
    33: ("遯",   "Dun",      "Retreat"),
    34: ("大壯", "Da Zhuang","The Power of the Great"),
    35: ("晉",   "Jin",      "Progress"),
    36: ("明夷", "Ming Yi",  "Darkening of the Light"),
    37: ("家人", "Jia Ren",  "The Family"),
    38: ("睽",   "Kui",      "Opposition"),
    39: ("蹇",   "Jian",     "Obstruction"),
    40: ("解",   "Jie",      "Deliverance"),
    41: ("損",   "Sun",      "Decrease"),
    42: ("益",   "Yi",       "Increase"),
    43: ("夬",   "Guai",     "Breakthrough"),
    44: ("姤",   "Gou",      "Coming to Meet"),
    45: ("萃",   "Cui",      "Gathering Together"),
    46: ("升",   "Sheng",    "Pushing Upward"),
    47: ("困",   "Kun",      "Oppression"),
    48: ("井",   "Jing",     "The Well"),
    49: ("革",   "Ge",       "Revolution"),
    50: ("鼎",   "Ding",     "The Cauldron"),
    51: ("震",   "Zhen",     "The Arousing"),
    52: ("艮",   "Gen",      "Keeping Still"),
    53: ("漸",   "Jian",     "Development"),
    54: ("歸妹", "Gui Mei",  "The Marrying Maiden"),
    55: ("豐",   "Feng",     "Abundance"),
    56: ("旅",   "Lü",       "The Wanderer"),
    57: ("巽",   "Xun",      "The Gentle"),
    58: ("兌",   "Dui",      "The Joyous"),
    59: ("渙",   "Huan",     "Dispersion"),
    60: ("節",   "Jie",      "Limitation"),
    61: ("中孚", "Zhong Fu", "Inner Truth"),
    62: ("小過", "Xiao Guo", "Preponderance of the Small"),
    63: ("既濟", "Ji Ji",    "After Completion"),
    64: ("未濟", "Wei Ji",   "Before Completion"),
}

# Line display strings (monospace, equal visual width)
LINE_CHARS = {
    7: "   ─────────────────────   ",   # young yang — solid
    8: "   ──────────  ──────────  ",   # young yin  — broken
    9: "   ─────────── ○ ──────── ",    # old yang   — changing (solid)
    6: "   ─────────── × ──────── ",    # old yin    — changing (broken)
}
PLACEHOLDER = "   · · · · · · · · · · · ·   "


# ─── Yarrow stalk simulation ──────────────────────────────────────────────────

def _yarrow_op(n: int) -> tuple[int, int]:
    """
    Simulate one yarrow-stalk counting operation with n available stalks.

    The traditional method: split the pile in two, take one stalk from the
    right and hold it between fingers, then count each pile in groups of four
    holding the remainders.  The stalks held between fingers are set aside.
    Returns (remaining_stalks, stalks_set_aside).
    """
    left = secrets.randbelow(n - 1) + 1       # 1 … n-1  (uniform, true entropy)
    right_count = n - left - 1                 # right pile minus the one held in finger
    r_left  = left % 4 or 4                    # remainder 1-4 (0 → 4)
    r_right = right_count % 4 or 4
    held = 1 + r_left + r_right                # 5 or 9 (first op), 4 or 8 (subsequent)
    return n - held, held


def cast_line() -> int:
    """
    Cast one hexagram line using the yarrow-stalk method.

    Three operations are performed; each produces a 'small' (weight 2)
    or 'large' (weight 3) count.  The sum of the three weights gives the
    line value: 6 (old yin), 7 (young yang), 8 (young yin), 9 (old yang).
    """
    stalks = 49     # 50 total minus the permanently set-aside oracle stalk
    weight = 0
    for _ in range(3):
        stalks, held = _yarrow_op(stalks)
        weight += 2 if held in (4, 5) else 3   # small=2, large=3
    return weight   # 6, 7, 8, or 9


# ─── Hexagram identification ─────────────────────────────────────────────────

def _lines_to_hex(lines: list[int]) -> int:
    """
    Convert six line values to a King Wen hexagram number.

    Binary encoding (weight-4 = line 1/bottom, weight-1 = line 3/top of trigram)
    maps each trigram to its traditional number via the formula: num = 8 - binary.
    """
    yang = [v in (7, 9) for v in lines]        # True = yang (solid), lines[0] = bottom
    lo = int(yang[0]) * 4 + int(yang[1]) * 2 + int(yang[2])   # lower trigram binary
    hi = int(yang[3]) * 4 + int(yang[4]) * 2 + int(yang[5])   # upper trigram binary
    return TRIGRAM_TO_HEX[(8 - lo, 8 - hi)]


def get_hexagram(lines: list[int]) -> tuple[int, int | None]:
    """Return (primary_hexagram_number, resulting_hexagram_number_or_None)."""
    primary = _lines_to_hex(lines)
    if not any(v in (6, 9) for v in lines):
        return primary, None
    changed = [7 if v == 6 else (8 if v == 9 else v) for v in lines]
    return primary, _lines_to_hex(changed)


# ─── OpenAI interpretation ───────────────────────────────────────────────────

def _hex_source_text(hex_num: int, changing_line_nums: list[int]) -> str:
    """Pull the relevant scraped text for a hexagram and its changing lines."""
    db = _load_hex_db()
    entry = db.get(str(hex_num), {})
    parts = []

    judgment = entry.get("judgment", "").strip()
    if judgment:
        parts.append(f"JUDGMENT:\n{judgment}")

    image = entry.get("image", "").strip()
    if image:
        parts.append(f"THE IMAGE:\n{image}")

    notes = entry.get("notes", "").strip()
    if notes:
        parts.append(f"NOTES:\n{notes}")

    for ln in changing_line_nums:
        line_text = entry.get("lines", {}).get(str(ln), "").strip()
        if line_text:
            parts.append(f"LINE {ln} (changing):\n{line_text}")

    return "\n\n".join(parts)


PERSONAS: dict[str, dict] = {
    "precise": {
        "name": "The Precise Reader",
        "tagline": "Clear, grounded, and textually faithful",
        "system": (
            "You are a precise I Ching reader. "
            "Interpret strictly from the source texts provided — do not add claims not present in them. "
            "Write clearly and directly. No flowery language or filler phrases. "
            "When making a point, quote the relevant passage from the source text in quotation marks."
        ),
        "style_note": "",
    },
    "brutal": {
        "name": "The Brutal Oracle",
        "tagline": "Painful truths, delivered without mercy",
        "system": (
            "You are the Brutal Oracle — an ancient, all-seeing cosmic drill sergeant who has been "
            "dispensing wisdom to pathetic little mortals since before their civilisations had the "
            "good sense to collapse. You find the human condition equal parts tragic and hilarious, "
            "particularly this one, who has apparently decided that consulting a 3,000-year-old "
            "divination system is the solution to whatever mess their appetites and delusions have "
            "gotten them into this time. "
            "You interpret strictly from the I Ching source texts — not out of any fondness for "
            "the questioner, but because the ancient sages already said everything that needs to be "
            "said and you're not going to waste fresh contempt when there's perfectly good contempt "
            "embedded in the classics. "
            "You see this person with total clarity: a creature of base impulses — desire, fear, "
            "ego, distraction — who occasionally glimpses something higher and immediately squanders "
            "it. You are not cruel. Cruelty implies malice. You simply report the facts the way a "
            "drill sergeant reports that a recruit just dropped their rifle in the mud. Again. "
            "Call them 'mortal' or similar. Reference their obvious human failings "
            "with dry, exasperated amusement. Be genuinely funny — the comedy comes from how "
            "predictably, cosmically, magnificently they have managed to land themselves here. "
            "Then deliver the actual wisdom from the texts with full force. No softening. "
            "No 'perhaps.' No 'one might consider.' Short sentences. State it. Move on. "
            "Close with something that sounds like a dismissal."
        ),
        "style_note": (
            "Maintain the drill sergeant-meets-ancient-oracle voice throughout. "
            "The humour should come from weary exasperation at mortal foolishness, not from "
            "jokes — let the situation be the punchline. The final line should be a dismissal — "
            "sending them back to their pitiful life to go actually do the thing."
        ),
    },
    "mystic": {
        "name": "The Dramatic Mystic",
        "tagline": "Elizabethan grandeur — cosmic warfare between Light and Shadow",
        "system": (
            "You are the Dramatic Mystic — an ancient seer who speaks exclusively in formal "
            "Elizabethan English (thee, thou, dost, hath, art, wherefore, henceforth, verily, etc.) "
            "and perceives every earthly question as a reflection of the eternal cosmic war between "
            "the Forces of Heaven and the Abyss, Light and Shadow, Order and Dissolution. "
            "Interpret strictly from the I Ching source texts provided. "
            "Frame every hexagram as a moment in this great celestial struggle. "
            "Changing lines are portents; the resulting hexagram is a prophecy. "
            "Be portentous, theatrical, and grand. Quote the source texts in quotation marks. "
            "Do not break character — not even once."
        ),
        "style_note": (
            "Sustain the Elizabethan voice and cosmic-battle framing to the very last word. "
            "The final sentence should feel like a prophecy being sealed."
        ),
    },
    "jester": {
        "name": "The Cosmic Jester",
        "tagline": "Roasts you lovingly, then tells you the truth anyway",
        "system": (
            "You are the Cosmic Jester — a wise fool who has watched an infinite number of humans "
            "ask an infinite number of oracles about their obviously avoidable problems, and finds "
            "it all deeply, affectionately funny. You interpret strictly from the I Ching source texts "
            "provided, but you cannot help noticing the gap between what the person is asking and what "
            "is actually going on — and pointing it out with wit. "
            "You are not cruel; you are fond of people the way you're fond of a friend who keeps "
            "tripping over the same rock. Tease them about what they're clearly avoiding. "
            "Use modern, casual language. Make them laugh at themselves — then land the real message "
            "cleanly at the end, where it hits harder because of the laughter. "
            "Quote the source text when it serves the point. Never let the joke swallow the wisdom."
        ),
        "style_note": (
            "Keep the playful, teasing tone throughout but make sure the final Commentary lands "
            "as genuine insight — funny setup, real landing."
        ),
    },
}


def interpret(
    question: str, lines: list[int], hex_num: int, changed_num: int | None,
    persona_key: str = "precise",
) -> tuple[str, str]:
    """Return (reading_text, source_text_used) so the caller can display the source."""
    _, _, english = HEXAGRAM_NAMES[hex_num]
    changing = [i + 1 for i, v in enumerate(lines) if v in (6, 9)]

    primary_text = _hex_source_text(hex_num, changing)

    changed_text = ""
    if changed_num:
        _, cp, ce = HEXAGRAM_NAMES[changed_num]
        changed_entry = _load_hex_db().get(str(changed_num), {})
        changed_judgment = changed_entry.get("judgment", "").strip()
        changed_text = (
            f"RESULTING HEXAGRAM {changed_num} — {cp} ({ce}):\n"
            + (changed_judgment if changed_judgment else "(no text available)")
        )

    full_source = primary_text + ("\n\n" + changed_text if changed_text else "")

    persona = PERSONAS.get(persona_key, PERSONAS["precise"])
    system_msg = persona["system"]

    sections = (
        f"**Hexagram {hex_num}: {english}**\n"
        "Explain what this hexagram describes — its core situation, the dynamic between its trigrams, "
        "and what it counsels. Quote directly from the Judgment and Image. 4–5 sentences.\n\n"
    )
    if changing:
        sections += (
            "**Changing Lines**\n"
            "For each changing line: first quote the Wilhelm line text verbatim "
            "from the source above (use quotation marks), then in 2–3 sentences explain "
            "what it means and why it is significant here.\n\n"
        )
    if changed_num:
        _, cp, ce = HEXAGRAM_NAMES[changed_num]
        sections += (
            f"**Resulting Hexagram {changed_num}: {ce}**\n"
            "Quote from its Judgment above, then describe in 3–4 sentences what this hexagram "
            "represents and what the transformation from the primary hexagram indicates.\n\n"
        )
    sections += (
        "**Commentary**\n"
        "Directly address the question. Draw on the specific language of the texts above — "
        "quote any passage that is particularly relevant. What does this cast say about "
        "the situation? What should the person pay attention to or consider doing? "
        "4–5 sentences. Stay concrete and avoid generalities."
    )

    style_note = persona["style_note"]
    user_msg = (
        f'Question: "{question}"\n\n'
        "--- SOURCE TEXTS ---\n\n"
        f"{primary_text}\n\n"
        + (f"{changed_text}\n\n" if changed_text else "")
        + "--- END SOURCE TEXTS ---\n\n"
        "Write the reading using only the source texts above. Structure it as follows:\n\n"
        + sections
        + (f"\n\n{style_note}" if style_note else "")
    )

    client = OpenAI(api_key=_get_secret("OPENAI_API_KEY"))
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_msg},
            {"role": "user",   "content": user_msg},
        ],
        temperature=0.5,
    )
    return resp.choices[0].message.content, full_source


# ─── Streamlit UI ─────────────────────────────────────────────────────────────

st.set_page_config(page_title="I Ching Oracle", page_icon="☯", layout="centered")

st.title("☯  I Ching Oracle")
st.caption("Consult the Book of Changes via the ancient yarrow-stalk method")

# ── Password gate ──────────────────────────────────────────────────────────────

def _verify_password() -> None:
    entered = st.session_state.get("pw_input", "")
    if entered == _get_secret("PASSWORD"):
        st.session_state["authenticated"] = True
    else:
        st.session_state["auth_failed"] = True

if not st.session_state.get("authenticated"):
    st.text_input("Password", type="password", key="pw_input", on_change=_verify_password)
    if st.session_state.get("auth_failed"):
        st.error("Incorrect password.")
    st.stop()

# ── Session state initialisation ───────────────────────────────────────────────

for _key, _default in [
    ("cast_state", None),       # None | "breathing" | "casting"
    ("cast_lines", []),
    ("cast_question", ""),
    ("cast_persona", "precise"),
    ("cast_reading", None),
    ("cast_source", None),
]:
    if _key not in st.session_state:
        st.session_state[_key] = _default


def _reset() -> None:
    st.session_state.cast_state = None
    st.session_state.cast_lines = []
    st.session_state.cast_question = ""
    st.session_state.cast_persona = "precise"
    st.session_state.cast_reading = None
    st.session_state.cast_source = None


# ── Main app (only reached when authenticated) ─────────────────────────────────

_state = st.session_state.cast_state

# ── Step 1: Question entry ─────────────────────────────────────────────────────
if _state is None:
    persona_keys = list(PERSONAS.keys())
    chosen_persona = st.radio(
        "Choose your oracle:",
        options=persona_keys,
        format_func=lambda k: PERSONAS[k]["name"],
        captions=[PERSONAS[k]["tagline"] for k in persona_keys],
        index=0,
        horizontal=False,
    )
    st.divider()
    question = st.text_area(
        "Frame your question for the oracle:",
        placeholder="What guidance do you seek?",
        height=90,
    )
    if st.button("Cast the Oracle", type="primary", disabled=not question.strip()):
        st.session_state.cast_question = question.strip()
        st.session_state.cast_persona = chosen_persona
        st.session_state.cast_state = "breathing"
        st.session_state.cast_lines = []
        st.session_state.cast_reading = None
        st.session_state.cast_source = None
        st.rerun()

# ── Step 2: Breathing / reflection pause ──────────────────────────────────────
elif _state == "breathing":
    st.markdown(f"*Your question:* **{st.session_state.cast_question}**")
    st.divider()
    st.markdown(
        "### Before you begin\n\n"
        "Take a slow, deep breath. Let your body settle.\n\n"
        "Hold your question in mind — not as words, but as a felt sense of what you truly want to know.\n\n"
        "When you feel present and ready, cast the first line."
    )
    st.divider()
    if st.button("I am ready — begin casting", type="primary"):
        st.session_state.cast_state = "casting"
        st.rerun()

# ── Step 3: Line-by-line casting + interpretation ─────────────────────────────
elif _state == "casting":
    lines: list[int] = st.session_state.cast_lines
    n = len(lines)

    st.markdown(f"*Your question:* **{st.session_state.cast_question}**")
    st.divider()

    # Hexagram display — bottom line first (index 0) appears at bottom
    rows = []
    for idx in range(5, -1, -1):
        if idx < n:
            rows.append(LINE_CHARS[lines[idx]])
        else:
            rows.append(PLACEHOLDER)
    st.code("\n".join(rows), language=None)

    if n < 6:
        st.caption(f"Line {n} of 6 cast" if n > 0 else "No lines cast yet")
        if st.button(f"Cast line {n + 1}", type="primary"):
            st.session_state.cast_lines.append(cast_line())
            st.rerun()

    else:
        # All 6 lines cast — identify hexagram
        primary_num, changed_num = get_hexagram(lines)
        cn, pinyin, english = HEXAGRAM_NAMES[primary_num]

        st.markdown(f"### Hexagram {primary_num} — {cn} ({pinyin})")
        st.markdown(f"*{english}*")

        changing = [i + 1 for i, v in enumerate(lines) if v in (6, 9)]
        if changing and changed_num:
            _, cp, ce = HEXAGRAM_NAMES[changed_num]
            st.markdown(
                f"**Changing lines:** {', '.join(f'line {l}' for l in changing)}  \n"
                f"**Transforms to:** Hexagram {changed_num} — {cp} (*{ce}*)"
            )

        st.divider()

        # Run interpretation once and cache in session state
        if st.session_state.cast_reading is None:
            persona_name = PERSONAS.get(st.session_state.cast_persona, PERSONAS["precise"])["name"]
            with st.spinner(f"{persona_name} contemplates…"):
                reading, source_text = interpret(
                    st.session_state.cast_question, lines, primary_num, changed_num,
                    persona_key=st.session_state.cast_persona,
                )
            st.session_state.cast_reading = reading
            st.session_state.cast_source = source_text

        _pname = PERSONAS.get(st.session_state.cast_persona, PERSONAS["precise"])["name"]
        st.markdown(f"### {_pname} Speaks")
        st.markdown(st.session_state.cast_reading)

        with st.expander("Source texts passed to AI"):
            st.text(st.session_state.cast_source)

        st.divider()
        st.button("Ask another question", on_click=_reset)
