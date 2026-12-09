#!/usr/bin/env python3
"""Fetch all main-namespace articles from undertale.wiki (CC BY-SA 4.0) via MediaWiki API.

Produces `wiki_data/undertale_wiki.jsonl.gz` covering all enemies, bosses, rooms,
items, routes, minor/major endings, and console exclusives (Nintendo Switch Mad Mew Mew,
PS4/Vita Dog Shrine, Xbox Dog Casino, borders, version differences, etc.).

Attribution: Content sourced from https://undertale.wiki/ under Creative Commons
Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).
"""

from __future__ import annotations

import argparse
import gzip
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

API_URL = "https://undertale.wiki/api.php"
UA = "BenchTaleDatasetBuilder/1.0 (https://github.com/cmdr-chara/BenchTale)"


def api_get(params: dict[str, str]) -> dict:
    params = dict(params)
    params["format"] = "json"
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def list_all_articles() -> list[tuple[int, str]]:
    pages: list[tuple[int, str]] = []
    apcontinue: str | None = None
    while True:
        params = {
            "action": "query",
            "list": "allpages",
            "apnamespace": "0",
            "apfilterredir": "nonredirects",
            "aplimit": "500",
        }
        if apcontinue:
            params["apcontinue"] = apcontinue
        data = api_get(params)
        for p in data.get("query", {}).get("allpages", []):
            pages.append((int(p["pageid"]), str(p["title"])))
        apcontinue = data.get("continue", {}).get("apcontinue")
        if not apcontinue:
            break
    return pages


def strip_balanced(text: str, open_tok: str, close_tok: str) -> str:
    out: list[str] = []
    i = 0
    depth = 0
    n = len(text)
    olen, clen = len(open_tok), len(close_tok)
    while i < n:
        if text[i : i + olen] == open_tok:
            depth += 1
            i += olen
        elif text[i : i + clen] == close_tok and depth > 0:
            depth -= 1
            i += clen
        else:
            if depth == 0:
                out.append(text[i])
            i += 1
    return "".join(out)


def clean_wikitext(raw: str) -> str:
    s = raw
    # Remove HTML comments, <ref>...</ref>, <gallery>...</gallery>, <style>...</style>
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<ref\b[^>]*/>", "", s, flags=re.I)
    s = re.sub(r"<ref\b[^>]*>.*?</ref>", "", s, flags=re.I | re.S)
    s = re.sub(r"<gallery\b[^>]*>.*?</gallery>", "", s, flags=re.I | re.S)
    s = re.sub(r"<style\b[^>]*>.*?</style>", "", s, flags=re.I | re.S)
    # Remove templates {{...}} and wiki tables {|...|}
    s = strip_balanced(s, "{{", "}}")
    s = strip_balanced(s, "{|", "|}")
    # Remove File:/Image:/Category: links
    s = re.sub(r"\[\[(?:File|Image|Category):[^\]]*(?:\[\[[^\]]*\]\][^\]]*)*\]\]", "", s, flags=re.I)
    # Replace [[Target|Label]] -> Label and [[Target]] -> Target
    s = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    # External links [url label] -> label
    s = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\]", "", s)
    # Bold/italic wiki markup and HTML tags
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    # Normalize headings == Heading == -> ## Heading
    s = re.sub(r"^={4}\s*(.+?)\s*={4}$", r"#### \1", s, flags=re.M)
    s = re.sub(r"^={3}\s*(.+?)\s*={3}$", r"### \1", s, flags=re.M)
    s = re.sub(r"^={2}\s*(.+?)\s*={2}$", r"## \1", s, flags=re.M)
    # Drop trailing References / Gallery / Navbox empty sections
    s = re.sub(r"\n##\s*(?:References|Gallery|External links)\b.*", "", s, flags=re.I | re.S)
    # Collapse excessive blank lines
    lines = [ln.rstrip() for ln in s.splitlines()]
    cleaned: list[str] = []
    blank = 0
    for ln in lines:
        if not ln.strip():
            blank += 1
            if blank <= 1:
                cleaned.append("")
        else:
            blank = 0
            cleaned.append(ln)
    return "\n".join(cleaned).strip()


def fetch_revisions_batch(pageids: list[int]) -> list[dict]:
    params = {
        "action": "query",
        "prop": "revisions|categories|info",
        "rvprop": "content",
        "rvslots": "main",
        "inprop": "url",
        "cllimit": "max",
        "pageids": "|".join(str(pid) for pid in pageids),
    }
    data = api_get(params)
    out: list[dict] = []
    for pid_str, page in data.get("query", {}).get("pages", {}).items():
        revs = page.get("revisions") or []
        if not revs:
            continue
        raw = revs[0].get("slots", {}).get("main", {}).get("*") or ""
        if raw.lstrip().upper().startswith("#REDIRECT"):
            continue
        text = clean_wikitext(raw)
        if len(text) < 40:
            continue
        cats = [
            c["title"].removeprefix("Category:")
            for c in page.get("categories", [])
            if not c["title"].startswith("Category:Pages ")
        ]
        out.append({
            "pageid": int(pid_str),
            "title": page.get("title", ""),
            "url": page.get("fullurl", ""),
            "categories": cats,
            "license": "CC BY-SA 4.0",
            "source": "undertale.wiki",
            "text": text,
        })
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Download undertale.wiki articles to JSONL.gz")
    parser.add_argument("--out", type=Path, default=Path("wiki_data/undertale_wiki.jsonl.gz"))
    parser.add_argument("--batch-size", type=int, default=50)
    args = parser.parse_args()

    pages = list_all_articles()
    print(f"Found {len(pages)} non-redirect main-namespace articles on undertale.wiki")

    articles: list[dict] = []
    for i in range(0, len(pages), args.batch_size):
        batch = [pid for pid, _ in pages[i : i + args.batch_size]]
        articles.extend(fetch_revisions_batch(batch))
        time.sleep(0.15)

    articles.sort(key=lambda r: r["title"].lower())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(args.out, "wt", encoding="utf-8") as gz:
        for art in articles:
            gz.write(json.dumps(art, ensure_ascii=False) + "\n")

    total_chars = sum(len(a["text"]) for a in articles)
    print(
        f"Wrote {len(articles)} articles ({total_chars:,} chars, "
        f"{args.out.stat().st_size / 1024:.1f} KiB gz) to {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
