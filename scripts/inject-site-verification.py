#!/usr/bin/env python3
"""Write the Search Console verification meta tag only when a token is set.

Token source, first non-empty wins:
  1. GOOGLE_SITE_VERIFICATION
  2. config/site.json key googleSiteVerification

Both are empty by default. An empty token writes nothing: no
<meta name="google-site-verification"> tag is added, and any such tag
already in the HTML is removed. The homepage keeps its HTML comment slot.

This repo is static GitHub Pages (the Pages workflow uploads the repo root).
There is no shared layout, so this script is what puts the tag in every
HTML <head> at deploy time. It does not invent a token.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "site.json"
TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{8,200}$")
CHARSET_RE = re.compile(
    r"<meta\s+charset\s*=\s*[\"']utf-8[\"']\s*/?>",
    re.IGNORECASE,
)
HEAD_RE = re.compile(r"<head\b[^>]*>", re.IGNORECASE)
META_RE = re.compile(
    r"\n?[ \t]*<meta\s+[^>]*name=[\"']google-site-verification[\"'][^>]*>\s*",
    re.IGNORECASE,
)
SLOT_RE = re.compile(
    r"\n?[ \t]*<!-- google-site-verification-slot:.*?-->\s*",
    re.IGNORECASE,
)
SKIP_DIRS = {".git", "node_modules"}


def token_from_config() -> str:
    if not CONFIG.is_file():
        sys.exit(f"missing {CONFIG.relative_to(ROOT)}")
    try:
        data = json.loads(CONFIG.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"{CONFIG.relative_to(ROOT)} is not valid JSON: {exc}")
    if not isinstance(data, dict) or "googleSiteVerification" not in data:
        sys.exit(f"{CONFIG.relative_to(ROOT)} needs a googleSiteVerification string")
    value = data["googleSiteVerification"]
    if not isinstance(value, str):
        sys.exit("googleSiteVerification must be a string")
    return value.strip()


def resolve_token() -> str:
    env = os.environ.get("GOOGLE_SITE_VERIFICATION", "")
    if env.strip():
        return env.strip()
    return token_from_config()


def html_files() -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS and not name.startswith(".")]
        for name in filenames:
            if name.endswith(".html"):
                files.append(Path(dirpath) / name)
    return sorted(files)


def meta_tag(token: str) -> str:
    return f'<meta name="google-site-verification" content="{token}">'


def apply_html(text: str, token: str) -> str:
    text = META_RE.sub("\n", text)
    if not token:
        return text
    tag = meta_tag(token)
    if SLOT_RE.search(text):
        return SLOT_RE.sub("\n" + tag + "\n", text, count=1)
    match = CHARSET_RE.search(text)
    if match:
        return text[: match.end()] + "\n" + tag + text[match.end() :]
    head = HEAD_RE.search(text)
    if not head:
        raise ValueError("no <head> or charset meta")
    return text[: head.end()] + "\n" + tag + text[head.end() :]


def main() -> int:
    token = resolve_token()
    if token and not TOKEN_RE.fullmatch(token):
        sys.exit(
            "Search Console token must be 8–200 characters of letters, digits, "
            "_ or -. No meta tag was written."
        )
    changed = 0
    for path in html_files():
        original = path.read_text(encoding="utf-8")
        try:
            updated = apply_html(original, token)
        except ValueError as exc:
            sys.exit(f"{path.relative_to(ROOT)}: {exc}")
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    if token:
        print(f"google-site-verification meta written into {changed} HTML file(s).")
    else:
        print(
            "googleSiteVerification is empty. No google-site-verification meta tag was written."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
