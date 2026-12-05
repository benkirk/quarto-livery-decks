#!/usr/bin/env python3
"""The engine's HTML post-render step, on a deck `quarto render --to engine-revealjs` wrote.

    html_post.py <deck.html> ...

A self-contained deck (`embed-resources: true`) carries every face its stylesheets declare, used or
not. Quarto's own quarto.scss imports reveal's default face, Source Sans Pro, into every reveal
theme, and pandoc's embed inlines it as TTF, EOT (twice) and WOFF: 2.85 MB of a 10 MB deck, never
drawn, since the engine's theme sets every font itself (the slide menu's included, which
reveal-menu's menu.css would set in it). Quarto embeds after every postprocessor, so Make.common's
HTML recipe runs this after rendering: in each embedded stylesheet (a `data:text/css` link) it
drops the @font-face rules of REPLACED and of any family nothing outside the faces names, and
says what went. A deck that is not self-contained is left alone (its browser fetches only the
faces it draws). Only Python's standard library: it reads no livery."""

import base64
import re
import sys
import urllib.parse
from pathlib import Path

# reveal's default face, which the engine's theme replaces wherever it is set (engine-revealjs.scss)
REPLACED = ("Source Sans Pro",)
SHEET = re.compile(r'(?:href|src)="data:text/css(?P<meta>[^,"]*),(?P<data>[^"]*)"')
FACE = re.compile(r"@font-face\s*\{[^{}]*\}")
DATA = re.compile(r"data:[^\"')\s]+")


def family(face: str) -> str:
    m = re.search(r"font-family:\s*['\"]?([^;'\"}]+)", face)
    return m.group(1).strip() if m else ""


def raw(meta: str, data: str) -> bytes:
    """A data: URI's payload (meta its ;params, data after the comma) as bytes: base64 or percent-encoded."""
    return base64.b64decode(data) if ";base64" in meta else urllib.parse.unquote_to_bytes(data)


def decode(meta: str, data: str) -> str:
    """A stylesheet's payload as text (a percent-encoded one as unquote() reads it, bad bytes replaced)."""
    return raw(meta, data).decode("utf-8") if ";base64" in meta else urllib.parse.unquote(data)


def encode(meta: str, css: str, like: str) -> str:
    """css encoded as the stylesheet was: base64, or percent-encoded leaving alone the characters
    pandoc left alone in it (like, the original payload)."""
    if ";base64" in meta:
        return base64.b64encode(css.encode("utf-8")).decode("ascii")
    safe = {ord(c) for c in like if c != "%"}   # pandoc's own: letters and digits only
    return "".join(chr(b) if b in safe or (b < 128 and chr(b).isalnum()) else f"%{b:02X}" for b in css.encode("utf-8"))


def sheets(html: str) -> list[tuple[re.Match, str]]:
    """Each embedded stylesheet of the page: its match (meta, data) and its text."""
    return [(m, decode(m["meta"], m["data"])) for m in SHEET.finditer(html)]


def unused(html: str, sheets: list[tuple[re.Match, str]]) -> set[str]:
    """The families to drop: REPLACED, and those no rule, style or script outside the faces names.
    The one rule of what a self-contained deck never draws: common/utils/html_weight.py --strict
    fails a deck that still carries one of them."""
    page = DATA.sub("", SHEET.sub("", html))
    named = page + "\n".join(DATA.sub("", FACE.sub("", css)) for _, css in sheets)
    families = {family(f) for _, css in sheets for f in FACE.findall(css)}
    return {f for f in families if f and (f in REPLACED or not re.search(re.escape(f), named))}


def post(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    embedded = sheets(html)
    if not embedded:
        return   # not self-contained
    drop = unused(html, embedded)
    if not drop:
        return
    out, at, n = [], 0, 0
    for m, css in embedded:
        if encode(m["meta"], css, m["data"]) != m["data"]:   # a stylesheet this cannot write back as it was
            print(f"html_post: {path.name}: a stylesheet left as it is (its encoding is not pandoc's)", file=sys.stderr)
            continue
        kept = FACE.sub(lambda f: "" if family(f.group(0)) in drop else f.group(0), css)
        if kept == css:
            continue
        n += len(FACE.findall(css)) - len(FACE.findall(kept))
        out += [html[at:m.start("data")], encode(m["meta"], kept, m["data"])]
        at = m.end("data")
    if not n:
        return
    new = "".join(out) + html[at:]
    path.write_text(new, encoding="utf-8")
    print(f"html_post: {path.name}: dropped {n} unused @font-face rules ({', '.join(sorted(drop))}), "
          f"{(len(html) - len(new)) / 1e6:.2f} MB")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for a in sys.argv[1:]:
        post(Path(a))
