#!/usr/bin/env python3
"""RSS-Feeds de/feed.xml und en/feed.xml aus den Beitraegen der News-Seite erzeugen.

Quelle sind die Karten (<article class="post-card ...">) in de/blog.html und en/blog.html,
in derselben Reihenfolge wie dort (neueste zuerst). Uebernommen werden Titel, Link, Datum,
Kategorie, Kurztext und Vorschaubild der neuesten Beitraege.

Aufruf im Repo-Hauptordner:  python3 .claude/tools/feed.py
Nur pruefen:                 python3 .claude/tools/feed.py --check
"""
import html
import re
import sys
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = "https://www.egroupware.org"
ANZAHL = 30
TZ = ZoneInfo("Europe/Berlin")
ROOT = Path(__file__).resolve().parents[2]

SPRACHEN = {
    "de": {
        "title": "EGroupware – News",
        "description": "Neues aus Entwicklung, Veranstaltungen und Presse: Releases, "
                       "Anwenderberichte und Webinare rund um EGroupware.",
        "language": "de",
    },
    "en": {
        "title": "EGroupware – News",
        "description": "News from development, events and the press: releases, "
                       "customer stories and webinars around EGroupware.",
        "language": "en",
    },
}

ARTICLE = re.compile(r'<article class="post-card[^"]*"[^>]*>(.*?)</article>', re.S)


def text(s):
    """HTML-Schnipsel in reinen Text wandeln (Tags weg, Entities aufloesen, Trennhilfen weg)."""
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("­", "").replace("⁠", "")
    return re.sub(r"\s+", " ", s).strip()


def esc(s):
    return html.escape(s, quote=True)


def absolut(lang, href):
    if href.startswith("http"):
        return href
    href = href.lstrip("./")
    while href.startswith("../"):
        href = href[3:]
    return f"{BASE}/{lang}/{href}"


def bild_url(lang, src):
    src = src.split("?")[0]
    if src.startswith("http"):
        return src
    return BASE + "/" + re.sub(r"^(\.\./)+", "", src)


def beitraege(lang):
    seite = (ROOT / lang / "blog.html").read_text(encoding="utf-8")
    for block in ARTICLE.findall(seite):
        link = re.search(r'<h2><a href="([^"]+)">(.*?)</a></h2>', block, re.S)
        datum = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})"', block)
        if not (link and datum):
            continue
        kurz = re.search(r"<p>(.*?)</p>", block, re.S)
        kat = re.search(r'<span class="post-card__cat">(.*?)</span>', block, re.S)
        img = re.search(r'<img class="post-card__img" src="([^"]+)"', block)
        tag = datetime.strptime(datum.group(1), "%Y-%m-%d").replace(hour=9, tzinfo=TZ)
        yield {
            "title": text(link.group(2)),
            "link": absolut(lang, link.group(1)),
            "date": format_datetime(tag),
            "description": text(kurz.group(1)) if kurz else "",
            "category": text(kat.group(1)) if kat else "",
            "image": bild_url(lang, img.group(1)) if img else "",
        }


def feed(lang):
    k = SPRACHEN[lang]
    items = list(beitraege(lang))[:ANZAHL]
    if not items:
        raise SystemExit(f"{lang}/blog.html: keine Beitraege gefunden")
    zeilen = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
        'xmlns:media="http://search.yahoo.com/mrss/">',
        "  <channel>",
        f"    <title>{esc(k['title'])}</title>",
        f"    <link>{BASE}/{lang}/blog</link>",
        f'    <atom:link href="{BASE}/{lang}/feed.xml" rel="self" type="application/rss+xml"/>',
        f"    <description>{esc(k['description'])}</description>",
        f"    <language>{k['language']}</language>",
        f"    <lastBuildDate>{items[0]['date']}</lastBuildDate>",
        "    <image>",
        f"      <url>{BASE}/assets/img/og-egroupware{'-en' if lang == 'en' else ''}.jpg</url>",
        f"      <title>{esc(k['title'])}</title>",
        f"      <link>{BASE}/{lang}/blog</link>",
        "    </image>",
    ]
    for it in items:
        zeilen += [
            "    <item>",
            f"      <title>{esc(it['title'])}</title>",
            f"      <link>{esc(it['link'])}</link>",
            f'      <guid isPermaLink="true">{esc(it["link"])}</guid>',
            f"      <pubDate>{it['date']}</pubDate>",
        ]
        if it["category"]:
            zeilen.append(f"      <category>{esc(it['category'])}</category>")
        zeilen.append(f"      <description>{esc(it['description'])}</description>")
        if it["image"]:
            zeilen.append(f'      <media:content url="{esc(it["image"])}" medium="image"/>')
        zeilen.append("    </item>")
    zeilen += ["  </channel>", "</rss>", ""]
    return "\n".join(zeilen)


def main():
    nur_pruefen = "--check" in sys.argv
    veraltet = False
    for lang in SPRACHEN:
        ziel = ROOT / lang / "feed.xml"
        neu = feed(lang)
        alt = ziel.read_text(encoding="utf-8") if ziel.exists() else ""
        if neu == alt:
            print(f"{lang}/feed.xml ist aktuell.")
            continue
        veraltet = True
        if nur_pruefen:
            print(f"{lang}/feed.xml ist veraltet.")
        else:
            ziel.write_text(neu, encoding="utf-8")
            print(f"{lang}/feed.xml neu geschrieben ({neu.count('<item>')} Beitraege).")
    if nur_pruefen and veraltet:
        sys.exit(1)


if __name__ == "__main__":
    main()
