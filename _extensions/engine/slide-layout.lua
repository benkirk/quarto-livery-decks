-- pptx only. The theme's per-slide layout controls (.hcenter, .vcenter,
-- .center, scale="S", .fill, .full, .caution, .feature, .wide, .brand-dark; C.take_layout) mean nothing
-- to pandoc's pptx writer, which drops slide classes. Carry them to
-- the engine's pptx_steps/slide_layout.py as one speaker-notes line,
--   engine-layout: hcenter vcenter scale=1.4
-- which that script applies, and removes, after rendering. Pandoc merges
-- every notes Div on a slide, so the line joins any notes the author wrote.
-- .closing becomes `closing` (the template's Closing layout), the slide holding ::: {#refs}
-- `references` (a deck that cites without one gets it last, C.ensure_refs()); themeoptions title=light becomes
-- the string `engine-title: light` in the metadata (pandoc records lists in the pptx as empty), the
-- marking strips' texts the strings `engine-marking-<name>` (C.marking_texts, the one reader of
-- `marking:`; pandoc records a map as empty too), the watermark's text `engine-watermark`
-- (C.watermark_text) and the cover's fine print `engine-fineprint`, a line per paragraph
-- (C.fineprint_paragraphs), each `none` for none. A details slide ({.details}, C.details_slides) gets a
-- notes line of its own, `engine-details: hide` (or `show`, the deck's `details: show`), for
-- pptx_steps/details.py. A content slide with a deck's own ground (C.grounds(): background-image:,
-- background-color:, a slide's own) gets `engine-ground: none` or `engine-ground: src=<path>` (deck-
-- relative, white space, `=` and `%` percent-encoded), ` color=<RRGGBB>` after either, for
-- slide_layout.py; its attributes are off the heading, so pandoc writes no <p:bg> of its own.

if not quarto.doc.is_format("pptx") then
  return {}
end

local C = dofile(pandoc.path.join({ pandoc.path.directory(PANDOC_SCRIPT_FILE), "engine-common.lua" }))   -- beside this filter

-- the layout controls (C.take_layout, as the other formats read them) and the slide kinds
-- (C.SLIDE_KINDS), as the words of the notes line, in one order
local WORDS = { "hcenter", "vcenter", "fill", "full", "caution", "feature", "closing", "wide", "dark", "references" }

local function take_layout(blk, refs)
  local lay = C.take_layout(blk, "slide-layout")
  local have, kept = {}, pandoc.List({})
  for _, c in ipairs(blk.classes) do
    if C.SLIDE_KINDS[c] then have[c] = true else kept:insert(c) end
  end
  blk.classes = kept
  if lay then
    have.hcenter, have.vcenter, have.fill, have.caution, have.wide, have.dark = lay.h, lay.v, lay.fill, lay.caution, lay.wide, lay.dark
  end
  have.references = refs   -- the slide holding ::: {#refs} (C.refs_heading())
  local words = {}
  for _, w in ipairs(WORDS) do
    if have[w] then table.insert(words, w) end
  end
  if lay and lay.scale then table.insert(words, "scale=" .. lay.scale) end
  return #words > 0 and ("engine-layout: " .. table.concat(words, " ")) or nil
end

local function light_title(meta)
  return C.theme_options(meta).title == "light"
end

-- the cover's author and institute lines as strings (one per line): pandoc's pptx writer joins the
-- authors into the subtitle placeholder and drops the institute, and records lists in
-- docProps/custom.xml as empty strings; slide_layout.py's cover_byline() reads these
local function lines_of(v)
  local out = {}
  if not v then return out end
  for _, it in ipairs(pandoc.utils.type(v) == "List" and v or { v }) do
    local s = pandoc.utils.stringify(type(it) == "table" and (it.name and (it.name.literal or it.name)) or it)
    if s ~= "" then table.insert(out, s) end
  end
  return out
end

local function byline_meta(meta)
  local authors, institutes = lines_of(meta["by-author"] or meta["author"]), {}
  for _, it in ipairs(meta["by-author"] and meta["by-author"] or {}) do
    for _, s in ipairs(lines_of(it.affiliations)) do table.insert(institutes, s) end
  end
  if #institutes == 0 then institutes = lines_of(meta["institute"]) end
  if #authors > 0 then meta["engine-author"] = pandoc.MetaString(table.concat(authors, "\n")) end
  if #institutes > 0 then meta["engine-institute"] = pandoc.MetaString(table.concat(institutes, "\n")) end
end

-- the cover's fine print (C.fineprint_paragraphs: the deck's fineprint:, else the cover composition's
-- default) as one string, a line per paragraph (pandoc records Blocks in the pptx as their text run
-- together), for slide_layout.py's cover, which draws and never decides; "none" for none
local function fineprint_meta(meta, livery)
  local fp = C.fineprint_paragraphs(meta, livery.compositions[C.cover_name(meta, livery, light_title(meta))])
  local lines = {}
  local function parts(inl)   -- a line break parts a paragraph too: Quarto reads a metadata file's
    local run = pandoc.Inlines({})   -- blank line as one
    for _, i in ipairs(inl) do
      if i.t == "LineBreak" then table.insert(lines, pandoc.utils.stringify(run)); run = pandoc.Inlines({})
      else run:insert(i) end
    end
    table.insert(lines, pandoc.utils.stringify(run))
  end
  for _, b in ipairs(fp) do
    if b.t == "Para" or b.t == "Plain" then parts(b.content) else table.insert(lines, pandoc.utils.stringify(b)) end
  end
  meta["engine-fineprint"] = pandoc.MetaString(#lines > 0 and table.concat(lines, "\n") or "none")
end

-- every marking strip's text, one string per strip, for pptx_steps/marking.py, which draws and never
-- decides: C.marking_texts reads the deck's marking: over the livery's defaults as HTML and PDF do
-- (the livery: C.load_livery, as the other filters find it; the step sees only docProps/custom.xml,
-- where pandoc records a map as an empty string), "none" for a strip with no text
local EXTDIR = pandoc.path.directory(PANDOC_SCRIPT_FILE)
if not pandoc.path.is_absolute(EXTDIR) then
  EXTDIR = pandoc.path.join({ pandoc.system.get_working_directory(), EXTDIR })
end

local function marking_meta(meta, livery)
  for _, t in ipairs(C.marking_texts(meta, livery.marking, "slide-layout")) do
    meta["engine-marking-" .. t.strip.name] = pandoc.MetaString(t.text and pandoc.utils.stringify(t.text) or "none")
  end
end

-- the watermark's text for pptx_steps/watermark.py (C.watermark_text: the deck's watermark:, else the
-- livery's default), "none" for none
local function watermark_meta(meta, livery)
  local t = C.watermark_text(meta, livery)
  meta["engine-watermark"] = pandoc.MetaString(t and pandoc.utils.stringify(t) or "none")
end

-- a ground's notes line (C.grounds()): its picture's path percent-encoded where it would break the line's
-- words (white space, `=`) or decode wrongly (`%`); slide_layout.py decodes it once
local function ground_line(g)
  local src = g.image == "none" and "none"
    or ("src=" .. g.image:gsub("[%s=%%]", function(c) return string.format("%%%02X", c:byte()) end))
  return "engine-ground: " .. src .. (g.color and (" color=" .. g.color:sub(2)) or "")
end

function Pandoc(doc)
  if light_title(doc.meta) then doc.meta["engine-title"] = pandoc.MetaString("light") end
  byline_meta(doc.meta)
  local livery = C.load_livery(doc.meta, EXTDIR, "slide-layout")   -- once, for every reader of it
  marking_meta(doc.meta, livery)
  watermark_meta(doc.meta, livery)
  fineprint_meta(doc.meta, livery)
  local level = C.slide_level()
  -- the references slide (a deck that cites without one gets it last), before the walks below, so the
  -- deck's ground reaches an added one as in HTML
  doc.blocks = C.ensure_refs(doc.blocks, doc.meta, level)
  -- the content slides' grounds (C.grounds(), before take_layout(), which takes .brand-dark off), each
  -- marked for the loop below
  doc.blocks = C.grounds(doc.blocks, doc.meta, livery, level, "slide-layout", function(h, g)
    h.attributes["engine-ground"] = ground_line(g)
  end)
  -- the details slides (C.details_slides: the one reader), each marked for the loop below
  local hide = C.details_hidden(C.details_mode(doc.meta, "slide-layout"), "pptx")
  local blocks = C.details_slides(doc.blocks, level, "slide-layout", hide, function(h) h.attributes["engine-details"] = "1" end)
  local refs = C.refs_heading(blocks, level)
  local out, pending = pandoc.Blocks({}), {}
  local function flush()   -- the slide's lines (C.notes_lines: the steps read them line by line)
    if #pending > 0 then out:insert(C.notes_lines(pending)) end
    pending = {}
  end
  for k, b in ipairs(blocks) do
    if C.is_slide_break(b, level) then flush() end
    if b.t == "Header" and b.level == level then
      local details, ground = b.attributes["engine-details"], b.attributes["engine-ground"]
      b.attributes["engine-details"], b.attributes["engine-ground"] = nil, nil
      local line = take_layout(b, k == refs)
      if line then table.insert(pending, line) end
      if details then table.insert(pending, "engine-details: " .. (hide and "hide" or "show")) end
      if ground then table.insert(pending, ground) end
    end
    out:insert(b)
  end
  flush()
  doc.blocks = out
  return doc
end
