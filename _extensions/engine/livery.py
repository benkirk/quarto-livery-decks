#!/usr/bin/env python3
"""The `livery` command, everything a livery owner does, and the reader of a livery's resolved
truth, build/livery.json, for the template builder, the checks, the pptx post-render steps and
the framework's scripts.

    livery new <dir> [--from <deck.pptx>] [--extends <name>]   scaffold a livery (livery_new.py)
    livery inspect <deck.pptx> [-o report.md] [--media DIR]     report on a reference deck
    livery build <dir>... [--check]     _brand.yml + livery.yml -> build/, validated (livery_build.py)
    livery template <dir> [-o FILE]     build/livery.json -> template.pptx (livery_template.py)
    livery check <dir>... [--swatch DIR] [--qa]   the livery's checks; --qa then the quickstart's make qa
    livery all <dir>... [--qa]          build, template, check: the onboarding loop
    livery zip <dir> -o <zip> [--starter FILE] [--photo FILE]   the Overleaf project: the starter and the cookbook (overleaf_zip.py)
    livery zip --charts <dir> -o <zip>  the charts bundle for matplotlib (mpl_zip.py)
    livery schema --doc [-o FILE] [--check]   livery.yml's reference from its schema
    livery deps|mono|figsize <dir>      for Make.common: the files a deck build reads, the code
                                        face's family, the plots' default size ("<w> <h>" inches)

`livery` is this file: `python3 <framework>/_extensions/engine/livery.py`, or the framework's
`make livery LIVERY=<name>` (or LIVERY_DIR=), which runs `livery all`. The subcommands import
their modules only when run, so `zip` needs nothing beyond Python and the engine.

    import livery as livery_mod     load, color, hex, scheme, blend, mix, font_file, mark, files

The reader's directory comes from the argument, else $LIVERY_DIR (exported by the framework's
Make.common), else a `_livery` link in the current directory. `deps` prints
build/livery.{json,sty,css,theme,mplstyle,gp}, the template, every file the data names (the
parent's too) and the HTML's copies (build/web/, livery.json `web`), joined to the directory as given, and warns when another engine version wrote
build/; deps, mono and figsize print nothing when build/livery.json is missing."""

import json
import math
import os
import sys
from pathlib import Path


# the pptx template's space before a body paragraph, as a share of the body type: the first list
# level, then the deeper ones (livery_template.py writes it as a:spcBef; the steps that cut a box
# to its measured text add the same, pptx_steps/measure.py)
SPC_BEFORE = (0.5, 0.3)
# the template's body indent (a:lvl1pPr marL, the bullet's), points on its 540 pt canvas: the
# template builder writes it, and measure.py takes it off a text box's width
BODY_INDENT_PT = 18
# the bands of art.content that are furniture (art.content-bands), in their drawing order (livery.json's
# keys are sorted: a drawer walks this): header, the strip above the body (to frametitle.body); footer,
# the strip under it (from geometry.body-bottom); an entry {header: 0.19} or {footer: 0.95} its band's
# own cut, where the picture's furniture ends short of the body. engine-revealjs.lua restates it
# (tests/test_cli.py holds the two together)
CONTENT_BANDS = ("header", "footer")
# a light livery's dark content slide ({.brand-dark}): the roles and blends it swaps, light -> dark
# (its text, muted text, accents and table blends); a box with a fill of its own keeps the light
# ones. livery_build writes livery.css's and livery.sty's swaps from it, the pptx steps their inks
DARK_SWAP = {"foreground": "on-dark", "muted": "dark-muted", "primary-contrast": "secondary", "primary": "secondary",
             "table-rule": "dark-rule", "table-band": "dark-band"}


def livery_dir(path: str | os.PathLike | None = None) -> Path:
    for candidate in (path, os.environ.get("LIVERY_DIR"), "_livery"):
        if candidate and Path(candidate).is_dir():
            return Path(candidate).resolve()
    raise FileNotFoundError("no livery: pass a directory, export LIVERY_DIR, or run where _livery links")


def load(path: str | os.PathLike | None = None) -> dict:
    d = livery_dir(path)
    f = d / "build" / "livery.json"
    if not f.exists():
        raise FileNotFoundError(f"{f} missing: run livery build {d}")
    data = json.loads(f.read_text())
    data["dir"] = str(d)
    return data


def mix(a: str, b: str, share: float) -> str:
    """Sass mix(): a's share of each channel plus b's remainder, rounded; '#RRGGBB' in and out."""
    pairs = zip(bytes.fromhex(a.lstrip("#")), bytes.fromhex(b.lstrip("#")))
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02X}" for x, y in pairs)


def linear(c: float) -> float:
    """An sRGB channel in 0..1 as linear light (IEC 61966-2-1; WCAG's 0.03928 is the same on 8-bit
    channels: none falls between it and 0.04045)."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(hexv: str) -> tuple[int, int, int]:
    """'#RRGGBB' as its three 0..255 channels (a pixel's, PIL's)."""
    return tuple(bytes.fromhex(hexv.lstrip("#")))


def luminance(hexv: str) -> float:
    """WCAG relative luminance of '#RRGGBB'."""
    r, g, b = (linear(x / 255) for x in bytes.fromhex(hexv.lstrip("#")))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    """WCAG 2 contrast ratio of two '#RRGGBB' colors."""
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def color(livery: dict, role: str) -> str:
    """A role's hex without '#', as the pptx scripts write it."""
    return livery["roles"][role].lstrip("#").upper()


def hex(livery: dict, value: str) -> str:
    """A role's or a blend's, or a '#RRGGBB' value's, six digits upper: the one color form the pptx
    steps write (a box's color in livery.json is a hex, a role= attribute a role)."""
    if not value.startswith("#"):
        value = livery["roles"].get(value) or livery["blends"][value]
    return value.lstrip("#").upper()


def scheme(livery: dict, slot: str) -> str:
    """The hex of a theme1.xml scheme slot (dk2, accent4, ...; design section 4)."""
    return livery["pptx"]["scheme"][slot].lstrip("#").upper()


def blend(livery: dict, key: str) -> str:
    """The hex of a blend `livery build` derived from the roles (table-rule, caution-fill, ...)."""
    return livery["blends"][key].lstrip("#").upper()


def type_pt(livery: dict, role: str, height_pt: float | None = None) -> float:
    """A text role's size in points on the livery's pptx canvas (livery.json type: whole or half
    points, livery_build.py TYPE and livery.yml type:); on a slide height_pt tall, scaled to it."""
    t = livery["type"]
    pt = t["roles"][role]["pt"]
    return pt if height_pt is None else pt * height_pt / t["canvas"]["h"]


def canvas_scale(livery: dict) -> float:
    """The livery's canvas height over the 540 pt (7.5 in) one the absolute lengths in the
    post-processors were drawn for (indents, pads, gaps): multiply them by it."""
    return livery["type"]["canvas"]["h"] / 540


def half_pt(pt: float) -> float:
    """A size to the nearest half point, as every computed pptx size is (scale=, the deck's step)."""
    return math.floor(pt * 2 + 0.5) / 2   # halves up, not to even


def font_file(livery: dict, family: str, weight: int = 400, italic: bool = False) -> Path:
    """The TTF of one face of a brand.yml font family, resolved against the livery directory."""
    for font in livery["typography"]["fonts"]:
        if font.get("family") != family:
            continue
        for f in font.get("files", []):
            if f.get("weight", 400) == weight and (f.get("style") == "italic") == italic:
                return Path(livery["dir"]) / f["path"]
    raise FileNotFoundError(f"livery {livery['name']}: no {family} file at weight {weight}"
                            f"{' italic' if italic else ''}")


def web_file(livery: dict, path: str) -> str:
    """The file the HTML shows for a bundled one (a font, a logo), relative to the livery dir: its
    build/web/ copy when livery.json web names one (livery_build.web_plan()), else the file itself."""
    w = (livery.get("web") or {}).get(path)
    return w["file"] if w else path


def mark(livery: dict, role: str, kind: str = "logo") -> str | None:
    """The image of the mark named kind (logo, signoff, any name geometry.marks wears) a field of this
    role wears, relative to the livery dir; None for a name no corner wears (logo is always there: the
    compositions' slot). A role marks: does not name wears primary's."""
    m = livery["marks"].get(role, livery["marks"]["primary"])
    return m.get(kind)


# the pptx layouts drawn from a composition (livery_template.py's, which the steps read back by
# layout name): layout -> (composition, its band variant)
FIELD_LAYOUTS = {"Title Slide": ("title", "title-band"), "Title Slide (light)": ("title-light", None),
                 "Section Header": ("section", None), "Closing": ("closing", "closing-band"),
                 "Closing (light)": ("closing-light", None)}


def comp_of(layout: str, band: bool) -> str | None:
    """The composition a pptx layout is drawn from (a band livery's cover and closing are the
    band's), None for a content layout."""
    base, alt = FIELD_LAYOUTS.get(layout, (None, None))
    return alt if band and alt else base


def files(livery: dict) -> list[tuple[str, str]]:
    """Every livery-relative file the data names, with what names it; a logo's or art file's
    same-named .pdf (which LaTeX picks) too, when it exists."""
    d = Path(livery["dir"])
    out = []
    for font in livery["typography"].get("fonts", []):
        out += [(f["path"], f"font {font['family']}") for f in font.get("files", [])]
    images = [(img["path"], f"logo {k}") for k, img in livery["logo"].get("images", {}).items()]
    for role, m in livery.get("marks", {}).items():
        images += [(path, f"marks {role} {k}") for k, path in m.items()]
    images += [(v, f"art {kind}") for kind, v in (livery.get("art") or {}).items() if isinstance(v, str)]
    for path, what in images:
        out.append((path, what))
        pdf = Path(path).with_suffix(".pdf")
        if pdf.as_posix() != path and (d / pdf).exists():
            out.append((pdf.as_posix(), what + " (pdf)"))
    pptx = livery["pptx"]
    out.append((pptx.get("template", "template.pptx"), "pptx template"))
    if "fonts" in pptx:
        family = pptx["typeface"].lower().replace(" ", "")
        out += [(f"{pptx['fonts']}/{family}-{face}.fntdata", "pptx font blob") for face in ("regular", "bold", "italic", "bolditalic")]
    return out


def engine_version() -> str:
    """The engine's one version, _extension.yml's."""
    import re
    return re.search(r"^version:\s*(\S+)", (Path(__file__).resolve().parent / "_extension.yml").read_text(), re.M)[1]


def deps(d: str) -> list[str]:
    if not (Path(d) / "build" / "livery.json").exists():
        return []
    lv = load(d)
    if lv.get("engine") != engine_version():   # Make.common runs this once a build: the warning's place
        by = f"engine {lv['engine']}" if lv.get("engine") else "an older engine"
        print(f"warning: {d}'s build/ was written by {by}, this is {engine_version()}: rebuild it with "
              f"`livery build {d}`", file=sys.stderr)
    rel = [f"build/livery.{x}" for x in ("json", "sty", "css", "theme", "mplstyle", "gp")] + [p for p, _ in files(lv)]
    rel += [w["file"] for w in lv.get("web", {}).values()]   # the HTML's copies (build/web/, a parent's fonts)
    return sorted({os.path.normpath(Path(d) / p) for p in rel if (Path(d) / p).exists()})


def mono(d: str) -> str:
    """The pptx's code face (pandoc's monofont, the pptx its only reader): pptx.code-typeface when the
    livery names one (an installed face, as the template's), else typography.monospace's family when
    the livery bundles its files (livery_build's mono_font()). HTML and PDF read typography.monospace."""
    if not (Path(d) / "build" / "livery.json").exists():
        return ""
    L = load(d)
    if (L.get("pptx") or {}).get("code-typeface"):
        return L["pptx"]["code-typeface"]
    import livery_build   # beside this file; only this command needs it (and PyYAML)
    return livery_build.mono_font(L)[0]


def figsize(d: str) -> str:
    """charts.figsize.full, the content area in canvas inches, as "<w> <h>"."""
    if not (Path(d) / "build" / "livery.json").exists():
        return ""
    return " ".join(str(v) for v in load(d)["charts"]["figsize"]["full"])


SAMPLE_MARKINGS = ("SAMPLE — CONTAINS NO CUI",
                   "SAMPLE MARKING — CONTAINS NO PROPRIETARY OR EXPORT-CONTROLLED DATA")
LOREM = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et "
         "dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex "
         "ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat "
         "nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit "
         "anim id est laborum. ")


def placeholders(d: str) -> str:
    """A metadata file (YAML) that puts sample text over the livery's default markings and cover
    notice, for the images we publish (Make.common's DECK_META; gallery.py): no screenshot of ours
    reads as a real restricted deck. Each strip with a default text gets a SAMPLE marking (the
    first a CUI one, the rest a legend), a default watermark SAMPLE, a cover notice its own shape
    in Lorem ipsum (the first paragraph a SAMPLE heading, a "(a)" label kept), so the layout is the
    real one's. Nothing for a livery without defaults."""
    import json
    import re
    L = load(d)
    meta = {}
    strips = {s["name"]: SAMPLE_MARKINGS[min(i, 1)] for i, s in enumerate(L.get("marking") or []) if s.get("text")}
    if strips:
        meta["marking"] = strips
    if (L.get("watermark") or {}).get("text"):
        meta["watermark"] = "SAMPLE"
    paras = next((c["fineprint"]["paragraphs"] for c in L.get("compositions", {}).values()
                  if (c.get("fineprint") or {}).get("paragraphs")), None)
    if paras:
        out = []
        for i, p in enumerate(paras):
            if i == 0:
                out.append("SAMPLE NOTICE — PLACEHOLDER TEXT")
                continue
            label = re.match(r"\(\w\)\s*", p)
            lead = "\\" + label.group(0) if label else ""   # escaped: "(a) " would start a markdown list
            text = (LOREM * (len(p) // len(LOREM) + 1))[:max(len(p) - len(lead), 20)]
            out.append(lead + text.rsplit(" ", 1)[0].rstrip(",") + ".")
        meta["fineprint"] = "\n\n".join(out)
    return json.dumps(meta, ensure_ascii=False, indent=1) + "\n" if meta else ""


def placeholders_to(d: str, f: Path) -> str:
    """placeholders() written to f: `DECK_META=<f, absolute>`, make's argument, or "" (nothing
    written) for a livery without defaults."""
    if not (meta := placeholders(d)):
        return ""
    f = f.resolve()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(meta)
    return f"DECK_META={f}"


ENGINE = Path(__file__).resolve().parent
QUICKSTART = ENGINE.parents[1] / "decks" / "quickstart"   # the framework's, for check --qa


def check_qa(d: Path) -> bool:
    """The quickstart deck's `make qa` under the livery: LIVERY=<name> for one of the framework's
    liveries, else LIVERY_DIR=<dir>; its default markings, if any, under placeholders() (the
    contact sheets are images we keep)."""
    import subprocess
    if not (QUICKSTART / "Makefile").exists():
        print(f"{d.name}: --qa needs the framework's decks/quickstart, not found at {QUICKSTART}")
        return False
    bundled = (ENGINE.parents[1] / "liveries" / d.name).resolve() == d.resolve()
    which = f"LIVERY={d.name}" if bundled else f"LIVERY_DIR={d.resolve()}"
    meta = placeholders_to(str(d), QUICKSTART / "_qa" / f"placeholders-{d.name}.yml")
    ok = subprocess.run(["make", "-C", str(QUICKSTART), "qa", which, *([meta] if meta else [])]).returncode == 0
    print(f"{d.name}: {'ok   ' if ok else 'FAIL '} make -C decks/quickstart qa {which}")
    return ok


def check_cmd(dirs: list[Path], swatch: Path | None, qa: bool, verbose: bool = False) -> int:
    import livery_check
    bad = 0
    for d in dirs:
        ok = livery_check.check([d], swatch or (QUICKSTART / "_qa" if qa else None), verbose)
        if ok and qa:
            ok = check_qa(d)
        bad |= not ok
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="livery", description="Everything a livery owner does (livery.py).")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="command")
    p = sub.add_parser("new", help="scaffold a livery directory")
    p.add_argument("dir", type=Path)
    p.add_argument("--from", dest="deck", type=Path, metavar="DECK", help="a reference deck (.pptx) to seed it from")
    p.add_argument("--extends", metavar="NAME", help="make a flavor of the livery NAME beside it")
    p = sub.add_parser("inspect", help="report on a reference deck")
    p.add_argument("deck", type=Path)
    p.add_argument("-o", "--output", type=Path, help="write the report here (default: stdout)")
    p.add_argument("--media", type=Path, metavar="DIR", help="extract the deck's pictures into DIR")
    p = sub.add_parser("build", help="write build/ from _brand.yml and livery.yml")
    p.add_argument("dirs", nargs="+", type=Path)
    p.add_argument("--check", action="store_true", help="exit 1 if a committed build/ is stale")
    p = sub.add_parser("template", help="build template.pptx from build/livery.json")
    p.add_argument("dir", type=Path)
    p.add_argument("-o", "--output", type=Path, help="default: <dir>/template.pptx")
    p = sub.add_parser("check", help="the livery's checks")
    p.add_argument("dirs", nargs="+", type=Path)
    p.add_argument("--swatch", type=Path, metavar="DIR", help="write the chart colors' contact sheet into DIR")
    p.add_argument("--qa", action="store_true", help="then the quickstart deck's make qa under the livery")
    p.add_argument("-v", "--verbose", action="store_true", help="print every check, not only warnings and failures")
    p = sub.add_parser("all", help="build, template, check")
    p.add_argument("dirs", nargs="+", type=Path)
    p.add_argument("--qa", action="store_true", help="then the quickstart deck's make qa under the livery")
    p.add_argument("-v", "--verbose", action="store_true", help="print every check, not only warnings and failures")
    p = sub.add_parser("zip", help="the Overleaf project, or with --charts the charts bundle")
    p.add_argument("dir", type=Path)
    p.add_argument("-o", "--output", type=Path, required=True)
    p.add_argument("--charts", action="store_true", help="the charts bundle for matplotlib")
    p.add_argument("--starter", type=Path, help="the Overleaf starter (default: the engine's talk.tex)")
    p.add_argument("--photo", type=Path, help="the Overleaf title and photo-slide picture")
    p = sub.add_parser("schema", help="livery.yml's reference from its schema")
    p.add_argument("--doc", action="store_true", required=True)
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--check", action="store_true", help="exit 1 if the file is not the schema's")
    for name, help in (("deps", "the files a deck build reads (Make.common)"),
                       ("mono", "the code face's family, or nothing"), ("figsize", "the plots' default size")):
        sub.add_parser(name, help=help).add_argument("dir")
    p = sub.add_parser("placeholders", help="sample text over the default markings, for published images (DECK_META)")
    p.add_argument("dir")
    p.add_argument("-o", "--output", type=Path, help="write it here and print DECK_META=<file> (default: stdout)")
    a = ap.parse_args(argv)

    if a.cmd == "new":
        import livery_new
        livery_new.new(a.dir, a.deck, a.extends)
    elif a.cmd == "inspect":
        import livery_inspect
        livery_inspect.inspect(a.deck, a.output, a.media)
    elif a.cmd == "build":
        import livery_build
        return livery_build.build(a.dirs, a.check)
    elif a.cmd == "template":
        import livery_template
        livery_template.write(a.dir, a.output)
    elif a.cmd == "check":
        return check_cmd(a.dirs, a.swatch, a.qa, a.verbose)
    elif a.cmd == "all":
        import livery_build
        import livery_template
        for d in a.dirs:
            first = not (d / "template.pptx").exists()
            if livery_build.build([d], template_note=False):   # the template comes next
                return 1
            livery_template.write(d)
            if first:   # a new flavor's build named its parent's template; now it has its own
                livery_build.build([d], template_note=False)
        return check_cmd(a.dirs, None, a.qa, a.verbose)
    elif a.cmd == "zip":
        if a.charts:
            if a.starter or a.photo:
                ap.error("--starter and --photo are the Overleaf zip's, not --charts'")
            import mpl_zip
            mpl_zip.write(a.dir, a.output)
        else:
            import overleaf_zip
            overleaf_zip.write(a.dir, a.output, *([a.starter] if a.starter else []), photo=a.photo)
    elif a.cmd == "schema":
        import livery_schema
        return livery_schema.write_doc(a.output or livery_schema.REFERENCE, a.check)
    elif a.cmd == "placeholders":
        if not a.output:
            print(placeholders(a.dir), end="")
        elif meta := placeholders_to(a.dir, a.output):
            print(meta)
    else:
        print({"deps": lambda d: " ".join(deps(d)), "mono": mono, "figsize": figsize}[a.cmd](a.dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
