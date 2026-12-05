--[[
engine-revealjs.lua -- the engine theme's slide furniture for revealjs (HTML) output

The same Markdown as the beamer theme (engine-beamer.lua):

  # Section
  One paragraph right after the divider heading.
      brand-field divider with the brand waves, a "SECTION n" eyebrow, and the
      paragraph as its subtitle

  ## Thank you! {.closing}
      closing slide on the brand field, the heading as a large headline

  ## Title {.feature background-image="photo.jpg"}
      full-bleed photo (pandoc makes it the slide background; the CSS adds
      the translucent title band and drops the logo)

  ## Title {.full}
      one figure (a diagram cell or an image) fills the slide: no title,
      logo, rule or waves; the paragraphs after it (or a ::: note) are a
      one-line caption. The title stays in the page, hidden, for navigation
      and tools.

  ::: note
  A remark under a figure or table.
  :::
      drawn as its caption: the caption size, muted, centered (.engine-note)

  ## Title {.brand-dark}
      a content slide on the livery's dark role (.engine-dark): its text on-dark,
      its accents secondary, the dark role's marks, no content art or waves (the
      pptx and the PDF draw it too); a no-op on a dark livery

  ## Title {background-image="images/x.jpg"}   (or none; background-color=<role|hex>)
      the slide's own ground in place of the livery's content art and waves, over
      the deck's background-image:/background-color: (=livery: the livery's back);
      the livery's furniture bands (art.bands) kept (C.grounds())

  metadata `livery: <dir>`, `themeoptions: [title=light]`, `titlegraphic:`,
  `fineprint:` (`none`, else the livery's default), `institute:` -- as for beamer; HTML also reads `autofit=false`

Overflowing content slides shrink their body text to fit (engine-revealjs.js);
{.no-autofit} or {.scrollable} on a slide opts out.

  ## Title {.center scale="1.4"}
      per-slide layout of the body (everything but the title, notes and
      footnotes), each control independent: .hcenter centers the body block
      across (its text stays left-aligned), .vcenter centers it between the
      title rule and the floor, .center does both (NOT Quarto's .center,
      which moves the title too), scale="S" sizes its text, tables and code
      by S, and .fill grows it until it just fits (HTML only)
      .caution sets the body on a soft yellow field with a brand-yellow bar
      at its left: the warning slides (footnotes stay below it); .wide widens
      the body to the slide less geometry.wide-margin a side

  :::: {.columns} / ::: {.column width="55%"}
      each column its share of the row less the livery's gap (boxes.columns),
      as PDF and pptx lay them out; ::: {.lead}, ::: {.column .card} (with
      .pick, .solid, role=, a ### title, [..]{.sub}, [..]{.label}, [..]{.big}),
      ::: {.strip role=} and status items (- [x] ✓, - [!] ⚠, - [-] ✗) are drawn
      from livery.css's boxes (engine-common.lua reads them for every format)

  ::: {.steps role=} (an ordered list) / ::: {.timeline role=} (a bullet list)
      a rail across the row: a numbered badge per step, its bold title and
      text below; a dot per milestone (filled when - [x]), its bold date above
      and its label below (boxes.rail)

  metadata `marking: "CUI"` (the first strip) or `marking: {<name>: "...", <name>: none}`
      the marking strips on every slide (the livery places and colors them)
  metadata `watermark: DRAFT`
      a faint diagonal word across every slide, behind the content (the livery's look;
      `none` drops a livery's default)

Layout lives in engine-revealjs.scss; colors, fonts and logos come from the livery
(`livery:` in the metadata, else the bundled liveries/ncar): its build/livery.css,
attached here with the font and logo files and the autofit script as an HTML dependency
(Quarto copies them into <deck>_files/libs/, or inlines everything under
`embed-resources: true`), and build/livery.json for the roles the waves are drawn in.

The waves are inline SVG drawn in slide pixels (the theme fixes the slide at
1600x900) from the same fitted curves as beamerouterthemeEngine.sty (see
common/utils/fit-waves.py); `themeoptions: [waves=false]` drops them from content
slides.
]]

if not FORMAT:match("revealjs") then
  return {}
end

local W, H = 1600, 900

-- Shared with the other format's filter (engine-common.lua): the readers of every element (cards,
-- strips, status lists, rails, quotes, galleries, the agenda, footnotes and citations, sections),
-- the slide walk, breaks and kinds, the layout classes, the deck's type step, the theme options,
-- the livery. This filter draws what they read.
local C = dofile(quarto.utils.resolve_path("engine-common.lua"))
local has_class, deck_type_scale = C.has_class, C.deck_type_scale
local footnote_marker, strip_marker, is_note = C.footnote_marker, C.strip_marker, C.is_note

-- The livery (C.load_livery): its build/livery.json carries the roles the waves and fields are drawn
-- in; build/livery.css, attached with the font and logo files, the rest.
local EXTDIR = pandoc.path.directory(quarto.utils.resolve_path("engine-revealjs.lua"))

-- The engine's version, read from _extension.yml beside this file (its one home; a release bumps
-- it there): it names the HTML dependency, engine-revealjs-<version>, so every deck's paths
-- change with it.
local VERSION = (function()
  local f = assert(io.open(pandoc.path.join({ EXTDIR, "_extension.yml" })), "engine-revealjs.lua: no _extension.yml beside the filter")
  local v = f:read("a"):match("\nversion:%s*([%w%.]+)")
  f:close()
  return assert(v, "engine-revealjs.lua: no version: in _extension.yml")
end)()

local PLOTS = dofile(pandoc.path.join({ EXTDIR, "engine-plots.lua" }))

-- Plots at the canvas scale (engine-plots.lua): a figure shown at its natural inches times the
-- slide pixels per canvas inch (and the autofit's factor, as the text), kept out of reveal's
-- stretch, which would size it to the slide's free height; the scss's max-width keeps an
-- oversized one inside its column. A diagram baked to a picture (`mermaid-format: png`) the same
-- way, from its fig-width in place of Quarto's inches (960 px of the 1600, where pptx shows it
-- at its inches on the canvas: the whole width of ncar's 10 in).
local function size_plots(doc, livery)
  local per_in = 1600 / (livery.type.canvas.w / 72)
  return doc:walk({
    Image = function(img)
      local path = PLOTS.figure_path(img, "revealjs")
      local w = path and PLOTS.natural_inches(path)
      if not w then
        w = PLOTS.diagram_inches(img, "revealjs")
        if not w then return nil end
        img.attributes.width, img.attributes.height = nil, nil
      end
      local style = img.attributes.style or ""
      if style ~= "" and not style:match(";%s*$") then style = style .. "; " end
      img.attributes.style = style .. string.format("width: calc(%.0fpx * var(--engine-fit, 1));", w * per_in)
      img.classes = img.classes:filter(function(c) return c ~= "r-stretch" end)
      for _, c in ipairs({ "nostretch", "engine-plot" }) do
        if not img.classes:includes(c) then img.classes:insert(c) end
      end
      return img
    end,
  })
end

local slide_level = 2

local function html(s) return pandoc.RawBlock("html", s) end
local function html_inline(s) return pandoc.RawInline("html", s) end

-- Movies (C.movie): a <video> in the image's place, reveal's data-src (loaded as the slide nears) and
-- data-autoplay (it starts on entering the slide and pauses on leaving), muted, loop and playsinline by
-- the movie's flags, the poster shown before it plays and under ?print-pdf; controls when it does not
-- start by itself, and when it has sound (a browser holds autoplay with sound until the viewer has
-- clicked or typed on the page: the controls are the way in). .engine-movie (the scss) fills the
-- column's width under the content height; an
-- author's width=, height= or style= stays. Run last, so .full's one-figure test and the height map
-- (Image(), below) have seen an image.
local function attr_html(s)
  return (s:gsub("&", "&amp;"):gsub('"', "&quot;"):gsub("<", "&lt;"))
end

local function movies(doc)
  return doc:walk({
    Image = function(img)
      if not C.is_movie(img) then return nil end
      local m = C.movie(img)
      local has_poster = C.ensure_poster(m, "engine-revealjs")
      local parts = { '<video class="' .. attr_html(table.concat({ "engine-movie", table.unpack(img.classes) }, " ")) .. '"',
        ' data-src="' .. attr_html(m.src) .. '"' }
      if has_poster then table.insert(parts, ' poster="' .. attr_html(m.poster) .. '"') end
      if m.autoplay then table.insert(parts, " data-autoplay") end
      if not m.autoplay or not m.muted then table.insert(parts, " controls") end
      if m.muted then table.insert(parts, " muted") end
      if m.loop then table.insert(parts, " loop") end
      table.insert(parts, ' playsinline preload="metadata"')
      for _, k in ipairs({ "width", "height", "style" }) do
        local v = img.attributes[k]
        if v then table.insert(parts, " " .. k .. '="' .. attr_html(v) .. '"') end
      end
      local alt = pandoc.utils.stringify(img.caption)
      if alt ~= "" then table.insert(parts, ' aria-label="' .. attr_html(alt) .. '"') end
      table.insert(parts, "></video>")
      return html_inline(table.concat(parts))
    end,
  })
end

-- Slide footnotes: a paragraph that starts with † (or ‡) is an aside.  Every
-- one on a content slide, columns included, moves to the slide's foot, in order, under
-- one short rule (scss); its marker hangs in the margin in the accent color.

local function dagger(p)
  local inl = pandoc.Inlines({ pandoc.RawInline("html",
    '<span class="engine-dagger">' .. footnote_marker(p) .. "</span>") })
  inl:extend(strip_marker(p.content))
  return pandoc.Para(inl)
end

-- Per-slide layout controls (C.take_layout).  The body is wrapped in a Div here,
-- before the footnote hoist (which reaches into it), and becomes raw tags afterwards
-- (unwrap_layout), since pandoc turns a Div that starts with a heading into a
-- <section>.  The classes go on the slide; the script and the scss act on them.
local function wrap_layout(blocks, livery)
  local out, i = pandoc.Blocks({}), 1
  while i <= #blocks do
    local blk = blocks[i]
    out:insert(blk)
    i = i + 1
    local lay = C.content_heading(blk, slide_level) and C.take_layout(blk, "engine-revealjs")
    if lay then
      blk.classes:insert("engine-layout")
      if lay.h then blk.classes:insert("engine-hcenter") end
      if lay.v then blk.classes:insert("engine-vcenter") end
      if lay.fill then blk.classes:insert("engine-fill") end
      if lay.caution then blk.classes:insert("engine-caution") end
      if lay.wide then blk.classes:insert("engine-wide") end
      if lay.dark and livery.mode ~= "dark" then   -- the slide on the dark role (a dark livery's slides are)
        blk.classes:insert("engine-dark")
        blk.attributes["data-background-color"] = livery.roles.dark
      end
      if lay.scale then blk.attributes["data-engine-scale"] = lay.scale end
      local slide
      slide, i = C.slide_from(blocks, i, slide_level)
      local body, notes = C.split_notes(slide)
      out:insert(pandoc.Div(body, pandoc.Attr("", { "engine-body" })))
      out:extend(notes)
    end
  end
  return out
end

-- A .columns div's columns at their shares of the row less its gaps (C.column_shares(), as the pptx
-- and PDF lay them out): flex-grow by the share from a zero basis, Quarto's width= dropped (the
-- scss gives the row its gap)
local function flex_columns(blocks)
  return blocks:walk({ Div = function(d)
    if not has_class(d, "columns") then return nil end
    local cols, shares = C.column_shares(d)
    for k, col in ipairs(cols) do
      col.attributes["width"] = nil
      col.attributes["style"] = string.format("flex: %.4f 1 0%%;", shares[k]) .. (col.attributes["style"] or "")
    end
    return d
  end })
end

-- A .strip (in a card or on its own): raw tags round its blocks, its role a custom property
-- (role= is ARIA's attribute), its source lines each a paragraph; the scss tints it
local function strips(blocks, livery)
  return blocks:walk({ Div = function(d)
    if not has_class(d, "strip") then return nil end
    local role = C.box_role(livery, d.attributes["role"], "accent", "engine-revealjs")
    local out = pandoc.Blocks({ html(string.format('<div class="engine-strip" style="--engine-strip-role: var(--engine-%s); --engine-strip-on: var(--engine-on-%s, var(--engine-primary-text))">',
      role, role)) })
    out:extend(C.split_lines(d.content))
    out:insert(html("</div>"))
    return out
  end })
end

-- Quote blocks (C.quote_blocks(): ::: {.quote}, or a bare `>`), at any depth: raw tags round its
-- lines, its role= a custom property (the scss falls back on the box's bar-color), its attribution
-- a paragraph led by "— "; the scss draws the bar, the sizes and the muted attribution
local function quote_boxes(blocks, livery)
  return C.quote_blocks(blocks, livery, "engine-revealjs", function(q)
    local style = q.role and string.format(' style="--engine-quote-role: var(--engine-%s)"', q.role) or ""
    local out = pandoc.Blocks({ html('<div class="engine-quote"' .. style .. '>') })
    out:extend(q.body)
    if q.attribution then
      local il = pandoc.Inlines({ pandoc.RawInline("html", '<p class="engine-attribution">'), pandoc.Str("—"), pandoc.Space() })
      il:extend(q.attribution)
      il:insert(pandoc.RawInline("html", "</p>"))
      out:insert(pandoc.Plain(il))
    end
    out:insert(html("</div>"))
    return out
  end)
end

-- Status items (C.status_lists()): the glyph a span of its status (⚠ with U+FE0E: no emoji), which
-- the scss sets where the bullet was (the bullet dropped), a failed item's text a span it mutes
local function status_items(blocks)
  return C.status_lists(blocks, function(l, kinds)
    for k, item in ipairs(l.content) do
      local kind = kinds[k]
      if kind then
        local first = item[1]
        local glyph = first.content[1].text .. (kind == "warn" and "\u{FE0E}" or "")
        local il = pandoc.Inlines({ pandoc.Span({ pandoc.Str(glyph) }, pandoc.Attr("", { "engine-glyph-" .. kind })) })
        local rest = pandoc.Inlines({})
        for j = 3, #first.content do rest:insert(first.content[j]) end
        if kind == "fail" then il:insert(pandoc.Span(rest, pandoc.Attr("", { "engine-glyph-text" }))) else il:extend(rest) end
        first.content = il
      end
    end
    return l
  end)
end

-- A .lead box: raw tags round its blocks (a Div whose first block is a heading becomes a <section>),
-- its source lines each a paragraph (C.split_lines()); the scss draws it from livery.css's boxes.
-- scale="S" (C.scale_attr()) sets its lines at S times the body: font-size on the div, whose pads
-- are slide pixels, so only the text grows (the heading's scale= sizes the whole slide).
local function lead_boxes(blocks)
  return blocks:walk({ Div = function(d)
    if not has_class(d, "lead") then return nil end
    local scale = C.scale_attr(d, "engine-revealjs.lua: a .lead")
    local out = pandoc.Blocks({ html('<div class="engine-lead"' .. (scale and (' style="font-size: ' .. scale .. 'em"') or "") .. '>') })
    out:extend(C.split_lines(d.content))
    out:insert(html("</div>"))
    return out
  end })
end

-- A card column (C.card_attrs()): the Div kept (its flex share), its content raw tags round a head
-- band (the title and sub) and a body, the role a custom property (role= is ARIA's attribute in
-- HTML); [..]{.label} and [..]{.big} spans as engine- classes (a .sub is the band's, read by
-- card_attrs; one in a body is left alone, as the other formats leave it). The scss draws it.
local function inline_html(inlines)
  return (pandoc.write(pandoc.Pandoc({ pandoc.Plain(inlines) }), "html"):gsub("%s+$", ""))
end

local SPANS = { label = "engine-label", big = "engine-big" }

local function card_columns(blocks, livery)
  local roles = livery.boxes.card.roles
  local function card(d, k)
    local default = roles[(k - 1) % #roles + 1]
    local c = C.card_attrs(d, default)
    if not c then return nil end
    c.role = C.box_role(livery, c.role, default, "engine-revealjs")
    local cls = "engine-card" .. (c.pick and " engine-pick" or "") .. (c.solid and " engine-solid" or "")
    local out = pandoc.Blocks({ html(string.format('<div class="%s" style="--engine-card-role: var(--engine-%s); --engine-card-on: var(--engine-on-%s, var(--engine-primary-text))">', cls, c.role, c.role)) })
    if c.title or c.sub then
      local head = '<div class="engine-card-head">'
      if c.title then head = head .. '<div class="engine-card-title">' .. inline_html(c.title) .. "</div>" end
      if c.sub then head = head .. '<div class="engine-card-sub">' .. inline_html(c.sub) .. "</div>" end
      out:insert(html(head .. "</div>"))
    end
    out:insert(html('<div class="engine-card-body">'))
    out:extend(c.body:walk({ Span = function(sp)
      for k, v in pairs(SPANS) do
        if has_class(sp, k) then sp.classes = sp.classes:filter(function(x) return x ~= k end); sp.classes:insert(v) end
      end
      return sp
    end }))
    out:insert(html("</div></div>"))
    d.content = out
    return d
  end
  return blocks:walk({ Div = function(d)   -- a card's default role is by its place in the row
    if not has_class(d, "columns") then return nil end
    if C.tabled_row(d) then   -- plain columns, as every format draws the row (role= is ARIA's: off)
      C.warn("engine-revealjs: a table in a card: the row is drawn as plain columns")
      for _, col in ipairs(C.column_shares(d)) do col.attributes["role"] = nil end
      return d
    end
    for k, col in ipairs(C.column_shares(d)) do card(col, k) end
    return d
  end })
end

-- Steps and timelines (C.rail_items()): raw tags, a grid the scss lays out (--engine-rail-n columns,
-- one row per part: a step's badge over its title and text, a milestone's date over its dot over
-- its label), the role a custom property (role= is ARIA's attribute); each item's parts are the
-- grid's cells (.engine-rail-item is display: contents), so a row's parts line up across the items
-- and the rail runs through the marks. The scss draws it from livery.css's boxes.rail. At the
-- slide's top level only (C.top_rails()): one in a column is warned of and stays a list.
local function rails(blocks, livery)
  return C.top_rails(blocks, livery, "engine-revealjs", function(kind, r)
    local out = pandoc.Blocks({ html(string.format('<div class="engine-rail engine-%s" style="--engine-rail-role: var(--engine-%s); --engine-rail-n: %d">',
      kind, r.role, #r.items)) })
    for k, it in ipairs(r.items) do
      local title = '<div class="engine-rail-title">' .. (it.title and inline_html(it.title) or "") .. "</div>"
      local mark = '<div class="engine-rail-mark">' .. (kind == "steps" and ('<div class="engine-rail-badge">' .. (k + r.start - 1) .. "</div>")
        or '<div class="engine-rail-dot"></div>') .. "</div>"
      local open = '<div class="engine-rail-item' .. (it.done and " engine-done" or "") .. '">'
      if kind == "steps" then   -- the badge, then the title in the text's cell
        out:insert(html(open .. mark .. '<div class="engine-rail-body">' .. title))
      else                      -- the date above the dot, the label in the cell
        out:insert(html(open .. title .. mark .. '<div class="engine-rail-body">'))
      end
      out:extend(it.body)
      out:insert(html("</div></div>"))
    end
    out:insert(html("</div>"))
    return out
  end)
end

-- An image gallery (C.gallery_items()): raw tags, a grid the scss lays out (--engine-gallery-cols and
-- -rows equal tracks, the boxes.gallery gap), per image a <figure> holding the Image itself (pandoc
-- writes the <img>, so embed-resources inlines it; its width= and height= the reader dropped) and,
-- when any image has a caption, a <figcaption> in every one (&nbsp; for none: the row's pictures and
-- captions line up); the fit and a height= share as custom properties
local function gallery_html(g)
  local style = string.format("--engine-gallery-cols: %d; --engine-gallery-rows: %d; --engine-gallery-fit: %s",
    g.cols, g.rows, g.fit) .. (g.height and string.format("; --engine-gallery-height: %s", g.height) or "")
  local out = pandoc.Blocks({ html(string.format('<div class="engine-gallery%s" style="%s">',
    g.height and " engine-gallery-sized" or "", style)) })
  for _, it in ipairs(g.items) do
    local il = pandoc.Inlines({ html_inline('<figure class="engine-gallery-item">'), it.image })
    if g.captioned then
      il:insert(html_inline("<figcaption>"))
      if it.caption then il:extend(it.caption) else il:insert(html_inline("&nbsp;")) end
      il:insert(html_inline("</figcaption>"))
    end
    il:insert(html_inline("</figure>"))
    out:insert(pandoc.Plain(il))
  end
  out:insert(html("</div>"))
  return out
end

-- Each content slide's galleries (C.top_galleries(): at its top level; a {.full} slide's is the
-- .full branch's): drawn by gallery_html(), and a slide holding one gets its body (less notes) in
-- .engine-gallery-body, the body box in slide pixels (the scss: a flex column to
-- --engine-body-bottom), so the rows share what the text above leaves; unwrap_layout() makes it raw
-- tags. After rails() (which reads the slide's top level), before wrap_layout(), so a {.wide} slide's
-- .engine-body wraps outside it.
local function galleries(blocks)
  local out, i = pandoc.Blocks({}), 1
  while i <= #blocks do
    local blk = blocks[i]
    out:insert(blk)
    local slide, drawn
    slide, i = C.slide_from(blocks, i + 1, slide_level)
    if C.content_heading(blk, slide_level) then
      slide = C.top_galleries(slide, "engine-revealjs", function(g) drawn = true; return gallery_html(g) end)
      if drawn then   -- the body (less notes) in the wrapper, the notes after it
        local body, notes = C.split_notes(slide)
        out:insert(pandoc.Div(body, pandoc.Attr("", { "engine-gallery-body" })))
        out:extend(notes)
      else
        out:extend(slide)   -- as it was, in its order
      end
    else
      local where = C.composed_kind(blk, slide_level)   -- nil for a .full slide: its branch draws the gallery
      out:extend(where and C.unwrap_galleries(slide, "engine-revealjs", where) or slide)
    end
  end
  return out
end

local UNWRAP = { ["engine-body"] = true, ["engine-gallery-body"] = true }

local function unwrap_layout(blocks)
  local out = pandoc.Blocks({})
  for _, b in ipairs(blocks) do
    local cls = b.t == "Div" and b.classes[1]
    if cls and UNWRAP[cls] then   -- a gallery body inside a {.wide} slide's body too
      out:insert(html('<div class="' .. cls .. '">'))
      out:extend(unwrap_layout(b.content))
      out:insert(html("</div>"))
    else
      out:insert(b)
    end
  end
  return out
end

-- the marks: on a content slide one box per corner the livery wears (geometry.marks), which
-- livery.css places and fills (.engine-mark-<corner>), in one .engine-marks box over the slide
-- (always there, empty or not: Quarto's `.columns:nth-child(3)` margin counts a slide's children,
-- so the body's place among them must not depend on the livery); on a divider and a closing the
-- composition's sign-off box (the title slide's is in title-slide.html). None on a feature or
-- full slide. Raw tags, not a Div (the <section> trap).
local MARK_SKIP = { feature = true, full = true }   -- a closing slide wears its composition's
local CORNERS = { "top-left", "top-right", "bottom-left", "bottom-right" }

local function add_marks(blocks, livery)
  local worn = {}
  for _, c in ipairs(CORNERS) do
    if type(livery.geometry.marks[c]) == "table" then table.insert(worn, c) end
  end
  -- a deck's own ground (C.grounds(): .engine-ground-none or -own on the slide): its picture an element in the
  -- box painting --engine-ground-<n>, the file named once in the page's header (Pandoc() below: an <img> a
  -- slide was inlined once a slide by embed-resources, which reads a <style>'s url() and not a style
  -- attribute's; reveal's own background would flag the slide dark by a color under it), cover-fit by the
  -- scss, then the livery's furniture bands (livery.json art.bands), each livery.css's crop of the content
  -- picture at its full-slide placement, over it (the box must stay one element)
  local bands = {}
  for _, b in ipairs({ "header", "footer" }) do
    if livery.art and livery.art.bands and livery.art.bands[b] then
      table.insert(bands, '<div class="engine-ground-band engine-ground-band-' .. b .. '"></div>')
    end
  end
  local out = pandoc.Blocks({})
  for _, blk in ipairs(blocks) do
    out:insert(blk)
    if (blk.t == "Header" and blk.level == 1) or (C.content_heading(blk, slide_level, MARK_SKIP) and has_class(blk, "closing")) then
      out:insert(html('<div class="engine-signoff"></div>'))
    elseif C.content_heading(blk, slide_level, MARK_SKIP) then
      local marks = {}
      local img = blk.attributes["data-engine-ground"]
      blk.attributes["data-engine-ground"] = nil
      if img then
        table.insert(marks, '<div class="engine-ground-img" style="background-image: var(--engine-ground-' .. img .. ')"></div>')
      end
      if has_class(blk, "engine-ground-none") or has_class(blk, "engine-ground-own") then
        for _, b in ipairs(bands) do table.insert(marks, b) end
      end
      for _, c in ipairs(worn) do table.insert(marks, '<div class="engine-mark engine-mark-' .. c .. '"></div>') end
      out:insert(html('<div class="engine-marks">' .. table.concat(marks) .. '</div>'))
    end
  end
  return out
end

-- every slide's tail: the marking strips (livery.json marking; each one's text the deck's marking:,
-- else its default; raw divs livery.css places and colors, over everything) and the watermark
-- (C.watermark_text: the deck's watermark:, else the livery's default) as the LAST element: z-index -1
-- in the scss puts it under the body in flow and, later in the DOM than the art and the waves (z-index
-- -1 too), over them. On every slide, feature, full and untitled ones too, as PDF and pptx draw them: a
-- slide ends at the next heading at or above the slide level, a top-level rule, or the deck's end, and
-- blocks before the first heading are a slide of their own; the title slide's is title-slide.html's.
local function add_tail(blocks, text)
  if text == "" then return blocks end
  local function starts(blk) return (blk.t == "Header" and blk.level <= slide_level) or blk.t == "HorizontalRule" end
  local out, open = pandoc.Blocks({}), #blocks > 0 and not starts(blocks[1])
  for _, blk in ipairs(blocks) do
    if starts(blk) then
      if open then out:insert(html(text)) end
      open = true
    end
    out:insert(blk)
  end
  if open then out:insert(html(text)) end
  return out
end

-- A details slide's tab (boxes.details; the heading carries .engine-details, C.details_slides): the
-- label in a box at the end of the slide's own elements, which the scss places on the paper's left
-- edge and turns. A real element, not a pseudo-element: the slide's ::before is its hairline.
local function add_details(blocks, label)
  local tab = html('<div class="engine-details-tab">'
    .. pandoc.write(pandoc.Pandoc({ pandoc.Plain({ pandoc.Str(label) }) }), "html"):gsub("%s+$", "") .. '</div>')
  local out, open = pandoc.Blocks({}), false
  for _, blk in ipairs(blocks) do
    if (blk.t == "Header" and blk.level <= slide_level) or blk.t == "HorizontalRule" then
      if open then out:insert(tab) end
      open = blk.t == "Header" and has_class(blk, "engine-details")
    end
    out:insert(blk)
  end
  if open then out:insert(tab) end
  return out
end

local function hoist_footnotes(blocks)
  local out, i = pandoc.Blocks({}), 1
  while i <= #blocks do
    local blk = blocks[i]
    out:insert(blk)
    i = i + 1
    if C.content_heading(blk, slide_level) then
      local slide
      slide, i = C.slide_from(blocks, i, slide_level)
      local kept, notes = C.take_footnotes(slide)
      if #notes > 0 then
        local body, tail = C.split_notes(kept)
        out:extend(body)
        out:insert(html('<div class="engine-footnotes">'))
        for _, p in ipairs(notes) do out:insert(dagger(p)) end
        out:insert(html("</div>"))
        out:extend(tail)
      else
        out:extend(kept)
      end
    end
  end
  return out
end

-- ::: note: the div as .engine-note (the scss: the caption's look, under the figure), after the
-- footnote hoist has lifted any † line out of it; a note left empty goes
local function mark_notes(blocks)
  return blocks:walk({
    Div = function(d)
      if not is_note(d) then return nil end
      if #d.content == 0 then return {} end
      d.classes = d.classes:filter(function(c) return c ~= "note" end)
      d.classes:insert("engine-note")
      return d
    end,
  })
end

-- A percentage height resolves against the whole 900-px slide here, so the
-- beamer recipe for a full-width screenshot, {height="72%"}, runs past the
-- bottom.  Map it onto the content height instead: 72% is the 600-px cap the
-- diagrams get, a smaller percentage is proportionally smaller, and nothing
-- exceeds the cap.  Any style the author set is kept.
local CAP, FULL = 600, 72
function Image(el)
  local pct = tonumber((el.attributes.height or ""):match("^([%d.]+)%%$"))
  if not pct then return nil end
  local px = math.min(CAP, CAP * pct / FULL)
  local style = el.attributes.style or ""
  if style ~= "" and not style:match(";%s*$") then style = style .. ";" end
  el.attributes.height = nil
  el.attributes.style = string.format(
    "%s max-height: calc(%.0fpx * var(--engine-fit, 1)); width: auto;", style, px):gsub("^ ", "")
  return el
end

---------------------------------------------------------------------------
-- brand waves (y runs down here, up in TikZ)
---------------------------------------------------------------------------
-- The livery's wave lines (art.waves in livery.json; common/utils/fit-waves.py fits them): each
-- two cubics from the top edge to the bottom edge, as {x, y} fractions of the slide (y
-- down): start, ctrl, ctrl, peak, ctrl, ctrl, end; and the shift of the cover art per
-- slide kind. Set from the livery in Pandoc(); nil when the livery has no waves.
local WAVES, SHIFT = nil, {}

local function n(v) return string.format("%.1f", v) end
local function P(k, i, dx)
  local p = WAVES[k][i]
  return (p[1] + dx) * W, p[2] * H
end
local function pt(x, y) return n(x) .. " " .. n(y) end
local function seg(k, dx, a, b, c)  -- cubic to point c through controls a, b
  return string.format("C %s %s %s", pt(P(k, a, dx)), pt(P(k, b, dx)), pt(P(k, c, dx)))
end

-- Every shape continues past the slide and the field to the left, so
-- letterboxed screens show no cut edge.  Past each end a line follows its
-- tangent for L px, then eases to vertical over M more (the tangents differ,
-- so a longer run would let the lines cross, which the brand forbids) and
-- runs straight on to E.
local E, L, M = 1200, 100, 160
-- past endpoint i (tangent towards control point j), in direction dir:
-- the end of the straight run, the easing control point, and the far end
local function ext(k, i, j, dx, dir)
  local xe, ye = P(k, i, dx)
  local xc, yc = P(k, j, dx)
  local slope = (xc - xe) / (yc - ye)
  local near = pt(xe + slope * dir * L, ye + dir * L)
  local xfar = xe + slope * dir * (L + M)
  return near, pt(xfar, ye + dir * (L + M)), pt(xfar, ye + dir * E)
end
local function top(k, dx) local _, _, far = ext(k, 1, 2, dx, -1) return far end
local function bottom(k, dx) local _, _, far = ext(k, 7, 6, dx, 1) return far end
-- line k from above the slide to below it, and back up
local function down(k, dx)
  local tnear, tc, tfar = ext(k, 1, 2, dx, -1)
  local bnear, bc, bfar = ext(k, 7, 6, dx, 1)
  return string.format("L %s C %s %s %s L %s %s %s L %s C %s %s %s", tfar, tc, tc, tnear,
    pt(P(k, 1, dx)), seg(k, dx, 2, 3, 4), seg(k, dx, 5, 6, 7), bnear, bc, bc, bfar)
end
local function up(k, dx)
  local tnear, tc, tfar = ext(k, 1, 2, dx, -1)
  local bnear, bc, bfar = ext(k, 7, 6, dx, 1)
  return string.format("L %s C %s %s %s L %s %s %s L %s C %s %s %s", bfar, bc, bc, bnear,
    pt(P(k, 7, dx)), seg(k, dx, 6, 5, 4), seg(k, dx, 3, 2, 1), tnear, tc, tc, tfar)
end

-- the slide left of line k
local function field(k, dx, fill)
  return string.format('<path d="M %d %d L %d %d %s Z" fill="%s"/>',
    -E, H + E, -E, -E, down(k, dx), fill)
end
-- between lines k and m
local function band(k, m, dx, fill, opacity)
  return string.format('<path d="M %s %s %s Z" fill="%s" fill-opacity="%s"/>',
    top(k, dx), down(k, dx), up(m, dx), fill, opacity)
end
local function lines(dx, stroke, width)
  local out = {}
  for k = 1, 3 do
    out[k] = string.format('<path d="M %s %s" fill="none" stroke="%s" stroke-width="%s"/>',
      top(k, dx), down(k, dx), stroke, width or 2.4)
  end
  return table.concat(out)
end

local function svg(body)
  return string.format('<svg class="engine-waves" viewBox="0 0 %d %d" '
    .. 'preserveAspectRatio="none" aria-hidden="true" focusable="false">%s</svg>', W, H, body)
end

-- the title photo as a plain <img>, not an svg <image>: pandoc's embed-resources inlines the
-- former only. Its box is the composition's, from livery.css.
local function photo_img(src)
  if src then return string.format('<img class="engine-title-photo-img" src="%s" alt="">', src) end
  -- the livery's art.titlegraphic: a box livery.css paints (its url() is beside the css)
  return '<div class="engine-title-photo-img engine-title-photo-default"></div>'
end

-- A composition's drawing (livery.json compositions): its band, then the waves by style --
-- bands: the lines with the brand's translucent bands between them (Brand Guide p24); lines:
-- the lines alone; cover: the field to line 2, a translucent band to line 3, the lines -- or,
-- without waves, a field narrower than the slide as a straight-edged rect. `img` (the title
-- photo) goes under the waves, over the band.
local function comp_art(comp, r, img)
  local body, w = {}, comp.waves
  if comp.band then
    local b = comp.band.box
    table.insert(body, string.format('<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>',
      b[1] * W, b[2] * H, b[3] * W, b[4] * H, r[comp.band.role]))
  end
  if w and WAVES then
    local c, sw = r[w.role], w.line * W
    if w.style == "bands" then
      table.insert(body, band(1, 2, w.shift, c, w.opacity[1]) .. band(2, 3, w.shift, c, w.opacity[2]))
    elseif w.style == "cover" then
      local f = r[comp.field.role]
      table.insert(body, field(2, w.shift, f) .. band(2, 3, w.shift, f, w.opacity[1]))
    end
    table.insert(body, lines(w.shift, c, sw))
  elseif comp.field and comp.field.box[3] < 1 then
    local b = comp.field.box
    table.insert(body, string.format('<path d="M %g %g H %g V %g H %g Z" fill="%s"/>',
      b[1] * W, b[2] * H, (b[1] + b[3]) * W, (b[2] + b[4]) * H, b[1] * W, r[comp.field.role]))
  end
  local art = #body > 0 and svg(table.concat(body)) or ""
  img = img or ""
  return comp.band and art .. img or img .. art
end

-- content slides: the faint lines of the brand's content slides (p26), in the surface color
local function content_waves(c)
  if not WAVES then return "" end
  return svg(lines(SHIFT.content, c.surface))
end

---------------------------------------------------------------------------
-- document setup
---------------------------------------------------------------------------
-- livery.css with the font and logo files beside it (its url()s are bare names), and the
-- autofit script; paths relative to this filter's directory, as the dependency wants. A file with
-- a web copy (livery.json `web`, livery_build.web_plan(): a font as WOFF2, a logo at twice its
-- largest display width) goes as its copy, which livery.css names (#184)
local function add_dependency(livery)
  local function rel(p)
    if not pandoc.path.is_absolute(p) then p = pandoc.path.join({ livery.dir, p }) end
    return pandoc.path.make_relative(p, EXTDIR)
  end
  local web = livery.web or {}
  local res, seen = {}, {}
  local function add(p)
    p = web[p] and web[p].file or p
    local name = pandoc.path.filename(p)
    if not seen[name] then seen[name] = true; table.insert(res, { name = name, path = rel(p) }) end
  end
  local mono = livery.typography.monospace   -- a family name, or {family = ...}
  if type(mono) == "table" then mono = mono.family end
  local quote = livery.boxes and livery.boxes.quote and livery.boxes.quote.family   -- a bundled family or null
  for _, font in ipairs(livery.typography.fonts or {}) do   -- the families livery.css declares: base, headings, code, quote
    if font.family == livery.typography.base or font.family == livery.typography.headings or font.family == mono
        or font.family == quote then
      for _, f in ipairs(font.files or {}) do add(f.path) end
    end
  end
  local roles = {}   -- every field's mark and sign-off (marks): background, primary, the rest sorted
  for role in pairs(livery.marks) do
    if role ~= "background" and role ~= "primary" then table.insert(roles, role) end
  end
  table.sort(roles)
  table.insert(roles, 1, "primary"); table.insert(roles, 1, "background")
  for _, role in ipairs(roles) do   -- each role's logo first, then its other names sorted (no print twin: LaTeX's)
    local names = {}
    for n in pairs(livery.marks[role]) do
      if n ~= "logo" and not n:match("%-print$") then table.insert(names, n) end
    end
    table.sort(names)
    table.insert(names, 1, "logo")
    for _, n in ipairs(names) do add(livery.marks[role][n]) end
  end
  local comps = {}   -- every composition's own mark and sign-off files (an image: of its own)
  for k in pairs(livery.compositions or {}) do table.insert(comps, k) end
  table.sort(comps)
  for _, k in ipairs(comps) do
    for _, part in ipairs({ "mark", "signoff" }) do
      local p = livery.compositions[k][part]
      if type(p) == "table" and type(p.img) == "string" then add(p.img) end
    end
  end
  for _, kind in ipairs({ "title", "title-light", "section", "closing", "content", "titlegraphic" }) do   -- static art files
    if livery.art and type(livery.art[kind]) == "string" then add(livery.art[kind]) end
  end
  quarto.doc.add_html_dependency({
    name = "engine-revealjs",
    version = VERSION,
    stylesheets = { rel("build/livery.css") },
    scripts = { "engine-revealjs.js" },
    resources = res,
  })
end

-- merge key/values into the title-slide-attributes map, keeping the user's
local function title_slide_attributes(meta, kv)
  local tsa = meta["title-slide-attributes"] or {}
  for k, v in pairs(kv) do
    if tsa[k] == nil then tsa[k] = v end
  end
  meta["title-slide-attributes"] = tsa
end

function Pandoc(doc)
  slide_level = C.slide_level()
  local meta = doc.meta
  local opts = C.theme_options(meta)

  local livery = C.load_livery(meta, EXTDIR, "engine-revealjs")
  -- the filters after this one (linked-images, diagram-dark) read the livery it resolved
  if not meta["livery"] then meta["livery"] = livery.dir end
  doc = size_plots(doc, livery); meta = doc.meta
  if livery.art and livery.art.waves then
    WAVES, SHIFT = livery.art.waves.lines, livery.art.waves.shift
  end
  local r = livery.roles
  local c = { surface = r.surface, dark = r.dark }
  local comps = livery.compositions
  local band = livery.title and livery.title.style == "band"
  local light = (opts.title == "light")
  if band and light then
    C.warn("engine-revealjs: themeoptions title=light is ignored under the livery's band title")
    light = false
  end
  -- a composition's field: the slide's background color, and .engine-field unless it is the page
  -- (field: null, a photo cover's with no field over the photo, is the page)
  local function field_of(comp)
    if not comp.field then return r.background, "" end
    return r[comp.field.role], comp.field.role ~= "background" and " engine-field" or ""
  end
  local content_art = opts.waves ~= "false" and content_waves(c) or nil
  if content_art == "" then content_art = nil end

  add_dependency(livery)
  local tscale = deck_type_scale(meta, livery.type.roles.body.pt, "engine-revealjs")
  if tscale ~= 1 then   -- livery.css multiplies its base sizes by it (every other size is em-relative)
    quarto.doc.include_text("in-header", string.format("<style>:root { --engine-type-scale: %.4f; }</style>", tscale))
  end
  quarto.doc.include_text("in-header", string.format(
    "<script>document.documentElement.classList.add('engine-title-%s'%s)</script>",
    light and "light" or "dark",
    opts.autofit == "false" and ",'engine-no-autofit'" or ""))

  -- title slide: the composition by the band, a photo (the deck's or the livery's) and light
  local tcomp = comps[C.cover_name(meta, livery, light)]
  local tg = meta["titlegraphic"] and pandoc.utils.stringify(meta["titlegraphic"])
  local nophoto = tg == "none"   -- `titlegraphic: none`: the plain cover, not the livery's default
  if nophoto then tg = nil; meta["titlegraphic"] = nil end
  local default_photo = not tg and not nophoto and livery.art and type(livery.art.titlegraphic) == "string"
  local bg, fieldclass = field_of(tcomp)
  title_slide_attributes(meta, { ["data-background-color"] = bg })
  meta["engine-title-art"] = pandoc.RawInline("html", comp_art(tcomp, r, (tg or default_photo) and photo_img(tg) or nil))
  meta["engine-title-class"] = fieldclass .. (band and " engine-band" or "") .. (default_photo and " engine-title-photo" or "")
  -- a cover's byline with a box of its own (livery.json compositions): title-slide.html's second stack
  if tcomp.byline and tcomp.byline.box then meta["engine-byline"] = true end
  -- the cover's fine print (title-slide.html): C.fineprint_paragraphs, the deck's fineprint: (none:
  -- none), else the livery's default
  local fp = C.fineprint_paragraphs(meta, tcomp)
  meta["fineprint"] = #fp > 0 and pandoc.MetaBlocks(fp) or nil
  -- the marking strips, as HTML: each with its text (C.marking_texts: the deck's marking:, else the
  -- strip's default), in the livery's order; livery.css places and colors each by its class
  local divs = {}
  for _, t in ipairs(C.marking_texts(meta, livery.marking, "engine-revealjs")) do
    if t.text then
      table.insert(divs, '<div class="engine-marking engine-marking-' .. t.strip.name .. '">'
        .. pandoc.write(pandoc.Pandoc({ pandoc.Plain(t.text) }), "html"):gsub("%s+$", "") .. '</div>')
    end
  end
  local marking = #divs > 0 and table.concat(divs) or nil
  if marking then meta["engine-marking"] = pandoc.RawInline("html", marking) end
  -- the watermark, as HTML: the same element on the title slide (title-slide.html) and every slide's end
  local wtext = C.watermark_text(meta, livery)
  local watermark = wtext and ('<div class="engine-watermark">'
    .. pandoc.write(pandoc.Pandoc({ pandoc.Plain(wtext) }), "html"):gsub("%s+$", "") .. '</div>') or nil
  if watermark then meta["engine-watermark"] = pandoc.RawInline("html", watermark) end
  local ccomp = comps[band and "closing-band" or light and "closing-light" or "closing"]

  -- the references slide (a deck that cites without one gets it last): .engine-references (the scss)
  local cited = C.ensure_refs(doc.blocks, meta, slide_level)
  local refs = C.refs_heading(cited, slide_level)
  if refs then cited[refs].classes:insert("engine-references") end
  doc.blocks = cited

  -- the details slides (C.details_slides): .engine-details on the slide, which add_details() gives
  -- its tab. Under `details: hide` the page says so (html.engine-details-hide) and the theme's script
  -- leaves them out of the show; they stay in the file (Quarto drops a data-visibility="hidden"
  -- slide at render time), so ?details=show brings them back and `make qa` checks them
  local dhide = C.details_hidden(C.details_mode(meta, "engine-revealjs"), "html")
  doc.blocks = C.details_slides(doc.blocks, slide_level, "engine-revealjs", dhide, function(h)
    h.classes:insert("engine-details")
  end)
  if dhide then
    quarto.doc.include_text("in-header", "<script>document.documentElement.classList.add('engine-details-hide')</script>")
  end

  -- the content slides' grounds (C.grounds(): the deck's background-image:/background-color:, a slide's
  -- own): .engine-ground-none or -own on the slide, which livery.css paints no art on and the loop below
  -- gives no waves; its color the section's own (--engine-ground-color, the scss), its picture add_marks()'s.
  -- Each picture is named once, in a <style> in the page's header (--engine-ground-<n>, as livery.css
  -- names its files once): a deck-wide picture on thirty slides is one file in a self-contained deck
  local pictures, numbered = {}, {}
  doc.blocks = C.grounds(doc.blocks, meta, livery, slide_level, "engine-revealjs", function(h, g)
    h.classes:insert(g.image == "none" and "engine-ground-none" or "engine-ground-own")
    if g.image ~= "none" then
      if not numbered[g.image] then
        table.insert(pictures, g.image)
        numbered[g.image] = #pictures
      end
      h.attributes["data-engine-ground"] = tostring(numbered[g.image])
    end
    if g.color then h.attributes["style"] = "--engine-ground-color: " .. g.color .. ";" .. (h.attributes["style"] or "") end
  end)
  if #pictures > 0 then
    local props = {}
    for n, src in ipairs(pictures) do   -- (a CSS string: its backslashes and quotes escaped)
      props[n] = string.format('--engine-ground-%d: url("%s");', n, (src:gsub('[\\"]', "\\%0")))
    end
    quarto.doc.include_text("in-header", "<style>html:root { " .. table.concat(props, " ") .. " }</style>")
  end
  -- a content slide's waves: none on a dark slide, a deck's own ground, or a slide's own reveal background
  local function waves(blk)
    if not content_art or has_class(blk, "engine-dark") or has_class(blk, "engine-ground-none")
        or has_class(blk, "engine-ground-own") or blk.attributes["background"] or blk.attributes["background-image"]
        or blk.attributes["data-background-image"] then
      return {}
    end
    return { html(content_art) }
  end

  local out = pandoc.Blocks({})
  local i, blocks, section = 1, wrap_layout(lead_boxes(card_columns(strips(quote_boxes(flex_columns(status_items(galleries(rails(doc.blocks, livery)))), livery), livery), livery)), livery), 0
  local secs = C.sections(blocks, slide_level)   -- the dividers, for an agenda slide
  local total = 0   -- the numbered ones, for section.progress
  for _, sec in ipairs(secs) do if sec.number then total = total + 1 end end
  local eyebrow = comps.section.eyebrow
  local progress = type(eyebrow) == "table" and eyebrow.progress == true
  while i <= #blocks do
    local blk = blocks[i]
    if blk.t == "Header" and blk.level == 1 and slide_level > 1 then
      local sbg, sclass = field_of(comps.section)
      blk.classes:insert("engine-section")
      if sclass ~= "" then blk.classes:insert("engine-field") end
      blk.attributes["data-background-color"] = sbg
      if not has_class(blk, "unnumbered") then
        section = section + 1
        blk.attributes["data-engine-section"] = tostring(section)
        if progress then blk.attributes["data-engine-section-total"] = tostring(total) end   -- "3 of 5"
      end
      out:insert(blk)
      out:insert(html(comp_art(comps.section, r)))
      -- paragraphs alone between the divider and the next slide: the subtitle
      local paras
      paras, i = C.divider_subtitle(blocks, i, slide_level)
      if paras then out:insert(pandoc.Div(paras, pandoc.Attr("", { "engine-subtitle" }))) end
    elseif blk.t == "Header" and blk.level == slide_level and has_class(blk, "closing") then
      local cbg, cclass = field_of(ccomp)
      blk.attributes["data-background-color"] = cbg
      if cclass ~= "" then blk.classes:insert("engine-field") end
      if band then blk.classes:insert("engine-band") end
      out:insert(blk)
      local art = comp_art(ccomp, r)
      if art ~= "" then out:insert(html(art)) end
      i = i + 1
    elseif blk.t == "Header" and blk.level == slide_level and has_class(blk, "feature") then
      -- the body goes on a translucent panel over the photo; Space under the
      -- photo so reveal flags the slide dark (white slide number), and a
      -- missing photo is not white-on-white
      if not blk.attributes["data-background-color"] and not blk.attributes["background-color"] then
        blk.attributes["data-background-color"] = c.dark
      end
      -- feature.style: the bar (and the body on its panel), or the cover (the field and waves over
      -- the photo, the title and body in the column)
      local fimg
      if not comps.feature.panel then   -- the cover: the photo into its box, not reveal's full-bleed background
        blk.classes:insert("engine-feature-cover")
        for _, k in ipairs({ "background-image", "background", "data-background-image" }) do
          if blk.attributes[k] then fimg = fimg or blk.attributes[k]; blk.attributes[k] = nil end
        end
      end
      out:insert(blk)
      if comps.feature.bar then out:insert(html('<div class="engine-feature-bar"></div>')) end
      local fart = comp_art(comps.feature, r, fimg and photo_img(fimg))
      if fart ~= "" then out:insert(html(fart)) end
      i = i + 1
      local slide
      slide, i = C.slide_from(blocks, i, slide_level)
      local body, notes = C.split_notes(slide)
      -- raw tags, not a Div: pandoc turns a Div that starts with a heading
      -- into a <section>, which reveal would count as a slide of its own
      if #body > 0 then
        out:insert(html('<div class="engine-feature-body">'))
        out:extend(body)
        out:insert(html('</div>'))
      end
      out:extend(notes)
    elseif blk.t == "Header" and blk.level == slide_level and has_class(blk, "full") then
      i = i + 1
      local slide
      slide, i = C.slide_from(blocks, i, slide_level)
      local fig, caption, rest = C.split_full(slide)
      local gallery = fig and C.is_gallery(fig) and C.gallery_items(fig, "engine-revealjs")
      if fig and C.is_gallery(fig) and not gallery then fig = nil end   -- refused, warned of: an ordinary slide
      if fig then
        if #caption > 0 then blk.classes:insert("engine-captioned") end
        out:insert(blk)
        -- raw tags, not a Div (the <section> trap; see the feature body)
        out:insert(html('<div class="engine-full-figure">'))
        if gallery then out:extend(gallery_html(gallery)) else out:insert(fig) end
        out:insert(html("</div>"))
        if #caption > 0 then
          out:insert(html('<div class="engine-full-caption">'))
          out:extend(caption)
          out:insert(html("</div>"))
        end
        out:extend(rest)
      else
        C.warn("engine-revealjs: {.full} slide \"" .. pandoc.utils.stringify(blk.content)
          .. "\" needs one figure or a gallery, then only paragraphs; drawn as an ordinary slide")
        blk.classes = blk.classes:filter(function(c) return c ~= "full" end)
        out:insert(blk)
        out:extend(waves(blk))
        out:extend(slide)
      end
    elseif C.is_agenda(blk, slide_level) then
      -- the agenda: the numbered sections (C.agenda_rows(), by the section this slide sits in) as an
      -- <ol> of rows, the number beside the title and the divider's subtitle; the slide's own body
      -- dropped (warned), its notes kept
      blk.classes = blk.classes:filter(function(c) return c ~= "agenda" end)
      out:insert(blk)
      out:extend(waves(blk))
      i = i + 1
      local body
      body, i = C.slide_from(blocks, i, slide_level)
      local notes = C.agenda_notes(body, "engine-revealjs", pandoc.utils.stringify(blk.content))
      out:insert(html('<ol class="engine-agenda">'))
      for _, row in ipairs(C.agenda_rows(secs, section)) do
        local il = pandoc.Inlines({ html_inline(string.format('<li data-engine-state="%s"><span class="engine-agenda-number">%d</span>'
          .. '<span class="engine-agenda-text"><span class="engine-agenda-title">', row.state, row.number)) })
        il:extend(row.title)
        il:insert(html_inline("</span>"))
        if row.sub then
          il:insert(html_inline('<span class="engine-agenda-sub">')); il:extend(row.sub); il:insert(html_inline("</span>"))
        end
        il:insert(html_inline("</span></li>"))
        out:insert(pandoc.Plain(il))
      end
      out:insert(html("</ol>"))
      out:extend(notes)
    else
      out:insert(blk)
      i = i + 1
      -- (not over a slide's own background image: the waves sit above
      -- reveal's background layer)
      if blk.t == "Header" and blk.level == slide_level then out:extend(waves(blk)) end
    end
  end
  doc.blocks = add_tail(add_details(mark_notes(unwrap_layout(hoist_footnotes(add_marks(out, livery)))), livery.boxes.details.label),
                        (marking or "") .. (watermark or ""))
  return movies(doc)
end
