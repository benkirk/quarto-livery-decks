# Writing a deck

A new deck directory, the front matter and the slide kinds, the slide patterns (linked images,
columns, cards and lead boxes, quotes, the agenda, steps and timelines, image galleries, notes
under a figure, citations and footnotes), the per-slide controls (centering and scaling, shell
chunks), the text sizes and autofit, and `make qa`. The quickstart deck
(`decks/quickstart/quickstart.qmd`) is the one to copy; `decks/sample/sample.qmd` shows every pattern.

## Adding a new deck

```bash
cd decks
mkdir roadmap && cd roadmap

cat > Makefile <<'EOF'
include ../../Make.common
EOF

# then author roadmap.qmd. _quarto.yml is auto-symlinked from
# ../../common/_quarto.yml on first `make` invocation.
make pptx
```

`Make.common` infers the deck name from `$(notdir $(CURDIR))`, so the
output file is `<dirname>.pptx`. Override with `OUT=foo` if needed.

A directory can hold several decks that share images and fragments, e.g. a
full deck plus one deck per part:

```make
DECKS := roadmap 1-intro 2-details
include ../../Make.common
```

Each `<name>.qmd` builds `<name>.pptx` / `.html` / `.pdf`, and `make pptx`
builds all of them. Put shared slide bodies in `_*.qmd` fragments and pull
them in with `{{< include _1-intro.qmd >}}`; quarto skips underscore files
when rendering, and make treats every `_*.qmd` and `data/*` in the directory
as a prerequisite of every deck, so editing one rebuilds them all.

`make pptx DECK_META=meta.yml` hands every render a metadata file (Quarto's `--metadata-file`),
filling the keys the front matter leaves out: a `marking:` for a whole set of decks, say. It is a
prerequisite too, so a different file rebuilds, and under the container runtime its directory is
mounted with the deck's.

A deck that needs custom Quarto config (a different reference template,
extra extensions, etc.) can replace the symlinked `_quarto.yml` with a
real file: `make` sees the file already exists and skips the symlink
recipe.

## Front matter and slide kinds

**Theme options** go in a deck's front matter: `themeoptions: [title=light, fonts=bundled]`.
Quarto 1.11 (the image's and the conda env's) adds a deck's list to the shared one, the deck's
value for a key winning; an older Quarto replaces the shared list, so keep `fonts=bundled` (from
the shared `_quarto.yml`), which is right under both: it pins the livery's bundled fonts and never
probes for a system copy
(`fonts=brand` uses an installed brand face instead; see
[formats.md "Installed brand fonts"](formats.md#installed-brand-fonts)).

- `titlegraphic: images/photo.jpg` puts a photo on the title slide, in every
  format, where the livery's title composition places it. Without one the livery's
  default appears (`art.titlegraphic`: ncar's Mesa Lab, nsi's campus, nasa's Earth
  limb); `titlegraphic: none` keeps the plain cover.
- `fineprint: "..."` adds small print to the cover (several paragraphs as a `|` block). A livery
  may give every cover a default (a rights notice: its `compositions.title.fineprint.text`), which
  the deck's replaces; `fineprint: none` drops it.
- `marking: "CUI"` (any text) puts a marking strip on every slide, in every format: a
  restriction or distribution marking. Where it sits, how wide, its fill, size and colors are
  the livery's `marking:`, and a livery may set default text every deck under it shows
  (nasa-jsc-eg does); `marking: none` turns every default off. A livery may have several
  strips, by name (a CUI `banner` at the top and a `legend` at the foot, say): the plain
  string sets the first, and a map sets them by name, `marking: {banner: "CUI//SP-EXPT", legend:
  none}`; a strip the deck does not name keeps its default.
- `watermark: DRAFT` (any text) puts a faint diagonal word across every slide, in every format:
  centered, turned, behind the content (a review copy's mark). Its look is the livery's
  `watermark:` (a color, an opacity, an angle and a size; 8% of the foreground, 30 degrees, by
  default): on a content slide that color, on a cover, divider, closing or photo slide the
  slide's own text color, on a `{.brand-dark}` slide on-dark, so it reads on every field. A
  livery may set default text every deck under it shows; `watermark: none` drops it. A box
  placed on its own (a `{.full}` figure, a photo slide's panel) covers it. In the pptx it is a
  picture of the word (Google Slides would show a transparent text run solid), so it is not
  editable there.
- `embed-resources: true` and `chalkboard: false` under `format: engine-revealjs:` make the HTML
  one self-contained file, and `mermaid-format: png` there draws its diagrams as pictures, without
  mermaid.js: [formats.md "A self-contained deck"](formats.md#a-self-contained-deck).
- `mathfont=stix` (or `lm`, `pagella`, `sans`, `fira`, `poppins`, any
  OpenType math font) changes the math font; the default is New Computer
  Modern Math, scaled to sit with the text font. Quarto's own `mathfont:` key
  also works. [latex/README.md "Math fonts"](../latex/README.md#math-fonts) shows every preset on one slide.
- `waves=false` removes the faint wave lines behind content slides of a
  livery that has them (they are on the pptx master too).
- `background-image: none` (or a picture, or `background-color:`) replaces the livery's content
  background, its picture and its waves, on every content slide; a slide's own attributes
  override it (["Backgrounds"](#backgrounds)).

**Conditional content is outside the engine's elements.** Quarto rewrites a
`::: {.content-visible when-format="pptx"}` (or `.content-hidden`) div before the engine's filters
run, into a wrapper with no classes of its own, so a `::: {.lead}` or `::: note` inside one is
plain text to the engine, and a wrapper after a table or figure splits the pptx slide. Write the
element once for every format; a format-specific variant of an element is not supported.

**Slide kinds**, by a class on the heading (the quickstart deck shows each):

- `## Title {.feature background-image="images/photo.jpg"}` makes a
  full-bleed photo slide (`background=` also works; `background-image=`
  doubles as the revealjs background). Its look is the livery's `feature.style`:
  `bar` (the title on a dark bar, the text on a translucent panel; the default) or
  `cover` (the title cover's field and waves, the photo beside them), in every format.
- `## Title {.full}` gives one diagram or image the whole slide: no title,
  logo or rule, and the paragraph after it (or a `::: note`) becomes a one-line caption. The
  title stays in the source for navigation and `make qa`. pptx gets it
  from `slide_layout.py`. A `::: {.gallery}` in place of the image fills the slide with its cells
  (["Image galleries"](#image-galleries)).
- `# Backup {.unnumbered}` is a section divider outside the count, in every format: no
  "SECTION n" over it, and the dividers after it keep their numbers. A paragraph right after it
  is its subtitle, as under any divider. In the PDF it has no bookmark.
  A livery with `section: {progress: true}` reads "SECTION 3 OF 5" over a numbered divider: its
  number of the numbered sections.
- `## Title {.brand-dark}` puts a content slide on the livery's dark role, in every format: its
  text in the `on-dark` role, its accents (bullets, links, a table's head rule) in `secondary`,
  its muted text and table rules in the dark blends, the dark role's mark and sign-off, no
  content art or waves. A box with a fill of its own (a card, a lead, a strip, a caution body)
  keeps its colors. Under a dark livery (`nasa-dark`) every slide already is, and the class does
  nothing. A plot in it takes `with livery_mpl.dark():`. A mermaid or Graphviz picture baked for
  the pptx and the PDF stays light on it under a light livery, and HTML's live mermaid keeps the
  slide's light colors: put a diagram on a light slide.
- `## Title {.details}` marks an optional-depth slide, in the flow right after the slide it
  deepens: a tab on the slide's left edge in every format, and hidden in the pptx unless the deck
  says otherwise (["Details slides"](#details-slides)).
- `## Thank you! {.closing}` makes a closing slide.
- `### Heading {.example}` / `{.alert}` give block variants.
- `[text]{.alert}` emphasizes text.

## Backgrounds

A content slide's background is the livery's: a picture (cu's Flatirons, nasa-dark's starfield,
the title band of the NASA template liveries) or the faint wave lines (ncar and its family). A
deck can switch it off or bring its own, for every content slide or for one:

```markdown
---
background-image: none          # every content slide: no livery picture, no waves
---

## A photo of our own {background-image="images/site.jpg"}
## A quiet slide {background-color=surface}
## The livery's look, here {background-image=livery}
```

- `background-image: none` or `background-image: <file>` in the front matter sets every content
  slide's ground; `background-color: <role | blend | hex>` (`surface`, `"#F4F1EA"`) does too, alone or
  under a picture. Quote a hex in the front matter: YAML reads an unquoted `#` as the start of a
  comment, and the key arrives empty (`make` warns of an empty key).
- `{background-image=...}` and `{background-color=...}` on a content slide's heading set its
  own over the deck's. `{background-image=livery}` gives one slide the livery's picture and waves
  back (the deck's color too).
- A picture covers the slide, cropped to fill it and centered (a 3:2 photo loses a strip top and
  bottom on 16:9), in every format.
- What stays: the title with its tab and rule, the corner marks, the page number, the marking
  strips, the watermark, a details tab, and the body. The text keeps the livery's colors, so pick
  a ground it reads on: `make` warns of a color under 3:1 against the text. For a dark slide on a
  light livery use `{.brand-dark}`, which swaps the text colors too.
- `waves=false` (in `themeoptions:`) drops only the wave lines and keeps the livery's picture.
- A livery may keep parts of its picture as furniture: nasa-ccp's title bar, nasa-jsc-eg's title
  band and the tick by its page number (the livery's `art.content-bands`). Those parts stay over
  your ground, so the title still sits on its band.
- Content slides only. A `.feature` slide's `background-image` is its photo, as always; a `.full`
  slide, and a `.brand-dark` slide on a light livery, has a ground of its own and ignores the
  attributes (with a warning) and the deck's setting (on a dark livery `.brand-dark` changes
  nothing, so the slide takes them); covers, dividers and the closing slide keep the livery's. So does a slide
  opened by `---` with no heading, in every format: the setting rides on a slide's heading, so
  give such a slide one.
- A picture is a `.jpg` or a `.png`, the types every format draws. One that is missing, or of
  another type (an `.svg`), is warned of, and the livery's ground stays.
- reveal's own background attributes (`background=`, `background-opacity=`, `background-size=`,
  `data-background-image=` and the rest) are not the engine's: on a content slide they are taken
  off in every format, with a warning (the HTML alone used to draw them). To wash a photo, make a
  pale copy of it, as `decks/backgrounds/make_grounds.py` does.

The cookbook `decks/backgrounds/` shows each form under any livery, with the good practice: a
table on nothing at all, a role's color, and a photo washed toward the slide's background by its
`make_grounds.py` (a dozen lines of Pillow: the way to make a quiet ground of your own photo, toward
white on a light livery and black on a dark one), the same photo whole on a `.feature` slide. In LaTeX: `\engineground{none}` in the preamble and
the `engineground=` frame key ([latex/authoring.md](../latex/authoring.md)).

## Linked images

Wrap an image in a link and the picture opens that page, in every format:

```markdown
[![](images/dashboard.png){height="72%" fig-align="center"}](https://example.org/dashboard)
```

Each format also shows the URL, small and muted, so a reader knows the
picture is live: the slide footer in HTML, a line at the foot of the PDF page
(the engine's `linked-images.lua`), and a caption box in pptx (`link_captions.py`;
pandoc can't add one without splitting the slide). One line per slide, from
its first linked image. Text or a list after a linked picture stays on its slide, under it, as after
a bare one. `{height="72%"}` is the full-width screenshot recipe
and fits all three.

## Columns

`:::: {.columns}` with a `::: {.column}` per column lays them out side by side, alike in every
format: each column takes its `width=` share of the row less the livery's gap, and a column
without a width takes an equal share of what is left.

```markdown
:::: {.columns}
::: {.column width="67%"}
- The wider column
:::
::: {.column}
![](images/example.jpg)
:::
::::
```

- **Two columns** are pandoc's own two-column layout in pptx, set to their widths after
  rendering; a picture or table in a column moves and scales with it. Text before or after the
  columns, or after a picture or table in a column, makes the slide one the engine draws (the
  next point's way): pandoc would split the slide over it, or drop the text.
- **Three or more columns** are drawn in pptx as text boxes at the same widths (pandoc's pptx
  keeps only two). A picture in one of them (`![Caption](path)`, an image line, or a plot cell)
  takes the column's width in every format, its aspect kept (a `width=` keeps its own), the
  caption under it in the caption look; pptx draws it as a picture in the column, from the file
  (an executed plot's bytes are carried through the render). A simple table (no merged cells,
  one paragraph a cell) is a native pptx table at the column's width, styled as every table;
  any other picture or table there is not drawn in its column: the render warns, naming the
  slide, and pandoc splits the slide (`make qa`'s slide count catches it).
- **`{.wide}`** on the heading widens the body to the slide less a narrower margin
  (`geometry.wide-margin`), in every format: the deliberate way to room for four columns or a
  wide table.
- A livery may draw a **rule** between columns (`boxes.columns.rule`; nasa-jsc-eg does).
- In pptx, text after a picture or table the engine cannot draw in a column (a linked picture, a
  table with merged cells or blocks in them) is dropped by pandoc; the render warns, naming the
  slide. Keep that text above it or in the other column.

## Cards and lead boxes

A lead box over a row of cards is a slide of options side by side:

```markdown
::: {.lead}
**Three ways to spend the next allocation**
Each trades local capacity against a share of the consortium system.
:::

:::: {.columns}
::: {.column .card .pick}
### OPTION 1
[A modern GPU system]{.sub}

**Total cost $30M**
[Local investment]{.label}
[$20M]{.big}

::: {.strip role="accent"}
→ **$10M** to the consortium
:::

- [x] Data archive expansion
- [!] High-resolution runs
- [-] Interactive analysis
:::
::: {.column .card}
...
:::
::::
```

- **`::: {.lead}`** sets its lines on the livery's lead fill with an accent bar at its left.
  In a lead and in a card each source line is a line: no blank line between the bold headline
  and the line under it. `::: {.lead scale="1.25"}` sets its lines at that share of the body
  size in every format, the box's pads unchanged (the heading's `scale=` sizes the whole slide).
- **`.card`** on a column draws a head band in its `role=` (any livery role) over a body. A card
  without one takes the livery's `boxes.card.roles` in turn by its place in the row (by default
  primary, secondary, accent), so a row's cards differ. The `###` is the band's title, a `[...]{.sub}` paragraph right after it the band's
  second line. The band's text is the livery's primary text color where that reads on the role
  (3:1 or better), else whichever of the background and the foreground reads better, so a
  `role="foreground"` card stays readable on a livery whose primary text is black. `.pick` outlines
  the chosen card; `.solid` makes the whole card the role's color, its text in the band's. Every other card has a hairline round its edge
  (the livery's `boxes.card.border`, in the `rule` blend; `0` draws none). Its body sits on the
  livery's surface, off the page as a lead is, and code in it on the background; a livery's
  `boxes.card.tint` washes each body in its own role instead (`fill: background, tint: 0.09`).
  A row's cards are one height.
- **`[...]{.label}`** is a small capitals label, **`[...]{.big}`** a big number, each on a line
  of its own.
- **`::: {.strip role="accent"}`** is a band tinted in its role, across the card (or on its own,
  across the body).
- **Status items.** In a card or a `::: {.status}` list, `- [x]`, `- [!]` and `- [-]` show ✓, ⚠
  and ✗ in the livery's status colors where the bullet was, a failed item's text muted. A
  literal ✓ ⚠ ✗ first in an item works anywhere. `- [ ]` stays an unchecked task box.
- pptx draws cards, leads and strips as native shapes and text boxes, editable in PowerPoint:
  each is one group ("Card 1", "Lead"), so a click selects it whole and a second click its text.
  A picture in a card takes the card's width less its pads, its caption under it, in every
  format (inside the card's group in pptx; the sample deck's "Pictures in cards"). A table in a
  card is not a card in any format: a row holding a card and a table is drawn as plain columns,
  with a warning. A lead beside a table goes in the title or the
  notes: a lead makes the slide a card slide, and the table would split it. A card slide's
  `.caution` does not apply in pptx (`.vcenter` does: the drawn flow is centered).
- The same slide in LaTeX is [latex/authoring.md "Cards, strips and status lists"](../latex/authoring.md#cards-strips-and-status-lists).

A lead may also follow a figure or precede a table, and lands the same way in every format: under
the picture (which yields room when the lead needs it) or over the table at the body's width, a
`::: note` under the table. The sample deck shows both ("A lead under a figure", "A lead over a
table").

## Quotes

A quotation is a `quote` div, or a bare `>` blockquote, anywhere in a slide's body:

```markdown
::: {.quote role="accent"}
The purpose of computing is insight, not numbers.
— Richard Hamming, 1962
:::

> A bare blockquote is the same box, in the livery's bar color.
```

- Its lines are set in the livery's `quote` size (24 pt on the default canvas) beside a bar at
  its left, with no fill. `role=` colors the bar (any livery role or blend); without it the bar
  takes the livery's `boxes.quote.bar-color`, by default `primary-contrast` (the primary that reads
  on the background). A `role=` you pick should read on the background too: a thin bar in a light
  role fades on white. Each source line is a line, as in a lead.
- Its face is the body's unless the livery names one: `boxes.quote.family` (a family the livery
  bundles in `_brand.yml`'s `typography.fonts`) and `boxes.quote.style` (`normal` or `italic`),
  in every format; PowerPoint sets it in `pptx.quote-typeface` (by default the family's name, so
  install the face or name an installed one). The attribution stays in the body's face.
- A last line that starts with `—`, `–` or `--` is the **attribution**: set under the quote at the
  caption size, muted, after "— ". A last line that begins with a dash for another reason is
  read the same way, so reword it.
- A quote works on its own, in a column and in a card (inside the card's pads). Inside a lead or a
  strip it is not drawn (those are boxes of lines already): a warning, and its lines stay. In the
  speaker notes a `>` stays as it is.
- pptx draws it as a text box and a bar, one group ("Quote"); a quote in a column makes the slide
  a card slide (drawn by the engine, like three columns). Beside a picture or table in a two-column
  slide the slide stays pandoc's and the quote is pandoc's plain blockquote there, with a warning
  (HTML and the PDF draw the box).
- In LaTeX it is `\begin{enginequote}[role=accent]{Richard Hamming, 1962}`
  ([latex/authoring.md](../latex/authoring.md#the-patterns)).

## Agenda

An agenda slide lists the deck's numbered sections; the engine writes its body:

```markdown
## Agenda {.agenda}

# Basics

A paragraph right after a divider is its subtitle, and the agenda shows it too.

...

# Wrap-up

## Where we are {.agenda}
```

- **`{.agenda}`** on a slide heading with an empty body draws a row per numbered section: its
  number beside its title, the divider's subtitle under it. Speaker notes stay; anything else in
  the body warns and is dropped.
- **By position.** Up front (before the first divider) every section is upcoming. Placed in a
  section, that one is current (bold, in the livery's `boxes.agenda.current-color`), the earlier
  ones are done (muted) and the later ones upcoming. The numbers take `boxes.agenda.number-color`;
  both are `primary-contrast` by default, the primary that reads on the background.
- An unnumbered divider (`# Backup {.unnumbered}`) is not on the agenda.
- pptx draws the rows as text boxes, one group ("Agenda"); a long agenda that runs past the slide
  loses its subtitles there, with a warning. The PDF draws it from beamer's table of contents,
  which a second LaTeX run fills (Quarto's build reruns for it).
- In LaTeX it is `\engineagenda` in a frame ([latex/authoring.md](../latex/authoring.md#the-patterns)).

## Steps and timelines

A process, step by step, is an ordered list in a `steps` div; milestones are a bullet list in a
`timeline` div:

```markdown
## A process, step by step

::: {.steps}
1. **Propose** A one-page case; the review board reads it in a week.
2. **Pilot** Six weeks on the shared system.
   A second source line is a second line, as in a card.
3. **Scale** The allocation follows the pilot's numbers.
:::

## A timeline

::: {.timeline}
- [x] **Q1 2025** Proposal accepted
- [x] **Q3 2025** Pilot complete
- **2026** Full allocation
:::
```

- Both draw a thin rail across the row, the items at equal widths with the columns' gap between
  them. A step gets a numbered badge on the rail, its title bold under the badge and its text
  below; a milestone gets a dot, its date bold above the dot and its label below.
- **The first bold run of an item is its title** (a step's) **or its date** (a milestone's); the
  rest of the item is the text, and in it each source line is a line, as in a card.
- **`- [x]`** marks a milestone done: its dot is filled. A plain item (or `- [ ]`) is still to
  come: its dot is hollow. `[!]` and `[-]` mean nothing on a timeline; they warn and draw hollow.
- **`role=`** colors the badges and dots. Without it they take the livery's `primary-contrast`,
  the primary that reads on the slide's background (on a dark livery the primary itself does
  not), and a badge's number is knocked out in the background color. A role you pick should read
  on the background too: a light one on a light livery makes faint marks.
- **Limits:** at most six items; text only (a list in a step is fine, a picture or table is not);
  never inside a card or a column. Anything else in the div, the wrong kind of list or a seventh
  item, warns and leaves the div as plain content. A longer process goes on over a second slide
  whose list starts at `7.`: the badges follow the list's numbers. Keep a step to two or three lines: the row is
  as tall as its tallest step, and a long one crowds the slide in pptx and overflows in the PDF.
- pptx draws each as native shapes, one group ("Steps", "Timeline"; inside it "Step 1 badge",
  "Step 1 text", "Milestone 1 dot", "Milestone 1 title", "Rail"), so a click selects the whole
  row and a second click a part. A slide with one is a grid slide, as a lead makes it: a picture
  or table beside it splits the slide.
- The same slides in LaTeX are [latex/authoring.md "Steps and timelines"](../latex/authoring.md#steps-and-timelines).

## Image galleries

A grid of pictures is a `gallery` div of image files:

```markdown
## Six views from orbit and beyond

A line above a gallery takes its own height; the cells share what is left (PDF: give `height=`).

::: {.gallery cols=3 rows=2 height=0.75}
![The Blue Marble](images/gallery-1.jpg)
![Earthrise](images/gallery-2.jpg)
![Artemis I](images/gallery-3.jpg)
![Aurora](images/gallery-4.jpg)
![Helene](images/gallery-5.jpg)
![Liftoff](images/gallery-6.jpg)
:::

## A strip of six {.wide}

::: {.gallery cols=6 rows=1 fit=cover}
![](images/gallery-1.jpg)
...
:::

## Earth and space, six ways {.full}

::: {.gallery cols=3 rows=2 fit=cover}
...
:::

With `{.full}` the cells fill the slide, and this line is the caption.
```

- The pictures sit in equal cells, row by row, close together with no frame (the livery's
  `boxes.gallery`: its `gap`, its `pad` round each picture, and a `fill` behind each cell if it
  sets one). **`cols=`** and **`rows=`** set the grid; without them it is as square as the count
  allows (five images are 3 by 2, seven are 3 by 3), and one given alone sets the other.
- **`fit=contain`** (the default) shows each picture whole, letterboxed in its cell; **`fit=cover`**
  crops it to fill the cell, the same amount off either side.
- **A caption** is the image's own (`![Caption](path)`) and goes under its picture on one line, in
  the caption size, muted, centered. When any image has one, every cell keeps the line, so a row's
  pictures and captions line up; keep each short (`make qa` fails one that runs past its cell).
- **Where it goes.** Under the title, a gallery takes the body; text above it takes its own height
  and the cells share the rest. **`height=0.6`** gives the gallery that share of the body instead.
  The PDF cannot measure what is above the gallery, so give `height=` whenever there is text above
  it, or it runs past the foot there. Text after a gallery (a `†` footnote) needs `height=` too:
  without it the cells take the whole body and the text lands under them (squeezed into the pptx's
  foot, over the last row in HTML, past the foot in the PDF). On a `{.wide}` slide the gallery takes the wider body; on a
  `{.full}` slide it fills the slide (no title, logo or rule) and the paragraph after it is the
  slide's caption, as for a full-slide figure.
- **Limits:** at most twelve images; image files only (`png`, `jpg`, `svg`), each its own paragraph
  or one after another on consecutive lines; on the slide itself, not in a column or a card. A plot
  or diagram cell is refused, in every format: the pptx reads the gallery's files from disk after
  the render, where an executed cell's figure is not. A link round a gallery image is not drawn
  yet. Anything else in the div, too many images for `cols` x `rows`, or a gallery in a column warns
  and leaves the pictures as they were. In the pptx a refused gallery on the slide itself splits
  the slide over its pictures, which `make qa`'s slide count catches; one in a column keeps its
  first picture only (pandoc drops what follows a picture in a column, silently), so watch the
  render's warning. An image's own `width=` or `height=` is dropped: the cell sizes the picture.
- pptx draws a gallery as native pictures, one group ("Gallery"; inside it "Gallery 1 picture",
  "Gallery 1 caption", "Gallery 1 cell", and "Gallery caption" on a `{.full}` slide): `cover`
  crops each picture in place, so PowerPoint's crop tool restores it. An SVG image becomes a PNG
  of it there.
- In HTML a slide's gallery fills the body to its foot, so a `†` slide footnote on the same slide
  sits over its last row: give the gallery `height=`, or put the remark in a caption.
- The same slides in LaTeX are [latex/authoring.md "Galleries"](../latex/authoring.md#galleries).

## Movies

A movie is an image whose source is a movie file (`.mp4`, `.m4v`, `.mov`, `.webm`):

```markdown
## Vortex shedding at Re = 200

![The wake behind the cylinder, 240 frames](movies/vortex.mp4)

## Click to play

![](movies/vortex.mp4){autoplay=false loop=false}

## The whole slide {.full}

![](movies/vortex.mp4){poster-time=2.5}

A `.full` slide's movie; this line is its caption.
```

- **HTML plays it** where the image would be, as wide as its column and no taller than the
  content area. **pptx embeds it**: PowerPoint and Keynote play it in the slide's frame, over its
  poster. **The PDF does not play it**, on purpose: no PDF viewer plays a movie everywhere (the
  old ways needed Flash, or played frames in Acrobat and a few others only), so the PDF shows the
  poster with a play badge, and the picture is a link to the movie.
- **By default a movie starts with its slide, loops and is silent.** `autoplay=false` makes it
  wait for a click (HTML shows its controls), `loop=false` plays it once, `muted=false` plays its
  sound (HTML shows its controls too: a browser holds a movie with sound until you have clicked or
  pressed a key on the page).
- **The poster** is the still pptx and the PDF show and HTML shows before it plays:
  `<name>.poster.png` beside the movie, made from its first frame with ffmpeg when it is missing.
  `poster-time=2.5` takes the frame 2.5 s in instead (its own file, `<name>.poster-2.5.png`);
  `poster=other.png` names a picture of your own (give it a name of its own: Make remakes
  `<name>.poster.png` when the movie is newer).
- **The PDF's link** goes to the movie file beside the PDF, as a launch action: Acrobat and Okular
  ask and open it, Preview and the browsers' viewers do nothing on the click. `href=` gives a URL
  instead, which every viewer opens, and the PDF travels without the movie.
- **From stills.** Put a run's frames in `frames/<name>/` beside the deck's Makefile: `make` turns
  each such directory into `movies/<name>.mp4` and its poster before it renders, and again when a
  frame changes (`common/utils/frames2movie.py`). The frames go in name order, numbers read as
  numbers (`frame_9` before `frame_10`), all of one kind (PNG, JPEG, TIFF). The movie is H.264 at
  24 frames a second, its size even (an odd frame is padded, never stretched), and a transparent
  frame (matplotlib's under the livery's style) lies on the livery's background. A
  `frames/<name>/movie.yml` changes that movie: `fps: 12`, `width: 1280` (scaled, the aspect
  kept), `crf: 23` (smaller file, softer picture; 18 is the default), `background: "#000000"`,
  `poster-time: 2.5`. A script that draws the frames can be a prerequisite of the movie, as the
  movies cookbook's is (`decks/movies/Makefile`).
- **A movie of your own** works as it is when it is H.264 in 4:2:0 color, which plays in every
  browser, PowerPoint and Keynote; `make qa` fails one that is not, and
  `python3 common/utils/frames2movie.py reencode in.mov movies/out.mp4` makes one that is. WebM plays
  in HTML only (pptx and the PDF show its poster, warned).
- **ffmpeg** makes the movies and posters: the image has it; on a Mac, `brew install ffmpeg`.
  Without it, bring your own mp4s, each with a `poster=` of its own or a `<name>.poster.png`
  beside it: `make` makes no poster then (it says so), a movie without one is warned and shows
  its path in the pptx and the PDF, and a `frames/<name>/` still needs ffmpeg.
- **Where it goes:** on the slide, in a plain two-column slide's column, or as a `{.full}` slide's
  figure. In a card, a grid's column or a gallery the pptx shows its poster only (warned).
- **Size.** A movie is a file beside the HTML deck (`make site` copies `movies/`), and inside the
  pptx; `make qa` hints at one past 100 MB (`width:` or `crf:` in its `movie.yml`). Under
  `embed-resources: true` the HTML holds the movie too, a third larger.
- In the pptx a movie is a native media shape ("Movie 1"): PowerPoint's Playback tab changes its
  start, loop and volume.
- The same slides in LaTeX are [latex/authoring.md "Movies"](../latex/authoring.md#movies).

## Notes under a figure

A remark that belongs to a figure or table, a summary line or where its numbers come from, goes
in a `note` div right after it:

```markdown
## Campaign quotas and use

![](images/capacity.png)

::: note
121 PiB used of 141 PiB; quotas total 166 PiB, 1.24x the 95% line.
:::
```

Every format draws it as the figure's caption, as a `{.full}` slide draws its caption: the
caption size, the livery's muted color, centered, just under the figure. In pptx the engine's
`single-body.lua` folds it into pandoc's caption box, and `slide_layout.py` sets its look and
moves the box up under the picture or table, shrinking a picture that would leave it no room. A
note may hold several paragraphs. A `†` line in it or after it stays a footnote: HTML and PDF
move it to the slide's foot, pptx sets it on the left under the note. A cell prints one with
`#| output: asis`: `print("\n::: note\n" + summary + "\n:::\n")`.

Put it after the slide's one figure or table: anywhere else pptx shows it as body text. Without
the div, a paragraph after a figure is body text in HTML and PDF, and in pptx it joins the
caption box at body size.

A figure's own caption (`![A caption](x.png)`) has the same look in every format, note or not:
the caption size, muted, centered, just under the picture, with no "Figure 1:" label in the PDF.
A note follows it in the same look, so the two read as one block. A table and its caption
(`: A caption` after the table) are centered in every format too, the caption in the same look:
under the table in HTML and pptx, above it in the PDF, where beamer puts a table's caption.

A bullet or numbered list after the slide's one figure or table is the body's list under it in
every format, nested items too:

```markdown
## Why it pays off

| Benefit                  | How the system delivers it                   |
|--------------------------|----------------------------------------------|
| A container ready to run | built and contract-checked in CI             |

**Is it worth the work?** The cost is paid once per app and once per question:

- A new app: one `app.yaml` naming the binary
- A new question: a short experiment file
```

pandoc's pptx writer would move the list onto an untitled slide of its own; the engine folds it
into the caption and draws it back as bullets under the table or picture, the lines beside it
left-aligned. Keep each item to one line of text and its sublists: an item holding a code block or
a second paragraph still splits the pptx slide, which `make qa`'s slide count catches.

## Citations and footnotes

A deck cites from a bibliography beside it, as any Quarto document does:

```markdown
---
bibliography: references.bib      # beside the .qmd; csl: optional (author-year styles only)
---

## Citing sources

MPAS solves the compressible equations on a C-grid [@skamarock2012]; see also @knuth84.
A footnote citation^[Skamarock et al. (2012), eqs. (3)–(7).] lifts to the slide's foot.

† A dagger line is still a slide footnote; a lifted note takes the next marker (‡).

## References

::: {#refs}
:::
```

`[@key]` cites in parentheses, `@key` in the text. The slide that holds `::: {#refs}` is the
references slide in every format: the entries in the footnote size, each hanging by 1.5 em, 0.4 em
apart. In the PDF its frame breaks over as many pages as the list needs, titled "References (1)",
"References (2)" once it runs past one page. A deck that cites but has no `::: {#refs}` gets a References slide last, with a
warning (`reference-section-title:` names it; `suppress-bibliography: true` leaves it out). A
`[@fig-x]` cross-reference is not a citation. Editing the `.bib` (or a `.csl`) rebuilds the deck.

**Slide footnotes.** A paragraph that starts with `†`, `‡`, `§` or `¶` is a slide footnote: HTML
and PDF move every one on a slide (in a column or a div too) to its foot, under a short rule, the
marker in the accent; pptx cannot move content, so it mutes them in place. A `^[...]` note is one
too: it takes the next of those markers after the slide's own dagger lines, leaves the marker as a
superscript in the text, and joins them, so a deck has one footnote look in every format (pptx no
longer makes a "Notes" slide at the end). On a two-column slide pptx puts it at the foot of the
last column. A note in the speaker notes stays as pandoc writes it; a fifth note on a slide, or one
holding more than paragraphs (a list), warns and stays as pandoc writes it.

A citation may stand in the body, a slide footnote, a quote's attribution (`— @knuth84`), a
`::: note` under a figure and a `{.full}` slide's caption, in every format. In a slide title, a
card's head or a gallery caption the PDF would print its key, so the build warns: cite in the
body.

Limits: author-year styles only (a note style, whose citations are footnotes, would need the
engine to run citeproc itself); pptx shows a citation as text, not a link. A very long list in
HTML shrinks to the autofit floor and then scrolls; split it over two slides.

## Centering and scaling a short slide

Six per-slide controls on the heading, each independent, act on the body
(everything but the title, speaker notes and footnotes). The engine's themes draw them
in HTML and PDF; pptx gets them through `slide_layout.py`, a step of the
[build pipeline](formats.md#build-pipeline).

```markdown
## Who's still on legacy {.center scale="1.4"}
## A short script {.hcenter .fill}
```

| Control | HTML | PDF | pptx |
|---|---|---|---|
| `.hcenter`: center the body across as a block | yes | prose, lists, plain code (a table centers anyway) | no |
| `.vcenter`: center it between the title and the floor | yes | yes | yes: text, a table to its measured center, a grid slide's drawn flow (cards, a lead, a rail, three or more columns) |
| `.center`: both (the theme's, not Quarto's) | yes | yes | as `.vcenter` |
| `scale="S"`: text, tables and code × S | yes (autofit shrinks an overshoot) | yes (no autofit: check the page) | yes |
| `.fill`: grow until it just fits, up to 3× | yes | no; add `scale=` | no; add `scale=` |
| `.caution`: the body on a soft field with a bar in the warning color, for warning slides | yes | yes | yes; the box cut to its measured text, footnotes inside it |

## Details slides

A talk for two audiences has two depths: the slides everyone sees, and the ones that deepen them
for the audience that asks (the formula, the level-by-level table). Mark the second kind where it
belongs, right after the slide it deepens:

```markdown
## How the share is set

- The idea, in three bullets

## The formula {.details}

- The same, in full

## The numbers, level by level {.details .wide}
```

- **Marked in every format**: a small tab on the slide's left edge, level with the body's top,
  holding the word DETAILS turned to read upward. It sits outside the body, so the slide keeps
  its whole area, and it says what it is in a word, not by color alone. On a `{.full}` slide,
  which draws no title, it lies over the figure's edge.
- **Hidden in the pptx**: PowerPoint, Keynote and LibreOffice skip a hidden slide in a slide
  show. It stays in the file, in order, editable; "Unhide Slide" on its thumbnail brings one
  back. A hidden slide keeps its number, so the numbers the audience sees jump over it.
- **Shown in the PDF and HTML**: they are the reference copies. A PDF that left frames out
  would renumber the rest.

`details:` in the front matter, or `DETAILS=` on the command line, changes that for a build:

| | pptx | HTML | PDF |
|---|---|---|---|
| unset | hidden | shown | shown |
| `details: show` (`make pptx DETAILS=show`) | shown | shown | shown |
| `details: hide` (`make html DETAILS=hide`) | hidden | hidden | shown |

`make pptx DETAILS=show` is the power-user deck from the same source; the next plain `make pptx`
rebuilds the general one (a `.details` stamp beside the deck remembers which is built). An HTML
deck holds every slide either way, and its URL says which show to give: `talk.html?details=show`
(or just `?details`) shows them, `?details=hide` leaves them out, whatever the deck was built
with. Reveal counts only the slides it shows, in its slide numbers and in a link to one slide
(`talk.html?details=hide#/2/1`).

The class goes with the other heading controls (`scale=`, `.vcenter`, `.wide`, `.caution`,
`.brand-dark`, `.full`, columns, cards), on a slide that pandoc splits in the pptx (both halves are
marked and hidden), and not on a `#` divider (a section is not a detail: warned and ignored). The
agenda and the section count read dividers only, so details slides change neither. The slide
before a run of them gets a line in its speaker notes, "The next 2 slides are details slides
(hidden).", in the formats that have notes. `make qa` counts and checks a hidden slide like any
other.

The tab is the livery's `boxes.details`: its word (`label`, "Details"), its fill (`role`, the
primary that reads on the background; the word is knocked out in the background color), `width`,
`size` and `pad` ([liveries/REFERENCE.md](../liveries/REFERENCE.md)). `livery check` reports the
word's contrast on its fill.

## Executable shell chunks

Quarto can capture the live output of a shell command at render time:

````markdown
```{bash}
#| echo: true
which mpicxx && mpicxx --version
```
````

Both the command and its captured stdout land on the slide. This needs
the Jupyter `bash` kernel, which `make conda-env` installs and registers
into the env (`bash_kernel` pip package + `python -m bash_kernel.install
--sys-prefix`). The deck's frontmatter must opt in:

```yaml
engine: jupyter
jupyter: bash
```

Code runs on the build host, not the viewer's machine: output is baked
into the .pptx.

## Values in the text

A deck on a Jupyter kernel (`jupyter: python3`) can put a computed value in a sentence, a table
cell, a card or a timeline item: an inline expression, written as inline code that starts with the
kernel's name in braces and a space. It is evaluated at render time and reads the same in pptx,
HTML and PDF:

````markdown
```{python}
#| include: false
n_liveries = 10
```

The engine ships `{python} n_liveries` liveries, `{python} f"{n_liveries / 2:.0f}"` of them flavors.
````

**Showing one without running it.** Quarto evaluates an inline expression wherever its pattern
stands (a backtick, `{python}`, then a space or a tab), inside a fenced code block and inside
inline code too, so a slide that shows the syntax fails the render with a `NameError`. On such a
slide put a non-breaking space (U+00A0) after `{python}` in place of the space: it reads the same
and is not run. A cell's fence is shown, not run, with doubled braces (`{{python}}`) inside a
four-backtick block. The plots deck's "Numbers in a sentence" slide is the working example.

## Text sizes and the slide size

Each livery states its text sizes in whole or half points on its PowerPoint canvas, from the
brand's own template or deck. ncar uses the NSF NCAR template's 10 x 5.625 in slide, with a 12 pt
body, 12/11/10/9/8 pt list levels, 20 pt slide titles and a 22 pt cover title. cu and nsi use
the NSI deck's 13.33 x 7.5 in slide, with a 16 pt body, 32 pt titles and 60 pt dividers. nasa
and nasa-dark use the NASA Science public-engagement deck's 10 x 5.625 in slide, with a 12 pt
body and 22 pt titles; nasa-jsc-eg its division template's 13.33 x 7.5 in slide, with a 16 pt
body and 32 pt titles, in Arial. So a slide copied from a built pptx into a hand-made deck on that
template keeps its geometry and its round sizes. HTML and PDF set the same sizes as the same
share of the slide, so a slide fits, or overflows, alike in all three. `scale="S"` on a slide
sizes it in every format, and PowerPoint's sizes round to the half point.

A whole deck can step its sizes down (or up) from the livery's, in all three formats:

```yaml
type-body: 10      # the body in points; every size scales by 10/12 under ncar
# type-scale: 0.85 # or a plain factor (type-body wins if both are set)
```

The NSF NCAR guide's "10 pts for three and four column layouts" is `type-body: 10`. PowerPoint
gets every size rounded to the half point (`type_step.py`), and a slide's `scale=` multiplies
on top. In plain LaTeX or Overleaf, the theme option `typescale=0.85` does the same. A livery's
sizes live in its `livery.yml` (`type:`, `pptx.size`; `livery_build.py`'s `TYPE` lists the roles).

## About text autofit

Pandoc leaves every pptx text box on "Do not Autofit", so the post-render step
`enable_autofit` sets "Shrink text on overflow". PowerPoint applies the shrink only on edit,
not on load: the file opens with the text overflowing, and a click into the box shrinks it
for good. Splitting a wall of text, or using columns, beats either.

The HTML deck fits itself: a content slide that runs past the bottom margin
shrinks its body text (down to 65%) until it fits, keeping the title size.
`{.smaller}` sets a slide smaller from the start:

```markdown
## Wall of text {.smaller}
```

PPTX silently ignores `{.smaller}`; revealjs honors it. Opt a slide out of
the HTML autofit with `{.no-autofit}` (or `{.scrollable}`), or a whole deck
with `themeoptions: [autofit=false]`. Beamer never shrinks overflowing text, but a slide's one
picture or plot gives up the height its slide lacks, up to a quarter of its own, so a note or
text under it ends above the body's foot (the PDF is set twice for it: the first run measures
where the body ends). A slide with two pictures, or one that needs more, still overflows: add
`{.shrink}` to a dense slide's heading to scale that one slide down (pptx ignores the class), or
check it with `make qa`.

## Checking a deck

`make qa` builds every format, then checks the outputs (`common/utils/deck_qa.py`):

- **Failures:**
  - slide counts that differ between pptx, PDF and HTML (every slide in the file counts, a
    hidden [details slide](#details-slides) too, and is drawn and checked like the rest); when
    the pptx has more, the report names each untitled slide pandoc split off and the slide it
    came from;
  - PDF text past the right margin, into the footer, overlapping other text, or running into
    the next table column (the table's own columns: bullets or a plot beside it are not read);
    a plot's text in a Type 3 font (matplotlib's for cu's, nsi's and nasa-ccp's faces), whose
    boxes are twice the glyphs, overlaps only where the page's pixels show no gap between the lines;
  - a PDF picture or drawing that runs under the body's foot (a figure too tall for the room
    the text above it leaves, past the quarter a lone figure gives up; see
    [About text autofit](#about-text-autofit)), read from the page's pixels;
  - HTML content past the right edge, a `{.full}` caption that wraps, and a `::: note`
    paragraph that wraps (each is one caption line);
  - a code block taller than its box in HTML: it scrolls inside the box, so the slide never
    overflows and the lines past it are simply not on the slide (the report says what share
    shows; `{.scrollable}` on the heading says the scrolling is meant);
  - a pptx slide whose text still holds a grid marker (`⟦engine:…⟧`): an element the pptx steps
    did not draw, which their warnings name;
  - a bare `<word>` in the sources, outside code and backticks: revealjs reads it as a tag
    (reported as `file:line`).
- **Hints:**
  - short slides, with the share of the body they use;
  - `.smaller` without `.fill`;
  - slides the HTML autofit had to shrink.
- **The pptx itself**, as LibreOffice draws it, runs through the PDF's right-margin, footer and
  overlap checks and fails like them (`pptx s12: ...` lines; `_qa/<deck>-pptx.png` to read them
  against). The checks know LibreOffice's ways (no autofit, a fallback face for a symbol the
  livery's face lacks, its leading under a big line); on a machine whose LibreOffice draws
  otherwise, `QA_PPTX_FAIL=0 make qa` keeps them as hints.
- **Plain names:** list names that belong in backticks in `qa-names.txt` (one per line) in
  the deck directory, and every plain-text use is reported.

Everything lands in `_qa/` (gitignored): `report.txt`, `usage.tsv`, a contact sheet per
format, and per-slide PNGs. In a directory with several decks, `make qa DECKS=name`
checks one.

### A picture of one slide

`make shot TITLE="Columns"` writes one slide of the built deck as a PNG, found by text in its
title (`TITLE=""` is the title slide), to `_qa/shots/<deck>-<title>-<format>.png`:
`FORMAT=html` (the default: the slide in a browser at 1600 x 900), `pdf` (the page), `pptx` (the
slide as LibreOffice draws it) or `all`; `SHOT_WIDTH=960` resizes it, `SHOT_OUT=dir` writes
elsewhere. Only the formats it shoots are built. For a README's images, a talk about a deck or a
review; `common/utils/slide_shot.py` is the same as a command and a module
(`slide_shot(deck, title, fmt)`), and the quickstart's `screenshots.py` is built on it.

`make measure` checks the slides a livery composes, the title, divider, feature and closing
slides, against their **compositions**: the boxes in the livery's `build/livery.json` that
say where each one's field, photo, marks and text go, which every format draws from. It
shoots those slides in all three formats, measures every edge against its box and writes
`_qa/measure.tsv` and a contact sheet, `_qa/compositions-<livery>.png`; `MEASURE_FAIL` names
the formats whose misses fail the run.

The checks need poppler, Pillow and Playwright, which are all in `conda-env.yaml`, and the pptx
checks (and `make measure`'s pptx shots) LibreOffice. `make conda-env` installs Playwright's
headless Chromium; set `CHROME` to use another build. Without Playwright the HTML checks are
skipped, without LibreOffice the pptx ones, and the rest run. For Claude Code, the `deck-polish` skill (`.claude/skills/`)
covers what to do with the findings.
