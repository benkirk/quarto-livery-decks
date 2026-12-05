"""The text on a box filled with a role (a card's head, a solid card, a strip in one): livery.json `on`,
derived by livery_build.on_ink(), read alike by the three formats.

    python3 -m pytest tests/test_card_ink.py

A card head's text was always the livery's primary-text, whatever the card's role: cu's and nsi's is
black, so a `role="foreground"` or `role="dark"` card was black on black (ucar's and ucp's navy on
navy, nasa-dark's white on white). Now primary-text where it reads at ON_MIN, else whichever of the
background and the foreground reads better.
"""

import json
import subprocess

import pytest
from pptx import Presentation

import livery as livery_mod
import livery_build

from conftest import ENGINE, ROOT, flat, pandoc_exe, run_steps


def test_every_role_reads(livery):
    """Every role and blend has its text, which reads at ON_MIN when any candidate does, else is the
    best of them; primary-text kept wherever it reads (the brand's own pairing)."""
    j = json.loads((livery / "build" / "livery.json").read_text())
    colors = {**j["roles"], **j["blends"]}
    assert set(j["on"]) == set(j["latex"]["roles"]), "a role or blend without its text"
    for name, ink in j["on"].items():
        fill = colors[name]
        ratio = lambda r: livery_mod.contrast(j["roles"][r], fill)
        if ratio("primary-text") >= livery_build.ON_MIN:
            assert ink == "primary-text", (name, ink)
        else:
            assert ink in ("background", "foreground") and ratio(ink) == max(ratio("background"), ratio("foreground")), (name, ink)


def test_formats_carry_it(livery):
    """livery.css names each role's text as a var of its role (so a dark slide's swap is the root's,
    which a card keeps), livery.sty keys it by the fill's TeX color (a card stores its role so)."""
    j = json.loads((livery / "build" / "livery.json").read_text())
    css, sty = (livery / "build" / "livery.css").read_text(), (livery / "build" / "livery.sty").read_text()
    for name, ink in j["on"].items():
        assert f"--engine-on-{name}: var(--engine-{ink});" in css, name
        tex = j["latex"]["roles"][name]
        assert f"\\csname engine@on@{tex}\\endcsname{{{livery_build.ROLE_TEX[ink]}}}" in sty, name


def test_cu_foreground_card_reads():
    """cu's black primary-text no longer sits on a black head: a foreground card's head, a dark card's
    head and a solid foreground card's text are cu's background (white); a primary (gold) card keeps
    black."""
    j = json.loads((ROOT / "liveries" / "cu" / "build" / "livery.json").read_text())
    assert (j["on"]["foreground"], j["on"]["dark"], j["on"]["primary"]) == ("background", "background", "primary-text")


CARDS = """## Cards

:::: {.columns}
::: {.column .card role="foreground"}
### Foreground head
:::
::: {.column .card role="primary"}
### Primary head
:::
::: {.column .card .solid role="dark"}
### Solid dark

Its body.
:::
::::
"""


def test_cu_pptx(tmp_path):
    d = ROOT / "liveries" / "cu"
    j = json.loads((d / "build" / "livery.json").read_text())
    out = tmp_path / "t.pptx"
    subprocess.run([pandoc_exe(), "--lua-filter", str(ENGINE / "grid-pptx.lua"), "--reference-doc", str(d / "template.pptx"),
                    "-o", str(out)], input=f"---\nlivery: {d}\n---\n\n" + CARDS, text=True, cwd=tmp_path, check=True,
                   capture_output=True)
    run_steps(out, ["grid"], d)
    shapes = {sh.name: sh for sh in flat(Presentation(str(out)).slides[0].shapes)}
    colors = lambda name: {str(r.font.color.rgb) for p in shapes[name].text_frame.paragraphs for r in p.runs if r.text.strip()}
    white, black = j["roles"]["background"].lstrip("#").upper(), j["roles"]["primary-text"].lstrip("#").upper()
    assert colors("Card 1 title") == {white}, "the foreground card's head, white on black"
    assert colors("Card 2 title") == {black}, "the gold card's head keeps primary-text"
    assert colors("Card 3 title") == {white} and colors("Card 3 body") == {white}, "the solid dark card's text"


def test_html_and_beamer_read_it():
    """The HTML card and strip carry their role's text as a property, the scss draws the head and a
    solid card's text in it, and the beamer theme's card title, solid text and solid strip take
    \\engine@oncolor."""
    lua = (ENGINE / "engine-revealjs.lua").read_text()
    scss = (ENGINE / "engine-revealjs.scss").read_text()
    sty = (ENGINE / "beamerinnerthemeEngine.sty").read_text()
    assert "--engine-card-on: var(--engine-on-%s" in lua and "--engine-strip-on: var(--engine-on-%s" in lua
    assert scss.count("var(--engine-card-on, var(--engine-primary-text))") == 2
    assert "var(--engine-strip-on, var(--engine-primary-text))" in scss
    assert "coltitle=\\engine@oncolor{\\engine@crole}" in sty and "coltext=\\engine@oncolor{\\engine@crole}" in sty
    assert "\\color{\\engine@oncolor{\\engine@rolename}}" in sty
