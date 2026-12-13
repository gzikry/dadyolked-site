#!/usr/bin/env python3
"""Rewrite sitemap.xml with git lastmod dates. Drops changefreq and priority.

Each <loc> maps to the page file (index.html for "/"). <lastmod> is that
file's last commit date, git %cI (strict ISO 8601). robots.txt is not touched.
Run this after the page commit so the dates include that commit.
"""
from __future__ import annotations

import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITEMAP = ROOT / "sitemap.xml"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def page_file(loc: str) -> Path:
    prefix = "https://dadyolked.com"
    if not loc.startswith(prefix):
        sys.exit(f"unexpected loc: {loc}")
    path = loc[len(prefix) :]
    rel = "index.html" if path in ("", "/") else path.strip("/") + "/index.html"
    file = ROOT / rel
    if not file.is_file():
        sys.exit(f"no page file for {loc}: {rel}")
    return file


def lastmod(file: Path) -> str:
    result = subprocess.run(
        ["git", "log", "-1", "--format=%cI", "--", str(file.relative_to(ROOT))],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    stamp = result.stdout.strip()
    if not stamp:
        sys.exit(f"no git history for {file.relative_to(ROOT)}")
    return stamp


def locs() -> list[str]:
    ET.register_namespace("", NS["s"])
    root = ET.parse(SITEMAP).getroot()
    found = [node.text.strip() for node in root.findall("s:url/s:loc", NS) if node.text]
    if not found:
        sys.exit("sitemap.xml has no <loc> entries")
    return found


def main() -> int:
    urls = locs()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc in urls:
        stamp = lastmod(page_file(loc))
        lines.extend(
            [
                "  <url>",
                f"    <loc>{loc}</loc>",
                f"    <lastmod>{stamp}</lastmod>",
                "  </url>",
            ]
        )
    lines.append("</urlset>")
    lines.append("")
    SITEMAP.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {len(urls)} urls to sitemap.xml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
