"""Compile a deck written on the theme's LaTeX layer (latex/authoring.md): cards on keys, strips,
status lists, columns, a caution box, a note, a scale group, steps, a timeline, the marking and
an unnumbered divider.

    python3 -m pytest tests/test_latex.py

A small deck on every environment (a status list nested in a status list among them, which once
looped TeX) compiles with XeLaTeX through latexmk, TEXINPUTS and TTFONTS set as latex/Makefile
sets them (the theme, the liveries and the root), and its log has no Overfull line; the frame
whose pick moves (`pick=<2>`) is two pages, and the frame whose step holds an `\\uncover<2->`; a
`role=` that is neither a role nor a color leaves the theme's warning in the log and takes the
default; the marking is on every page; a quote reads with its attribution, in a card too; an unnumbered divider has no eyebrow and leaves the count alone; the agenda lists the numbered
sections, a hand subtitle under its title, the Backup not; a third card or step on a row opened for two is the share
error; a gallery under its caption line, a bare [enginefull] frame filled with one, and four images on
three cells or thirteen in all the gallery's errors; on a dark frame the lead, the strips and the
caution body keep the livery's text on their light fills, read off the page. A deck's own ground (\\engineground{none} in the
preamble, engineground= and enginegroundcolor= on a frame) read off the pages under cu and nasa-ccp's band. A second deck cites with biblatex (author-year, bibtex, as the cookbook): the citation reads
on its frame, `\footcite` sets beamer's footnote there, the entries are on the References frame,
and its log has no Overfull line; skipped without biblatex. Skipped without xelatex (CI's latex
job runs in the image, which has TeX).
"""

import os
import re
import shutil
import subprocess

import pytest

from conftest import ENGINE, ROOT

TEXENV = {"TEXINPUTS": f"{ENGINE}//:{ROOT}/liveries//:{ROOT}/:", "TTFONTS": f"{ROOT}/:{ROOT}/liveries//:{ENGINE}//:"}

DECK = r"""
\documentclass[aspectratio=169]{beamer}
\usetheme[livery=liveries/ncar,fonts=bundled]{Engine}
\enginemarking{TEST MARKING}
\begin{document}
\begin{frame}{Lead and cards}
\begin{enginelead}\textbf{Three ways.} Each trades one thing for another.\end{enginelead}
\begin{enginecards}{3}
\begin{enginecard}[pick]{OPTION 1}{A sub-line}
\enginelabel{Local investment}\enginebig{\$20M}
\begin{enginestrip}[role=accent]A strip in the card\end{enginestrip}
\begin{enginestatus}
\done Done thing
\warn<2-> Risky thing
\fail Failed thing
\item A plain item
\end{enginestatus}
\end{enginecard}
\begin{enginecard}[role=secondary,pick=<2>]{OPTION 2}{}
A body, the glyph in a line: \engineglyph{done}
\end{enginecard}
\begin{enginecard}[solid,role=nonesuch]{OPTION 3}{A sub-line}
On a solid card.
\begin{enginestatus}
\fail Failed, with a status list under it
  \begin{enginestatus}
  \warn Nested warn
  \done Nested done
  \end{enginestatus}
\done Done again
\end{enginestatus}
\end{enginecard}
\end{enginecards}
\end{frame}
\begin{frame}{Columns}
\begin{enginecolumns}{2,1}
\enginecolumn The wide column.
\enginecolumn The narrow one.
\end{enginecolumns}
\end{frame}
\begin{frame}[c]{Caution}
\begin{enginescale}{1.15}\begin{enginecaution}Careful.\end{enginecaution}\end{enginescale}
\enginenote{A note under it.}
\end{frame}
\begin{frame}{Steps and a timeline}
\begin{enginesteps}[role=secondary]{3}
\begin{enginestep}{Propose} A one-page case. \end{enginestep}
\begin{enginestep}{Pilot} Six weeks. \par A second line. \uncover<2->{Overlays work.} \end{enginestep}
\begin{enginestep}{Scale} The allocation follows the pilot's numbers. \end{enginestep}
\end{enginesteps}
\begin{enginetimeline}{3}
\enginemilestone[done]{Q1 2025}{Proposal accepted}
\enginemilestone{Q3 2025}{Pilot complete}
\enginemilestone{2026}{Full allocation}
\end{enginetimeline}
\end{frame}
\begin{frame}{Steps from four}
\begin{enginesteps}[start=4]{2}
\begin{enginestep}{Review} The board reads it. \end{enginestep}
\begin{enginestep}{Decide} Yes or no. \end{enginestep}
\end{enginesteps}
\end{frame}
\begin{frame}{A quote}
\begin{enginequote}[role=accent]{R. Hamming, 1962}
The purpose of computing is insight, not numbers.
\end{enginequote}
\begin{enginequote}{}
No attribution, its own color.
\end{enginequote}
\begin{enginecards}{2}
\begin{enginecard}{IN A CARD}{}
\begin{enginequote}[role=nosuchrole]{Them}A quote in a card.\end{enginequote}
\end{enginecard}
\begin{enginecard}{OTHER}{}Text.\end{enginecard}
\end{enginecards}
\end{frame}
\begin{frame}{Pictured cards}
\begin{enginecards}{2}
\begin{enginecard}{PICTURED}{}
\includegraphics[width=\linewidth]{g1.png}
\enginenote{A caption.}
A line under it.
\end{enginecard}
\begin{enginecard}{OTHER}{}Text.\end{enginecard}
\end{enginecards}
\end{frame}
\begin{frame}[enginedark]{Dark}
\begin{itemize}\item A list item with \texttt{inline code}\end{itemize}
\begin{enginestatus}\done Done\fail Failed\end{enginestatus}
\begin{enginecards}{2}\begin{enginecard}{CARD}{}\enginelabel{A label} On its own fill.\end{enginecard}
\begin{enginecard}{OTHER}{}Text.\end{enginecard}\end{enginecards}
\enginefootnotespring
\begin{enginefootnotes}\enginefootnote{†}{A footnote on the dark frame.}\end{enginefootnotes}
\end{frame}
\begin{frame}{Light again}Back on the background.\end{frame}
\sectionsubtitle{Its subtitle}
\section{Numbered}
\begin{frame}{In the section}A slide.\end{frame}
\enginesectionunnumbered{Backup}{A subtitle}
\section{Second}
\begin{frame}{Where we are}\engineagenda\end{frame}
\begin{frame}{A gallery}
\begin{enginegallery}[cols=3]
\engineimage[A wide one]{g1.png}
\engineimage{g2.png}
\engineimage{g3.png}
\end{enginegallery}
\end{frame}
\begin{frame}[enginefull]
\enginefullcaption{The caption of the full gallery.}
\begin{enginegallery}[fit=cover]
\engineimage{g1.png}\engineimage{g2.png}\engineimage{g3.png}\engineimage{g1.png}
\end{enginegallery}
\end{frame}
\end{document}
"""

TOO_MANY_IMAGES = r"""
\documentclass[aspectratio=169]{beamer}
\usetheme[livery=liveries/ncar,fonts=bundled]{Engine}
\begin{document}
\begin{frame}{Four on three}
\begin{enginegallery}[cols=3,rows=1]
\engineimage{g1.png}\engineimage{g2.png}\engineimage{g3.png}\engineimage{g1.png}
\end{enginegallery}
\end{frame}
\end{document}
"""
THIRTEEN_IMAGES = TOO_MANY_IMAGES.replace("[cols=3,rows=1]", "").replace(
    r"\engineimage{g1.png}\engineimage{g2.png}\engineimage{g3.png}\engineimage{g1.png}", r"\engineimage{g1.png}" * 13)

TOO_MANY_STEPS = r"""
\documentclass[aspectratio=169]{beamer}
\usetheme[livery=liveries/ncar,fonts=bundled]{Engine}
\begin{document}
\begin{frame}{Three on two}
\begin{enginesteps}{2}
\begin{enginestep}{One} a \end{enginestep}
\begin{enginestep}{Two} b \end{enginestep}
\begin{enginestep}{Three} c \end{enginestep}
\end{enginesteps}
\end{frame}
\end{document}
"""

TOO_MANY = r"""
\documentclass[aspectratio=169]{beamer}
\usetheme[livery=liveries/ncar,fonts=bundled]{Engine}
\begin{document}
\begin{frame}{Three on two}
\begin{enginecards}{2}
\begin{enginecard}{One}{} a \end{enginecard}
\begin{enginecard}{Two}{} b \end{enginecard}
\begin{enginecard}{Three}{} c \end{enginecard}
\end{enginecards}
\end{frame}
\end{document}
"""


CITE = r"""
\documentclass[aspectratio=169]{beamer}
\usetheme[livery=liveries/ncar,fonts=bundled]{Engine}
\usepackage[style=authoryear,backend=bibtex]{biblatex}
\addbibresource{refs.bib}
\begin{document}
\begin{frame}{Citing sources}
MPAS runs on a C-grid \parencite{skamarock2012}; see \textcite{knuth84}.
A footnote citation\footcite{knuth84} at the foot.
\end{frame}
\begin{frame}[allowframebreaks]{References}
\printbibliography[heading=none]
\end{frame}
\end{document}
"""
BIB = """
@book{knuth84, author = {Knuth, Donald E.}, title = {The TeXbook}, publisher = {Addison-Wesley}, year = {1984}}
@article{skamarock2012, author = {Skamarock, William C. and Klemp, Joseph B.}, title = {A Multiscale
  Nonhydrostatic Atmospheric Model}, journal = {Monthly Weather Review}, volume = {140}, year = {2012}}
"""


def compile_tex(d, name: str, text: str):
    """latexmk on the deck written to d/name.tex: the completed process and the log's text."""
    (d / f"{name}.tex").write_text(text)
    r = subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
                       cwd=d, env={**os.environ, **TEXENV}, capture_output=True, text=True)
    log = d / f"{name}.log"
    return r, log.read_text(errors="replace") if log.exists() else ""


@pytest.fixture(scope="module")
def deck(tmp_path_factory):
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk: the LaTeX layer compiles only with TeX")
    d = tmp_path_factory.mktemp("latex")
    from PIL import Image   # the galleries' images: a wide, a tall and a square one
    for name, size, color in (("g1.png", (320, 120), "#0057C2"), ("g2.png", (90, 240), "#FFA300"), ("g3.png", (150, 150), "#00A650")):
        Image.new("RGB", size, color).save(d / name)
    r, log = compile_tex(d, "deck", DECK)
    assert r.returncode == 0, (r.stdout[-2000:], log[-3000:])
    return d, log


def pages(pdf) -> list[str]:
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout).group(1))
    return [subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
            for k in range(1, n + 1)]


def test_compiles_clean(deck):
    _, log = deck
    assert "Overfull" not in log, [l for l in log.splitlines() if l.startswith("Overfull")]


def test_pick_moves(deck):
    d, _ = deck
    texts = pages(d / "deck.pdf")
    assert len(texts) == 18, "the pick=<2> and the \\uncover<2-> frames are two pages, the other fourteen one each"
    assert all("Lead and cards" in t for t in texts[:2]) and "Columns" in texts[2] and "Caution" in texts[3]
    assert "Overlays work" not in texts[4] and "Overlays work" in texts[5], "an overlay inside a step"
    for t in texts[4:6]:   # the rail's text in reading order: titles, bodies, dates, labels
        assert all(w in t for w in ("Propose", "Six weeks.", "Scale", "Q1 2025", "Proposal accepted", "2026")), t
    assert "Review" in texts[6] and {"4", "5"} <= set(texts[6].split()), "start=4: the badges read 4 and 5"


def test_quote(deck):
    """enginequote: its lines and the attribution after "— " on the frame, none without one; in a
    card too; a role= that is neither a role nor a color warns and takes the bar's color."""
    d, log = deck
    t = " ".join(pages(d / "deck.pdf")[7].split())
    assert "The purpose of computing is insight, not numbers. — R. Hamming, 1962" in t, t
    assert "No attribution, its own color." in t and "— No" not in t
    assert "A quote in a card. — Them" in t, t
    assert "role=nosuchrole is not a role of the livery or a color" in " ".join(log.split()), "the warning"


def test_pictured_card(deck):
    """A picture in a card at \\linewidth (the card's body width) with an \\enginenote caption under it:
    the frame draws the picture and the caption, the card's line after it (test_compiles_clean: no
    Overfull, so the picture fits the card)."""
    d, _ = deck
    t = " ".join(pages(d / "deck.pdf")[8].split())
    assert "Pictured cards" in t and "A caption." in t and t.index("A caption.") < t.index("A line under it."), t
    out = subprocess.run(["pdfimages", "-list", "-f", "9", "-l", "9", str(d / "deck.pdf")], capture_output=True, text=True).stdout
    assert len([l for l in out.splitlines()[2:] if l.split()[2:3] == ["image"]]) >= 1, out


def test_dark_frame(deck):
    """[enginedark]: the page on the livery's dark role (ncar's #011837, read off the page's corner), its
    text there; the frame after it back on the background (the colors put back on reset)."""
    from PIL import Image
    d, _ = deck
    t = " ".join(pages(d / "deck.pdf")[9].split())
    assert t.replace("TEST MARKING", "").strip().startswith("Dark") and "inline code" in t and "A footnote on the dark frame." in t and "A LABEL" in t, t
    for page, want in ((10, (0x01, 0x18, 0x37)), (11, (0xFF, 0xFF, 0xFF))):
        subprocess.run(["pdftoppm", "-r", "20", "-f", str(page), "-l", str(page), "-png", str(d / "deck.pdf"), str(d / f"pg{page}")],
                       check=True)
        im = Image.open(next(d.glob(f"pg{page}*.png"))).convert("RGB")
        px = im.getpixel((im.width // 2, im.height // 2 + im.height // 4))
        assert all(abs(a - b) <= 3 for a, b in zip(px, want)), (page, px, want)
    assert "Light again" in pages(d / "deck.pdf")[10]


def test_dark_frame_on_a_dark_livery(tmp_path):
    """[enginedark] under nasa-dark (a dark livery, livery.sty's \\engine@mode dark) changes nothing:
    the page is the livery's background, as the frame without the key."""
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk")
    from PIL import Image
    tex = DECK.split("\\begin{document}")[0].replace("liveries/ncar", "liveries/nasa-dark")
    tex += "\\begin{document}\n\\begin{frame}[enginedark]{Dark}Text.\\end{frame}\n\\begin{frame}{Plain}Text.\\end{frame}\n\\end{document}\n"
    r, log = compile_tex(tmp_path, "dd", tex)
    assert r.returncode == 0, log[-2000:]
    px = []
    for page in (1, 2):
        subprocess.run(["pdftoppm", "-r", "20", "-f", str(page), "-l", str(page), "-png", str(tmp_path / "dd.pdf"), str(tmp_path / f"p{page}")], check=True)
        im = Image.open(next(tmp_path.glob(f"p{page}*.png"))).convert("RGB")
        px.append(im.getpixel((im.width // 2, im.height // 2 + im.height // 4)))
    assert px[0] == px[1], px


DARK_BOXES = r"""\begin{frame}[enginedark]{Dark boxes}
\begin{enginelead}LEADWORD on the lead fill.\end{enginelead}
\begin{enginestrip}STRIPWORD on the strip tint.\end{enginestrip}
\begin{enginestrip}[role=secondary]ROLEWORD on a secondary strip.\end{enginestrip}
\begin{enginecaution}CAUTIONWORD in the body.\begin{itemize}\item ITEMWORD in a list\end{itemize}\end{enginecaution}
\begin{enginequote}{}QUOTEWORD on the dark role.\end{enginequote}
\end{frame}
"""


def test_dark_frame_boxes(tmp_path):
    """On an [enginedark] frame the lead, a strip and the caution body keep the livery's text on
    their light fills (once on-dark there, invisible); the quote, unfilled, stays on-dark. Read off
    the page: the darkest pixel in each word's box is dark, the quote's brightest light."""
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk")
    from PIL import Image
    tex = DECK.split("\\begin{document}")[0] + "\\begin{document}\n" + DARK_BOXES + "\\end{document}\n"
    r, log = compile_tex(tmp_path, "db", tex)
    assert r.returncode == 0, log[-2000:]
    dpi = 100
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", str(tmp_path / "db.pdf"), str(tmp_path / "db")], check=True)
    im = Image.open(tmp_path / "db.png").convert("L")
    words = subprocess.run(["pdftotext", "-bbox", str(tmp_path / "db.pdf"), "-"], capture_output=True, text=True).stdout
    for word in ("LEADWORD", "STRIPWORD", "ROLEWORD", "CAUTIONWORD", "ITEMWORD", "QUOTEWORD"):
        m = re.search(rf'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">{word}<', words)
        assert m, word
        lo, hi = im.crop(tuple(round(float(v) * dpi / 72) for v in m.groups())).getextrema()
        assert (hi > 200) if word == "QUOTEWORD" else (lo < 100), (word, lo, hi)


def test_unnumbered_divider(deck):
    """\\enginesectionunnumbered draws a divider outside the count: no eyebrow, its subtitle, and
    the next \\section is still section 2."""
    d, _ = deck
    texts = pages(d / "deck.pdf")[11:]
    words = [" ".join(t.replace("TEST MARKING", "").split()) for t in texts]
    assert words[0] == "SECTION 1 Numbered Its subtitle" and "In the section" in words[1], words
    assert words[2] == "Backup A subtitle", words[2]
    assert words[3] == "SECTION 2 Second", words[3]


def test_agenda(deck):
    """\\engineagenda: the numbered sections from beamer's table of contents (latexmk's second run),
    each once, a hand author's \\sectionsubtitle under its title (the aux file's copy), the
    unnumbered Backup absent."""
    d, _ = deck
    t = " ".join(pages(d / "deck.pdf")[-3].replace("TEST MARKING", "").split())   # before the two gallery frames
    assert t.startswith("Where we are"), t
    assert t.count("Numbered") == 1 and t.count("Second") == 1 and "Its subtitle" in t, t
    assert "Backup" not in t, t


def test_role_warns_and_falls_back(deck):
    _, log = deck
    assert re.search(r"Package Engine Warning: role=nonesuch is not a role of the livery or a color;\s*\n?\(Engine\)\s+accent", log) \
        or "role=nonesuch is not a role of the livery or a color" in log, "the theme warns on an unknown role"


def test_marking_on_every_page(deck):
    d, _ = deck
    assert all("TEST MARKING" in t for t in pages(d / "deck.pdf"))


WATERMARKED = r"""
\documentclass[aspectratio=169]{beamer}
\usetheme[livery=liveries/ncar,fonts=bundled]{Engine}
\enginewatermark{DRAFT}
\title{A title}
\begin{document}
\begin{frame}\titlepage\end{frame}
\section{Part one}
\begin{frame}{Content}One line of body text.\end{frame}
\begin{frame}[enginedark]{Dark}A dark frame.\end{frame}
\end{document}
"""


def test_watermark_on_every_page(deck):
    """\\enginewatermark{}: the word on every page, the cover, the divider, a content frame and a dark
    one (pdftotext -raw keeps the turned word whole; -layout splits it into its letters among the
    body's lines, so a document of its own, not DECK); none with no word and no default."""
    d, _ = deck
    r, log = compile_tex(d, "wm", WATERMARKED)
    assert r.returncode == 0, log[-1500:]
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(d / "wm.pdf")], capture_output=True, text=True).stdout).group(1))
    raw = [subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), "-raw", str(d / "wm.pdf"), "-"], capture_output=True, text=True).stdout
           for k in range(1, n + 1)]
    assert n == 4 and all("DRAFT" in t for t in raw), raw
    r, log = compile_tex(d, "plain", WATERMARKED.replace("\\enginewatermark{DRAFT}\n", ""))
    assert r.returncode == 0 and not any("DRAFT" in t for t in pages(d / "plain.pdf"))


NAMED = r"""
\documentclass[aspectratio=169]{beamer}
\usetheme[livery=liveries/ncar,fonts=bundled]{Engine}
\enginemarking[banner]{NAMED MARKING}
\enginemarking[nonesuch]{LOST}
\begin{document}
\begin{frame}{One}x\end{frame}
\end{document}
"""


def test_marking_by_name(deck):
    """\\enginemarking[<strip>]{}: the strip by its name; an unknown name warns and draws nothing."""
    d, _ = deck
    r, log = compile_tex(d, "named", NAMED)
    assert r.returncode == 0, log[-1500:]
    text = pages(d / "named.pdf")[0]
    assert "NAMED MARKING" in text and "LOST" not in text, text
    assert "nonesuch is not a marking strip" in " ".join(log.split()), "the theme warns on an unknown strip"


def test_too_many_cards(deck):
    d, _ = deck
    r, log = compile_tex(d, "toomany", TOO_MANY)
    assert r.returncode != 0 and "enginecards{2}: card 3 has no share" in log, log[-1500:]


def test_too_many_steps(deck):
    d, _ = deck
    r, log = compile_tex(d, "toomanysteps", TOO_MANY_STEPS)
    assert r.returncode != 0 and "enginesteps{2}: item 3 has no share" in log, log[-1500:]


@pytest.fixture(scope="module")
def cited(tmp_path_factory):
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk: the LaTeX layer compiles only with TeX")
    if not subprocess.run(["kpsewhich", "biblatex.sty"], capture_output=True, text=True).stdout.strip():
        pytest.skip("biblatex: the image's texlive-bibtex-extra")
    d = tmp_path_factory.mktemp("cite")
    (d / "refs.bib").write_text(BIB)
    r, log = compile_tex(d, "cite", CITE)
    assert r.returncode == 0, (r.stdout[-2000:], log[-3000:])
    return pages(d / "cite.pdf"), log


def test_cites(cited):
    texts, log = cited
    assert len(texts) == 2 and "Overfull" not in log, [l for l in log.splitlines() if l.startswith("Overfull")]
    assert "Skamarock and Klemp 2012" in texts[0] and "Knuth (1984)" in texts[0], texts[0]
    assert "Knuth 1984." in texts[0] or "Knuth 1984" in texts[0].split("at the foot.")[1], "the footcite at the frame's foot"
    assert "References" in texts[1] and "(1)" not in texts[1], "one page: no continuation count"
    assert "Knuth, Donald E. (1984)" in texts[1] and "Monthly Weather Review" in texts[1], texts[1]


def test_gallery(deck):
    """enginegallery: its frame's caption line under the pictures (cols=3, one row); the bare
    [enginefull] frame draws the gallery and its caption with no title."""
    d, _ = deck
    texts = pages(d / "deck.pdf")
    assert "A gallery" in texts[-2] and "A wide one" in texts[-2], texts[-2]
    full = " ".join(texts[-1].replace("TEST MARKING", "").split())
    assert full.startswith("The caption of the full gallery.") and "A gallery" not in full, full
    out = subprocess.run(["pdfimages", "-list", "-f", str(len(texts)), "-l", str(len(texts)), str(d / "deck.pdf")],
                         capture_output=True, text=True).stdout
    assert len([l for l in out.splitlines()[2:] if l.split()[2:3] == ["image"]]) >= 4, out   # four cells drawn


@pytest.mark.parametrize("tex, why", [("TOO_MANY_IMAGES", "enginegallery: 4 images do not fit cols=3, rows=1"),
                                      ("THIRTEEN_IMAGES", "enginegallery: more than twelve images")])
def test_too_many_images(deck, tex, why):
    d, _ = deck
    r, log = compile_tex(d, tex.lower(), globals()[tex])
    assert r.returncode != 0 and why in log, log[-1500:]


def test_long_deck_keeps_its_colors(tmp_path):
    """The frame hook's color (it runs at group level 0, where \\set@color's pop is lost) is popped at
    the next frame's hook: a deck of 140 frames, dividers among them, stays under xdvipdfmx's color
    stack (128), and its last page is the livery's background, not the text color (#178: an 82-slide
    deck's 79th page was drawn navy)."""
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk")
    from PIL import Image
    tex = DECK.split("\\begin{document}")[0] + "\\begin{document}\n"
    for k in range(140):
        if k % 20 == 0:
            tex += f"\\section{{Part {k // 20}}}\n"
        tex += f"\\begin{{frame}}{{Frame {k}}}Text {k}.\\end{{frame}}\n"
    tex += "\\end{document}\n"
    r, log = compile_tex(tmp_path, "long", tex)
    assert r.returncode == 0, log[-2000:]
    assert "Color stack overflow" not in r.stdout + r.stderr, "xdvipdfmx's color stack overflowed"
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(tmp_path / "long.pdf")], capture_output=True, text=True).stdout).group(1))
    subprocess.run(["pdftoppm", "-r", "20", "-singlefile", "-f", str(n), "-l", str(n), "-png", str(tmp_path / "long.pdf"), str(tmp_path / "last")],
                   check=True)
    im = Image.open(tmp_path / "last.png").convert("RGB")
    assert im.getpixel((im.width - 3, im.height // 2)) == (255, 255, 255), "the last page is not on the background"


def test_card_beside_a_plain_column(tmp_path):
    """A row's height is the tallest of each card's body and its own head: a titled card beside a
    taller plain column (a picture) ends with the column, not a head band lower (it took the row's
    tallest body, the column's, plus the row's tallest head, the card's)."""
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk")
    from PIL import Image
    tex = (r"\documentclass[aspectratio=169]{beamer}" "\n"
           r"\usetheme[livery=liveries/ncar,fonts=bundled,waves=false]{Engine}" "\n"
           r"\begin{document}\begin{frame}{Mixed row}" "\n"
           r"\begin{enginecards}{0.5,0.5}" "\n"
           r"\begin{enginecard}[plain]{}{}{\color{red}\rule{2cm}{3cm}}\end{enginecard}" "\n"
           r"\begin{enginecard}{ONE ENVIRONMENT}{A sub-line}A line.\end{enginecard}" "\n"
           r"\end{enginecards}\end{frame}\end{document}" "\n")
    r, log = compile_tex(tmp_path, "mixed", tex)
    assert r.returncode == 0, log[-2000:]
    subprocess.run(["pdftoppm", "-r", "72", "-singlefile", "-png", str(tmp_path / "mixed.pdf"), str(tmp_path / "m")], check=True)
    im = Image.open(tmp_path / "m.png").convert("RGB")
    w, h = im.size
    red = [y for y in range(h) for x in range(w // 2) if im.getpixel((x, y)) == (255, 0, 0)]
    card = [y for y in range(int(0.2 * h), int(0.9 * h)) if im.getpixel((3 * w // 4, y)) != im.getpixel((3 * w // 4, h - 2))]
    assert red and card, (bool(red), bool(card))
    pad = min(red) - min(card)   # the plain column's top pad over its picture, which it has under it too
    assert abs(max(card) - (max(red) + pad)) <= 2, f"the card ends at {max(card)}px, the plain column at {max(red) + pad}px"


FIT = r"""
\documentclass[aspectratio=169]{beamer}
\usepackage{graphicx}
\makeatletter
\newsavebox\pandoc@box
\newcommand*\pandocbounded[1]{% pandoc's, as its template writes it
  \sbox\pandoc@box{#1}%
  \Gscale@div\@tempa{\textheight}{\dimexpr\ht\pandoc@box+\dp\pandoc@box\relax}%
  \Gscale@div\@tempb{\linewidth}{\wd\pandoc@box}%
  \ifdim\@tempb\p@<\@tempa\p@\let\@tempa\@tempb\fi
  \ifdim\@tempa\p@<\p@\scalebox{\@tempa}{\usebox\pandoc@box}\else\usebox{\pandoc@box}\fi}
\makeatother
\usetheme[livery=liveries/nasa,fonts=bundled]{Engine}
\begin{document}
\begin{frame}{A title long enough to wrap onto a second line, so the body starts lower down}
\pandocbounded{\includegraphics[width=0.53\paperwidth]{f.png}}
\enginenote{NOTEWORD under the picture, which should end above the body's foot.}
\enginefitend
\end{frame}
\begin{frame}{Two pictures}
\pandocbounded{\includegraphics[width=0.3\paperwidth]{f.png}}\pandocbounded{\includegraphics[width=0.3\paperwidth]{f.png}}
\enginefitend
\end{frame}
\begin{frame}{Fits already}
Some text above it.

{\centering\pandocbounded{\includegraphics[width=0.3\paperwidth]{f.png}}\par}
\enginefitend
\end{frame}
\begin{frame}{A picture beside a longer column}
\begin{columns}[t]
\begin{column}{0.4\textwidth}
\pandocbounded{\includegraphics[width=\linewidth]{f.png}}
\end{column}
\begin{column}{0.5\textwidth}
\rule{2pt}{0.78\paperheight}
\end{column}
\end{columns}
\enginefitend
\end{frame}
\end{document}
"""


def test_figure_fits_its_frame(tmp_path):
    """A frame's one figure gives up the height its frame lacks (the theme's fit, two passes): the
    note under a picture that ran past the body's foot (nasa's bottom wordmark is there) ends above
    it once latexmk reruns on the theme's request; without \\enginefitend (the premise) it runs past;
    the last run asks for no other; a frame of two pictures is left alone, and one that fits is set
    exactly as without the wrapper (a centered figure in its paragraph). A picture beside a longer
    column is not what runs long: its shrink is the first overflow and stays there (it grew by the
    overflow every run, to the cap, and Quarto ran LaTeX ten times for it)."""
    if not (shutil.which("xelatex") and shutil.which("latexmk") and shutil.which("pdftotext") and shutil.which("pdftoppm")):
        pytest.skip("xelatex, latexmk, pdftotext and pdftoppm")
    from PIL import Image
    import json
    Image.new("RGB", (400, 300), "#0B3D91").save(tmp_path / "f.png")
    foot = json.loads((ROOT / "liveries" / "nasa" / "build" / "livery.json").read_text())["geometry"]["body-bottom"]

    def note_bottom(name, text):
        r, log = compile_tex(tmp_path, name, text)
        assert r.returncode == 0, log[-2000:]
        xml = subprocess.run(["pdftotext", "-f", "1", "-l", "1", "-bbox", str(tmp_path / f"{name}.pdf"), "-"],
                             capture_output=True, text=True).stdout
        h = float(re.search(r'<page width="[\d.]+" height="([\d.]+)"', xml).group(1))
        y = float(re.search(r'yMax="([\d.]+)">NOTEWORD<', xml).group(1))
        return y / h, log

    bare, _ = note_bottom("bare", FIT.replace("\\enginefitend\n", ""))
    assert bare > foot + 0.01, f"the premise: the note runs past the foot ({bare:.3f} against {foot})"
    fitted, log = note_bottom("fit", FIT)
    assert fitted <= foot + 0.005, f"the note still ends at {fitted:.3f}, past the foot {foot}"
    assert "Rerun to get the figure" not in log, "the last run asked for another"
    aux = (tmp_path / "fit.aux").read_text()
    assert re.search(r"\\engine@fitpos\{1\}\{1\}\{\d+\}", aux), "the lone picture's record"
    assert re.search(r"\\engine@fitpos\{2\}\{2\}", aux), "two pictures counted (and so left alone)"

    # a frame that fits is set as pandoc's \pandocbounded alone sets it: in a paragraph, centered
    plain = FIT.replace("\\begin{document}", "\\makeatletter\\def\\engine@fitfigure#1{#1}\\makeatother\n\\begin{document}")
    r, log = compile_tex(tmp_path, "plain", plain)
    assert r.returncode == 0, log[-2000:]
    pages = []
    for name in ("fit", "plain"):
        subprocess.run(["pdftoppm", "-f", "3", "-l", "3", "-r", "40", "-png", "-singlefile",
                        str(tmp_path / f"{name}.pdf"), str(tmp_path / f"{name}-p3")], check=True)
        pages.append(Image.open(tmp_path / f"{name}-p3.png").convert("RGB"))
    from PIL import ImageChops
    assert ImageChops.difference(*pages).getbbox() is None, "the wrapper moved a figure the fit left alone"

    # beside a longer column: the shrink is what the first run measured (the plain deck, whose figures
    # are never shrunk, records it every run), under the cap, and the fitted deck's last run kept it
    record = lambda name: re.search(r"\\engine@fitpos\{4\}\{\d\}\{(-?\d+)\}\{(\d+)\}", (tmp_path / f"{name}.aux").read_text())
    first, (kept, height) = int(record("plain").group(1)), map(int, record("fit").groups())
    assert 0 < first < 0.25 * height, f"the premise: the column runs {first} pt past the foot, under the cap of {height} pt"
    assert kept == first, f"the shrink crept from {first} pt to {kept} pt"


GROUND = r"""\engineground{none}
\begin{document}
\begin{frame}{Deck's none}Text.\end{frame}
\begin{frame}[engineground=livery]{Livery's back}Text.\end{frame}
\begin{frame}[enginegroundcolor=red]{A color}Text.\end{frame}
\begin{frame}[engineground={g4.png}]{A picture}Text.\end{frame}
\end{document}
"""


def test_ground(tmp_path):
    """A deck's own ground on the LaTeX layer (\\engineground{} in the preamble, the frame keys over it),
    read off the pages: under cu the preamble's none is the background, not the Flatirons, =livery
    brings the photo back, a color fills the page, a 3:2 picture covers it to the edges; under nasa-ccp
    the title bar (art.content-bands: header) stays over none, the body below it the background."""
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk")
    from PIL import Image
    Image.new("RGB", (300, 200), (0, 160, 0)).save(tmp_path / "g4.png")

    def page_px(name, page, *at):
        subprocess.run(["pdftoppm", "-r", "20", "-f", str(page), "-l", str(page), "-png", "-singlefile",
                        str(tmp_path / f"{name}.pdf"), str(tmp_path / f"{name}{page}")], check=True)
        im = Image.open(tmp_path / f"{name}{page}.png").convert("RGB")
        return [im.getpixel((round(x * (im.width - 1)), round(y * (im.height - 1)))) for x, y in at]

    for livery in ("cu", "nasa-ccp"):
        tex = DECK.split("\\begin{document}")[0].replace("liveries/ncar", f"liveries/{livery}").replace("\\enginemarking{TEST MARKING}\n", "")
        r, log = compile_tex(tmp_path, livery, tex + GROUND)
        assert r.returncode == 0, log[-2000:]
        assert "Overfull" not in log
    white = (255, 255, 255)
    (none,) = page_px("cu", 1, (0.5, 0.75))
    (back,) = page_px("cu", 2, (0.5, 0.75))
    (red,) = page_px("cu", 3, (0.5, 0.75))
    edge = page_px("cu", 4, (0.5, 0.75), (0.005, 0.5), (0.995, 0.5))
    assert none == white and back != white, (none, back)
    assert red[0] > 200 and red[1] < 60, red
    assert all(abs(g - 160) < 20 and r < 40 for r, g, _ in edge), edge
    bar, body = page_px("nasa-ccp", 1, (0.3, 0.12), (0.5, 0.75))
    assert bar != white and body == white, (bar, body)


def test_bullet_glyphs_print(tmp_path):
    """A livery's own bullet glyphs (bullets:) print at every level, in its face or in DejaVu Sans
    (\\engine@bulletglyph): nasa-ccp's ● and ▪ printed nothing in TeX Gyre Heros, which has neither, and
    the log said "Missing character". Every livery that names glyphs, a three-level list, no such line."""
    if not (shutil.which("xelatex") and shutil.which("latexmk")):
        pytest.skip("xelatex and latexmk")
    import json
    named = [p.parent.parent.name for p in sorted((ROOT / "liveries").glob("*/build/livery.json"))
             if json.loads(p.read_text())["bullets"]]
    assert "nasa-ccp" in named, named
    body = ("\\begin{frame}{Bullets}\\begin{itemize}\\item one\\begin{itemize}\\item two\\begin{itemize}"
            "\\item three\\end{itemize}\\end{itemize}\\end{itemize}\\end{frame}\n\\end{document}\n")
    for livery in named:
        tex = DECK.split("\\begin{document}")[0].replace("liveries/ncar", f"liveries/{livery}")
        r, log = compile_tex(tmp_path, livery, tex + "\\begin{document}\n" + body)
        assert r.returncode == 0, (livery, log[-2000:])
        missing = [line for line in log.splitlines() if line.startswith("Missing character")]
        assert not missing, (livery, missing)
