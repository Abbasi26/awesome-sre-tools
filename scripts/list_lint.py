#!/usr/bin/env python3
"""Reject an increase in duplicate primary URLs in curated Markdown bullets.

Existing duplicates are a baseline; moving an item without adding a copy is
allowed. This is intentionally not a Markdown parser or network link checker.
"""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ENTRY = re.compile(r"^\s*[-+*]\s+(?:\*\*)?\[[^\]\n]+\]\((?P<url><https?://[^>\n]+>|https?://[^\s)]+)", re.I)
FENCE = re.compile(r"^\s{0,3}(\x60{3,}|~{3,})")


def entries(text):
    """Count first inline HTTP(S) links in list bullets outside fence blocks."""
    result = Counter()
    fence = None
    for line in text.splitlines():
        marker = FENCE.match(line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not line[marker.end():].strip():
                fence = None
            continue
        if fence is not None:
            continue
        match = ENTRY.match(line)
        if not match:
            continue
        raw = match["url"].strip("<>")
        # Skip ambiguous syntax (such as an unescaped balanced URL parenthesis).
        # Curators can use angle brackets around these URLs.
        if "(" in raw and not match["url"].startswith("<"):
            continue
        try:
            url = urlsplit(raw)
            if not url.hostname:
                continue
        except ValueError:
            continue
        # The path, trailing slash, query and fragment can identify different
        # resources. Do not normalize them into false duplicates.
        result[(url.scheme.lower(), url.netloc.lower(), url.path, url.query, url.fragment)] += 1
    return result


def added_duplicates(before, after):
    return [(url, before.get(url, 0), count) for url, count in sorted(after.items())
            if count > 1 and count > before.get(url, 0)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    changes = added_duplicates(entries(args.baseline.read_text(encoding="utf-8")),
                               entries(args.candidate.read_text(encoding="utf-8")))
    from urllib.parse import urlunsplit
    for url, before, after in changes:
        print(f"Duplicate primary URL: {urlunsplit(url)} ({before} → {after} entries)", file=sys.stderr)
    return int(bool(changes))


if __name__ == "__main__":
    sys.exit(main())
