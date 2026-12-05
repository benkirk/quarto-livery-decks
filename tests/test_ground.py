"""Check a deck's own content ground (`background-image:`, `background-color:`, the livery's
`art.content-bands`): the one reader (engine-common.lua), the build's band boxes, and each format's
drawer.

    python3 -m pytest tests/test_ground.py

A content slide's ground is the livery's art.content picture and its waves; a deck's
`background-image: none | <file>` or `background-color: <role | blend | hex>` replaces it on every
content slide, a slide's own attributes over the deck's ({background-image=livery} the livery's back).
The livery's furniture bands (the template liveries' title band and footer tick) are drawn over a
replaced ground. engine-common.lua's grounds() reads a deck alike for every format.
Needs pandoc ($QUARTO_PANDOC).
"""

import json

import pytest

from conftest import ROOT, lua_common

# grounds() over the deck on stdin, under a stand-in livery: each marked slide's title, picture and color
READER = r"""
local doc = pandoc.read(io.read("a"), "markdown")
local livery = { roles = { foreground = "#1A1A1A", background = "#FFFFFF", dark = "#002855", primary = "#0057B7" },
                 blends = { ["caution-fill"] = "#FFF6D0" }, mode = arg[2] or "light" }
local seen = {}
C.grounds(doc.blocks, doc.meta, livery, 2, "t", function(h, g)
  table.insert(seen, pandoc.utils.stringify(h.content) .. "|" .. g.image .. "|" .. (g.color or ""))
end)
for _, s in ipairs(seen) do print(s) end
-- what is left on the headings: no attribute the engine owns, but a feature's photo
for _, b in ipairs(doc.blocks) do
  if b.t == "Header" and b.level == 2 then
    local left = {}
    for k, v in pairs(b.attributes) do table.insert(left, k .. "=" .. v) end
    table.sort(left)
    if #left > 0 then print("left " .. pandoc.utils.stringify(b.content) .. ": " .. table.concat(left, " ")) end
  end
end
"""


def deck(front, body):
    return f"---\n{front}\n---\n\n# Part\n\n{body}"


@pytest.fixture
def photo(tmp_path):
    p = tmp_path / "photo.jpg"
    p.write_bytes(b"")
    return p


def test_deck_key_and_slide_override(tmp_path, photo):
    """The deck's none on every content slide; a slide's picture, its own none-with-color, and the
    livery's back; covers and dividers untouched."""
    body = (f"## Plain\n\nx\n\n## Own {{background-image=\"{photo}\"}}\n\nx\n\n"
            "## Colored {background-color=caution-fill}\n\nx\n\n## Back {background-image=livery}\n\nx\n")
    out, warns = lua_common(tmp_path, READER, deck("background-image: none", body))
    assert out.splitlines() == ["Plain|none|", f"Own|{photo}|", "Colored|none|#FFF6D0"], out
    assert warns == []


def test_unset_and_color(tmp_path, photo):
    """No deck key: only a slide that asks is marked; a deck color is a ground of its own, a hex as
    #RRGGBB, under a slide's picture."""
    out, _ = lua_common(tmp_path, READER, deck("title: t", "## A\n\nx\n\n## B {background-image=none}\n\nx\n"))
    assert out.splitlines() == ["B|none|"]
    out, _ = lua_common(tmp_path, READER, deck("background-color: \"#fafafa\"",
                                               f"## A\n\nx\n\n## B {{background-image=\"{photo}\"}}\n\nx\n"))
    assert out.splitlines() == ["A|none|#FAFAFA", f"B|{photo}|#FAFAFA"]


def test_feature_full_dark(tmp_path, photo):
    """A .feature slide keeps its photo attribute (its own drawers'); a .full and a .brand-dark slide
    ignore theirs, warned, and the deck's; a dark livery's .brand-dark (a no-op) takes the deck's."""
    body = (f"## Feat {{.feature background-image=\"{photo}\"}}\n\nx\n\n## Full {{.full background-image=none}}\n\nx\n\n"
            "## Dark {.brand-dark background-color=primary}\n\nx\n\n## Plain\n\nx\n")
    out, warns = lua_common(tmp_path, READER, deck("background-image: none", body))
    assert out.splitlines() == ["Plain|none|", f"left Feat: background-image={photo}"], out
    assert any('{.full} slide "Full"' in w for w in warns) and any('{.brand-dark} slide "Dark"' in w for w in warns), warns
    out, warns = lua_common(tmp_path, READER, deck("background-image: none", "## Dark {.brand-dark}\n\nx\n"), "dark")
    assert out.splitlines() == ["Dark|none|"] and warns == []


def test_warnings(tmp_path):
    """A missing picture leaves the livery's ground; a word that is not a color is dropped; a color the
    text reads poorly on, and a color beside background-image=livery, are warned of."""
    body = ("## Missing {background-image=\"nope/x.jpg\"}\n\nx\n\n## Word {background-color=mauve}\n\nx\n\n"
            "## Low {background-color=dark}\n\nx\n\n## Both {background-image=livery background-color=dark}\n\nx\n")
    out, warns = lua_common(tmp_path, READER, deck("title: t", body))
    assert out.splitlines() == ["Low|none|#002855"], out
    text = "\n".join(warns)
    assert "nope/x.jpg not found" in text and '"mauve" is not a role, a blend or a hex color' in text
    assert "background-color dark is under 3:1" in text and "ignored under background-image=livery" in text


def test_bands_key_in_the_template_liveries():
    """nasa-ccp keeps its title bar, nasa-jsc-eg its band and footer tick."""
    import yaml
    for name, bands in (("nasa-ccp", ["header"]), ("nasa-jsc-eg", ["header", "footer"])):
        y = yaml.safe_load((ROOT / "liveries" / name / "livery.yml").read_text())
        assert y["art"]["content-bands"] == bands


def test_band_boxes():
    """The build's boxes at the existing cuts (frametitle.body, geometry.body-bottom), in livery.json and
    livery.sty; none in a livery that declares none."""
    for name, bands in (("nasa-ccp", ["header"]), ("nasa-jsc-eg", ["header", "footer"]), ("cu", []), ("ncar", [])):
        j = json.loads((ROOT / "liveries" / name / "build" / "livery.json").read_text())
        sty = (ROOT / "liveries" / name / "build" / "livery.sty").read_text()
        art = j.get("art") or {}
        assert "content-bands" not in art, "the yml's list becomes the boxes"
        if not bands:
            assert "bands" not in art and "\\engine@bands" not in sty
            continue
        top, bottom = j["frametitle"]["body"], j["geometry"]["body-bottom"]
        want = {"header": [0, 0, 1, top], "footer": [0, bottom, 1, round(1 - bottom, 4)]}
        assert art["bands"] == {b: want[b] for b in bands}, art["bands"]
        assert f"\\def\\engine@bands{{{','.join(sorted(bands, key=['header', 'footer'].index))}}}" in sty
        assert f"\\def\\engine@band@header{{{round(1 - top, 4):g}}}{{1}}" in sty
        if "footer" in bands:
            assert f"\\def\\engine@band@footer{{0}}{{{round(1 - bottom, 4):g}}}" in sty
    assert json.loads((ROOT / "liveries" / "nasa-jsc-eg" / "build" / "livery.json").read_text())["frametitle"]["body"] == 0.1853


def test_bands_need_the_picture(tmp_path):
    """A list of bands on a livery without a content picture fails the build, naming the key."""
    from conftest import flavor, run
    d = flavor(tmp_path, "banded", "art:\n  content-bands: [header]\n")
    r = run("build", d)
    assert r.returncode != 0 and "art.content-bands needs art.content" in r.stderr, r.stderr
