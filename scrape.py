"""
Scrape all 64 hexagram pages from jamesdekorne.com and save as hexagrams.json.
Run once: python scrape.py
"""

import json
import re
import time
import urllib.request
from bs4 import BeautifulSoup

BASE_URL = "https://jamesdekorne.com/GBCh/hex{n}.htm"
OUT_FILE = "hexagrams.json"


def fetch(n: int) -> str:
    url = BASE_URL.format(n=n)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("iso-8859-1", errors="replace")
        except Exception as e:
            if attempt == 3:
                raise
            print(f"(retry {attempt + 1})...", end=" ", flush=True)
            time.sleep(3 * (attempt + 1))


def extract_text_block(soup_elements) -> str:
    """Convert a list of tag elements to clean plain text."""
    parts = []
    for el in soup_elements:
        text = el.get_text(" ", strip=True)
        if text and text != "\xa0":
            parts.append(text)
    return "\n".join(parts)


def parse_page(html: str, n: int) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    # Main content div is named hexNN
    content_div = soup.find("div", id=f"hex{n}")
    if not content_div:
        # Fallback: grab the second large div
        content_div = soup

    all_tags = list(content_div.find_all(["p", "blockquote"]))

    # ── Locate section boundaries ──────────────────────────────────────────────
    def section_start(heading: str) -> int:
        """Return index of the <p> tag whose text matches heading, or -1."""
        for i, tag in enumerate(all_tags):
            if tag.get_text(strip=True).upper() == heading.upper():
                return i
        return -1

    def collect_until_next_section(start_idx: int, stop_headings: list[str]) -> list:
        """Collect tags from start_idx+1 until we hit one of the stop headings."""
        result = []
        for tag in all_tags[start_idx + 1:]:
            txt = tag.get_text(strip=True).upper()
            if any(txt == h.upper() for h in stop_headings):
                break
            result.append(tag)
        return result

    SECTIONS = ["JUDGMENT", "THE IMAGE", "CONFUCIAN COMMENTARY",
                "NOTES AND PARAPHRASES", "SUGGESTIONS FOR MEDITATION"]

    judgment_idx = section_start("Judgment")
    image_idx    = section_start("The Image")
    notes_idx    = section_start("NOTES AND PARAPHRASES")

    judgment_text = extract_text_block(
        collect_until_next_section(judgment_idx, SECTIONS)
    ) if judgment_idx != -1 else ""

    image_text = extract_text_block(
        collect_until_next_section(image_idx, SECTIONS)
    ) if image_idx != -1 else ""

    notes_text = extract_text_block(
        collect_until_next_section(notes_idx, ["SUGGESTIONS FOR MEDITATION", "Line-1"])
    ) if notes_idx != -1 else ""

    # ── Extract individual lines ───────────────────────────────────────────────
    lines: dict[int, str] = {}

    for line_num in range(1, 7):
        # Lines are marked: <p class="style7"> Line-N </p>
        marker = f"Line-{line_num}"
        marker_idx = -1
        for i, tag in enumerate(all_tags):
            if tag.get_text(strip=True) == marker:
                marker_idx = i
                break

        if marker_idx == -1:
            continue

        # Collect until next Line-N marker or end
        stop = [f"Line-{j}" for j in range(line_num + 1, 8)]
        block = collect_until_next_section(marker_idx, stop + SECTIONS)
        lines[line_num] = extract_text_block(block)

    # ── Title: search all <p> tags for the "N -- Name -- N" pattern ───────────
    dekorne_name = ""
    for p in content_div.find_all("p"):
        raw = p.get_text(" ", strip=True)
        m = re.search(r"^\s*\d+\s*[-–]+\s*(.+?)\s*[-–]+\s*\d+\s*$", raw)
        if m:
            dekorne_name = m.group(1).strip()
            break

    return {
        "number":      n,
        "dekorne_name": dekorne_name,
        "judgment":    judgment_text,
        "image":       image_text,
        "notes":       notes_text,
        "lines":       {str(k): v for k, v in lines.items()},
    }


def main():
    import os
    # Load any partial results so we can resume
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, encoding="utf-8") as f:
            results = json.load(f)
        print(f"Resuming — {sum(1 for v in results.values() if v.get('lines'))} already fetched.")
    else:
        results = {}

    for n in range(1, 65):
        key = str(n)
        if results.get(key, {}).get("lines"):
            print(f"Hexagram {n}: already have it, skipping.")
            continue
        print(f"Fetching hexagram {n}...", end=" ", flush=True)
        try:
            html = fetch(n)
            data = parse_page(html, n)
            results[key] = data
            print(f"ok — '{data['dekorne_name']}'  ({len(data['lines'])} lines)")
        except Exception as e:
            print(f"ERROR: {e}")
            results[key] = {}
        # Save after each fetch so a crash doesn't lose progress
        with open(OUT_FILE, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        time.sleep(0.5)

    good = sum(1 for v in results.values() if v.get("lines"))
    print(f"\nDone: {good}/64 hexagrams saved to {OUT_FILE}")


if __name__ == "__main__":
    main()
