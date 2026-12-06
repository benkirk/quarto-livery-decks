# Unplanned-city ledger

The record of the `unplanned-city-sweep` skill (`.claude/skills/unplanned-city-sweep/SKILL.md`):
each sweep over a window of merged PRs or an area of the tree adds an entry, newest first, and
the findings nobody picked wait in **Untriaged** until a later sweep takes them up or drops them.
Window mode starts from the newest window entry's end commit (an area entry records where it
branched from, not a window read).

## Entry format

```
## <date>: <window #a–#b | area <name>>

- Mode: window | area
- Range: <end of the previous entry>..<end commit> (window), or the area name
- End commit: <sha> (the `origin/main` commit the sweep read up to, or branched from)
- Done: <finding> (#PR), ...
- Tried and dropped: <finding>: <the numbers that said no>, ...
- Open: <finding>, ...
```

## Entries

## 2026-12-05: window #182–#188 and the deferred list

- Mode: window
- Range: `7952bd3..c35e12b`. #182 (a watermark letter in `make qa`'s table check), #186 (the 26.12.0
  sprint: lean HTML, the watermark as a picture, card ink, the PDF figure fit) and #188 (content
  backgrounds and the furniture bands) read; #180 was the last sweep and #181 its release. Ben also
  asked for the deferred list: every Untriaged item and the 2026-11-13 Open list checked against the
  tree. Sixteen findings; Ben picked the fixes, the prose and every lift that leaves the decks as they
  were, and "warn and take off" for reveal's own background attributes. The visual items wait.
- End commit: `c35e12b`
- Done (this PR):
  - **nasa-ccp's PDF bullets.** Its ● and ▪ printed nothing: TeX Gyre Heros has neither. The first fix,
    a ● beside ▪ in `engine_livery.sty`'s `\newunicodechar` list, did nothing, and a test that only
    read the list passed it. `livery.sty`, which holds the glyphs, is read before that list, so the
    borrow never reached a bullet; the slide shot showed none. The itemize templates now set a glyph
    the face lacks in DejaVu Sans (`\engine@bulletglyph`, `\iffontchar`), and the test compiles a
    three-level list under every livery that names glyphs and fails on "Missing character".
  - **One path encoder**, `C.encode_src()`, for grid-pptx, movie-pptx and slide-layout (#188's F7).
  - **reveal's own background attributes** (`background=`, `background-opacity=`,
    `data-background-image=`, ...) on a content heading: warned of and taken off in every format; the
    HTML alone drew them. `waves()` lost three attribute tests.
  - **Lua:** `role_hex()` for three role-or-blend lookups; `grounds()` gated by `composed_kind()`; two
    dead exports. **One band order**, `livery.CONTENT_BANDS`, held to the Lua copy by
    `test_twins_across_languages_agree` (the pptx drew footer first).
  - **Python:** `slide_layout.hide_master()` and `_back_picture()` through `_to_back()`;
    `measure.face_path()` for the watermark; `livery.linear()` (two sRGB-to-linear functions: 0.03928
    and 0.04045 agree on 8-bit channels); `html_post.raw()` for `html_weight`; `livery.web_file()`;
    `livery.rgb()` for `deck_qa` and `comp_measure`; `conftest.reveal_shim()`; `livery_build.half()`
    through `livery.half_pt()`.
  - **LaTeX:** one file cover-fit, `\engine@coverfile`, for a ground and a gallery cell (#188's F7);
    `\engine@begincard`'s dead `coltitle`.
  - **Prose and plans:** docs/authoring.md (a blend; only a light livery's `.brand-dark` ignores a
    ground; reveal's attributes), docs/formats.md (`html_post` drops unnamed faces), README.md (the
    stand-in face's license); the background-image handoff, the #136–#149 sweep's and the catalogue
    roadmap marked done.
  - **The ledger:** three Untriaged items dropped as fixed (white by hand, held by `test_cli.py`'s
    ratchet; small-caps tracking, `type.tracking`; strip spacing, `boxes.strip.gap`), the duplicate
    `version:` readers item dropped (the 2026-10-20 entry's Open list keeps it), the sprint-124 pointer
    spelled out, the note citation narrowed, #188's F7 notes taken.
  - **The skill** gains a "Proof on the page" heuristic (the bullet fix's lesson).
  - **Parity** (ncar, cu, nsi): every pptx, HTML and PDF unchanged, but for the order of the pptx
    ground's band shapes (header first now). `parity-latex`: 435 pages identical. Only nasa-ccp's PDF
    changes (its bullets print), outside parity's liveries: seen by `make shot`.
- Tried and dropped:
  - The ground through `\engine@coverbox`, the title photo's. Not flat: its `\resizebox` rounds the
    scale to five digits (0.47333), the washed photo came out 0.006pt larger, and the backgrounds
    deck's two photo pages moved by resampling noise up to 15/255. `\engine@coverfile` (graphicx's
    own `height=`/`width=`) is pixel-identical at 150 dpi; the photos keep `\engine@coverbox` (a
    `\titlegraphic` is a box).
  - `design/engine-and-liveries.md` section 10 still says `livery new` took Public Sans from
    `liveries/nasa`: a dated log, left as written.
- Noted, not proposed: `\engine@fitcap` (0.25) beside the HTML autofit's `MIN` (0.65), two mechanisms
  that need not agree; `latex/Makefile`'s bare `quarto render` (no executed cells, no
  `embed-resources`); Public Sans stored twice, in the engine and in `liveries/nasa` (each ships
  alone).
- Open:
  - A step badge's number in `on[role]` (Untriaged, finding 17), and the visual items there unchanged:
    the columns `nth-child(3)` margin, the five `ex` gaps, the inline-code tints, the fine print's
    0.85, the page number's numbers, the title-stack fractions, `corner_room()`.
  - The 2026-11-13 Open list stands: two routes for a picture and text in pptx, PDF table widths, the
    Courier stand-in.

## 2026-11-13: window #176–#179

- Mode: window
- Range: `7373e42..7952bd3`. #179, the Derecho deck's friction (#178), is the one PR read; #176 was
  the last sweep and #177 its release. The question was whether the fixes reach further and what
  debt they retire. Three findings; Ben picked all three. A fourth fix, the PDF card height, came in
  from a teammate session during the sweep.
- End commit: `7952bd3`
- Done (this PR):
  - **The lead, quote, strip or rail above a picture or table.** pptx set them beside it (Content
    with Caption), silently, and the probe deck caught it. #179's `text_then_figure()` took plain
    text only. It now takes those boxes before the shape, and a strip or quote after it, by
    returning the slide's blocks with its flow as one `.engine-flow` Div for `mark()` to finish. A
    `.caution` slide's picture and text above a linked picture or a spanned table now warn.
    `grid.py`'s lead-beside-table branch is gone, and with it `common.body_frame()`.
  - **The prose.** CLAUDE.md's "dropped by pandoc, silently, in either tier", and two sample speaker
    notes: text after a table splits the slide, text before a diagram demotes it.
  - **`code_blocks.fit()` in a group.** It measured a code block in a card or column group against
    the group's frame. It now uses the box that holds it, with python-pptx's insets, and
    `style_tables.floors()` reads a cell's margins the same way.
  - **The PDF card row.** Its height is now the tallest of each card's body plus its own head; it
    was the tallest body plus the tallest head, so a titled card beside a taller plain column got
    an empty head band at its foot.
  - **Parity** (ncar, cu, nsi):
    - pptx changes only on sample's "A lead over a table" (s9: the table drawn by `figures.py`
      under the lead), plus the title date and the notes text.
    - fixtures/shapes gains "A lead above a picture"; its 11 earlier PDF pages are pixel-identical.
    - No PDF page moved anywhere. `parity-latex`: 435 pages identical. So the card fix is flat on
      every existing row; only a mixed row changes, and `test_latex.py` pins that from the page.
  - **The skill** gains a "Sibling shapes" heuristic.
- Tried and dropped:
  - The table line height (#179's `face_line()`, Poppins 1.4) for every measured box. In
    LibreOffice's drawing of `sample.pptx` under ncar, all 80 grid text boxes hold their text with
    room to spare (`text_height()`'s 1.2 times `SLACK` 1.1), and the other liveries' faces measure
    1.2. Moving them would shift every ncar box with no failure behind it.
  - The color-stack fix on other frame kinds: the LaTeX layer's deck repeated to 143 frames and the
    cookbook to 168 compile with no overflow.
- Open:
  - **Two routes for a picture and text in pptx.** The fold (`single-body.lua`; `grid.py`'s
    `above`, `tables` and `listed` placement) handles the picture first, `text_then_figure()` the
    text first. The flow could take the picture-first case and retire most of the fold, but it would
    move every picture-with-footnote slide. Pair it with the pandoc 3.13 retirement (#166).
  - **PDF table widths** (#179's "not done"): a word wider than its `p{}` column overruns.
  - **`pptx_pdf.py`'s Courier stand-in** misses `pptx.code-typeface` (Courier New, nasa-jsc-eg).
    No failure seen.

## 2026-11-12: window #169–#175

- Mode: window
- Range: `a994644..7373e42` (#169 the pptx QA failing by default and CI's wall, #171 movies, #174
  details slides, the talk deck's friction and the pandoc 3.13 probe, #175 Quarto 1.11; #167 the
  last sweep and #168 its release the start); read as one diff, ten findings, Ben picked 1–6 and 8
- End commit: `7373e42`
- Done (#176): the root `make site` built on every PR in the `sample` job (ci.yaml ran it only
  on a tag with `PAGES` on: a release would have been its first run); the prose (docs/formats.md's
  pipeline lacked the `movie` step and `movie-pptx.lua`, its tree the movies deck and two tools; the
  release's app-open list and this skill's parity list lacked movies; the README's guide row;
  "Quarto 1.10 bundles" in two engine comments; `design/movies.md`'s State, its hand checks done);
  a type step scales small capitals' tracking in the pptx (`type_step.scale()` left `a:spc` at
  the livery's size while HTML's and the PDF's em stepped, and `details.py` measured the tab as if
  it had: a render change and parity's only difference, the `spc` of the four parts of
  `fixtures/small` that hold a tracked run, 0.64 to 0.52 pt a letter under ncar, 2.24 to 1.40 on
  the layouts' labels under cu and nsi); `C.notes_lines()`, one writer of a pptx filter's notes lines (two identical
  `flush()`es and two one-liners); the movie extensions one `movie_exts` list in Make.common (its
  wildcard and four poster rules), held to `MOVIE_MIME` and `movie.py`'s `MIME` by `test_movie.py`
  (the #171 review's F4); `test_twins_across_languages_agree` (`RAIL_MIN` and the JS autofit floor,
  `DETAILS_HIDE` and the Lua's script line); `common/utils/slide_diff.py`, the per-slide pixel
  comparison of two builds, with `tests/test_slide_diff.py` (the #157–#165 entry's open item: both
  Quarto bumps wrote it in a scratchpad)
- Tried and dropped: nothing tried was dropped. Judged and left: the poster's ffmpeg line in both
  `ensure_poster()` (Lua) and `frames2movie.make_poster()` (sharing it would make the engine call
  into `common/utils`, the wrong direction, for one line); `type_step.factor(quiet=)`, a parameter
  for one caller; `make clean` keeping a brought movie's generated posters (deliberate)
- Open: `decks/plots/gallery.py`'s `shots()` hand-rolls the browser session `screenshots.py` gave
  to `slide_shot.html_slides()` (no MathJax route, no `?details=show`; moving it shoots every slide,
  a slower `make gallery`), and `comp_measure.shoot_html()` is a third copy, by selector;
  `tests/test_talk_fixes.py` is named for a PR, six tests of five areas; the two marker-path
  encoders (`grid-pptx.lua`'s over pandoc's URL form, `movie-pptx.lua`'s over a decoded path, both
  read back by `unquote`); `notes_clrmap.py` and `single-body.lua`'s table fold until a Quarto
  release bundles pandoc 3.13 (#166); the Pages deploy itself still first runs on a tag once
  `PAGES` is on (its build no longer does)

## 2026-11-01: window #157–#165

- Mode: window
- Range: `adb9cd2..540f4c5` (#160 the Quarto pin, #162 deck deps, #157 lists under a table or
  picture and in a cell, #163 nasa-dark's highlight, #165 Quarto 1.10, #164 the issue sweep: lead
  scale=, the conda runtime, the livery-owner path in CI, the nasa-jsc-eg notes; Release
  26.10.13 the start); read as one diff with the nine seams of `design/sweep-157-165-handoff.md`,
  seven findings, Ben picked 1–5 and the convention pass (7) whole
- End commit: `540f4c5`
- Done (#167): the bullet elements one tuple (`common.BULLET`, `strip_bullets()`: grid's list
  pass, style_tables' cell lists and status_glyphs each stripped a hand subset); one writer of the
  marker text (`C.marker_text()`, `prefixed()` on it, `test_cli` holds no other Lua literal);
  the note's shape name `common.NOTE` beside `PHOTO`, common's docstring on names as the steps'
  interface; conftest's `make_deck()` and `one_line()` (two `make()` runners and two line joiners,
  one named `flat` over conftest's `flat(shapes)`); the make files' names on the GNU manual's
  rule (upper a knob or read-out, lower the file's own: some thirty private names, `DEPS` →
  `prereqs`, `DECKS_SIF` → `sif_file`, Make.container's `DECKS_RUN`/`BASE`/`MOUNTS` →
  `container_run`/`mount_base`/`mounts`) with `tests/test_make_names.py` (the convention, and
  `make -n --warn-undefined-variables` under four runtimes pinned to the knobs a deck leaves
  unset, so a mistyped private name fails); the prose (the Quarto floor and the env's pin as two
  numbers, `deps` in the target list, conda under "Per runtime", the README's checkout env, the
  sprint-124 State, ci.yaml's consumer comment); the skill's two drift shapes; this handoff
  committed
- Tried and dropped: a shared `common/Make.dispatch` for the four-line goal block of
  `Make.conda` and `Make.container` (DECKS goals, `.PHONY`, the dependency, `@:`): four lines
  in each against a third file and a run-target variable the 3.81 header must parse, the run
  lines themselves different (publish maps to site and pushes on the host under a container;
  runs inside under conda); a lived-in-HOME `report` row for a deps folder of another Python
  (the key names the Python, so such a folder is simply not matched and the build says `make
  deps`; nothing seen); renaming the deps block's three names alone (a fourth idiom; the whole
  pass instead)
- Open: `notes_clrmap.py` and `single-body.lua`'s table fold to reevaluate when Quarto's pandoc
  reaches 3.10.1/3.13 (#166); `scratchpad/slidediff.py`, the per-slide pixel diff of the 1.10
  bump, a home in `common/utils/` if a second bump comes
- Closed after (#169, 2026-11-01): the sample job's second quickstart build measured 41 s on
  CI, not ~3 min: kept as it is; `QA_PPTX_FAIL` (carried since #136–#149) flipped to failing by
  default, the two false shapes of the pptx checks taught to deck_qa (a lone symbol's box is its
  fallback face's; an overlap must pass `SPILL` of the taller box, a big line's leading): 42 CI
  hints to 0 across the ten quickstarts, the sample and plots. The same PR took `runtimes` off
  PRs that touch no runtime file and moved the image's pull-back checks beside the deck jobs
  (~17 min of wall to ~10.5). Judged and left: gating `make measure` on PRs (2.5 min inside the
  livery jobs, under a minute of wall; Ben keeps the sheets on every PR), splitting the latex job
  (a second 8 GB image pull for ~1 min).

## 2026-10-24: window #136–#149

- Mode: window
- Range: `f493a70..de1ce55` (#136 the sweep of #127–#135, #138 the themes sweep, #139 the docs
  sweep, #145 consumer friction, #146 nasa-ccp and the named strips, #148 cells and the dark
  slide, #149 corner marks, the watermark and livery_mpl on pip; releases 26.10.9–26.10.11);
  read in four area passes, 31 findings, Ben picked Tier 1 and 2, then finding 9 of Tier 3
  (`design/sweep-136-149-handoff.md`)
- End commit: `de1ce55`
- Done (#150): the fixes that move a render: the PDF's lead, strip and caution body on a dark
  frame kept the livery's text (on-dark on their light fills before: `\engine@lightcolors`,
  `\engine@lightbox`); HTML's marking strips and watermark on every slide by one tail walk
  (`add_tail()`: a `---` slide or the blocks before the first heading had none; under nasa-ccp
  and nasa-jsc-eg a columns row now takes Quarto's 0.8em like every other livery's); `.full` and
  `.feature` ignore `.brand-dark` in every format, warned (beamer drew the frame dark); an HTML
  dark slide's inline code in a caution body, and in a lead, strip, card or callout (yellow on
  the light fill), off the field; the table's rules as `boxes.table` (finding 9, Ben's pick
  after the Tier 1 and 2 work: the head rule primary-contrast in every format, one width per
  rule, the PDF's thinner). `make qa`'s pptx hints read a bottom-right number as the footline
  (nsi: sample 49 → 1, quickstart 13 → 0, plots 15 → 1, fixtures 50 → 5). The dark slide's
  swapped roles one list, `livery.DARK_SWAP` (`DARK_INK`, `\engine@darkswap`/`\engine@darkswapped`
  and the css's code rules from it); the cover's fine print through one reader,
  `C.fineprint_paragraphs()` (`engine-fineprint` always written, `none` for none); `comp_of()`
  and `FIELD_LAYOUTS` in `livery.py`, `BAND` and `PHOTO` in common; `C.is_rendered()`,
  `C.decode_src()`, a grid cell's table parsed once; beamer's `card_body` on `cell_figure()`
  (flat: the PDF's plot cells are raw LaTeX by then); `measure.table_height()`, `CELL_MAR` in
  common; `peek_marker()` and `LAYOUT_KEY`; the JS's `FURNITURE` list with deck_qa's pinned to
  it; `linked-images.lua` on the muted role, its livery load gone; the dead keyword defaults
  and unused names; `LEAD_GAP` named (the flat option); conftest's `run_steps`, `flavor`,
  `title_ph`, `bare_env`; `livery placeholders -o`; CI's pip probe trimmed to the wheel and the
  PDF's family; slide-layout.lua's `WORDS` pinned; the comments, cu's and nsi's reference notes,
  the quickstart's pipeline diagram and formats.md's step list, the changelog's wording, the
  window's handoff State lines and the design log
- Tried and dropped: none
- Open: `QA_PPTX_FAIL=1` on CI's sample `make qa` waits on the one hint left there, the caution
  slide's ⚠︎ overlapping its title's first letter as LibreOffice draws the pptx (sample s31,
  plots s13, each fixture's s5): fix or exempt the glyph, then flip it; seen while fixing the
  dark boxes, not rendered: HTML links in a box on a dark slide take secondary on the light
  fill (`section.has-dark-background a`), a code block on a dark slide may take the warning ink
  on its light field (`has-dark-background code` matches `pre code`), beamer's
  `\engine@agenda@next{\color{BrandText}}` on a dark frame, a beamer card on a dark frame keeping
  only its text, label and number (its bullets and alerts secondary); the step harness's other
  copies (`test_grid`, `test_footnotes`, `test_gallery`, `test_quote`, `test_status`,
  `test_section_subtitle`; hand flavors in `test_compositions`, `test_cover_field`,
  `test_schema`, `test_cli`) could take `run_steps` and `flavor`; pyflakes' f-strings without
  placeholders at `livery_build.py`, `livery_inspect.py`, `pptx_waves.py`

## 2026-10-23: area docs (the user-facing docs after #138)

- Mode: area (`docs`, the user-facing part: README.md, docs/*.md, liveries/README.md,
  latex/README.md, latex/authoring.md, decks/plots/README.md, the quickstart's and sample's
  prose, the changelog's Unreleased section; CLAUDE.md, design/, the generated REFERENCE.md,
  code and tests out of scope), read against the code as it stands after #138; the Untriaged
  list held no docs item to start from
- Range: the area
- End commit: `c0ac0be` (#138, the branch point)
- Done (#139): American spelling (judgment, license, labeling, centered); the guides' intros
  listing the element sprints' patterns; liveries/README's ragged lines and the cookbook's
  filler typos; text on a field named by its role (a solid card's text, `.brand-dark`,
  title=light: "white" and "Space" gone); latex/README's roles (`BrandOnDark`) and exported
  palette names (one list per family, nasa-dark's and nasa-jsc-eg's extras); the sample's
  closing-in-pptx and SVG-in-pptx claims; livery-neutral prose for the caution slide's role and
  the text face; the quickstart's pipeline diagram with every filter and step; the README shots
  #138 moved (tracking, the gallery's dividers) reshot; `make previews` making `latex/preview.png`
  (shot by hand at the flatten until now, `sheet.py --pages`)
- Tried and dropped: none
- Open: `decks/plots/screenshots/liveries.png` (shot at #70) sees only #138's 1 → 1.4 px
  hairline, not worth six HTML builds until the plots change; `01-title.png` and `pdf.png` carry
  `date: last-modified`, so every reshoot after an edit churns them by the date alone (the
  screenshot recipe could pin the date); CLAUDE.md "The engine" names `sample.png` as what `make
  previews` makes, now three images (out of this sweep's scope). (The README's "white-rule
  insignia" for nasa's mark is right, the window sweep #136–#149 found: `logo.dark` is
  `meatball-rule`, `liveries/nasa/_brand.yml`.)

## 2026-10-22: area themes (the "one look, one key" sprint)

- Mode: area (`themes`: the beamer `*.sty`, the revealjs `*.scss`, the pptx steps that draw the same
  looks, and `livery_build.py`'s emitters), from the window #127–#135 entry's deferred list and
  the Untriaged piles of the same kind; the plan is `design/one-look-one-key-handoff.md`
- Range: the area
- End commit: `81a3c9d` (release 26.10.9, the branch point)
- Done (#138): the content title band from `frametitle.top/height/rule-y` (the pptx title centered
  in the band as HTML and beamer, the PDF's tab the band's height; Ben's pick); the hairline from
  `frametitle.rule-width/rule-color` (the `rule` blend at beamer's 0.4 pt, pick C; the dark PDF's
  hairline was near-black on black); the theme's `ex` gaps as em of their element from
  `boxes.note.gap`, `boxes.quote.attribution-gap`, `section.eyebrow-gap`, `section.subtitle-gap`
  (the PDF's gaps as keys, HTML shrinks to them; the pptx divider's pixel copies and the
  attribution's missing gap went with them); `boxes.footnote` (hang 0.9, gap 0.55, step 0.3, the
  `rule` blend; the pptx hangs the marker, spaces by gap and step, sets the mark bold);
  `boxes.strip.gap`; `type.tracking` (0.08: at 0.1 pdftotext splits the PDF's tracked words);
  the derived `on-dark` role for every white written by hand (the scss's four Sass defaults
  stay; the ratchet's ceilings fell to 4 and 0). Each change of look judged on a before/after
  contact sheet in all three formats under ncar, cu and nasa-dark; parity named every page and
  slide that moved, in each commit
- Tried and dropped: none
- Open: the pptx footnote rule (a shape drawn at style time is orphaned when `grid.py` or
  `columns.py` moves the paragraph; a late step would need the paragraph's rendered position,
  which nothing knows before PowerPoint opens the file); HTML's title hairline fixed at `rule-y`
  where beamer's follows a two-line title (pptx's cannot: a static layout); the pptx `::: note`
  keeps its measured placement, not `boxes.note.gap`; the four Sass defaults (`$body-bg`,
  `$dark-bg-text-color`, the mermaid pair) stay compile-time whites overridden at runtime; the
  feature panel's heading is `secondary` in HTML and the PDF but the panel's text color (white)
  in the pptx (`slide_layout.py` recolors every run), and on cu the secondary gray reads muted on
  the dark panel: a known look, left alone (Ben, 2026-10-23)

## 2026-10-22: window #127–#135

- Mode: window
- Range: `ba36ec5..f493a70` (#127 the sweep of #105–#126, #129 the LaTeX authors' layer, #131
  citations and footnotes, #132 the rail, #134 sections, quotes, the agenda and the progress mark,
  #135 image galleries; releases 26.10.7 and 26.10.8); read in four area passes (engine Python; the
  Lua filters; the beamer and revealjs themes; docs, design, CI and make), 54 leads, 26 findings,
  Ben picked the recommendation (`design/sweep-129-135-handoff.md`)
- End commit: `f493a70`
- Done (#136): a vcentered table centered on the height style_tables gives it (the untriaged
  `CELL_PAD` vs `CELL_MAR` item was a defect: 1.6 pt a row short; the one output change, named);
  the pptx steps coloring by role, not theme slot; a gallery drawn on a content slide only in every
  format (`composed_kind()`, `unwrap_galleries()`: HTML skipped one on a closing or feature slide,
  PDF and pptx drew it); the beamer `.full` reader run once; `boxes.references {hang, gap}`,
  `boxes.agenda {gap, number-width}`, `boxes.rail {ring, role}` for numbers three drawers wrote by
  hand (HTML's agenda title now hangs at the number column as PDF and pptx: its extra 0.9 em
  column gap dropped, the one look change); `--engine-leading-<role>` from `livery.css`, 16 scss
  `line-height` literals reading it (21 → 3); the Lua scaffolding (`slide_from`, `split_notes`,
  `is_notes`, `slide_level`, `warn`, `top_level`, `holds_shape`, one loader line, the small filters
  on common, dead code); the pptx idioms (`em`, `inset`, `slide_title`, `space_before`,
  `shape(preset=)`, `ooxml.py`, every Presentation step on `path`, `measure.block_height`); the
  beamer cell box, share width and share error lifted; the scss caption and trim mixins; the tests'
  harness in conftest; the records (six handoff state lines, the changelog's gaps, the Overleaf
  zip's contents named once, the grid-slide definition as `is_grid()`'s list, the small prose); CI
  checking the rendered sample's elements; two ratchets (the theme literal piles may only fall,
  `svg_fallback.DPI` = `fig-dpi`); the skill's gate-drift heuristic and its staging and worktree
  notes
- Tried and dropped: none
- Open (this window's, deferred as a "one look, one key" area sprint over the themes after the
  release, each moving a render): the slide footnotes' numbers (hang 1.1 em beamer / 0.9 em HTML /
  1.2 em beamer's own `\footnote`; rule 12mm×0.6pt vs 120px×2px; gap 0.8ex vs 0.55em; color
  `BrandText!30!BrandBackground` vs muted at 0.6 opacity) → `boxes.footnote`; the beamer's new gaps
  in `ex` where HTML's are `em` (`\enginenote` 0.4ex/0.4em, the quote attribution 0.6ex/.6em, the
  footnotes; Poppins' ex ≈ 0.55 em, so the PDF's are half); the content title band in four copies
  (beamer 0.0489/0.0778/0.1444 with `\ifdefined\engine@ft@bodytop` fallbacks twice, scss
  44px/70px/130px, `livery_template.py`'s `title_top`/`rule_y`) → `geometry.frametitle`; the title
  hairline's three blends (PDF ≈ #DCE3EA, HTML the `rule` blend #A9B8CB, pptx tx1 at 30 % ≈
  #B3C3D7; 0.4pt / 1px / 9525 EMU). Also: `grid.py` (676 lines) into `rail.py`, `agenda.py`,
  `quote.py`; `grid-pptx.lua`'s marker writer composing key=value tails; "of" ×3 →
  `section.progress-label`; `--engine-logo-aspect` and `--engine-full-footline` emitted and unread
  (delete, or HTML's full figure reads the footline and moves 60 px up to the PDF's place); the
  rails-before-status order in `grid-pptx.lua` holding only because the pptx's `fn` is identity;
  the agenda subtitle's 0.15 em gap in HTML and PDF (pptx has none); a both-filters `local function`
  whitelist as an equality pin, if the regrowth guard is wanted

## 2026-10-21: window #105–#126

- Mode: window
- Range: `62d6568..ba36ec5` (#105 consumer friction, #108 the first sweep, #109–#121 the Google
  Slides waves, notes under figures, SVG plots, Keynote notes, pytest, captions, app-open,
  Codespaces and tables, #123 nasa-jsc-eg and its engine sprint, #126 columns and cards); read in
  three area passes (engine-py; Lua and themes; docs, design, CI and make), 24 findings, Ben picked
  1–14 and 17 (`design/sweep-105-126-handoff.md`)
- End commit: `ba36ec5`
- Done (#127): ncar's pptx card head square at its foot (`top_only` never passed: a defect); the
  consumer workflow example pinned to a release that has the workflow, with `tests/test_docs.py`
  holding its pins to `_extension.yml`; runtimes.yaml's PPA add inside its own fallback; the
  changelog's link block caught up, with a ratchet; `pptx_steps/common.py` (the livery once, the
  shape and run helpers, the shape tests; `text_height` into measure.py; `livery.hex()`; a
  private-import ratchet); `livery.json latex.roles` and one unknown-`role=` check for all three
  formats (`C.box_role`, `grid._pick_role`; blends now reach the pptx); the Lua lifts
  (`is_slide_break`, `split_full`, `take_layout`, `LAYOUT_CLASSES`/`SLIDE_KINDS`/`content_heading`,
  `theme_options`, `take_footnotes`, `load_livery`; a test holds the JS and css kind lists to the
  Lua table); the glyph colors renamed `--engine-glyph-*`/`EngineGlyph*` (the `boxes.status` key
  stays); `section.label-color` resolved to a hex at build (untriaged item c); `geometry.body` and
  `geometry.half` derived once; dead code (four TeX macros, `engine-sub`, two parameters); the TeX
  requirements stated (`\NeedsTeXFormat` 2022-06-01, tcolorbox); the pptx text-height estimate on
  the template's own paragraph spacing (`livery.SPC_BEFORE`; the caution, lead, panel and note
  boxes grow 2–9 pt, nsi's band title stack moves 2 pt; shipped on the contact sheet); the
  prose batch; a state line on each finished `design/` handoff; the two heuristics below
- Done after (#129, the LaTeX-first-class sprint, 2026-10-21): `\cmark`/`\xmark`/`\pmark` and pifont
  retired from `engine_livery.sty`; `enginestatus` and `\engineglyph` are the one status idiom
- Done after (the gallery sprint, `design/gallery-handoff.md` commit 1, 2026-10-22): the lift the
  steps handoff asked for once `grid.py` passed ~600 lines (753 after the quote and the agenda):
  `body_box`, `group`, `shape`, `style_runs` and `para_text` moved to `pptx_steps/common.py`, with
  the picture recipes as new public helpers there (`contain_box`, `cover_crop`, `fit_picture`,
  which `slide_layout.py` and `gallery.py` import); `svg_fallback.py`'s rasterizer public as `rasterize_svg(svg, dpi)` (it stays
  there: that step reads no livery, and common.py loads one); `grid.run()` takes the deck's path
- Tried and dropped: none
- Open (this window's): the `.full` divergence (revealjs leaves a `.full` slide out of
  `wrap_layout` and `hoist_footnotes`, beamer does not: a `.full` frame with `scale=` is scaled in
  the PDF only; `CONTENT_KINDS` in engine-beamer.lua marks it); `notes-last.lua` and
  `linked-images.lua` keep their own one-line slide-break test (neither loads engine-common);
  the sprint-124 handoff's three follow-ups (a status-color contrast warning in `livery check`,
  `a:latin` on the ⚠ run if PowerPoint draws an emoji (seen 2026-11-01: PowerPoint on the Mac
  draws the caution emoji in a title and a status bullet, ✓ and ✗ as text; Ben: spacing fine,
  left as it is), the pptx box pads `type_step` does not
  scale); stress-test-findings' measuring scripts as a `utils/` tool; the unpicked findings, now
  under Untriaged

## 2026-10-20: area tests

- Mode: area
- Range: `tests/`, `make test` and CI's engine-test step, read after #113 landed the ninth script
- End commit: `4ab788f`
- Done (#115): the nine scripts as pytest modules, discovery the one list of tests (the
  Makefile's and CI's hand-kept lists had drifted: `test_charts.py` never ran in CI); CI's step
  calls `make test`; the duplicated `livery schema --doc --check` dropped (test_schema holds the
  reference current); the harness once in `tests/conftest.py` (ROOT, the per-livery argument, the
  pandoc deck helper the two pptx-step tests each carried, the livery subprocess); pytest-xdist
  from the start, `-n auto --dist loadfile`, with the rules that keep the suite parallel
- Tried and dropped: none
- Open: none

## 2026-10-20: window #95–#103

- Mode: window
- Range: `113892d..62d6568` (#95–#103: the runtime sprint, the shared installation, the first-run
  fixes, releases 26.10.1 and 26.10.2); read in #106's dry run, done after 26.10.3
- End commit: `62d6568`
- Done (#108): engine-common.lua for the six functions both filters carried; the version read from
  `_extension.yml` by the revealjs filter, with a test pin; luminance, contrast and mix once in
  `livery.py`, the tools importing each other by name (the tests' by-path loading and
  `_sibling()` gone); the roadmap's log closed at 26.10.0; CLAUDE.md's test list
- Tried and dropped: none
- Open: the `version:` line's three shell readers (`image.mk`, `release.yml`, `ci.yaml`), which must
  stay shell since the host side runs without Python; `livery_mpl.py` keeps its own reader because
  it ships alone in the charts zip

## Untriaged

- `engine-revealjs.scss` mixin candidates: the section, closing and feature-cover slides' identical
  flex-column block (×3, with its `html.reveal-print` restatements), the title tab (×2) and the
  field-code rule (×2); cosmetic.
- The title-stack fractions (`livery_template.py`'s band stack and `slide_layout.py`'s
  `band_stack`/`draw_feature`): hand numbers (0.04, 0.01, 0.015, 0.02, 0.16, 0.185, 0.21) beside
  the compositions' boxes.
- `build-decks.yaml`: a `framework:` input picking the submodule's tag, so a consumer pins one thing.
- `deck_qa.py`'s `h * 0.16` for the title line (nsi and nasa-jsc-eg sit lower).
- `livery.canvas_scale()` bypassed by `livery_template.py`'s own `self.k`.
- The sprint-124 handoff's three follow-ups: the status colors are not in `livery_check.py`'s
  `CONTRAST` (no warning of a status glyph that does not read); `status_glyphs.py` sets no `a:latin`
  on the glyph (it shows in the run's face); `type_step.py` scales `sz` and `spc`, not a box's insets.
  And the stress-test measuring scripts.
- Deferred by the three element sprints of 2026-10-22 (`design/citations-handoff.md`, "Deferred"):
  chevron steps (`style="chevron"`), alternating timeline labels, subsections in the agenda,
  `agenda: each`, the quote's quotation-mark glyph, `current=` on the agenda, a note-style CSL
  (needs citeproc in the filter), callouts reaching pptx as a native shape, stat tiles as a card
  preset, editable pptx charts from data, icons in pptx. (The image grid with captions on that list
  is done: the gallery sprint, `design/gallery-handoff.md`.)
- Deferred by the gallery sprint (2026-10-22): links round gallery images; vector (SVG) gallery
  images in pptx (rasterized now: an svgBlip twin per picture is svg_fallback's zip surgery); cells
  of unequal size (spans or weights). (A picture or table inside a grid-slide column is done: the
  cells-dark sprint, `design/cells-dark-handoff.md`; vector pictures there are rasterized too.)
- From the agenda-quote sprint (#134): pptx draws a quote in a plain column of a grid slide but
  still flattens a strip there to its text (`grid.py` `_flat()`; `_plain_column()` could take the
  strip too); `measure.py` measures an italic quote face upright (`font()` takes a weight, no
  style); the pptx agenda's number sits on its title's line by a hand constant (0.8 of the two
  sizes' difference).
- A citation in a `::: note` that holds more than paragraphs is lost in the PDF: a note of paragraphs
  keeps pandoc's inlines (`engine-beamer.lua`'s `note_frames()`, "a note may cite"), any other goes
  through `pandoc.write(..., "latex")`, so citeproc never sees it.
- A long reference list in HTML (30 entries on one slide) shrinks to the autofit floor, then
  scrolls under Quarto's `scrollable` and runs over the slide number; the PDF breaks the frame.
- Quarto's `.reveal .slide .columns:nth-child(3) { margin-block-start: 0.8em }` counts a slide's
  children, so a body that starts with columns sits 0.8em lower under cu and nsi (heading, marks
  box, columns) than under ncar, whose content waves add a child (found by the corner-marks
  sprint's parity, 2026-10-24: one marks box per slide keeps it as it was). A theme rule zeroing
  that margin, or pinning it, would make it livery-independent; it moves pixels, so a sweep pick.
- The beamer theme's six `ex` gaps (CLAUDE.md "Divider subtitles": every gap `em`): the title to
  subtitle `-0.25ex` (outer theme), `block begin` `-0.2ex`, the feature subtitle's gap `0.3ex`
  under the bar style and `0.5ex` under cover (two numbers for one gap), the subsection page
  `0.8ex` (`\midrule`'s went with `boxes.table`); `em` of the element, a sub-point render move
  (window #136–#149, finding 26).
- Inline code on a field: four tints in HTML, three of them hand numbers (the section subtitle's
  and the closing's 16%, the feature panel's 14%, the dark slide's `dark-code` blend); beamer and
  pptx draw none. The composed fields could read `--engine-dark-code`; HTML only, slightly lighter
  (finding 27).
- The cover fine print's `opacity: 0.85` is HTML's alone (`engine-revealjs.scss`); beamer and pptx
  draw the role's color: drop it, or a `fineprint.opacity` key all three read (finding 28).
- `emit_css` restates `corner_room()` (its own inset + 40px + width, unclamped at 0 where
  `title_room()` is); beamer measures the room itself (`\engine@measureroom`, light and dark
  passes); `\engine@corner@<c>@aspect` is emitted and never read. The css could read
  `title_room()` (flat on the bundled ten); beamer could take the emitted room per role, or the
  dead emit goes: a decision on beamer's measuring (finding 29).
- An absolute `DECK_META` or `LIVERY_DIR` under a host symlink crosses into the container
  unresolved: `Make.container` realpaths the mounts but passes the variables as typed, so
  `make pptx DECK_META=/tmp/p.yml` on a Mac without quarto stops "No rule to make target
  '/tmp/p.yml'" (`/tmp` is `/private/tmp`); the inner command line could restate both as real
  paths, checked under make 3.81 and by `smoke-test.sh` per runtime (finding 30).
- The page number's place is three hand numbers (beamer's `0.075\paperheight` and `0.035`, a twin
  of `geometry.full-footline`; the scss's `50px`/`14px`; `livery_build.py`'s `'50px'`;
  `livery_template.py`): `geometry.pagenumber.{inset, bottom}` beside `corner` (finding 31).
- Deferred by the corner-marks sprint (2026-10-24, `design/marks-watermark-mpl-handoff.md` open
  question 2): composed slides taking named corners (their mark and sign-off slots and the logo
  entry's `*-height` keys stay as they were).
- A deck-wide ground does not reach a slide opened by `---` (documented by #188's F6): a deck default
  per drawer (the PDF's `\engineground{}` exists) if a deck ever needs it.
- A step badge's number is knocked out in the background color in all three formats (scss, `grid.py`
  `_badge()`, the inner theme's `enginesteps`), where #186's `on` gives each role its text color:
  `on[role]` would read on a light role's badge too. Moves pixels where the two differ (window
  #182–#188, finding 17).
- Noted by #189's review (the window #182–#188 sweep):
  - the PDF's borrowed ● (DejaVu Sans, `\engine@bulletglyph`) is heavier than the HTML's bullet and
    than the face's own would be (nasa-ccp); a scale on the fallback would move it. Moves pixels.
  - reveal's own background attributes on a divider or the closing slide still reach the HTML alone
    (`# Part {background-opacity=0.5}` keeps `data-background-opacity`): `grounds()` takes them off
    content headings only, as the docs say; gate the other kinds alike if a deck ever writes one.
  - `livery.rgb()` gives 0..255 integers and `livery_charts.rgb()` 0..1 floats, one name in sibling
    modules; nothing imports the wrong one.
