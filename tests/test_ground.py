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
    """A missing picture leaves the livery's ground, and so does one that is not a .jpg or .png (an .svg
    stopped the pptx and the PDF builds; .JPG is a .jpg); a word that is not a color is dropped; a color
    the text reads poorly on, and a color beside background-image=livery, are warned of."""
    svg, upper = tmp_path / "g.svg", tmp_path / "G.JPG"
    svg.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
    upper.write_bytes(b"")
    body = ("## Missing {background-image=\"nope/x.jpg\"}\n\nx\n\n## Word {background-color=mauve}\n\nx\n\n"
            "## Low {background-color=dark}\n\nx\n\n## Both {background-image=livery background-color=dark}\n\nx\n\n"
            f"## Vector {{background-image=\"{svg}\"}}\n\nx\n\n## Upper {{background-image=\"{upper}\"}}\n\nx\n")
    out, warns = lua_common(tmp_path, READER, deck("title: t", body))
    assert out.splitlines() == ["Low|none|#002855", f"Upper|{upper}|"], out
    text = "\n".join(warns)
    assert "nope/x.jpg not found" in text and '"mauve" is not a role, a blend or a hex color' in text
    assert "g.svg is not a .jpg or .png picture" in text and "G.JPG" not in text
    assert "background-color dark is under 3:1" in text and "ignored under background-image=livery" in text


def test_reveals_own_attributes_are_warned_and_dropped(tmp_path):
    """reveal's own background attributes (background=, background-opacity=, data-background-image=, ...)
    on a content heading were drawn by the HTML alone and passed over by the PDF and pptx: now taken off
    in every format, each warned of; a feature's photo (background=) stays its own."""
    body = ("## Washed {background-opacity=0.3 data-background-image=\"x.jpg\"}\n\nx\n\n"
            "## Short {background=\"x.jpg\" background-size=contain}\n\nx\n\n"
            "## Photo {.feature background=\"x.jpg\"}\n\nx\n")
    out, warns = lua_common(tmp_path, READER, deck("title: t", body))
    assert out.splitlines() == ["left Photo: background=x.jpg"], out
    assert len(warns) == 4 and all("is reveal's, not the engine's" in w for w in warns), warns
    assert any('background-opacity on the slide "Washed"' in w for w in warns), warns


def test_empty_keys_are_warned_of(tmp_path):
    """An unquoted hex in the front matter is a YAML comment, so the key arrives empty: warned of, with
    the quotes it needs, and nothing marked; a quoted one is read. An empty background-image too."""
    out, warns = lua_common(tmp_path, READER, deck("background-color: #F4F1EA\nbackground-image:", "## A\n\nx\n"))
    assert out == "", out
    text = "\n".join(warns)
    assert 'background-color is empty; ignored (a hex needs quotes in the front matter: background-color: "#F4F1EA")' in text
    assert "background-image is empty; ignored" in text and len(warns) == 2, warns
    out, warns = lua_common(tmp_path, READER, deck('background-color: "#F4F1EA"', "## A\n\nx\n"))
    assert out.splitlines() == ["A|none|#F4F1EA"] and warns == []


def test_bands_key_in_the_template_liveries():
    """nasa-ccp keeps its title bar, cut at the bar's foot in its picture; nasa-jsc-eg its band and footer
    tick, at the default cuts."""
    import yaml
    for name, bands in (("nasa-ccp", [{"header": 0.1898}]), ("nasa-jsc-eg", ["header", "footer"])):
        y = yaml.safe_load((ROOT / "liveries" / name / "livery.yml").read_text())
        assert y["art"]["content-bands"] == bands


def test_band_boxes():
    """The build's boxes at the existing cuts (frametitle.body, geometry.body-bottom), or at a band's own
    (nasa-ccp's header ends at its bar's foot, above the body's top), in livery.json and livery.sty; none
    in a livery that declares none."""
    own = {"nasa-ccp": 0.1898}   # a header's own cut
    for name, bands in (("nasa-ccp", ["header"]), ("nasa-jsc-eg", ["header", "footer"]), ("cu", []), ("ncar", [])):
        j = json.loads((ROOT / "liveries" / name / "build" / "livery.json").read_text())
        sty = (ROOT / "liveries" / name / "build" / "livery.sty").read_text()
        art = j.get("art") or {}
        assert "content-bands" not in art, "the yml's list becomes the boxes"
        if not bands:
            assert "bands" not in art and "\\engine@bands" not in sty
            continue
        top, bottom = own.get(name, j["frametitle"]["body"]), j["geometry"]["body-bottom"]
        assert top <= j["frametitle"]["body"], "a header band over the body"
        want = {"header": [0, 0, 1, top], "footer": [0, bottom, 1, round(1 - bottom, 4)]}
        assert art["bands"] == {b: want[b] for b in bands}, art["bands"]
        assert f"\\def\\engine@bands{{{','.join(sorted(bands, key=['header', 'footer'].index))}}}" in sty
        assert f"\\def\\engine@band@header{{{{{round(1 - top, 4):g}}}{{1}}}}" in sty
        if "footer" in bands:
            assert f"\\def\\engine@band@footer{{{{0}}{{{round(1 - bottom, 4):g}}}}}" in sty
    assert json.loads((ROOT / "liveries" / "nasa-jsc-eg" / "build" / "livery.json").read_text())["frametitle"]["body"] == 0.1853


def test_bands_need_the_picture(tmp_path):
    """A list of bands on a livery without a content picture fails the build, naming the key."""
    from conftest import flavor, run
    d = flavor(tmp_path, "banded", "art:\n  content-bands: [header]\n")
    r = run("build", d)
    assert r.returncode != 0 and "art.content-bands needs art.content" in r.stderr, r.stderr


def test_a_bands_own_cut(tmp_path):
    """An entry may be a one-key map giving its band's cut, a fraction of the height from the top: the
    header ends there, the footer starts there, a plain name beside it keeps its default. A band named
    twice, a cut off the slide and a band that is not one fail the build, naming the key."""
    from conftest import flavor, run   # (cu: a content picture, and no parent of its own to link)
    d = flavor(tmp_path, "cuts", "art:\n  content-bands: [{header: 0.15}, footer]\n", parent="cu")
    r = run("build", d)
    assert r.returncode == 0, r.stderr
    j = json.loads((d / "build" / "livery.json").read_text())
    bottom = j["geometry"]["body-bottom"]
    assert j["art"]["bands"] == {"header": [0, 0, 1, 0.15], "footer": [0, bottom, 1, round(1 - bottom, 4)]}
    sty, css = (d / "build" / "livery.sty").read_text(), (d / "build" / "livery.css").read_text()
    assert "\\def\\engine@band@header{{0.85}{1}}" in sty and ".engine-ground-band-header { top: 0px; height: 135px;" in css
    d = flavor(tmp_path, "foot", "art:\n  content-bands: [{footer: 0.95}]\n", parent="cu")
    assert run("build", d).returncode == 0
    assert json.loads((d / "build" / "livery.json").read_text())["art"]["bands"] == {"footer": [0, 0.95, 1, 0.05]}
    bad = (("[header, {header: 0.15}]", "names header twice"), ("[{header: 1.5}]", "art.content-bands"),
           ("[{side: 0.2}]", "art.content-bands"), ("[{header: 0.1, footer: 0.9}]", "art.content-bands"))
    for k, (block, said) in enumerate(bad):
        r = run("build", flavor(tmp_path, f"bad{k}", f"art:\n  content-bands: {block}\n", parent="cu"))
        assert r.returncode != 0 and said in r.stderr, (block, r.stderr)


def reveal(tmp_path, livery, front, body, header=None):
    """The deck through engine-revealjs.lua under plain pandoc (test_marking's shim): its slides' HTML,
    one string per level-2 slide. header: a list that takes what the filter puts in the page's header
    (quarto.doc.include_text, which the shim here writes to stderr)."""
    import re
    import subprocess
    from conftest import ENGINE, pandoc_exe
    from test_marking import REVEAL_SHIM
    shim = tmp_path / "reveal-shim.lua"
    text = REVEAL_SHIM.format(engine=ENGINE)
    silent = "include_text = function() end"
    assert silent in text
    shim.write_text(text.replace(silent, 'include_text = function(w, t) io.stderr:write("INCLUDE " .. w .. " " .. t .. "\\n") end'))
    md = f"---\nlivery: {ROOT / 'liveries' / livery}\n{front}\n---\n\n# Part\n\n{body}"
    r = subprocess.run([pandoc_exe(), "-t", "revealjs", "--slide-level", "2", "--lua-filter", str(shim)],
                       input=md, text=True, capture_output=True, check=True, cwd=tmp_path)
    if header is not None:
        header += [l[len("INCLUDE in-header "):] for l in r.stderr.splitlines() if l.startswith("INCLUDE in-header ")]
    return [s for s in re.split(r"<section\b", r.stdout)[1:] if "level2" in s.split(">", 1)[0]]


def test_html(tmp_path):
    """The section's class, its color on the section (not reveal's data-background-color, which flags the
    slide dark), its picture an element inside the one marks box painting a property the page's header
    names once (embed-resources inlines a <style>'s url()), the livery's bands beside it; no waves on an
    overridden slide, the livery's ground back on =livery."""
    (tmp_path / "images").mkdir()
    (tmp_path / "images" / "p.jpg").write_bytes(b"")
    body = ("## None\n\nx\n\n## Own {background-image=\"images/p.jpg\" background-color=\"#223344\"}\n\nx\n\n"
            "## Back {background-image=livery}\n\nx\n")
    header = []
    none, own, back = reveal(tmp_path, "nasa-jsc-eg", "background-image: none", body, header)
    head = lambda s: s.split(">", 1)[0]
    assert "engine-ground-none" in head(none) and "engine-ground-own" in head(own) and "engine-ground" not in head(back)
    assert 'style="--engine-ground-color: #223344;"' in head(own) and "data-background" not in head(own)
    assert '<style>html:root { --engine-ground-1: url("images/p.jpg"); }</style>' in header, header
    marks = own.split('<div class="engine-marks">', 1)[1]
    assert marks.startswith('<div class="engine-ground-img" style="background-image: var(--engine-ground-1)"></div>'
                            '<div class="engine-ground-band engine-ground-band-header"></div>'
                            '<div class="engine-ground-band engine-ground-band-footer"></div>'), marks[:300]
    assert "engine-ground-band" in none and "engine-ground-band" not in back and "engine-ground-img" not in none
    assert all(s.count('class="engine-marks"') == 1 for s in (none, own, back)), "the marks box stays one element"
    none, back = reveal(tmp_path, "ncar", "background-color: surface", "## None\n\nx\n\n## Back {background-image=livery}\n\nx\n")
    assert "engine-waves" not in none and "engine-waves" in back and "engine-ground-band" not in none


def test_html_names_a_picture_once(tmp_path):
    """A deck-wide picture is one file however many slides wear it: an <img> a slide was inlined once a
    slide by embed-resources (html_weight.py --strict: "inlined 4 times"). The file is named once, in the
    header's <style>, a second picture gets the next number, and no slide's own HTML names a file."""
    (tmp_path / "images").mkdir()
    for n in ("p.jpg", 'q "2".png'):
        (tmp_path / "images" / n).write_bytes(b"")
    body = "## A\n\nx\n\n## B\n\nx\n\n## C {background-image='images/q \"2\".png'}\n\nx\n\n## D\n\nx\n"
    header = []
    slides = reveal(tmp_path, "ncar", "background-image: images/p.jpg", body, header)
    style = [h for h in header if "--engine-ground-" in h]
    assert style == ['<style>html:root { --engine-ground-1: url("images/p.jpg"); '
                     '--engine-ground-2: url("images/q \\"2\\".png"); }</style>'], header
    used = [s.split("var(--engine-ground-", 1)[1][0] for s in slides]
    assert used == ["1", "1", "2", "1"], used
    assert not any("images/" in s or "<img" in s for s in slides), "a file named on a slide"


def test_css():
    """livery.css paints no art on an overridden slide, and its band rules name the content picture once
    (css_files_once): no url() in the scss, none written by the filter."""
    import re
    from conftest import ENGINE
    assert "url(" not in (ENGINE / "engine-revealjs.scss").read_text()
    for name in ("nasa-ccp", "nasa-jsc-eg", "cu"):
        css = (ROOT / "liveries" / name / "build" / "livery.css").read_text()
        art = next(l for l in css.splitlines() if "section.slide.level2:not(" in l and "background:" in l)
        assert ":not(.engine-ground-none):not(.engine-ground-own)" in art
        bands = re.findall(r"\.engine-ground-band-(\w+) \{ top: ([\d.]+)px; height: ([\d.]+)px;", css)
        j = json.loads((ROOT / "liveries" / name / "build" / "livery.json").read_text())
        want = [(n, f"{round(b[1] * 900, 1):g}", f"{round(b[3] * 900, 1):g}") for n, b in (j["art"].get("bands") or {}).items()]
        assert sorted(bands) == sorted(want), (name, bands)
        if want:
            rule = next(l for l in css.splitlines() if ".engine-ground-band {" in l)
            assert "var(--engine-file-" in rule and "background-size: 1600px 900px" in rule


def test_deck_keys_leave_the_metadata(tmp_path):
    """The deck's keys come off the metadata once read: pandoc's beamer template makes a document's
    background-image every frame's \\usebackgroundtemplate (the theme's background gone)."""
    body = r"""
local doc = pandoc.read(io.read("a"), "markdown")
C.grounds(doc.blocks, doc.meta, { roles = { foreground = "#000000" }, blends = {} }, 2, "t", function() end)
print(tostring(doc.meta["background-image"]) .. " " .. tostring(doc.meta["background-color"]) .. " " .. tostring(doc.meta.title ~= nil))
"""
    out, _ = lua_common(tmp_path, body, deck("title: t\nbackground-image: none\nbackground-color: \"#ffffff\"", "## A\n\nx\n"))
    assert out.split() == ["nil", "nil", "true"]


def test_pptx(tmp_path, pandoc_deck):
    """The pptx step under nasa-jsc-eg: the overridden slide's master hidden, its picture cover-cropped
    (an integer srcRect, Keynote's and PowerPoint's rule), the livery's two bands cropped from the
    content art, the furniture redrawn at the back; the slide after it (=livery) untouched; no
    decimal anywhere in the slide's XML attributes."""
    import re
    import shutil
    import zipfile
    from pptx import Presentation
    from conftest import run_steps, slide_layout_shim
    livery = ROOT / "liveries" / "nasa-jsc-eg"
    (tmp_path / "images").mkdir()
    shutil.copy(ROOT / "decks" / "sample" / "images" / "gallery-4.jpg", tmp_path / "images" / "my photo.jpg")
    md = ("---\ntitle: t\nbackground-image: none\n---\n\n## Own {background-image=\"images/my photo.jpg\"}\n\n- x\n\n"
          "## Back {background-image=livery}\n\n- y\n")
    pandoc_deck(tmp_path, md, "t.pptx", "--slide-level", "2", "--reference-doc", str(livery / "template.pptx"),
                "--lua-filter", str(slide_layout_shim(tmp_path)), "-M", f"livery={livery}")
    run_steps(tmp_path / "t.pptx", ["slide_layout"], livery)
    prs = Presentation(tmp_path / "t.pptx")
    _, own, back = prs.slides
    assert own._element.get("showMasterSp") == "0" and back._element.get("showMasterSp") is None
    names = [s.name for s in own.shapes]
    assert names[:6] == ["Ground", "Ground band footer", "Ground band header", "Ground rule", "Ground signoff", "Ground logo"], names
    assert not any(s.name.startswith("Ground") for s in back.shapes)
    pic = own.shapes[0]
    assert pic.left == 0 and pic.top == 0 and pic.width == prs.slide_width and pic.height == prs.slide_height
    assert pic.crop_left == pic.crop_right == 0 and pic.crop_top == pic.crop_bottom > 0, "3:2 on 16:9: cropped top and bottom"
    header = next(s for s in own.shapes if s.name == "Ground band header")
    assert header.top == 0 and header.crop_bottom == round(1 - 0.1853, 5)
    assert not any("engine-ground" in s.notes_slide.notes_text_frame.text for s in prs.slides if s.has_notes_slide)
    with zipfile.ZipFile(tmp_path / "t.pptx") as z:
        xml = z.read("ppt/slides/slide2.xml").decode()
    assert re.search(r'<a:srcRect t="\d+" b="\d+"/>', xml), "an integer cover crop"
    assert not re.search(r'="-?\d+\.\d+"', xml), "a decimal attribute"


def test_pptx_color_and_none(tmp_path, pandoc_deck):
    """A color is a full-slide rectangle at the back, under the picture; none alone draws no ground shape
    (the master's background shows) but still hides the master and redraws the furniture (ncar: tab,
    rule, logo)."""
    from pptx import Presentation
    from conftest import run_steps, slide_layout_shim
    livery = ROOT / "liveries" / "ncar"
    md = "---\ntitle: t\n---\n\n## A {background-color=surface}\n\n- x\n\n## B {background-image=none}\n\n- y\n"
    pandoc_deck(tmp_path, md, "t.pptx", "--slide-level", "2", "--reference-doc", str(livery / "template.pptx"),
                "--lua-filter", str(slide_layout_shim(tmp_path)), "-M", f"livery={livery}")
    run_steps(tmp_path / "t.pptx", ["slide_layout"], livery)
    _, a, b = Presentation(tmp_path / "t.pptx").slides
    j = json.loads((livery / "build" / "livery.json").read_text())
    color = a.shapes[0]
    assert color.name == "Ground color" and str(color.fill.fore_color.rgb) == j["roles"]["surface"].lstrip("#").upper()
    assert [s.name for s in b.shapes][:3] == ["Ground tab", "Ground rule", "Ground logo"]
    assert b._element.get("showMasterSp") == "0"


def test_added_references_slide(tmp_path, pandoc_deck):
    """A deck that cites without a References slide gets one added (C.ensure_refs()), and the deck's
    ground reaches it in every format: each filter adds the slide before grounds() walks the deck."""
    from conftest import slide_layout_shim
    from test_beamer_filter import beamer
    front = "title: t\nbackground-image: none\nbibliography: refs.bib"
    body = "## Cites\n\n- A claim [@hamming1962].\n"
    tex, _ = beamer(tmp_path, f"---\n{front}\n---\n\n{body}")
    frames = [l for l in tex.splitlines() if l.startswith("\\begin{frame}")]
    assert len(frames) == 2 and "{References}" in frames[1], frames
    assert all("engineground={none}" in f for f in frames), frames
    cites, refs = reveal(tmp_path, "ncar", front, body)
    assert "engine-ground-none" in cites.split(">", 1)[0] and "engine-ground-none" in refs.split(">", 1)[0]
    parts = pandoc_deck(tmp_path, f"---\n{front}\n---\n\n{body}", "t.pptx", "--slide-level", "2",
                        "--lua-filter", str(slide_layout_shim(tmp_path)))
    notes = [v.decode() for k, v in sorted(parts.items()) if k.startswith("ppt/notesSlides/notesSlide")]
    assert len(notes) == 2 and all("engine-ground: none" in n for n in notes), [n[-300:] for n in notes]
