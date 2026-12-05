"""engine-plots.lua, the canvas scale both engine filters size pictures by: diagram_inches(), a
diagram Quarto baked to a picture for HTML (`mermaid-format: png`, #184), sized from its fig-width as
pptx places it, where Quarto's own inches would show it at 960 of the 1600 slide pixels."""

from conftest import ENGINE, lua_common

BODY = f"""
local P = dofile("{ENGINE / "engine-plots.lua"}")
local function img(src, w) return pandoc.Image("", src, "", pandoc.Attr("", {{}}, w and {{ width = w }} or {{}})) end
for _, case in ipairs({{
  {{ "deck_files/figure-revealjs/mermaid-figure-1.png", "10in" }},
  {{ "deck_files/figure-revealjs/dot-figure-2.png", "4.5in" }},
  {{ "deck_files/figure-revealjs/cell-3-output-1.png", "10in" }},
  {{ "deck_files/figure-pptx/mermaid-figure-1.png", "10in" }},
  {{ "deck_files/figure-revealjs/mermaid-figure-1.png", "80%" }},
  {{ "images/mermaid-figure-1.png", "10in" }},
}}) do print(tostring(P.diagram_inches(img(case[1], case[2]), "revealjs"))) end
"""


def test_diagram_inches(tmp_path):
    out, _ = lua_common(tmp_path, BODY, "")
    assert out.split() == ["10", "4.5", "nil", "nil", "nil", "nil"], out
