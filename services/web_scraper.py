"""
Fetches a fresh affirmation from the web.

Primary source  : ZenQuotes public API  (https://zenquotes.io/api/random)
Fallback source : affirmationslib.com  (HTML scrape)
"""

import httpx
import random
from bs4 import BeautifulSoup


# A handful of well-known affirmation pages to rotate through
_AFFIRMATION_PAGES = [
    "https://www.affirmationslib.com/",
    "https://www.developgoodhabits.com/morning-affirmations/",
]

_ZENQUOTES_URL = "https://zenquotes.io/api/random"


async def fetch_affirmation_from_web() -> str:
    """
    Returns a single affirmation string fetched from the web.
    Tries ZenQuotes first; falls back to HTML scraping.
    """
    # ── 1. Try ZenQuotes API ──────────────────────────────────────────────────
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(_ZENQUOTES_URL)
            resp.raise_for_status()
            data = resp.json()
            if data and isinstance(data, list):
                quote: str = data[0].get("q", "").strip()
                author: str = data[0].get("a", "").strip()
                if quote:
                    return f"{quote}" + (f" — {author}" if author else "")
    except Exception:
        pass  # fall through to scraping

    # ── 2. Try HTML scraping ──────────────────────────────────────────────────
    url = random.choice(_AFFIRMATION_PAGES)
    try:
        async with httpx.AsyncClient(
            timeout=12,
            headers={"User-Agent": "Mozilla/5.0 (compatible; WellnessBot/1.0)"},
            follow_redirects=True,
        ) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            # Look for blockquotes or paragraphs that look like affirmations
            candidates = []
            for tag in soup.find_all(["blockquote", "p", "li"]):
                text = tag.get_text(strip=True)
                if 30 < len(text) < 250 and not text.startswith(("©", "Cookie", "Privacy")):
                    candidates.append(text)

            if candidates:
                return random.choice(candidates[:20])
    except Exception:
        pass

    # ── 3. Hard-coded fallback ────────────────────────────────────────────────
    fallbacks = [
        "I am enough, I have enough, I do enough.",
        "I choose to be confident and strong.",
        "Every day I grow stronger and more resilient.",
        "I am worthy of love, joy, and happiness.",
        "My potential is limitless and my future is bright.",
    ]
    return random.choice(fallbacks)
