#!/usr/bin/env python3
"""What a self-contained HTML deck weighs, and where (#184).

    html_weight.py <deck.html> [--strict] [--budget MB]

Prints the file's bytes by kind: each embedded file (a data: URI, and those inside an embedded
stylesheet) by its type, the inline scripts and styles, and the rest of the page, with the largest
payloads and any payload inlined more than once. --strict fails (exit 1) on a payload of 1 KB or
more inlined twice (a stylesheet naming one file in two url()s: livery_build.css_files_once()) or
an @font-face nothing draws, by the engine's own rule (html_post.unused(), which `make html`
drops them by: reveal's default face, and a family nothing else names); --budget fails a file
over that many MB. Only Python's standard library and the engine's html_post.py."""

import argparse
import base64
import collections
import hashlib
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "_extensions" / "engine"))
import html_post  # noqa: E402  (the engine's HTML post-render step: its rule of an unused face)

URI = re.compile(r"data:(?P<mime>[a-z]+/[\w+.-]+)(?P<meta>(?:;[\w=-]+)*),(?P<data>[^\"')\s]*)")
MIN_DUP = 1024


def payload(m: re.Match) -> bytes:
    try:
        return base64.b64decode(m["data"]) if ";base64" in m["meta"] else urllib.parse.unquote(m["data"]).encode()
    except ValueError:
        return b""


def walk(text: str, seen: dict, by_kind: collections.Counter, depth: int = 0) -> None:
    """Every data: URI in text (and in an embedded stylesheet's text), by kind and by content."""
    for m in URI.finditer(text):
        raw = payload(m)
        kind = m["mime"] + (" (in a stylesheet)" if depth else "")
        by_kind[kind] += len(m.group(0))
        key = hashlib.sha1(raw).hexdigest()
        n, size, mime, _ = seen.get(key, (0, len(raw), m["mime"], depth))
        seen[key] = (n + 1, size, mime, depth)
        if m["mime"] == "text/css":
            walk(raw.decode("utf-8", "replace"), seen, by_kind, depth + 1)


def unused_faces(html: str) -> list[str]:
    """Families an embedded @font-face declares that nothing draws: html_post.py's own rule, so a
    deck `make html` built has none, and one a bare `quarto render` wrote names what it would drop."""
    return sorted(html_post.unused(html, html_post.sheets(html)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("html", type=Path)
    ap.add_argument("--strict", action="store_true", help="fail a payload inlined twice or an unused face")
    ap.add_argument("--budget", type=float, metavar="MB", help="fail a file over this many MB")
    a = ap.parse_args(argv)
    html = a.html.read_text(encoding="utf-8")
    total = len(html.encode("utf-8"))
    seen, by_kind = {}, collections.Counter()
    walk(html, seen, by_kind)
    top = sum(len(m.group(0)) for m in URI.finditer(html))
    # the inline scripts and styles less the files embedded in them (counted by their type)
    scripts = sum(len(URI.sub("", s)) for s in re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    styles = sum(len(URI.sub("", s)) for s in re.findall(r"<style[^>]*>(.*?)</style>", html, re.S))
    print(f"{a.html}: {total / 1e6:.2f} MB")
    rows = [(k, v) for k, v in by_kind.items() if "stylesheet" in k or k != "text/css"]
    rows += [("text/css stylesheets (their own rules)", by_kind["text/css"] - sum(v for k, v in by_kind.items() if "stylesheet" in k)),
             ("inline <script>", scripts), ("inline <style>", styles),
             ("the rest of the page", total - top - scripts - styles)]
    for k, v in sorted(rows, key=lambda kv: -kv[1]):
        if v >= 500:
            print(f"  {v / 1e6:7.3f} MB  {k}")
    big = sorted(seen.values(), key=lambda t: -t[1] * t[0])[:6]
    print("  largest payloads: " + ", ".join(f"{mime} {size / 1e3:.0f} KB" + (f" x{n}" if n > 1 else "") for n, size, mime, _ in big))
    dups = [(n, size, mime) for n, size, mime, _ in seen.values() if n > 1 and size >= MIN_DUP]
    faces = unused_faces(html)
    for n, size, mime in dups:
        print(f"  inlined {n} times: {mime}, {size / 1e3:.0f} KB each")
    for f in faces:
        print(f"  an @font-face nothing draws: {f}")
    bad = 0
    if a.strict and (dups or faces):
        bad = 1
    if a.budget is not None and total > a.budget * 1e6:
        print(f"  over the budget: {total / 1e6:.2f} MB > {a.budget:g} MB")
        bad = 1
    return bad


if __name__ == "__main__":
    sys.exit(main())
