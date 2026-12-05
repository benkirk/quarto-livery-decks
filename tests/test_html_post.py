"""html_post.py, a self-contained deck's unused faces dropped (#184): reveal's default face
(Source Sans Pro, which Quarto's quarto.scss imports into every reveal theme) and any family
nothing names, out of the embedded stylesheets, written back in pandoc's encoding; a deck that is
not self-contained left alone."""

import base64
import subprocess
import sys

from conftest import ENGINE

FACE = "@font-face { font-family: '%s'; src: url(data:font/ttf;base64,%s) format('truetype'); }"


def pandoc_css(css: str) -> str:
    """css as pandoc's embed writes a stylesheet: every byte but a letter or a digit percent-encoded."""
    return "".join(chr(b) if b < 128 and chr(b).isalnum() else f"%{b:02X}" for b in css.encode())


def deck(tmp_path, sheets, body=""):
    links = "".join(f'<link href="data:text/css,{pandoc_css(c)}" rel="stylesheet">' for c in sheets)
    html = f"<!DOCTYPE html><html><head>{links}<style>.slide-menu-wrapper {{ font-family: 'Source Sans Pro', Helvetica; }}</style></head><body>{body}</body></html>"
    p = tmp_path / "deck.html"
    p.write_text(html)
    return p


def post(p):
    return subprocess.run([sys.executable, str(ENGINE / "html_post.py"), str(p)], capture_output=True, text=True, check=True)


def test_drops_unused_faces(tmp_path):
    blob = base64.b64encode(b"\0" * 3000).decode()
    theme = (FACE % ("Source Sans Pro", blob)) + (FACE % ("Never Used", blob)) + (FACE % ("Poppins", blob)) \
        + "\n.reveal { font-family: 'Poppins', sans-serif; } .x::after { content: \"é → ✓\"; }"
    other = ".slide-menu-wrapper .item { color: #aaa; }"
    p = deck(tmp_path, [theme, other])
    before = p.read_text()
    r = post(p)
    after = p.read_text()
    assert "dropped 2 unused @font-face rules (Never Used, Source Sans Pro)" in r.stdout, r.stdout
    kept = (FACE % ("Poppins", blob)) + "\n.reveal { font-family: 'Poppins', sans-serif; } .x::after { content: \"é → ✓\"; }"
    assert pandoc_css(kept) in after, "the used face and the rest of the stylesheet, in pandoc's encoding"
    assert pandoc_css(other) in after, "an untouched stylesheet as it was"
    assert len(after) < len(before) - 2 * len(blob)
    post(p)
    assert p.read_text() == after, "a second run changes nothing"


def test_not_self_contained(tmp_path):
    p = tmp_path / "deck.html"
    html = '<html><head><link href="deck_files/libs/revealjs/dist/theme/quarto.css" rel="stylesheet"></head></html>'
    p.write_text(html)
    assert post(p).stdout == ""
    assert p.read_text() == html
