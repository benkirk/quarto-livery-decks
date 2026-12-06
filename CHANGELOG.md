# Changelog

What each release changes for the people who use it, newest first, in the
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) shape: **Decks** (what a deck author
sees), **Liveries** (what a livery owner must do), **Plots** (what a plot author sees) and
**LaTeX** (the theme's options and commands). The engineering narrative up to the first release
is `design/engine-and-liveries.md`, section 10; since then the PR bodies and
`design/unplanned-city-ledger.md`.

**Versions are calendar versions, `YY.MM.N`**: the year and month of the release, the month
unpadded, and `N`, from 0, the month's release count (`26.10.0`, `26.10.1`, ..., `26.11.0`). The
version is the engine's, `version:` in `_extensions/engine/_extension.yml`, and a release is the
tag `v<version>`. Tags are never moved: another release in the month is the next `N`. The
month's newest release is also `YY.MM` where a tool supports a moving name: the container image
(`ghcr.io/benkirk/quarto-livery-decks:26.10`). Compatibility is not in the number: a livery's
contract is its `schema:` (1), and what a release asks of you is in its *Liveries* section here.
A release's entry is written here before its tag is pushed, and becomes its notes on GitHub.

## [Unreleased]

## [26.12.0] - 2026-12-05

A deck's own content background (`background-image:`, `background-color:`, per slide or for the
whole deck, with the livery's header and footer bands kept over it) and a backgrounds cookbook; a
self-contained HTML deck at less than half the size; a watermark Google Slides shows faint; card
text on top in PowerPoint and readable in every role; a PDF slide's picture that gives up the room
its slide lacks; nasa-ccp's PDF bullets; and `livery new` from the engine alone.

### Decks

- **reveal's own background attributes on a content slide are warned of and dropped**
  (`background=`, `background-opacity=`, `data-background-image=`, ...): the HTML alone drew them,
  the PDF and pptx passed over them silently. `background-image=` and `background-color=` are the
  engine's, in every format (docs/authoring.md "Backgrounds").
- **nasa-ccp's PDF prints its bullets**: its ● and ▪ printed nothing, since TeX Gyre Heros has
  neither. A livery's bullet glyph that its PDF face lacks is now set in DejaVu Sans, and a test
  compiles every livery's bullets and fails on a missing glyph.
- **A deck's own content background** (docs/authoring.md "Backgrounds"): `background-image:
  none` in the front matter takes the livery's content picture and waves off every content slide,
  `background-image: <file>` puts your picture there (a `.jpg` or `.png`, cover-fit and centered), and
  `background-color: <role | hex>` a color, alone or under a picture. A slide's own
  `{background-image=...}` or `{background-color=...}` overrides the deck's, and
  `{background-image=livery}` gives one slide the livery's back. The title, its tab and rule, the
  marks, the page number, the marking strips and the watermark stay, in every format. A `.feature`
  slide's photo is unchanged; `.full` and `.brand-dark` slides keep their own ground (warned).
  `make qa` reads the band under the body against your ground. The cookbook is
  `decks/backgrounds/`: each form, and a photo washed toward the livery's background
  (`make_grounds.py`) so the text reads on it.

- **`make qa` no longer fails a table slide under a watermark**: a letter of the turned watermark
  over a table read as a cell running into the next column (a deck with `watermark: DRAFT` failed
  three table slides on an "A" and a "T"). The table check now drops the watermark's pieces, as
  the other text checks already did.
- **`make qa` no longer fails a plot's labels under cu, nsi and nasa-ccp**: their faces reach a
  plot's PDF as Type 3 fonts, which pdftotext boxes at about twice the glyphs' height, so the two
  lines of a label "overlapped" on chart after chart (18 pages of a 150-slide deck). On a page
  with a Type 3 font the check now looks at the page's pixels and passes two words with blank
  leading between them; text drawn over text still fails.
- **A note under a pptx table no longer sits on its last row when the table has an empty cell**:
  pandoc writes an empty cell as an empty run, which LibreOffice drops with its size, so the row
  was drawn at the template's 18 pt, a line taller than the rest and than the measure the note is
  placed by (Public Sans liveries showed it; Poppins' taller rows hid it). An empty cell is now an
  end mark at its row's size, as PowerPoint writes one, and its row is as tall as the others.
- **A PDF slide's picture gives up the room its slide lacks**: the PDF cannot shrink a slide
  that runs long, so a note under a plot or picture that filled the body ran past the foot, into
  the footer (onto nasa's bottom wordmark, and silently under the liveries with nothing there). A
  slide's one picture is now set shorter by what the slide lacks, at most a quarter of its height,
  so what follows it ends above the foot, as the HTML's autofit does. It takes one more LaTeX run
  where a slide needs it. A slide with two pictures is left as it is.
- **A card's text is on top in PowerPoint**: a card's hairline border (a picked card's outline)
  lay over the whole card inside its group, so a click on the text hit the border. It now sits
  under the text, still drawn over the card's fill and head band; the card stays one group.
- **A self-contained HTML deck is less than half the size** (#184): a deck built with
  `embed-resources: true` was 99% framework (10.4 MB for 18 slides of text). Now the livery's
  stylesheet names each logo and photo once (ncar's white logo was inlined eight times), the faces
  go as WOFF2 and the logos at twice the width they are shown at, and `make html` drops the face
  Quarto's reveal theme always brings and the engine never draws (Source Sans Pro, 3 MB). That deck
  is about 4.9 MB, and a deck with no diagram and no pictures of its own about 1.9 MB under ncar.
  The slide menu now wears the livery's face. Build it with `make`: a bare `quarto render` skips
  the last step. docs/formats.md "A self-contained deck".
- **`make site`'s index page wears the WOFF2 faces too**: it copied the livery's TTFs to `fonts/`
  (ncar: 0.8 MB) beside decks that no longer load them.
- **Diagrams as pictures in HTML, when a deck asks** (#184): `mermaid-format: png` under
  `format: engine-revealjs:` draws the diagrams as the pictures pptx and PDF carry, without the
  2.75 MB of mermaid.js. They are sized as pptx sizes them and turned to the dark on a dark livery,
  and wear mermaid's default theme, not the livery's colors and face (the trade). Live mermaid
  stays the default.
- **`html_weight.py`** (`common/utils/`) prints where a self-contained deck's bytes go.
- **A card head reads in every role** (all three formats). Its text was always the livery's
  primary text color: on cu and nsi that is black, so a `role="foreground"` or `role="dark"` card
  was black on black, and ucar's, ucp's, nasa-dark's and nasa-jsc-eg's had the same trap. The head,
  a solid card's text and a strip in a solid card now keep the primary text color where it reads at
  3:1, else take whichever of the background and the foreground reads better. ncar's and
  ncarucar's light-blue and orange heads change from white to navy, and nasa-ccp's gold and
  nasa-jsc-eg's yellow ones (each the second card of a row) from white to black.
- **Plots follow a livery switch** made from a terminal. Quarto kept a deck's Jupyter kernel alive
  for five minutes and reused it, so `make LIVERY=cu` right after an ncar build drew its plots in
  ncar's colors until the kernel was killed, and an interactive `make all` could size the PDF's
  plots as the pptx's. Every render now starts a fresh kernel (`--execute-daemon 0`).
- **The pptx watermark is faint in Google Slides too** (#183): it was a text run with a
  transparency, which Google Slides' import drops, so `watermark: DRAFT` showed solid across every
  slide. It is now a picture of the word, in the same face, color, opacity, size and angle, which
  PowerPoint, Keynote, LibreOffice and Google Slides all show faint; it is no longer text to edit
  in PowerPoint.

### Liveries

- **`art.content-bands`** (`[header]`, `[header, footer]`): the parts of a livery's content picture
  that are brand furniture, kept over a deck's own ground. `livery build` derives their boxes into
  `livery.json` `art.bands` and `livery.sty`; nasa-ccp keeps its title bar, nasa-jsc-eg its band
  and footer tick. An entry may give its band's own cut, a fraction of the height from the top,
  where the furniture ends short of the body (`[{header: 0.1898}]`, nasa-ccp's bar). A livery of
  your own whose content picture holds a title band: add the key and run `livery build`.
- **`livery.json` gains `on`**: for each role and blend, the role whose color is text on a box of
  that fill (a card's head). `livery build` derives it; `livery check` warns of a role that neither
  the primary text, the background nor the foreground reads on at 3:1.
- **`livery new` needs only the engine** (#87): its stand-in face, Public Sans, now sits beside
  the engine (`_extensions/engine/stand-in/`), so a bare copy of the engine can scaffold a livery.
- **`livery build` writes `build/web/`**, the HTML's own copies: every bundled font as WOFF2 (in
  the build of the livery that owns the file, so a flavor names its parent's) and each logo the
  HTML shows at twice its largest display width. Its stamps are in `livery.json` `web`, which
  `livery build --check` compares, and a build rewrites a copy only when its source changed. A
  livery of your own: run `livery build <dir>` and commit `build/web/` with the rest of `build/`.
  The build needs `brotli` (in the conda env and the image).

### Plots

- **`livery_mpl.fade(color, t=0.7)`**: a pale color that still shows on a dark livery. It moves
  `color` toward the plot's surface as `mix(color, surface, t)` does, but stops at 1.5:1 contrast
  with a light surface and 2:1 with a dark one, where a mix toward black sank nasa-dark's blue to
  1.1:1 (a de-emphasized path that vanished). On light liveries most fades are unchanged
  (`decks/plots/README.md`).

## [26.11.2] - 2026-11-13

What a long consumer talk (the Derecho explainer, #178) asked for: pptx slides of text and a
picture or table drawn as HTML and the PDF stack them, code blocks that keep their lines and fit
their box, table columns no narrower than their widest word, a long PDF deck that keeps its colors
(past about 125 frames every deck lost them), a PDF card beside a picture column that ends with
it, and `make qa` checks that see a split pptx slide and a PDF figure that runs off its page.

### Decks

- **pptx slides of text and a picture or table read as HTML and PDF stack them** (#178): text
  above one picture or table (pandoc set the picture beside the text at half width, or the
  paragraph as a side caption), body text before or after a `.columns` div (pandoc split the
  slide), and text after a table or picture inside a column (pandoc dropped it, silently: a †
  line, a `^[...]` note) are drawn by the engine, as cards and leads are. Where the engine
  cannot draw the picture or table (a linked picture, a table with merged cells), text after it
  in a column is still dropped, and the render now warns, naming the slide. A lead, a quote, a strip or a
  steps list above the picture or table stacks the same way, and a quote or strip after it stays
  under it. A caution slide's picture, and text above a linked picture or a table with merged
  cells, are still set beside the text, and the render warns.
- **A linked picture followed by a list or text stays on its slide** in pptx (#178), as a bare
  picture does; it split the slide.
- **pptx table columns no narrower than their widest word** (#178): a narrow table (in a
  column, or with short dash runs in its separator) no longer breaks a word inside a cell
  ("COMMUNI TY"), a short cell ("41.2 %") stays on one line when a wrapping column can give the
  room, and a table whose words cannot fit together warns, naming the slide. A `::: note` under
  a table whose last row wraps no longer overlaps it.
- **A `{.full}` caption as wide as its box** (#178): `make qa` measured a pptx full slide's
  caption against the content margin, failing one that fit its box (the slide less
  `geometry.full.pad` a side, HTML's too); it measures it against the box now, and a caption that
  does wrap grows its box upward, the picture giving way, rather than running off the slide.
- **No false "runs into the next table column"** for a paragraph just over a table (#178): its
  last line, inside the margin `make qa` reads the table's box with, read as a cell.
- **`make qa` names a split pptx slide** (#178): a slide-count mismatch with more pptx slides
  reports each untitled continuation and the slide pandoc split it from, where it said only the
  counts.
- **`make qa` fails a PDF figure that runs off its page** (#178): a picture or drawing too tall
  for the room the text above it leaves ran past the body's foot with only a hint; the check
  reads the band under the body from the page's pixels, against a livery's content art where it
  has one (marking strips and the corners' number and marks left out; `{.full}`, feature and
  closing slides skipped).
- **A text tree in a PDF code block keeps its branches** (#178): LM Mono has no box drawing
  (`├── └── │`), which dropped out of the PDF; the theme borrows DejaVu Sans Mono's, which line
  up with LM Mono's columns.
- **A long PDF deck keeps its colors** (#178): every frame left one color pushed on xdvipdfmx's
  stack (the theme's per-frame color hook runs outside any group, where its pop is lost), so past
  about 125 frames every color change was ignored, and an 82-slide deck's page came out on the
  text color; the hook's pushes are popped at the next frame.
- **A PDF card beside a picture column ends with it**: a row of cards was as tall as its tallest
  body plus its tallest head, so a titled card beside a taller plain column (a plot) took the
  column's height and its own head band again, empty at its foot. The row is now the tallest of
  each card's body and its own head, as HTML and the pptx end a card at its text.
- **pptx code blocks are blocks of lines** (#178): a block without a language (a text tree,
  terminal output) keeps its indentation and its lines single-spaced, as a highlighted one does,
  and a block wider than its box is set smaller until its longest line fits, no smaller than the
  table type (past that it wraps, and the render warns, naming the slide). `make qa` draws the
  pptx's code in a monospace face (DejaVu Sans Mono for Courier), as PowerPoint does, where
  LibreOffice drew a serif.

## [26.11.1] - 2026-11-12

Movies in decks (played in HTML and the pptx, a linked poster in the PDF, and a directory of
stills made a movie), details slides (`{.details}`: optional-depth slides marked by a tab and
hidden in the pptx), the fixes a talk built on 26.11.0 asked for, `make shot` for one slide as a
picture, `make qa` failing on the pptx's problems, and Quarto 1.11.

### Decks

- **Details slides** (docs/authoring.md "Details slides", #173): `## Title {.details}` marks an
  optional-depth slide in the flow, right after the slide it deepens. Every format marks it with a
  tab on the slide's left edge holding the word DETAILS, outside the body, which keeps its whole
  area; the pptx hides it (the slide stays in the file, in order), and the PDF and HTML show it.
  `details: show` in the front matter, or `make pptx DETAILS=show`, shows them everywhere;
  `details: hide` hides them in HTML too, where `?details=show` or `?details=hide` in the address
  decides for one visit. It goes with `scale=`, `.vcenter`, `.wide`, `.caution`, `.brand-dark`,
  `.full`, columns and cards, and both halves of a slide pandoc splits are marked and hidden. The
  slide before a run of them gets a speaker note saying how many follow. A build with `DETAILS=`
  leaves a `.details` stamp beside the deck: add it to the deck's `.gitignore` (a new
  `bin/new-deck` deck has it).
- Fixes from a talk built on 26.11.0 (#172):
  - PDF: a citation in a quote's attribution (`— @key`), a `::: note` or a `{.full}` slide's
    caption printed as its key and was missing from the references; it now reads as in HTML and
    the pptx. A citation where the PDF still cannot draw one (a slide title, a card's head, a
    gallery caption) is warned of at build time.
  - HTML: a lone, very wide picture (about 5:1) ran off the slide's right edge; it is capped at
    the body's width.
  - pptx: a hyperlink on a cover, divider, closing or `{.brand-dark}` slide was invisible (the
    link color is the field's); it takes the field's text color, underlined.
  - pptx: `{.vcenter}` now centers a slide of cards, a lead, steps, a timeline or three or more
    columns, as HTML and the PDF do.
  - pptx: the items of a `.steps` or `.timeline` row keep one text size. PowerPoint's
    shrink-on-overflow used to step one long item down alone; a row too tall for its room steps
    down together, and a hyphenated name is measured as wrapping at its hyphens, as PowerPoint
    wraps it (this moves a box by a line on a few slides whose text has hyphens).
- pptx: under a deck's size step (`type-body:`, `type-scale:`) the letter spacing of small
  capitals (a divider's "SECTION n", a table's head, a card's label, the details tab) now steps
  with their size, as HTML's and the PDF's does; it stayed at the livery's size's. Only a deck
  that sets a step changes: at `type-body: 10`, a tenth of a point a letter under ncar (body 12),
  up to 0.8 pt on a divider's label under cu and nsi (body 16).
- `make qa` fails a code block taller than its box in HTML: it scrolls inside the box, so the
  lines past it were silently missing from the slide. It also counts and draws a hidden slide
  like any other (LibreOffice's export leaves hidden slides out, which shifted every page after
  one).
- `make shot TITLE="..."` (docs/authoring.md "A picture of one slide"): one slide of a built deck
  as a PNG, found by its title, from the HTML, the PDF, the pptx or all three
  (`common/utils/slide_shot.py`).
- **Values in the text** (docs/authoring.md "Values in the text"): an inline expression is run
  and shown as its value in all three formats; the guide says how, and how to show one without
  running it. The plots deck's "Numbers in a sentence" is the example.
- `bin/new-deck --also PATH` (docs/container.md "Sharing an installation"): a Makefile that takes
  the first of several places the framework may be, for a deck used on a laptop and a cluster.
- The quickstart and sample decks' HTML can be published as this repository's site: `make site`
  at its top, deployed to GitHub Pages on a release once the repository turns it on
  (docs/other-repos.md "This repository's own site").
- `make qa` fails on the pptx's problems as it does on the PDF's: text past the right margin,
  into the footer or overlapping another word, as LibreOffice draws the deck. The checks allow
  for LibreOffice's ways (a symbol the livery's face lacks is drawn from a fallback face, whose box
  is skipped; a big line's font box reaching into the next line's is its leading, not a
  collision). `QA_PPTX_FAIL=0 make qa` keeps them hints on a machine whose LibreOffice draws
  otherwise.
- The image and the conda env carry Quarto 1.11 (1.11.9: pandoc 3.10 still, dart-sass 1.101, deno
  2.9.8, which needs macOS 12 or later). Every deck renders as under 1.10.20: each pptx slide and
  PDF page pixel for pixel, each HTML slide but for a pixel or two at the tip of reveal's progress
  bar, which differ between two builds on one Quarto too. A local env rebuilds (`make conda-env`,
  which `source etc/config_env.sh` runs when `conda-env.yaml` is newer).
- A render no longer hangs on a headless browser that is slow to start (a mermaid or Graphviz
  diagram's): Quarto 1.11 waits 15 s for it and then stops with the browser's own error, where
  1.10 waited 3 s and then for good. The image had patched 1.10's wait to 30 s and patches nothing
  now; a native build was never patched, and gains the fix.
- `themeoptions:` in a deck's front matter now adds to the shared list (`fonts=bundled`) where it
  replaced it: Quarto 1.11 combines a list a deck inherits with its own. The deck's value for a
  key still wins (`fonts=brand`), and a deck that repeats `fonts=bundled`, as the guide said to,
  builds the same.
- **Movies** (docs/authoring.md "Movies"): an image whose source is a movie
  (`![Caption](movies/vortex.mp4)`) plays in HTML and is embedded in the pptx, where PowerPoint and
  Keynote play it in the slide's frame; by default it starts with the slide, loops and is silent
  (`autoplay=false`, `loop=false`, `muted=false`). The PDF shows its poster with a play badge, a
  link to the movie (`href=` for a URL): a deliberate departure, since no PDF viewer plays a movie
  everywhere. A directory of stills, `frames/<name>/`, becomes `movies/<name>.mp4` and its poster
  before a render (`common/utils/frames2movie.py`: H.264 in 4:2:0 color, even dimensions, a
  transparent frame on the livery's background; `frames/<name>/movie.yml` for its fps, width,
  quality and poster time). `make qa` fails a movie that would not play everywhere, and
  `frames2movie.py reencode` fixes one. The cookbook is `decks/movies/`. The image has ffmpeg; on
  a Mac, `brew install ffmpeg`.

### Liveries

- `boxes.movie` (new, with defaults): the PDF's play badge, its diameter, disc fill and opacity,
  and the ink of its triangle and ring. Rebuild a livery of your own (`livery build`) to pick it up.
- `boxes.details` (new, with defaults): a details slide's tab, its `label` ("Details"), its fill
  (`role`, primary-contrast), `width`, `size` and `pad`; the width and size are derived from the
  title tab, the wide margin and the eyebrow type unless set. `livery check` reports the label's
  contrast on its fill (nsi's on its dark slide is low: a `role` of its own would fix it). Rebuild
  a livery of your own to pick it up.

### LaTeX

- `\begin{frame}[enginedetails]{Title}`: a details frame, marked by the livery's tab on the paper's
  left edge (latex/authoring.md); with any other key, `[enginedetails,enginedark]`.
- `\enginemovie[<graphics options>]{<poster>}{<link>}`, `\enginemoviebox{<link>}{<picture>}` and an
  `[enginefull=<poster>]` frame's `\enginefullmovie{<link>}`: a movie's poster under the play badge,
  linked to the movie (latex/authoring.md "Movies").

## [26.11.0] - 2026-11-01

The toolchain moves to Quarto 1.10, a deck can carry its own Python packages (`requirements.txt`
and `make deps`), a framework checkout's conda env is picked before the image, a list after a
slide's table or picture and a list in a table cell keep their bullets in pptx, a lead's lines
take a `scale=` of their own, and nasa-dark's highlight is a NASA color.

### Decks

- The image and the conda env carry Quarto 1.10 (1.10.20: pandoc 3.10, dart-sass 1.101, deno
  2.7; #161). Every deck renders pixel for pixel as under 1.9.38 in all three formats. A local env
  rebuilds (`make conda-env`, which `source etc/config_env.sh` runs when `conda-env.yaml` is newer).
- `DECKS_RUNTIME=auto` runs a framework checkout's own `conda-env/` before the image (#143): with
  no `quarto` on your PATH but the env built and `conda` on PATH, `make` runs once under `conda
  run` (`DECKS_RUNTIME=conda` names it); the container runtimes follow as before.
- A deck's own Python packages (#158): a pinned `requirements.txt` beside the Makefile and `make
  deps` install them once (in the image under a container runtime, in your env natively) into a
  folder the build puts on `PYTHONPATH`, a `{python}` cell's kernel included; only what the env
  lacks is fetched. A build whose folder is missing stops before rendering and says to run `make
  deps` (on an HPC system, on a login node: compute nodes have no network). docs/container.md
  "From your deck's Makefile".
- A bullet or numbered list after a slide's one table or picture stays on the slide in pptx, as
  bullets under the table or picture, where pandoc moved it onto an untitled slide of its own; HTML
  and the PDF already drew it there. A list item holding more than one line of text (a code block,
  a second paragraph) still splits the slide.
- A bullet list in a table cell (a grid table's) keeps its bullets in pptx, indented and spaced as
  the body's list; pandoc wrote its items as plain lines there.
- `make qa` no longer reads a line under a table, at its first column's edge, as a table cell
  running into the next column in the PDF.
- `::: {.lead scale="1.25"}` sizes a lead's lines apart from the slide (#142): that share of the
  body size in every format, the box's pads unchanged; the sample's "Options side by side" lead is
  at 1.15.

### Liveries

- nasa-dark's `highlight` (small blue text on black: examples, tips, strings, followed links) is
  `blue-tint` `#288BFF`, the Horizon Design System's `nasa-blue-tint`, in place of the reference
  deck's cyan `#00B0F0`, which was Office's "Light Blue" swatch and no NASA color (#66). The NASA
  roles themselves stay: the insignia color guide gives one hex per color for every medium.

## [26.10.13] - 2026-10-24

Cards on the livery's surface by default, with `boxes.card.tint` for a wash of the card's role
(#152); gnuplot in the livery's chart colors, font and sizes, beside matplotlib (#153, #155,
`design/plots-gnuplot-and-r.md`).

### Decks

- A card's body is on the livery's surface (NCAR's light gray), off the page as a lead is, where
  it was the page's own white; code in a card is on the background, so it still stands out. A
  solid card is unchanged.

### Liveries

- `boxes.card.fill` defaults to `surface` (was `background`); set `card: {fill: background}` for
  the white card. New `boxes.card.tint`, the card's role's share in its body over the fill: `card:
  {fill: background, tint: 0.09}` washes each card in its head's color. Rebuild (`livery build`).
- `livery build` also writes `build/livery.gp` (gnuplot's style): commit it with the rest of
  `build/` (`livery build --check` holds it current).

### Plots

- gnuplot in the livery: `import livery_gp`, then `livery_gp.plot("""...""")` (the cell's last line)
  draws a gnuplot script in the livery's chart colors, font and slide type sizes, at
  `livery_mpl.figsize()` (`kind="half"`, `height=`), the text as outlines: PDF in the PDF deck,
  SVG in pptx and HTML. `dark=True` for a `{.brand-dark}` slide; `@livery_div` for the diverging
  palette; `livery_muted`, `livery_good` ... as colors (`decks/plots/README.md` "gnuplot"). The
  plots deck has a gnuplot slide and a dark one.
- Each livery's `build/livery.gp` is gnuplot's style (the categorical slots as linetypes, the
  chrome, the default map as the palette), and `Make.common` exports `GNUPLOT_LIB`, so a plain
  gnuplot script can `load 'livery.gp'`. The charts bundle carries `livery.gp` and `livery_gp.py`.
- The image has gnuplot (`gnuplot-nox`). Natively: `brew install gnuplot`, or your distribution's
  `gnuplot-nox`.

## [26.10.12] - 2026-10-24

Pictures and tables in a grid slide's columns and cards in pptx, and the dark content slide in
every format (`design/cells-dark-handoff.md`); marks in any corner, a watermark on every slide and
`livery_mpl` from pip (`design/marks-watermark-mpl-handoff.md`); the sweep of both
(`design/sweep-136-149-handoff.md`): the dark slide's and the strips' edges, `make qa`'s pptx hints,
the table rules as livery data.

### Decks

- A picture in a card, or in a column of three or more, is drawn in the pptx at the column's
  width (a card's less its pads), its aspect kept, the caption under it in the caption look,
  as HTML and the PDF draw it; before, pandoc drew it as a shape of its own and split the slide.
  An executed plot or a baked diagram works too. A simple table in such a column is a native
  pptx table at the column's width. A table in a card is not drawn as a card in any format: the
  row is drawn as plain columns, with a warning (the PDF's rule, now everyone's). The sample
  deck shows both ("Pictures in cards", "A table between two columns"); docs/authoring.md
  "Columns" and "Cards and lead boxes".

- `{.brand-dark}` is a dark slide in every format: the content slide on the livery's dark role,
  its text on-dark, its accents secondary, the dark role's mark and sign-off, the hairline,
  table rules and muted text in dark blends; a card, lead, strip or caution body keeps its own
  colors (inline code in it too). pptx and the PDF drew an ordinary slide before, and HTML wore
  the field's mark (nsi's black lockup on black; now its white one) and colored a card's text
  white on white. Under a dark livery the class does nothing, and a `{.full}` or `{.feature}`
  slide ignores it with a warning (the picture fills the slide). docs/authoring.md "Front matter and slide kinds".

- Every card has a hairline round its edge in every format (`boxes.card.border`, 0.0016 of the
  slide's height, in the `rule` blend, the title hairline's): on a white card fill the body now
  has an edge. A picked card's outline replaces it; a solid card has none.

- `watermark: DRAFT` in a deck's front matter (any text) puts a faint diagonal word across every
  slide, behind the content, in every format. On a content slide it wears the livery's
  `watermark.color`, on a cover, divider, closing or photo slide that slide's text color, on a
  `{.brand-dark}` slide on-dark. `watermark: none` drops a livery's default. docs/authoring.md.

- nasa-ccp: the NASA insignia at the title bar's right end is a vector mark in every format (the
  content slides' top-right mark and the dividers' sign-off), where it was a bitmap in the bar's
  art; the bar's title gives it room on both sides.

- HTML draws the marking strips and the watermark on every slide, as PDF and pptx do: a slide
  opened by `---`, or the blocks before the first heading, had none (no CUI banner under
  nasa-ccp). Under nasa-ccp and nasa-jsc-eg a slide whose body starts with columns or cards now
  takes the same gap under the title as under the other liveries.

- A table's head rule is `primary-contrast` in every format (the PDF's was; HTML and pptx drew
  `primary`, which differs on cu, nsi, ucar, ucp and the NASA flavors: a thin rule in a light
  gold or teal hardly read), and each rule is one width everywhere, 3 px of 900 under the header
  and 1 px under a row, so the PDF's head rule and last rule are thinner. On a `{.brand-dark}`
  slide the head rule stays `secondary`. `boxes.table` under Liveries.

- `make qa` no longer reports a bottom-right slide number (cu, nsi, the NASA liveries) as past
  the right margin on every pptx slide, nor a linked picture's URL beside it as running into the
  footer: its pptx hints are the real ones.

### Liveries

- **Rebuild your livery** (`livery build <dir>`, or `make livery LIVERY_DIR=<dir>`): the themes
  read macros and properties only this release's `build/livery.{sty,css,json}` carry (the corner
  marks, the dark slide's swap, `boxes.table`); a livery built by an earlier release stops the PDF
  and draws HTML without them.
- **Reshape: `geometry.logo` and `signoff` became `geometry.marks.<corner>`**, one mark per corner,
  any of the four (`top-left`, `top-right`, `bottom-left`, `bottom-right`), each naming its mark;
  no alias, so a livery of your own moves its keys:
  - `geometry.logo: {corner: top-right, height, top, aspect, inset, title-height, ...}` is
    `geometry.marks.top-right: {mark: logo, height, top, aspect, inset, title-height, ...}` (its
    `corner:` names the entry; `corner: none` is no entry);
  - `signoff: {light, dark, aspect, height, bottom, corner: bottom-left}` is
    `geometry.marks.bottom-left: {mark: signoff, light, dark, aspect, height, bottom}`;
  - `signoff: null` in a flavor is `geometry.marks.<its corner>: null`;
  - `marks.<role>` names an image for `logo` and every name a corner wears; a corner's `light` and
    `dark` are the background and primary defaults.

  A flavor's corner merges over its parent's, unless it names another mark, which replaces it.
  The bundled ten moved alike (cu's corner-none logo block is gone; nsi's mark is `top-left`
  over cu's `bottom-left` sign-off; nasa-ccp's `top-left` and `top-right`), and draw as before.
  `livery.css` loses `--engine-logo-*` and `--engine-signoff-*` (an `.engine-mark-<corner>` rule
  per corner), `livery.sty` `\engine@geom@logo*` and `\engine@signoff*` (`\engine@corners` and
  `\engine@corner@<corner>@<key>`). In HTML a content slide's marks are elements now
  (`.engine-marks > .engine-mark-<corner>`), not the slide's `::after`: an `overrides/livery-extra.css`
  rule on the old pseudo-element moves to them.
- `boxes.card.border` and `border-color` (the card's hairline); `border: 0` turns it off.
- `watermark:` (optional): the watermark's look, `color` (a role, blend, palette name or hex;
  default the foreground, a content slide's), `opacity` (0.08), `angle` (30, degrees
  counter-clockwise), `size` (points on the canvas; default 120 on the default 13.33 x 7.5 in
  canvas, scaled to the livery's), and a default `text` every deck shows (none by default).
  `livery placeholders` gives a default text SAMPLE.
- `livery.json` gains `furniture` (a content slide's tab, rule, title and marks by corner) and
  the dark slide's four blends, `dark-rule`, `dark-band`, `dark-code` and `dark-muted` (on-dark
  into the dark role; `blends:` in `livery.yml` may set any of them), and its `marks` always holds
  the dark role (primary's unless `marks.dark` names its own): all derived, nothing to do for
  them. In LaTeX the marks are `\engine@mark@<role>@<name>`; `\enginelogo{light|dark}` is
  unchanged.
- `boxes.table` (optional): a table's rules, `head-rule` and `rule` (widths, of the slide's height;
  0.0033 and 0.0011) and `head-rule-color` (a role or blend name, `primary-contrast` by default).
- `livery placeholders <dir> -o FILE` writes the sample-text metadata file and prints
  `DECK_META=<file>` for make's command line (nothing for a livery without default markings).

### Plots

- A plot cell in a card or a grid column takes the column's width in the pptx, as in HTML and
  the PDF (the plots deck's "Plots in cards").
- `with livery_mpl.dark():` draws the dark chrome and colors in every format, since every format
  draws a `{.brand-dark}` slide dark; its `force=` argument is gone (it was the only way to have
  it outside HTML).
- `import livery_mpl` with no livery to find no longer raises: the module imports unconfigured
  and `livery_mpl.use(...)` configures it. `use()` takes a charts bundle's zip as it is
  (`use("ncar-charts.zip")`), unpacked once into `$XDG_CACHE_HOME` (else `~/.cache`)
  `/livery_mpl/<name>-charts-<engine>/`, or an unpacked bundle's directory. Decks are unchanged.
- `livery_mpl` installs with pip from its subdirectory at a release's tag, `pip install
  "livery-mpl @ git+https://github.com/benkirk/quarto-livery-decks@v<x.y.z>#subdirectory=_extensions/engine/mpl"`
  (Python 3.10 or later; matplotlib 3.6 or later), its `__version__` the release's; then
  `livery_mpl.use("<name>-charts.zip")` with that release's bundle. decks/plots/README.md
  "Outside the decks".

### LaTeX

- `\begin{frame}[enginedark]{...}`: a content frame on the livery's dark role, as the Quarto
  `{.brand-dark}` slide (a no-op under a dark livery); the cookbook's "Dark slide, step by step".
  `enginelead`, `enginestrip` and `enginecaution` on it keep the livery's text on their light
  fills.
- A card's `\linewidth` takes a picture at the card's width with `\enginenote{...}` as its caption
  (the cookbook's "Pictures in cards").
- `\enginewatermark{DRAFT}` in the preamble: the watermark on every frame, behind the body
  (`{}` turns a livery's default off).
- The marks are `\engine@mark@<role>@<name>` in `livery.sty` (`\engine@logo@light|dark` and
  `\engine@signoff@light|dark` are gone); `\enginelogo{light|dark}` is unchanged.

## [26.10.11] - 2026-10-23

The first consumer deck's friction list (#133, `design/consumer-friction-handoff.md`): the pptx
seams a 42-slide deck found that `make qa` could not see, and the checks that see them now.

### Decks

- A `.lead` after a figure is drawn under the picture in pptx, as HTML and PDF draw it. It
  reaches pandoc as the figure's caption (anything after a picture would split the slide), and
  PowerPoint showed the literal `⟦engine:lead⟧` markers with the text overflowing the foot; the
  engine now parts the caption's lines and draws the lead from them, and the picture yields room
  when the lead needs it. A `.lead` before a table no longer lands beside it (pandoc's Content
  with Caption): the lead sits over the table at the body's width, the note under the table.
  The sample deck shows both ("A lead under a figure", "A lead over a table").
- A deck may end on a `{.full}`, feature or agenda slide in HTML: Quarto's own
  `quarto-auto-generated-content` div, appended to the last slide, no longer makes the engine
  draw an ordinary slide (or warn of an agenda body, or draw an empty feature panel).
- `make qa` fails a pptx slide whose text still holds a grid marker (an element the pptx steps did
  not draw), and runs the pptx itself, as LibreOffice draws it, through the PDF's right-margin,
  footer and overlap checks as hints (`QA_PPTX_FAIL=1` makes them failures) with a contact
  sheet `_qa/<deck>-pptx.png`; its "runs into the next table column" reads only the table's own
  span, so bullets or a plot's labels beside a table in a `.columns` slide are no longer reported.
- An edit to the engine (a filter, a theme file, a pptx step) rebuilds the decks: the engine's
  sources are prerequisites of every format.
- `′` and `″` draw in the PDF (borrowed from DejaVu Sans, as the arrows and ⚠ are).
- A container build whose image is not pullable (between a version bump and its tag) says so
  and names the ways out, instead of the runtime's "manifest unknown".
- Quarto's `::: {.content-visible when-format=…}` divs are documented as unsupported inside the
  engine's elements (a lead or note inside one is plain text; one after a table splits the pptx
  slide).
- A livery may draw several marking strips, a CUI banner at the top and a legend at the foot,
  say. `marking: "CUI"` still sets the first and `marking: none` turns every one off; a map sets
  them by name, `marking: {banner: "CUI//SP-EXPT", legend: none}`, and a strip the deck does not
  name keeps the livery's default.
- The cover's `fineprint:` is drawn in pptx too (it showed only in HTML and PDF), a paragraph per
  paragraph, in the livery's box, size and color. A livery may give every cover a default (a
  rights notice, say), which a deck's `fineprint:` replaces; `fineprint: none` drops it.
- `make ... DECK_META=<file>` hands every render a metadata file, filling keys the deck leaves out.
  The images the framework keeps (the README's livery gallery, `livery check --qa`'s and CI's
  contact sheets) are shot under `livery placeholders <livery>`, which puts SAMPLE markings and a
  Lorem ipsum notice over a livery's defaults, so none reads as a real restricted deck.

### Plots

- A character the base face lacks (`′`, `→`) is drawn from DejaVu Sans instead of a box:
  `livery.mplstyle` names the fallback in `font.family` itself, which is where matplotlib builds
  its per-glyph chain (a generic `sans-serif` resolved to the one face).

### Liveries

- Nothing to do: every `build/livery.mplstyle` is regenerated by `livery build`.
- **`marking:` is a map of named strips** (`schema: 1` unchanged): a livery that sets one moves
  its keys under a name, `marking: {banner: {text: ..., fill: ...}}` (nasa-jsc-eg's is moved). A
  strip takes a `size` in points of its own (default the `marking` type role), and `<name>: null`
  drops a parent's strip; names are lower-case letters.
- `compositions.title.fineprint.text` (new, optional) is the cover's default small print,
  paragraphs a blank line apart; set on `title` it reaches every cover.
- `signoff: null` drops a parent's sign-off from a flavor (nasa-ccp drops nasa's agency name).
- `nasa-ccp`: NASA's Commercial Crew Program template, light, a flavor of `nasa`, whose markings
  are its point: a purple CUI banner across every slide's top and a proprietary-data legend at
  its foot (two marking strips), and the CCtCap limited-rights notice and distribution line on
  the cover (its default fine print), each the template's text unless a deck sets its own. White
  titles centered on a slate title bar between the CCP emblem and the insignia, the cover's
  Dragon, Starliner and station banner, the CCP lockup; Helvetica (TeX Gyre Heros standing in).
  The emblem, lockup and insignia are vectors (`liveries/nasa-ccp/reference/notes.md`).
- `frametitle.color` (new, optional; default the foreground) colors the content titles apart
  from the body, for titles on a bar of their own, and `frametitle.symmetric` (default false)
  mirrors the title's room beside the mark, so a centered title sits on the slide's center.

### LaTeX

- `make clean` in `latex/` works on a tree whose `talk-cu.tex` variant is already gone.
- `\enginemarking[<name>]{...}` sets a marking strip by its name; with no name it is the first
  strip, as before. An unknown name warns.
- Beside a top-left mark, a content title's gap is 0.025 of the width, as HTML and the pptx
  template have it (it was 0.03): titles start 0.005 of the width nearer the mark.
- `\titlefineprint{}` now means "no fine print"; without the command a cover shows the
  livery's default, if it has one.

## [26.10.10] - 2026-10-23

The "one look, one key" theme sprint (`design/one-look-one-key-handoff.md`): the furniture that
predates the element series drawn from one set of livery numbers in every format, so a livery
owner changes a band, a hairline or a footnote rule once.

### Decks

- The content title band is one set of numbers in every format (`frametitle.top/height/rule-y`).
  pptx: the title is centered in the band as HTML and the PDF center it, about 8 px of 900 higher
  than PowerPoint placed it (it was centered in the whole space down to the hairline). PDF: the
  accent tab beside the title is the band's height, as HTML's, not the title text's; the body
  sits 0.025 pt lower (the gap under the hairline derived once). HTML unchanged.
- The hairline under the content title is one color and one weight in every format
  (`frametitle.rule-color`, `frametitle.rule-width`): the `rule` blend the column rules already
  use, at the PDF's 0.4 pt. PDF: the hairline darkens from a near-white mix of surface, text and
  background to that mid gray (ncar #DDE3EA to #A9B8CB), and on a dark livery it appears (nasa-dark
  drew it near-black on black). HTML: 1.4 px instead of 1 px. pptx: the blend instead of the
  text color at 30 % alpha, 0.86 pt instead of 0.75.
- The gaps the PDF set in `ex` where HTML set `em` read alike (Poppins' ex is 0.55 em, so the
  PDF's were about half of HTML's): a `::: note` sits 0.3 em of the caption under its figure, a
  quote's attribution 0.5 em under the lines, a divider's eyebrow 0.33 em above its heading and
  the subtitle 0.66 em below it, in every format (`boxes.note.gap`, `boxes.quote.attribution-gap`,
  `section.eyebrow-gap`, `section.subtitle-gap`), the PDF's gaps as they were. HTML: each gap
  shrinks by 0.1–0.2 em. pptx: the attribution gains the gap (it had none); the divider's stack
  tightens by a few pixels. PDF as before. The feature panel's block headings keep their gaps,
  now in em of the heading.
- The slide footnotes read alike in every format (`boxes.footnote`). PDF: the marker's hang is
  0.9 em of the footnote size (1.1 before, 1.2 in a hand author's `\footnote`), the gap under the
  short rule 0.55 em (0.8 ex) and the step between entries 0.3 em (0.4 ex); the rule is the
  `rule` blend (text at 30 % over the background before). HTML: the rule is 2 px of the `rule`
  blend (muted at 60 % before) and the block stands on the body's foot. pptx: the marker hangs
  (the text's lines start under the text, not under the marker), is bold as in HTML and the PDF,
  and the spacing above a footnote is the gap or, after another, the step (10 pt before).
- A strip (`::: {.strip}`) has the same space above and below it in every format
  (`boxes.strip.gap`, 0.3 em of the body: HTML's margin as it was). PDF: the strip gains the gap
  above and below (it sat flush). pptx: a strip in a card gains it above and below (flush before),
  a strip on its own gains it above (it had its pad's height below only).
- Every small-caps run is tracked alike, 0.08 em of its size (`type.tracking`). HTML: a table
  header's spacing grows from 0.04 em, labels and eyebrows tighten from 0.1 (the date was 0.08).
  PDF: labels and table headers from 4 % to 8 %, the eyebrow and the date gain tracking (they
  had none). pptx: a card's label from a fixed 1 pt, a table header from 0.04 em, the eyebrow
  from 0.1, the date gains it.
- HTML: a picked card's outline (`.pick`) is whole. It was an inset shadow on the card, which the
  head's fill and a strip, both running to the card's edges, painted over; it is an overlay above
  the content now, as the PDF and pptx always drew it.
- Text on dark fields reads one role (`on-dark`) in every format: the feature slide's panel text,
  footline and slide number, the blocks on a feature frame in the PDF, a `.brand-dark` slide and
  the code tints on dividers and closings in HTML. White as before on every bundled livery; the
  PDF's feature title takes the feature composition's column role, as HTML and pptx did.
- The cookbook and the quickstart say what the code does (the docs sweep): the closing slide
  and SVG images are pptx's too, the pipeline diagram lists every filter and step, and the
  prose names a role or the text face where it named ncar's yellow, Space and Poppins. The
  README images show #138's tracking and divider gaps.

### Liveries

- `frametitle` gains the content title band: `top`, `height` and `rule-y`, fractions of the
  height (defaults 0.0489, 0.0778 and 0.1444: 44, 70 and 130 px of 900, what every format drew
  by hand before). The title is centered in the band and a taller one grows down; the accent tab
  is the band's height; the body starts a fixed 20 px under the hairline, or under a taller mark,
  as before (`frametitle.body` stays derived). Nothing to do: `livery build` writes the keys into
  every `build/`, and `livery template` draws the master from them.
- `frametitle.rule-width` (a fraction of the height, default 0.0016: the PDF's 0.4 pt, 1.4 px of
  900) and `frametitle.rule-color` (a role, a blend or a palette name, default the `rule` blend
  the column rules use) set the hairline under the content title in every format; the PDF's color
  theme and the pptx template read them (the theme's `frametitle rule` color is
  `EngineFrametitleRuleColor`). Nothing to do.
- `boxes.note.gap` (default 0.3, em of the caption type: a `::: note`'s distance under its
  figure), `boxes.quote.attribution-gap` (0.5, em of the caption: the attribution's under the
  lines), `section.eyebrow-gap` (0.33, em of the eyebrow, under it) and `section.subtitle-gap`
  (0.66, em of the subtitle, above it): the gaps HTML had in `em` and the PDF in `ex`, one number
  each, read by all three formats. Nothing to do.
- `boxes.footnote` holds the slide footnotes' numbers for every format: `rule` (0.0022 of the
  height) and `rule-length` (0.075 of the width) for the short rule above them, `rule-color` (a
  role, blend or palette name; default the `rule` blend), `width` (0.6 of the text width), and
  in em of the footnote type `gap` (0.55, under the rule), `hang` (0.9, the marker's) and `step`
  (0.3, between entries). Nothing to do.
- `boxes.strip.gap` (default 0.3, em of the body type): the space above and below a strip, in a
  card or on its own, in every format (HTML's margin before; the PDF and pptx had their own).
  Nothing to do.
- `type.tracking` (default 0.08, em of the run's size): the letter spacing of every small-caps run
  (a card's label, a divider's eyebrow, the title's date, a table header) in every format. Above
  0.08 pdftotext splits the PDF's tracked words into letters ("S E C T I O N"), so search and
  copy break. Nothing to do.
- A fourteenth role, `on-dark`: text on the `dark` role (the feature slide's bar and panel, the
  blocks on a feature frame, a `.brand-dark` slide, the code tints on a field). Derived: whichever
  of the background and the foreground reads better on dark (white on every bundled livery, so
  nothing moves); `roles.on-dark` names one instead. The themes' last hand-written whites read
  it (the scss keeps Quarto's four compile-time Sass defaults, overridden at runtime). Nothing
  to do.

### LaTeX

- `make previews` in `latex/` also writes `preview.png`, the README's starter deck under ncar
  and cu (`sheet.py --pages`); it had been shot by hand at the flatten and showed the old
  hairline. latex/README.md names `BrandOnDark` among the roles and the exported palette names
  as each `build/livery.sty` defines them.

## [26.10.9] - 2026-10-22

### Decks
- Steps and timelines: `::: {.steps}` around an ordered list draws a process as a thin rail with
  a numbered badge per step, each step's first bold run its title and the rest its text below;
  `::: {.timeline}` around a bullet list draws milestones as dots on the rail, the bold run the
  date above the dot and the rest the label below, `- [x]` a filled dot and a plain item a hollow
  one. The marks take `role=`, by default the livery's `primary-contrast` (the primary that reads
  on the background), and a badge's number is knocked out in the background color. In the pptx
  each is native shapes, one group ("Steps", "Timeline"), the badges and dots PowerPoint circles.
  Limits: six items at most, text only, on the slide itself (not in a card or a column); anything
  else warns and stays a plain list. A longer process goes on over a second slide whose list
  starts at `7.`: the badges follow the list's numbers. `docs/authoring.md` "Steps and timelines".
  The sample has one of each ("A process, step by step", "A timeline").
- Image galleries: `::: {.gallery}` around image files (each `![Caption](path)` or `![](path)`)
  draws them as a grid of equal cells, close together with no frame, a one-line caption under each
  picture in the caption look (any caption reserves the line in every cell, so a row lines up).
  `cols=` and `rows=` set the grid (by default as square as the count allows: five images are
  3 by 2), `fit=cover` crops each picture to fill its cell where the default `contain` shows it
  whole, and `height=0.6` gives the gallery that share of the body. Text above a gallery takes its
  own height and the cells share the rest; on a `{.wide}` slide the gallery takes the wider body,
  and on a `{.full}` slide the whole slide, the paragraph after it the slide's caption. In every
  format; in the pptx the pictures are cropped or fitted in place, one group ("Gallery"), and an SVG
  image is a PNG of it; in the PDF a gallery under text needs `height=` (TeX cannot measure what is
  above it). Limits: twelve images, image files only (a plot or diagram cell is refused), on the slide
  itself (not in a column or a card); anything else warns and leaves the pictures as they were.
  `docs/authoring.md` "Image galleries". The sample has three ("Six views from orbit and
  beyond", "A strip of six" wide, "Earth and space, six ways" full).
- `^[...]` footnotes are slide footnotes in every format: each takes the next of the printer's
  markers after the slide's own dagger lines (`† ‡ § ¶`), a superscript mark in the accent in the
  text, and joins the slide's footnotes under the rule (HTML, PDF) or in place, muted (pptx). pptx
  no longer adds a "Notes" slide at the end, and HTML no longer draws Quarto's own numbered aside.
  A paragraph starting with `§` or `¶` is a slide footnote too. A note in the speaker notes stays
  as it was; a fifth note on a slide, or one holding more than paragraphs, warns and stays.
- Citations (`bibliography:` and `[@key]`): the slide holding `::: {#refs}` is the references slide
  in every format, its entries in the footnote size with a 1.5 em hanging indent and 0.4 em
  between them; in the PDF its frame breaks across pages as the list needs. A deck that cites but
  has no `::: {#refs}` gets a References slide last (`reference-section-title:` names it), with a
  warning. A citation inside a slide footnote reaches the PDF too. A `.bib` or `.csl` in the deck's
  directory is a prerequisite, so editing one rebuilds the deck. The sample cites ("Citing
  sources", and "References" before its closing).
- Agenda slides: `## Agenda {.agenda}` with an empty body lists the deck's numbered sections, a
  row each (the number beside the title, the divider's subtitle under it), by position: up front
  every section upcoming; placed in a section, that one current (bold), the earlier ones done
  (muted). An unnumbered divider is not on it. In the pptx the rows are text boxes, one group
  ("Agenda"); in the PDF they are beamer's table of contents, drawn in the same rows.
  `docs/authoring.md` "Agenda". The sample has two, and its Backup divider is unnumbered.
- Quotes: `::: {.quote}` or a bare `>` blockquote sets its lines in the livery's new `quote` size
  beside a bar at its left (`role=` colors it; by default the livery's `boxes.quote.bar-color`),
  with no fill; a last line starting with `—`, `–` or `--` is the attribution, under it at the
  caption size, muted. On its own, in a column or in a card; inside a lead or a strip it warns and
  stays as its lines. In the pptx it is a text box and a bar, one group ("Quote"), and a quote in
  a column makes the slide a card slide (beside a picture or table, the slide stays pandoc's and the
  quote pandoc's own, warned). HTML's old blockquote look (a muted paragraph, a thin
  border) and the PDF's plain italic quote are gone. `docs/authoring.md` "Quotes". The sample
  has "A pull quote".
- pptx: a vcentered table (`{.vcenter}`, `{.center}`) is centered on the height its cells have once
  the table is styled (the estimate used PowerPoint's default cell margins, 1.6 pt a row short on
  ncar): the box grows that much and rises half of it. The agenda in HTML hangs its titles at the
  number column's edge, as PDF and pptx do (0.9 em further left).
- An unnumbered divider (`# Backup {.unnumbered}`) is outside the count in every format: pptx and
  PDF no longer give it a number, as HTML already did, so the dividers after it keep the numbers
  HTML shows. The PDF draws it with its subtitle (it drew no divider at all before, and the
  subtitle became a slide of its own), and a subtitle given to the next divider stays on it.

### Liveries
- `boxes.rail` (`line`, `line-color`, `badge`, `dot`, `fill`, `pad`): the look of the new steps and
  timelines, the rail's thickness and color, a step's badge, a milestone's dot, an optional cell
  behind each item. Every livery keeps its look with no change; the defaults draw the rail in the
  `rule` blend with no cell.
- `boxes.gallery` (`gap`, `pad`, `fill`): the look of the new image galleries, the gap between the
  cells (of the slide's width), a cell's inset and its caption's distance under the picture, an
  optional cell behind each picture. Nothing to do: the defaults draw a close wall of pictures
  with no cell.
- `boxes.quote` (`bar`, `bar-color`, `pad`, `family`, `style`) and the `quote` type role (24 pt on
  the default canvas, scaling with the body): the look of the new quote block, a bar at its left
  in `bar-color` and its text in the `quote` size. The bar is `primary-contrast` by default, the
  primary that reads on the background: a thin bar in `secondary` reads at 2.1:1 on ncar's white
  and 1.6:1 on ucar's, under the 3:1 a mark needs. `family` sets the lines in a face of their
  own, a family the livery bundles (`typography.fonts`; null, the default, is the body's), and
  `style` is `normal` or `italic`, in every format; `pptx.quote-typeface` names the face
  PowerPoint sets them in (by default the family's name). A family the livery does not bundle
  fails the build with its path.
- `section.progress` (default false): a numbered divider's eyebrow reads "SECTION 3 OF 5", its
  number of the deck's numbered sections, in every format.
- `boxes.agenda` (`number-color`, `current-color`): the agenda's section numbers and its current
  section's title, both `primary-contrast` by default (text on the content background: the
  divider's eyebrow color and the primary do not read there on every livery).

- `boxes.agenda.gap` and `boxes.agenda.number-width` (the row gap and the number column, em of the
  body), `boxes.rail.ring` (a pending dot's stroke, of the dot) and `boxes.rail.role` (the marks'
  color when the div names no `role=`): numbers every format drew by hand alike, now the
  livery's. Nothing to do: the defaults are those numbers. HTML's agenda title now hangs at the
  number column's edge as PDF and pptx set it (it sat 0.9 em further in).
- `boxes.references` (`hang`, `gap`): the references list's hanging indent and the gap above each
  entry, em of the footnote type, read by every format (each drew 1.5 em and 0.4 em by hand).
  Nothing to do: the defaults are those numbers.

### LaTeX
- `enginegallery` with `\engineimage[caption]{file}`: an image gallery in equal cells, `cols=`,
  `rows=`, `fit=contain|cover` and `height=` (a share of the body box) as its keys; the bare
  `[enginefull]` frame key (no image of its own) fills the slide with the gallery in its body.
  `latex/authoring.md` "Galleries"; the cookbook has the three gallery slides, and every Overleaf
  zip carries their six images.
- Steps and timelines: `\begin{enginesteps}[role=,start=]{n}` holding `\begin{enginestep}{Title} ...
  \end{enginestep}`, and `\begin{enginetimeline}[role=]{n}` holding
  `\enginemilestone[done]{Date}{Label}`: a rail through numbered badges or dots, at most six items
  (`start=7` numbers a second frame's badges on), overlays working inside a step. The cookbook
  (`latex/examples/sample.tex`) has both.
- Citations with biblatex: `\printbibliography` no longer stops the compile (the theme's
  `bibliography item` called `\insertbiblabel`, which biblatex never defines), and its list is
  set as the Quarto decks' (the footnote size, a 1.5 em hanging indent, 0.4 em between entries).
  beamer's own `\footnote` and biblatex's `\footcite` take the slide footnotes' look: the text
  muted, the mark bold in the accent, under the theme's short rule. The cookbook cites (a "Citing
  sources" frame and a References frame, `examples/references.bib`, biblatex run by bibtex;
  `backend=biber` switches to biber, which the container image does not install), every
  livery's Overleaf zip carries the bibliography, and the image installs `texlive-bibtex-extra`
  for biblatex.
- A frame that breaks across pages (`allowframebreaks`) numbers its title `(1)`, `(2)` only when it
  runs to more than one page; a one-page frame's title stands alone.
- `\begin{enginequote}[role=]{Attribution} ... \end{enginequote}`: a quote, its lines in the quote
  size beside a bar in the role (by default the livery's quote bar color), the attribution under it
  after "— " (`{}` for none); in a card or a column too. The cookbook has "A pull quote".
- `\engineagenda`: the agenda, beamer's table of contents in the Quarto decks' rows (the number,
  the title, the `\sectionsubtitle` under it; the section the frame sits in current, the earlier
  ones muted). The theme's table-of-contents templates draw a plain `\tableofcontents` the same
  way. The cookbook has an Agenda frame and a "Where we are" one, and its Backup is unnumbered.
- `\enginesectiontotal{<n>}` in the preamble: the numbered sections' count, for a livery's
  `section.progress` eyebrow ("SECTION 3 OF 5"); the Quarto filter writes it.
- `\enginesectionunnumbered{Title}{Subtitle}` draws a divider outside the count (an appendix,
  the backup slides): the divider's look without the eyebrow, and no `\section`, so no counter
  step, no table-of-contents line and no PDF bookmark (`\section*` is no substitute: it steps
  beamer's counter as `\section` does).

## [26.10.8] - 2026-10-22

### Decks
- PDF: a card's paragraphs are set in the text color. They took tcolorbox's black, which a dark
  livery's card fill hid (nasa-dark: invisible prose in a card) and a light one showed as black
  instead of the brand's; lists, labels and strips in a card colored themselves and were right.

### LaTeX
- `build/livery.sty` carries the livery's roles and blends by name (`\engine@role@<name>`, the
  color each stands for) and the card roles by place in a row (`\engine@boxes@card@roles`), so the
  theme resolves a `role=` itself.
- A strip inside a card no longer sets an overfull line (6 pt at ncar's body): the strip widened
  its line by the card's pad and took back only the left one. Nothing moves on the page; the
  `Overfull \hbox` goes from the log.
- Cards and strips take keys: `\begin{enginecards}{3}` (or weights, `{2,1,1}`) holds
  `\begin{enginecard}[role=secondary, pick, solid]{Title}{Sub}` (`{}` for no sub-line; `plain` for
  a column beside cards), and `\begin{enginestrip}[role=accent]`. A `role=` is a role or blend of
  the livery by name, else any defined color, else a warning and the default (a card's place in
  the row; a strip's accent). `pick=<2>` draws the outline on those steps only, its width kept on
  every step. The old positional form (`{<TeX color>}{<share>}{<n>}`) is gone; the Quarto filter
  writes the new one.
- Status lists: `\begin{enginestatus}` with `\done`, `\warn` and `\fail` items (an overlay spec as
  on `\item`: `\warn<2->`) and plain `\item`s, ✓ ⚠ ✗ as the bullets in the livery's status
  colors, a failed item muted to its end; `\engineglyph{done|warn|fail}` is the glyph anywhere.
  The three names exist only inside the environment. `\cmark`, `\xmark` and `\pmark` (and the
  pifont they loaded) are retired.
- Columns for a hand author: `\begin{enginecolumns}{2,1}` with `\enginecolumn` opening each column
  at its share of the text width less the livery's gap (and its rule, when it draws one), over
  beamer's `columns`; `\enginecolshare` and `\enginecolrule` stay as the primitives.
- `\begin{enginescale}{1.4}` scales a body (its lists, tables and code with it), and
  `\enginemarking{CUI}` in the preamble sets the marking strip's text (`{}` for none): the
  filter's private preamble macros for `scale=` and `marking:` are theme commands.
- `latex/examples/sample.tex` is the LaTeX cookbook: the twin of the Quarto sample deck slide for
  slide (columns, cards with a moving pick, steps inside cards, status lists, the caution box,
  notes, scale, footnotes, feature and full frames, captured output, pre-rendered diagrams),
  built by `make examples` in `latex/`; `make variants` adds it under cu, under the dark livery
  nasa-dark and at 4:3. CI compiles it and fails on an overfull line in it.
- The Overleaf zip of every livery ships the cookbook beside the starter: `sample.tex` on the
  livery's bundled fonts, with its photo, diagrams and captured session; `latexmk -xelatex
  sample.tex` builds it in the unpacked zip, and CI does so for every livery.
- `latex/sample.png`, the cookbook's contact sheet (four pattern slides under ncar, cu and
  nasa-dark), from `make previews` in `latex/` (`sheet.py`).
- `latex/authoring.md`: writing slides in LaTeX, every pattern of the Quarto decks by hand (the
  table moved from `latex/README.md` and grown), the cards, strips and status lists walked
  through on the Options slide with the overlay notes, and what stays Quarto's with the LaTeX
  way to do it (diagrams, executable cells, plots, the linked-image footer, callouts, autofit).

## [26.10.7] - 2026-10-21

### Decks
- A `{.shrink}` slide keeps its text color in the PDF. Beamer's shrink box reset it to black,
  so a dark livery's shrunk slide (the quickstart's equations) was black on black, and a light
  livery's shrunk text black instead of the brand's.
- A marking strip on every slide (`marking: "CUI"` in the front matter), in every format, for a
  restriction or distribution marking: the livery places and colors it, and may set default text
  (`marking: none` turns that off). nasa-jsc-eg shows a demo where its template has the strip.
- pptx: a closing slide or divider whose column hangs from its top (`anchor: top`) does so, as in
  HTML and PDF: the closing's body follows its measured headline, a divider's block starts at the
  column's top. Both were centered on the column before, whatever the anchor.
- A section divider can go without its "SECTION n" label (`section.label: null`) in every
  format; the PDF stopped on it before, and the pptx ignored it. The PDF now sets the livery's
  label word (it always said "Section"), and the pptx its label color.

- PDF: a `{.full}` slide's caption is set at the caption size; it was the body's (the node's
  font never selected the size).

- pptx: a slide of three or more columns shows them all, at the same widths and gap as HTML and
  PDF (pandoc's pptx kept the first two and dropped the rest without a word). A picture or table
  in such a column is not drawn in it yet: the render warns, naming the slide.
- A `{.caution}` slide's bar and pads, and a feature slide's panel pads, are the same in every
  format: the livery's `boxes:`, HTML's numbers. The pptx bar is a little thinner (ncar 4.5 to
  3.6 pt) and its pads follow the body type; the PDF bar is thinner (3 to 2.3 pt) and its text
  sits 0.9 em from the sides, as HTML's (0.55 em before), so a long caution line can wrap sooner.
- Columns are laid out alike in every format: each its `width=` share of the text width less the
  livery's gap (a column without a width shares what is left equally). pptx two-column slides
  take their widths (pandoc wrote two halves), a picture or table in a column moving with it;
  HTML columns get the gap in place of Quarto's small side margins; PDF columns keep to the text
  width (they reached into the margins).
- `{.wide}` on a slide's heading widens its body to the slide less a narrower margin
  (`geometry.wide-margin`), in every format: room for three or four columns, or a wide table.
- A rule between columns where the livery sets `boxes.columns.rule` (nasa-jsc-eg's hairline), in
  every format, centered in each gap and as tall as the row's tallest column.
- PDF: a cover whose field is the whole slide shows its photo, as HTML and pptx do; the field was
  painted over it (#125). Covers with a partial field (ncar, cu, nsi) are unchanged.
- PDF: a slide's body starts at the top, under its title, as in HTML and pptx; beamer centered
  it vertically. `{.vcenter}` (or `{.center}`) still centers a slide in every format.
- A lead box, `::: {.lead}`, before a slide's columns or alone: its lines on the livery's lead
  fill with an accent bar at its left, in every format (pptx: native shapes and a text box). In a
  lead each source line is a line: a bold headline over a plain line needs no blank line.
- Cards: `::: {.column .card}` with a `###` title and an optional `[...]{.sub}` line draws a head
  band over a body, in its `role=` or else the livery's `boxes.card.roles` by its place in the row
  (primary, secondary, accent), so a row's cards differ; `.pick` outlines the chosen card, `.solid`
  fills the whole card with the role; `[LOCAL INVESTMENT]{.label}` and `[$20M]{.big}` are a small
  caps label and a big number. A row's cards are one height, in every format; pptx draws them as
  native shapes and text boxes, editable in PowerPoint, each card (and a lead box, a strip) one
  group: a click selects the card, a second its text. A picture or table in a card is not drawn
  in it yet (a warning; the PDF draws a row with a table as plain columns).
- A strip, `::: {.strip role="accent"}`, in a card or on its own: a band tinted in its role
  (`boxes.strip.tint` over the background) at the card's full width; on a solid card the role
  itself. Every format.
- A card's or strip's `role=` may be a role or a blend of the livery (`table-band`, `rule`); a
  name that is neither warns once per format, naming the slide, and takes the default (the
  card's place in its row, a strip's accent). Before, HTML drew the name as given, the PDF
  failed on an undefined color, and the pptx fell to primary without a word.
- Status items: in a card or a `::: {.status}` list, `- [x]`, `- [!]` and `- [-]` show ✓, ⚠ and ✗
  in the livery's status colors (`boxes.status`), where the bullet was, a failed item's text
  muted; a literal ✓ ⚠ ✗ first in an item works anywhere. `- [ ]` stays a task list's box.
- The sample deck shows each of these (a 2/3 and 1/3 split, three plain columns, four on a wide
  slide, option cards with a lead, a strip and status items, solid cards), and the quickstart a
  card slide, in the README. docs/authoring.md "Columns" and "Cards and lead boxes".
- `make measure` skips a composition's empty box instead of stopping on it.
- pptx: a card's head band is square at its foot on a livery with rounded cards (ncar and its
  family); it was rounded all round, so the card's fill showed at the band's lower corners.
- pptx: a box cut to its text (caution, lead, the feature panel, a note under a figure) is sized
  with the template's own paragraph spacing; it was a little short, and the slack covered it.

### Liveries
- The `livery` command: `inspect` without `-o` prints its report; `new --from <deck> --extends
  <parent>` keeps the deck's report too; a new flavor's first `all` passes its checks (its build
  had named the parent's template).
- `marking:` (`edge`, `offset`, `width`, `height`, `align`, `fill` and `color`, each a role or a
  hex, `bold`, `text`) and
  `type.marking`: the marking strip's look and a default text.
- A cover's text in two parts: `compositions.title.byline` (`role`, `box`, `anchor`, `align`,
  `elements`) takes the author, institute and date (by default) apart from the title and subtitle,
  in its own color and, with a box, its own stack; `column.elements` orders the column's. Without a
  byline every cover is as before. The pptx draws the byline as a text box, the institute
  included (pandoc's pptx never showed it).
- `compositions.<name>.column.align: center` centers a composed slide's text (the closing's
  "Thank you!", a divider, the cover, the feature title) and its rule, in every format. Each
  composition part's keys now have their own table in `liveries/REFERENCE.md`.
- `section.label: null` drops the divider's eyebrow in every format;
  `section.label-color` now reaches the pptx too.
- `nasa-jsc-eg`: the NASA JSC Aeroscience and Flight Mechanics Division's template, dark, a
  flavor of `nasa-dark`: a starfield behind every slide, the division bar along the foot, the
  cover's yellow band, lab photo and the division's and a group's patches (the title on the band,
  the byline below it), the closing's centered patch and text, the template's marking strip with
  demo text, Arial (Liberation Sans standing in). A group in the division puts its own patch on
  the cover with a one-key flavor (`liveries/nasa-jsc-eg/reference/notes.md`).
- `boxes:`: one set of numbers for the columns and boxes every format draws (`columns`,
  `caution`, `panel`, `lead`, `card`, `strip`, `status`): gaps, bars, outlines and radii as
  fractions of the slide, pads in em of the body type, colors a role, a palette name or a hex. A
  livery sets only what differs (`liveries/REFERENCE.md`); ncar rounds its cards' corners and
  keeps its status glyphs off yellow, nasa-jsc-eg rules its columns. `type.display`: the size of
  a card's big number (default as the closing's headline).
- `bullets:` (`glyphs`, one per list level, the last repeating; `color`, a role, a palette name or
  a hex): a livery's own list glyphs in every format, in place of the dot, ring and bar. Without
  it nothing changes. nasa-jsc-eg uses its template's white square, dash and dot.
- `compositions.<name>.mark.image` and `.signoff.image` (a `logo.images` name) put a given
  image on one composed slide, in place of its field role's; a light variant keeps it. nasa-jsc-eg
  names its group patch and the NASA wordmark this way; its light title and closing showed the
  division bar in the patch's box.
- A flavor unsets an inherited `art` picture (`art: {titlegraphic: null}`) or code face
  (`typography: {monospace: null}` in its `_brand.yml`) with `null`. nasa-jsc-eg's cover no
  longer doubles as its default title photo: it is the title composition's art.
- `pptx.code-typeface`: the font the pptx sets code in, an installed face as a brand template
  names it (nasa-jsc-eg: Courier New); HTML and PDF keep `typography.monospace`.
- `art.title-light`: a picture covering the light cover's field (`themeoptions: [title=light]`),
  in every format; without it the light cover has none, as before.
- nasa-jsc-eg's light title (`themeoptions: [title=light]`) is its template's light cover: the
  band, lab photo and patches on white, the text black.
- `geometry.wide-margin` (default half the margin), a `{.wide}` slide's side margin, and
  `geometry.body-bottom`, the content body's foot, which the template and the plots' size read.
- A photo cover may have `field: null` (no field under the text); it stopped the pptx and HTML
  renders before.

### LaTeX
- The theme states its requirements: a LaTeX kernel of 2022-06-01 or later (`\NeedsTeXFormat`
  in `engine_livery.sty`, which every theme file loads through) and `tcolorbox` with `skins` and
  `breakable`, which the cards made unconditional. latex/README.md names both.
- Frames are top-aligned (the class option `t`, without beamer's 0.2 cm under the title); give a
  frame `[c]` to center it.

## [26.10.6] - 2026-10-20

### Decks
- A figure's caption looks the same in every format: the caption size, the livery's muted
  color, centered, just under the picture. HTML centered a lone image's caption (it sat at the
  left); the PDF drops its "Figure 1:" / "Table 1:" label and sets the caption muted; pptx gives a
  figure's own caption that look without a `::: note` too (it kept the layout's size and the body
  color).
- Tables and their captions are centered in every format. HTML centers a table in the body (or
  its column) with its caption under it (both sat at the left); pptx sets a table's caption in
  the caption look just under the table (it sat at the slide's foot, in body size); the PDF
  already centered both, the caption above the table.
- `make qa` no longer reads a table's caption (or a note under it) as a cell running into the
  next column; the sample deck's qa passes, and CI runs it.
- Decks in the cloud, nothing installed. `.devcontainer/` opens the repository in GitHub
  Codespaces on the published image (the README's badge, or `gh codespace create` and `ssh`
  from a laptop), within a personal account's free quota one codespace at a time
  (docs/container.md "In GitHub Codespaces"). A repository of your own decks builds them on
  every push with the reusable workflow `build-decks.yaml`: the pptx, PDF and HTML attached
  to the run, one directory's site deployed to GitHub Pages (docs/other-repos.md "Building
  in GitHub Actions").
- The image tag `latest` is the newest release, as an anonymous pull expects; `main` names
  the main branch's head as before.

### LaTeX
- A beamer caption is its text alone, muted and centered: no "Figure n:" / "Table n:" label.

## [26.10.5] - 2026-10-20

### Decks
- A pptx opens in Keynote. pandoc writes speaker notes without the color map PowerPoint
  gives every notes slide, and Keynote 15.4 refuses the whole file for it ("The file format is
  invalid"), so any deck with notes, the quickstart included, failed to import. The new pptx
  step `notes_clrmap` adds it, in PowerPoint's own form; PowerPoint opens the deck as before.

## [26.10.4] - 2026-10-20

### Decks
- A pptx imports into Google Slides. The wave bands and cover fields marked their path
  `stroke="0"`, which PowerPoint accepts and Google Slides' import refuses ("Upload failed") for
  the whole file. Their outline is already off through `a:ln`, so the mark is gone, from the
  templates (ncar, ncarucar, ucar, ucp regenerated) and the covers `slide_layout.py` draws;
  nothing looks different. `livery check` fails a template that has it.
- `::: note` after a slide's figure or table: a remark drawn as its caption in every format, the
  caption size in the livery's muted color, centred, just under the figure (as a `{.full}`
  slide's caption). In pptx it joins pandoc's caption box, which moves up under the picture or
  table; a `†` line in it stays a footnote. Opt-in: a paragraph without the div looks as before.
  `make qa` fails a note paragraph that wraps in HTML. docs/authoring.md "Notes under a figure".
- pptx: a paragraph after a captioned figure is kept. It vanished (the sample's "Image embed"
  lost its remark): pandoc captions a picture from its image's text, which the fold now fills.
- HTML: a table's caption is set at the caption size, as a figure's is; it was 0.8 of the
  table's text, a little larger.

### Plots
- pptx plots are vector. Each is an SVG with a 200 dpi PNG beside it, as PowerPoint saves one:
  PowerPoint draws the SVG, sharp at any zoom, and Google Slides' import shows the PNG. A deck
  grows: this plots deck 1.9 to 2.2 MB, a 33-plot report 7.5 to 10.4 MB. `livery_mpl.raster()`
  now makes a plot PNG in pptx too. The image and the conda env gain `librsvg` (`rsvg-convert`).

## [26.10.3] - 2026-10-20

### Decks
- `pytest` is in the image and the conda env, for a deck's own Python tests.
- A deck Makefile's own targets (an ingest step, its tests) are documented to go inside
  `ifeq ($(DECKS_RUNTIME_USED),native)`: under a container runtime a recipe of the deck's replaced
  Make.container's forwarding stub and ran a second time on the host, with the host's tools
  (`docs/container.md` "From your deck's Makefile").
- `bin/new-deck`'s Makefile names the framework as a default, `QUARTO_DECKS ?= <checkout>`, and
  includes `$(QUARTO_DECKS)/Make.common`, so `make QUARTO_DECKS=<checkout>` builds the deck on
  another checkout; an environment `QUARTO_DECKS` reaches the container's make too. It shows the
  native-side guard, commented.
- `bin/new-deck --bare DIR`: only the Makefile and `.gitignore`, beside a repository's own decks.
  It refuses an existing Makefile and adds only the `.gitignore` lines that are missing.
- new-deck's `.gitignore` uses Quarto's own spellings (`/.quarto/`, `**/*.quarto_ipynb`), so Quarto
  no longer appends them on the first render.

### Plots
- A deck can draw its HTML plots as PNG, `format: engine-revealjs: fig-format: png` in its front
  matter, when its SVGs are heavy (`docs/formats.md` "HTML (revealjs)").
- `livery_mpl.dense(scale=0.65)`: every text size scaled together inside the block, to the half
  point, for small multiples (a 3 x 4 grid at the slide's sizes crowds out its data).
- `livery_mpl.mix` and `livery_mpl.surface` are public (`__all__`): a color moved toward another
  in OKLab, and the background the plot sits on, the dark one inside `dark()`.
- `shade_family` tints toward the dark surface inside `dark()` on a light livery (it tinted toward
  white there).
- `with livery_mpl.raster():` shows the figures inside as PNG where the deck draws vector (HTML's
  SVG, the PDF's PDF): one heavy time series goes PNG, the rest of the deck stays vector. A cell's
  own `fig-format` is not honored by the Jupyter engine, so this is the per-plot form.

## [26.10.2] - 2026-10-19

### Decks
- A first build can no longer hang at its first diagram, however slowly the browser starts: the
  image's Quarto waits 30 s for its headless Chromium instead of 3 s, after which it waited for good.
  26.10.1's font index removed the largest delay but not the race: a new account's first build on a
  busy Casper login node still drew a 5 s start and hung.

## [26.10.1] - 2026-10-19

### Decks
- The README is a short front page for deck authors, the details in companion guides:
  `docs/authoring.md` (a new deck, the front matter and slide kinds, linked images, centering
  and scaling a slide, shell chunks, text sizes, autofit, `make qa`); `latex/README.md` (LaTeX and Overleaf: the Overleaf projects, the starter and the examples,
  writing slides in LaTeX, the theme options, math fonts, colors); `docs/formats.md` (the
  repository's layout, the build pipeline, the fonts, the template's constraints, the beamer and
  revealjs formats); `docs/container.md` (building in the container); `docs/other-repos.md` (the
  framework as a submodule, publishing the HTML decks); `decks/plots/README.md` takes the plots
  summary and `liveries/README.md` the dark liveries.
- A pptx with a table opens in PowerPoint without the "Repair?" prompt: the table rules'
  widths are whole EMUs (`style_tables.py` wrote `w="5715.0"`).
- A deck's `make` builds in the published image when no toolchain is activated, so a host
  needs only make and Docker, Podman or Apptainer. `DECKS_RUNTIME` (`auto`, `native`, `docker`,
  `podman`, `apptainer`) picks where the toolchain comes from; `auto` is native when `quarto` is
  on PATH. The deck's repository and the framework are mounted at their own paths, and
  `DECKS_IMAGE_TAG` picks the image: the release the framework checkout carries by default, `sha`
  for its own commit. docs/container.md "From your deck's Makefile".
- The image carries Chromium's own font index: a new user's first build no longer hangs at its
  first diagram. Chromium bundles a fontconfig whose index the system's does not write, so every new
  HOME indexed all the image's fonts first; on a busy login node that outlasted Quarto's 3 s wait for
  the browser, after which Quarto waits forever (a first build on Casper hung after `Cell 1/1 ...Done`).
- A container build has its own HOME, `~/.cache/quarto-livery-decks/home-<release>` (`DECKS_HOME`),
  under every runtime: what your own tools keep in your HOME (a conda env's Jupyter and IPython
  settings, matplotlib's font list, TeX trees, personal fonts) no longer reaches the build, and its
  caches persist between builds. `DECKS_BINDS` mounts more of the host, those directories that exist;
  an installation sets its site's in an untracked `site.mk` beside `Make.common`. A symlink in the deck
  directory resolves in the container: its target is mounted when nothing else covers it.
- One installation serves everyone on an HPC system (docs/container.md "Sharing an installation"):
  `make sif` pulls the SIF of the release a checkout carries into its `sif/`, an Apptainer build runs
  that SIF when it is there, and `bin/new-deck DIR` starts a deck from the quickstart, its Makefile
  including the installation's `Make.common` by absolute path. A user needs `module load apptainer`
  and nothing else installed.
- Apptainer runs with `--cleanenv`, the image's environment alone, as under Docker and Podman: in
  a deck's make (`DECKS_RUNTIME=apptainer`) and in docs/container.md's `apptainer run` and `exec`
  forms. A Casper profile's `TMPDIR=$SCRATCH/tmp` named a directory the container lacked and
  stopped Quarto (`No such file or directory: tmpdir`). Only command-line variables reach a deck's
  build, under every runtime. The image no longer blanks `PYTHONPATH`, `PYTHONHOME` and
  `TEXINPUTS`, which `--cleanenv` keeps out; it still ignores `pip --user` packages and Jupyter
  kernels in your HOME.

### Liveries
- `livery` is a command on your PATH: `bin/livery`, after `source etc/config_env.sh` and in the
  container (`<framework>/bin/livery` from a consumer repository).
- `livery check` prints warnings, failures and one summary line per livery; `-v` prints every
  check. `livery all` no longer warns about the template it is about to build.
- A color that is neither a palette name nor a hex names its key, as the schema's errors do:
  `livery.yml: roles.accent: 'orang' is neither a palette name nor a hex value`.
- `livery new` writes the editor's schema line by the schema's real path, so a livery outside
  this repository is checked as you type too.

## [26.10.0] - 2026-10-18

The first release: one Markdown file becomes a branded PowerPoint (`.pptx`, the first-class
output), a revealjs HTML deck and a beamer PDF, in any brand. The brand is a **livery**, a
directory of data and assets, and `make pptx LIVERY=<name>` switches it.

It comes from `benkirk/NCAR_beamer_template` (the NSF NCAR beamer theme), generalized into an
engine for any brand in `benkirk/beamer-livery-theme` (its 3.x line, through v3.8.0; now
archived), which merged here with its history (#57) beside the framework that had grown around
it (`benkirk/quarto-docs-framework`). Two releases of the merged repository during its first
sprint, v1.0.0 and v1.1.0, were withdrawn when the versions became calendar ones.

### Decks
- Three formats from one `.qmd`: `--to engine-pptx`, `engine-revealjs` and `engine-beamer`, each
  drawing the livery's title, section, closing, feature and full-figure slides from one set of
  compositions, with text sizes in points on the livery's canvas and a deck's size step
  (`type-body:`, `type-scale:`).
- `make qa` (overflow, slide counts, contact sheets), `make measure` (the composed slides against
  their boxes), `make site` and `make publish` (the HTML decks as a static site), and the
  framework as a submodule of another repository (`docs/other-repos.md`); a multi-platform container image with the whole toolchain.

### Liveries
- Eight: `ncar`, `ucar`, `ucp`, `ncarucar` (the NSF NCAR family), `cu` and its flavor `nsi`
  (University of Colorado), `nasa` and `nasa-dark` (the first dark livery). The README's
  gallery shows the quickstart deck under each.
- A livery is `_brand.yml` (colors, fonts, logos; Quarto's brand.yml) and `livery.yml`
  (everything else), which starts with `schema: 1` and is checked against the schema: an
  unknown key or an out-of-range value fails the build with its path. Every key is described in
  [`liveries/REFERENCE.md`](liveries/REFERENCE.md), generated from the schema.
- The `livery` command (`_extensions/engine/livery.py`): `new` (a scaffold that builds as it
  stands, `--from` a reference deck, `--extends` a parent), `inspect`, `build`, `template`,
  `check [--qa]`, `all` (`make livery LIVERY=<name>`), `zip` (the Overleaf project) and
  `zip --charts` (the charts bundle). [`liveries/README.md`](liveries/README.md) is the guide.
- `build/livery.json` records the engine and the schema it was built with, and a deck build
  warns when a livery was built by another engine version.

### Plots
- Every livery has chart colors per mode, light and dark, generated to pass the dataviz checks
  or taken from a brand's published palette (`charts:`), drawn in every format: matplotlib's
  style, `--engine-data-*` in HTML, `EngineData*` and a pgfplots cycle in LaTeX, and a Custom
  Colors row in PowerPoint.
- `livery_mpl`, the helper for plots in the livery, with a stable API: `__all__` (`use`,
  `colors`, `cycle`, `families`, `status`, `muted`, `figsize()`, `shade_family()`, `dark()`,
  `__version__`) and the `livery`, `livery_r`, `livery_div` and `livery_seq_*` colormaps with
  their `_dark` twins (`decks/plots/README.md`). Outside the decks, each release attaches one
  charts bundle per livery.

### LaTeX
- Every livery is a pure-LaTeX beamer theme too, `\usetheme[livery=liveries/<name>]{Engine}`
  (`liveries/ncar` by default), with `fonts=brand|bundled|helvetica`, `mathfont=`, `title=`,
  `footer=`, `typescale=` and the rest (latex/README.md "Theme options"); each release attaches an
  Overleaf project per livery.

[Unreleased]: https://github.com/benkirk/quarto-livery-decks/compare/v26.12.0...HEAD
[26.12.0]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.12.0
[26.11.2]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.11.2
[26.11.1]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.11.1
[26.11.0]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.11.0
[26.10.13]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.13
[26.10.12]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.12
[26.10.11]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.11
[26.10.10]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.10
[26.10.9]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.9
[26.10.8]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.8
[26.10.7]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.7
[26.10.6]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.6
[26.10.5]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.5
[26.10.4]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.4
[26.10.3]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.3
[26.10.2]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.2
[26.10.1]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.1
[26.10.0]: https://github.com/benkirk/quarto-livery-decks/releases/tag/v26.10.0
