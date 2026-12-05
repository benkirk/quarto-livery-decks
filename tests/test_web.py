"""The HTML's own copies of a livery's files (build/web/, livery_build.web_plan(), #184): every
bundled font as WOFF2 in the build of the livery that owns it, every logo the HTML shows at twice
its largest display width, livery.css naming the copies, and the stamp `livery build --check`
compares."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

from conftest import ROOT, flavor, run


def test_copies(livery):
    """Each planned copy is there and is what its stamp says: a WOFF2 font for every bundled font
    file, in its owner's build/web/; a PNG logo at its planned width, narrower than its file and
    at least twice as wide as it shows."""
    import livery_build
    j = json.loads((livery / "build" / "livery.json").read_text())
    web = j["web"]
    fonts = [f["path"] for font in j["typography"].get("fonts", []) for f in font.get("files", [])]
    assert set(fonts) <= set(web), "a bundled font with no WOFF2 copy"
    shown = livery_build._shown_widths(j, livery)
    for src, w in web.items():
        copy = livery / w["file"]
        assert copy.exists(), copy
        if src in fonts:
            assert copy.read_bytes()[:4] == b"wOF2", f"{copy} is not WOFF2"
            assert livery_build._owner(copy, livery) == livery_build._owner(livery / src, livery), "a font's copy in its owner's build"
        else:
            with Image.open(copy) as im, Image.open(livery / src) as orig:
                assert im.width == w["width"] < orig.width, (src, im.width, w["width"], orig.width)
                assert im.height == round(orig.height * im.width / orig.width), f"{src}: aspect"
            assert w["width"] >= 2 * shown[src], src


def test_css_names_the_copies(livery):
    """livery.css's faces are the WOFF2 copies, and the file names it uses are the copies' (a logo's
    copy keeps its name, so only the attached file changes)."""
    j = json.loads((livery / "build" / "livery.json").read_text())
    css = (livery / "build" / "livery.css").read_text()
    faces = re.findall(r"@font-face \{[^}]*\}", css)
    assert faces and all('format("woff2")' in f for f in faces), "a face that is not its WOFF2 copy"
    copies = {Path(w["file"]).name for w in j["web"].values()}
    for name in re.findall(r'url\("([^"]+)"\)', re.sub(r"@font-face \{[^}]*\}", "", css)):
        if Path(name).suffix == ".png":
            assert name in copies or not any(Path(src).name == name for src in j["web"]), name


def test_stamp(tmp_path):
    """--check sees a changed logo (the stamp is the source's hash), a missing copy, and a copy the
    plan no longer names is removed by the next build. A build writes only the copies whose stamp
    changed or that are missing: their bytes are the host's brotli's and Pillow's, so rewriting all
    of them would change every file on another host for no change of a source."""
    d = tmp_path / "liveries" / "ncar"
    shutil.copytree(ROOT / "liveries" / "ncar", d, ignore=shutil.ignore_patterns("*.pptx", "reference"))
    assert run("build", "--check", d).returncode == 0
    font = d / "build" / "web" / "Poppins-Regular.woff2"
    font.write_bytes(font.read_bytes() + b"another host's bytes")   # same stamp, other bytes
    kept = font.read_bytes()
    r = run("build", d)
    assert r.returncode == 0 and "build/web/" not in r.stdout, "a build with no source changed wrote a copy:\n" + r.stdout
    logo = d / "logos" / "NSF-NCAR_Logo_FullColor_RGB.png"
    with Image.open(logo) as im:
        im.rotate(180).save(logo)
    r = run("build", "--check", d)
    assert r.returncode == 1 and "stale: " + str(d / "build" / "livery.json") in r.stdout, r.stdout
    r = run("build", d)
    assert r.returncode == 0
    wrote = [ln for ln in r.stdout.splitlines() if "build/web/" in ln]
    assert len(wrote) == 1 and wrote[0].endswith(logo.name), f"the changed logo's copy alone: {wrote}"
    assert font.read_bytes() == kept, "a copy under its stamp was rewritten"
    (d / "build" / "web" / "Poppins-Bold.woff2").unlink()
    r = run("build", "--check", d)
    assert r.returncode == 1 and "Poppins-Bold.woff2 missing" in r.stdout, r.stdout
    (d / "build" / "web" / "stray.png").write_bytes(b"")
    assert run("build", d).returncode == 0
    assert not (d / "build" / "web" / "stray.png").exists() and (d / "build" / "web" / "Poppins-Bold.woff2").exists()


def test_flavor_wears_its_parents_fonts(tmp_path):
    """A flavor's fonts are its parent's files, so their copies are the parent's build's, named as
    the fonts are (../ncar/build/web/...); the flavor's build writes none of them."""
    d = flavor(tmp_path, "mine", "")
    r = run("build", d)
    assert r.returncode == 0, r.stderr
    web = json.loads((d / "build" / "livery.json").read_text())["web"]
    font = web["../ncar/fonts/Poppins-Bold.ttf"]
    assert font["file"] == "../ncar/build/web/Poppins-Bold.woff2", font
    assert not any(p.suffix == ".woff2" for p in (d / "build" / "web").glob("*")), "a parent's font copied into the flavor"


def test_site_index_wears_the_copies(tmp_path):
    """`make site`'s index page (site_index.py) copies the base family's WOFF2 copies to fonts/ and
    names them, as the decks beside it do: ncar's own, and a flavor's from its parent's build."""
    (tmp_path / "talk.qmd").write_text("---\ntitle: Talk\n---\n")
    for name in ("ncar", "ucar"):
        site = tmp_path / name
        r = subprocess.run([sys.executable, str(ROOT / "common" / "utils" / "site_index.py"), "--out", str(site), "talk"],
                           cwd=tmp_path, env={**os.environ, "LIVERY_DIR": str(ROOT / "liveries" / name)},
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-400:]
        copied = sorted(p.name for p in (site / "fonts").iterdir())
        assert copied and all(n.endswith(".woff2") for n in copied), f"{name}: {copied}"
        page = (site / "index.html").read_text()
        assert page.count(' format("woff2")') == len(copied) and "url(fonts/Poppins-Regular.woff2)" in page, name
