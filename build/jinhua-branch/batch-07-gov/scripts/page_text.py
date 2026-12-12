#!/usr/bin/env python3
"""Extract bounded clean text from a saved HTML page."""
import re
import sys
from html import unescape
from pathlib import Path


def to_text(raw):
    h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    h = re.sub(r"(?is)<br\s*/?>|</p>|</div>|</h[1-6]>|</tr>|</li>", "\n", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    t = unescape(h)
    t = re.sub(r"[ \t　]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = to_text(p.read_text(encoding="utf-8", errors="replace"))
    if len(sys.argv) > 2:
        greps = sys.argv[2:]
        for line in t.splitlines():
            if any(g in line for g in greps):
                print(line[:300])
    else:
        print(t[:3500])
