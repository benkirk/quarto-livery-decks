# Sprint handoff: bring your own content background (`background-image`), with livery furniture bands

**State (2026-12-05):** landed as #188, squash `c35e12b`, reviewed sound the same day; the window sweep
of #182–#188 followed (`design/unplanned-city-ledger.md`), then the 26.12.0 release. Departures from
the plan below: Ben's answers made `{background-image=livery}` and `background-color` in scope (the
"Not in scope" section predates them); the HTML picture is an element painting `--engine-ground-<n>`,
each file named once in a header `<style>` (review F1), not reveal's `data-background-image`; a
picture is a `.jpg` or `.png` (F3) and an empty key is warned of (F4); nasa-ccp's band is
`[{header: 0.1898}]`, a band's own cut at the bar's foot (F5), not `[header]`; a `---` slide keeps the
livery's ground (F6, documented). The sweep then had reveal's own background attributes warned of and
taken off in every format. Written on `main` at `da1f76c` (#186).

**For a fresh session.**
- One PR against `main`, on branch `decks/background-image` from `origin/main`, a commit per item
  below in order, squash-merged once, no version bump.
- Read first:
  - `CLAUDE.md` whole, especially:
    - "Title photo" (the `none` pattern this copies);
    - "Watermark" (a deck key with a livery default, three drawers);
    - "The dark slide" (`draw_dark()`, the furniture redraw this reuses);
    - "Full-slide figures";
    - "Marks and numbers";
    - "Content title" (`frametitle.body`);
    - "revealjs (HTML) theme" (`url()`s only in livery.css, `css_files_once`);
    - "Checking a change".
  - `design/marks-watermark-mpl-handoff.md` for the shape and house rules of a feature sprint.
- Then: `source etc/config_env.sh`, branch, take the parity baselines (Verification 1), and
  commit this file as commit 0.
- Report at the end of each commit: what moved, what the tests assert, what parity named.
- Report back to Ben when the PR is open, for `/pr-review`.

**House rules.**
- One reader, one drawer per format, every number from the livery.
- No new geometry numbers: the cuts below are existing ones.
- `liveries/*/build/` and every `template.pptx` are generated and committed (`livery build
  liveries/*/`, `livery template` only if a template changes; this sprint should change none).
- A livery key is renamed only with Ben's agreement.
- American spelling.
- A test writes only under `tmp_path`.
- No compatibility shims.
- Line numbers below are on `da1f76c`; re-grep.

## Why

A content slide's background is the livery's `art.content`:
- cu: the Flatirons;
- nsi: the pre-faded ISS photo;
- nasa-dark: the starfield;
- nasa-jsc-eg and nasa-ccp: a picture rendered from the brand template, whose top strip is the
  title band;
- ncar and its family: the wave lines instead (`art.waves`).

A deck cannot swap it or switch it off, in any format:
- `themeoptions: [waves=false]` drops the wave lines, not the picture.
- Per slide, only side effects drop it: `.full` hides all furniture, and `.brand-dark` replaces
  it, but only on a light livery.
- In HTML, reveal's own `background-image` on a content slide sits UNDER the livery's CSS picture
  (livery.css paints the `<section>` itself), so on cu it is invisible.

Ben wants to switch it off globally and per slide, and to bring his own, "done properly, not
make-work". The override is the general improvement and works in every livery. The bands exist
only so the override is correct on the two template liveries, where the picture's top strip
(and nasa-jsc-eg's footer tick) is brand furniture, and the title's white text assumes the band
under it.

**Ben's picks (2026-12-05):**
- **Vocabulary: `background-image`.** It is Quarto's and reveal's word, and already the `.feature`
  slide's photo attribute in PDF and pptx. One name everywhere.
- **`none` or your own picture replaces the art AND the waves** (the whole ground).
  `waves=false` stays as it is, for the waves alone.
- **The livery declares which bands of its picture are furniture; a deck swaps only the body.**
  Header and footer art stay the brand's; there are no deck keys for them.
- **This sprint runs before 26.12.0**, then the sweep, then the release.

## The design

### The reader (`engine-common.lua`)

`ground(meta, blk, livery)`, beside `cover_name()` (~:615) and `watermark_text()` (~:601), returns
`nil` (the livery's ground), `"none"`, or a deck-relative path:
- Front matter `background-image: none | <file>` sets every content slide.
- A content slide's `## Title {background-image="images/x.jpg"}` or `{background-image=none}`
  overrides the deck's value.
- **Scope.** Content slides only.
  - `.feature` keeps its meaning: its photo, read as today (`engine-beamer.lua` ~:890,
    `slide_layout.py` `_background_photo` ~:298).
  - `.full` and `.brand-dark` ignore it, with a warning, in `take_layout()`'s pattern (~:187).
  - Covers, dividers and the closing slide are untouched, and the deck-level key does not reach
    them.
- A missing file is a warning and falls back to the livery's ground.

Strip the attribute from the heading once it has been read, so reveal and pandoc never see a
value the engine owns. HTML re-adds it as reveal's `data-background-image` (below).

### What it replaces

The ground: the livery's `art.content` picture and the waves. Everything else stays:
- the title, tab and rule;
- the corner marks;
- the marking strips;
- the page number;
- the watermark;
- the details tab;
- the body's text and boxes.

Your own picture is drawn **cover-fit and centered** in every format, since a deck's photo is
rarely exactly 16:9.

### Bands (the livery)

- **The key.** `art.content-bands`: a list drawn from `header` and `footer`.
  - Add it to `livery.schema.json` (the `art` object, ~:243, `additionalProperties: false`).
  - Set nasa-ccp to `[header]`: its picture is the title bar on white.
  - Set nasa-jsc-eg to `[header, footer]`: the translucent band and insignia glow on top, and a
    thin tick by the page number at the foot.
  - It inherits through `extends:` like any key (`merge()` ~:225).
- **The boxes.** `livery_build.py` derives them into `livery.json`, under a name you pick (e.g.
  `art.bands`: `{header: [0, 0, 1, frametitle.body], footer: [0, body-bottom, 1, 1 - body-bottom]}`).
  These are the existing cuts:
  - `frametitle.body`: ~:353, the title's foot plus `BODY_GAP`; 0.1853 on nasa-jsc-eg, 0.2028 on
    nasa-ccp.
  - `geometry.body-bottom`: 0.9222.
- **Drawing order on an overridden slide:**
  - first the ground (none: the background color; your own: your picture, cover-fit);
  - then each declared band's crop of the livery picture, at its full-slide placement, over it.
  - A livery without bands simply loses the whole picture.
- Regenerate `liveries/REFERENCE.md` (`livery schema --doc`; `test_schema` holds it current).

### HTML (`engine-revealjs.lua`; livery.css from `livery_build.emit_css` ~:1421)

- **The section.** The filter marks an overridden content section `engine-ground-none` or
  `engine-ground-own`. Your own picture goes through reveal's `data-background-image` (with
  `data-background-size="cover"`).
  - **Verify first** that pandoc's `embed-resources` inlines `data-background-image` in a
    self-contained deck (the `embed` fixture's weigh-in shows it). If it does not, carry it as an
    `<img>` behind the slide as the title photo does (`photo_img()` ~:659).
- **The livery's picture.** The livery.css art selector (`section.slide.level2:not(...)`) gains
  `:not(.engine-ground-none):not(.engine-ground-own)`, so the section stops painting it.
- **The waves.** An overridden slide skips the content waves (`content_art`, inserted at ~:958,
  :967, :991).
- **The bands.** Elements inside the slide's ONE `.engine-marks` box (`add_marks()`; the box must
  stay one element, because Quarto's `nth-child(3)` margin counts a slide's children). Each is
  absolutely positioned to its band box, holds the livery picture at the full slide size (1600 x
  900 slide px), positioned so its crop matches, and clipped by its own box.
  - The picture's `url()` stays in livery.css as a `var(--engine-file-...)` (`css_files_once`);
    no `url()` in the scss or inline.
  - Dark and print: check `?print-pdf` (`html.reveal-print`, the descendant selectors).

### PDF (`beamerouterthemeEngine.sty` background template ~:369; `engine-beamer.lua`)

- **The keys.** A frame key `engineground=none|<file>`, written by the filter per overridden frame
  (beside `enginedark`). The deck-level default goes in as a macro the filter writes into the
  header (e.g. `\enginegrounddefault{none}`); a frame's key wins.
- **The template.** Under `\engine@ifstyle{normal}` and not `\ifengine@darkframe`, an overridden
  frame draws its ground instead of `\engine@art{content}` and the waves (~:374-375):
  - none: nothing over the background color;
  - a file: cover-fit, centered, clipped to the paper (a tikz `\clip` and `\includegraphics` at
    the larger of the two scales).
- **The bands.** Each band then draws `\engine@art@content` at the same full-page placement as
  `\engine@art` (which stretches to the paper, ~:363-367), clipped to the band's box. Emit the
  boxes from livery.sty (`emit_sty`, near `\engine@art@<kind>` ~:1163).
- **Paths.** A deck path is deck-relative, as `\titlegraphic` is; the filter writes it as the
  frame key's value. Mind `texpath`-style escaping (`livery_build` ~:1023 for how the livery's
  paths are written).

### pptx (`slide-layout.lua`; `pptx_steps/slide_layout.py`)

- **The hand-off.** `slide-layout.lua` writes `engine-ground: none|<path>` on the slide's notes
  line (`LAYOUT_KEY` ~:44 pattern), and the heading's attribute is dropped so pandoc writes no
  `<p:bg>`.
  - Alternative to weigh: let pandoc write `<p:bg>` for your own picture and pull its bytes as
    `_background_photo()` does for `.feature`. That saves resolving the path in Python, but
    pandoc's fill stretches, so either way the step draws its own cover-fit picture.
- **The step.** A branch in `slide_layout.run()` beside `dark` (~:740-760), on a content slide
  with the line:
  - `showMasterSp="0"` (as `draw_dark()` ~:652 and `hide_furniture()` ~:228 set it);
  - for your own picture, a "Ground" picture via `common.fit_picture(slide, src, 0, 0, W, H,
    "cover", name="Ground")` (~:480); for none, nothing (the background color shows);
  - each declared band as "Ground band <name>", from the livery's `art.content` file, cropped to
    its box (`a:srcRect` from the band's fractions, every value an integer: Keynote and
    PowerPoint refuse a decimal);
  - the furniture redrawn: the tab, rule and corner marks from `LIVERY["furniture"]` in the
    background role's inks.
  - Lift `draw_dark()`'s redraw into ONE shared helper taking the role (or the palette), used by
    both. `common.palette(slide)` and `common.is_dark()` give the inks.
  - Everything is inserted at the back (`spTree.insert(2, ...)`), under pandoc's text, in the
    order Ground, bands, furniture.
- **The deck-wide setting** is the same branch on every content slide. The template's master
  keeps its art for slides that are not overridden; no template change.
- **Steps after this one** must still find their shapes: the watermark goes before the first text
  shape (it lands over Ground, as over the dark slide's fill), and the marking strips draw last.
  Check `details` and `movie` too.

### QA (`common/utils/deck_qa.py`)

`ink_below()` judges a PDF content page's band under the body's foot against the livery's
`art.content`, pixel by pixel, when the livery names one. On an overridden page:
- none: judge against the background color;
- your own picture: skip it, as `.full` is skipped.

nasa-jsc-eg's footer band still shows the livery picture there, so judge it against the picture.
`deck_qa` learns which pages are overridden from the PDF (a marker the theme writes, as the
details and full pages are found) or from the source. Pick one and say which in the commit.
`make measure` is unaffected: it measures compositions only.

## Commits

1. **The reader and the schema:**
   - `ground()` in `engine-common.lua`, with the scope warnings;
   - `art.content-bands` in `livery.schema.json` and `REFERENCE.md`;
   - set on nasa-ccp and nasa-jsc-eg.
2. **The build's bands:** the boxes in `livery.json` and livery.sty; `livery build liveries/*/`;
   a test of both liveries' boxes.
3. **HTML:** the section classes, the livery.css selector, the waves skipped, the band elements.
4. **PDF:** `engineground`, the deck default, the cover-fit ground and the clipped bands.
5. **pptx:** the notes line, the step's branch, and the furniture redraw shared with
   `draw_dark()`.
6. **QA:** `ink_below()` on an overridden page.
7. **The fixture and tests:**
   - `decks/fixtures/ground.qmd` (below);
   - `tests/test_ground.py`;
   - the fixture added to `decks/fixtures/Makefile`'s `DECKS`, which `parity.sh` and CI's
     fixtures `all` follow;
   - a `test_latex` case.
8. **Docs:**
   - docs/authoring.md: a "Backgrounds" section (the key, the slide attribute, cover-fit, what
     stays, `waves=false` for waves alone, the bands);
   - liveries/README.md: `content-bands`, for a livery owner;
   - CHANGELOG under `[Unreleased]` (Decks and Liveries);
   - CLAUDE.md: a "Backgrounds" bullet beside "Title photo", and the fixtures list in "Several
     decks in one directory".

### The fixture

`decks/fixtures/ground.qmd` shares nothing with `_body.qmd`:
- front matter `background-image: none`;
- a plain content slide (the deck's none);
- a slide `{background-image="images/<photo>.jpg"}`, a public-domain NASA photo already in the
  tree (e.g. copy `decks/sample/images/gallery-4.jpg`, the aurora, 960 x 640, into
  `decks/fixtures/images/` with a CREDITS.md row; it exercises the cover crop);
- a slide with a table and a `::: note` (ink_below's case);
- a `.feature` slide with its own `background-image` (untouched);
- a `.brand-dark` slide with `background-image=none` (warned, ignored).

### `tests/test_ground.py`

- The reader under `pandoc lua` (`conftest.lua_common`):
  - the deck key, and a slide's override of it;
  - none against a path;
  - `.feature` untouched;
  - the warnings on `.full` and `.brand-dark`;
  - a missing file warned.
- The pptx step (`conftest.run_steps`) on a two-slide deck under nasa-jsc-eg:
  - `showMasterSp="0"` on the overridden slide only;
  - "Ground" with an integer `srcRect` (cover);
  - "Ground band header" and "Ground band footer";
  - the tab, rule and marks present;
  - no float attribute anywhere.
- `livery.json` bands for nasa-ccp and nasa-jsc-eg, and none on cu.
- HTML: the section classes and no `url()` outside livery.css (`css_files_once`).

## Verification

1. **Before commit 1:** `tests/parity.sh baseline` (quickstart, sample, fixtures, plots, movies
   under ncar, cu, nsi), the same day as the check.
2. **After each commit:** `python3 -m pytest tests -k <area>`; after the last, `make test`.
3. **Parity check:** no existing deck moves in any format; only the new `ground` fixture appears,
   named as new.
4. **`make qa` on the fixture** under ncar (waves), cu (a photo ground), nasa-jsc-eg and nasa-ccp
   (bands), and nasa-dark. Then `make shot TITLE=... FORMAT=all` on each override slide, and look
   at the images:
   - the band seam at the title's foot;
   - the cover crop;
   - the marks redrawn in pptx.
5. **HTML:** the fixture under `embed-resources` (a deck-level `-M embed-resources:true` build or a
   variant) shows your own picture with nothing missing; `?print-pdf` keeps the ground.
6. **On the Mac:** `tests/app-open.sh` with the fixture's pptx built: Keynote and PowerPoint open a
   master-hidden slide with a cropped picture.
7. **Open the PR** with the per-commit reasons and the checks, then report to Ben for
   `/pr-review`.

## Open questions for Ben (ask at the start, with a recommendation)

- **A slide restoring the livery's ground when the deck says none.** `background-image=livery`? Cheap
  to add; recommend yes only if the fixture shows a real need.
- **A color instead of a picture** (`background-image` is a picture name). Not in scope; a
  `background-color` attribute would be its own key.
