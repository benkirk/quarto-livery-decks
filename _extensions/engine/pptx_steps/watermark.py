"""The watermark (a deck's watermark:, the livery's look) on every slide of a deck.

Its text is `engine-watermark` in docProps/custom.xml, which slide-layout.lua writes from
engine-common.lua's one reader (the deck's watermark:, else the livery's default): "none", no
watermark. This step draws and never decides. A picture "Watermark": the word in the livery's bold
base face at its size (times the deck's type step, which type_step applies to text only), in its
color with the livery's opacity as the picture's alpha, trimmed to its ink, centered on the slide
and turned (OOXML turns clockwise: rot is 360 less the livery's counter-clockwise angle). A picture,
not a text run with an a:alpha: Google Slides' import drops a text fill's transparency and showed the
word solid (#183); it keeps a PNG's. The color is the livery's on a content slide, a composed
slide's text color (its composition's column role: a cover, divider or closing by its layout, a
feature by its photo) and on-dark on a dark slide, as HTML and the PDF choose; one PNG per color,
which the deck stores once. It goes in before the slide's first shape that holds text (a content
slide's title): behind the body and the title, over the master's furniture, a cover's photo, field,
waves and marks, a feature's photo and bar."""

import functools
import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx.util import Emu, Pt

import livery as livery_mod

from . import docprops, type_step
from .common import LIVERY, field_ink

WM = LIVERY["watermark"]   # color hex, opacity, angle (degrees counter-clockwise), size in points
PX_PT = 6                  # the picture's pixels a point: a 90 pt word is about 540 px tall


@functools.lru_cache
def picture(text: str, pt: float, color: str, opacity: float) -> tuple[bytes, float, float]:
    """The word as an RGBA PNG trimmed to its ink (a few pixels' margin), in the livery's bold base face
    (its regular when it has no bold, Pillow's own when it bundles none) at pt points, in color (six-digit
    hex) at opacity; and its width and height in points."""
    base = LIVERY["typography"]["base"]
    path = None
    for weight in (700, 400):
        try:
            path = livery_mod.font_file(LIVERY, base, weight)
            break
        except FileNotFoundError:
            continue
    px = round(pt * PX_PT)
    # BASIC: the same pixels whether or not Pillow can load Raqm here (measure.py's reason)
    font = (ImageFont.truetype(str(path), px, layout_engine=ImageFont.Layout.BASIC) if path
            else ImageFont.load_default(px))
    x0, y0, x1, y1 = font.getbbox(text)
    pad = 4
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - x0, pad - y0), text, font=font, fill=255)
    img = Image.new("RGBA", (w, h), tuple(int(color[i:i + 2], 16) for i in (0, 2, 4)) + (0,))
    img.putalpha(mask.point(lambda v: round(v * opacity)))
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue(), w / PX_PT, h / PX_PT


def ink(slide) -> str:
    """The watermark's six-digit hex on this slide (the module's docstring): a field slide's text
    color (common.field_ink()), else the livery's."""
    return field_ink(slide) or livery_mod.hex(LIVERY, WM["color"])


def run(prs, path: Path) -> None:
    text = docprops.prop(prs, "engine-watermark")
    if not text or text == "none":
        return
    part = docprops.part(prs)   # the deck's type step: type_step, after this, sizes text only
    step = (type_step.factor(docprops.props(part)[1], quiet=True) if part is not None else None) or 1.0
    pt = livery_mod.half_pt(WM["size"] * step)
    W, H = prs.slide_width, prs.slide_height
    for slide in prs.slides:
        png, w_pt, h_pt = picture(text, pt, ink(slide).lstrip("#").upper(), WM["opacity"])
        w, h = Pt(w_pt), Pt(h_pt)
        pic = slide.shapes.add_picture(io.BytesIO(png), Emu((W - w) // 2), Emu((H - h) // 2), w, h)
        pic.name = "Watermark"
        pic._element.nvPicPr.cNvPr.set("descr", text)
        pic.rotation = (-WM["angle"]) % 360
        tree = slide.shapes._spTree   # behind the first shape that holds text (the module's docstring)
        first = next((sh._element for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.strip()), None)
        if first is not None:
            tree.remove(pic._element)
            tree.insert(list(tree).index(first), pic._element)
    print(f"watermark: {text!r} on {len(prs.slides)} slide(s) → {path.name}")
