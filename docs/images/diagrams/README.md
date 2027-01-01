# Generated diagrams (house style)

Every series outside the SQL Server narrative keeps its figures here, one
folder per series. The figures are generated from sources with the shared
renderer, `scripts/diagrams/render.py`, which uses the same code, palette and
type as the SQL Server narrative diagrams (`docs/images/sql-server/diagrams/`).
Edit a source, re-render, and commit the source together with its rendered
files. Don't edit `svg/` or `png/` by hand.

| Folder | Contents | Used by |
|---|---|---|
| `<series>/src/` | One source per diagram (`*.flow.yaml`, `*.seq.yaml`, or `*.dot`) | `scripts/diagrams/render.py` |
| `<series>/svg/` | Web rendering, text converted to outlines so it needs no web font | The site pages (`![caption](…/svg/NAME.svg){fig-alt="…"}`) |
| `<series>/png/` | 2x rendering on white, tagged 192 dpi | The Word bundles: `scripts/build_bundles.py` embeds `png/NAME.png` in place of `svg/NAME.svg` |
| `<series>/masters/` | Governed editable SVG masters: the one source of each illustrated figure | `scripts/diagrams/build_art.py` |
| `<series>/art/` | Illustrated figures (PNG): built from a master, or a corrected AI-generated image that has no master yet | The site pages and the Word bundles, which embed the same file |

## Governed editable SVG masters

An illustrated figure has one source, `<series>/masters/<name>.svg`. A person or an AI tool corrects the master, and
every PNG is built from it: the page's copy, a larger one for print, or one panel for a slide.

```bash
python scripts/diagrams/build_art.py --check                        # do the masters keep the rules?
python scripts/diagrams/build_art.py b09-network                    # approved masters -> art/
python scripts/diagrams/build_art.py --drafts --out /tmp/preview    # look at drafts, 3,072 px wide
python scripts/diagrams/build_art.py --layers docs/images/diagrams/b09-network/masters/sdwan-four-parts.svg
python scripts/diagrams/build_art.py --drafts --layer protect-it-first --out /tmp/preview docs/images/diagrams/b09-network/masters/sdwan-four-parts.svg
```

**What makes it editable.** Lettering is live text in Inter Tight (Inter or Segoe UI where it isn't
installed); masters drawn before 2027 may still use Open Sans. Each panel is a
named layer, and each connector, path and icon is its own group. There are only plain shapes: no pictures, filters,
styles or linked files, so it opens the same in Inkscape, Illustrator, Figma and a browser.

**What makes it governed.** The master carries its own record, and `--check` (run by the unit tests) enforces it:

| Field | Meaning |
|---|---|
| `fmw:id` | `<series>/<name>`, the same as its path |
| `fmw:status` | `draft`, or `approved` once the editor has reviewed it |
| `fmw:approved-by` | Who approved it. Only the editor adds this; an AI tool never does |
| `fmw:version`, `fmw:updated` | Raised with each change to an approved master |
| `fmw:used-in` | The page it belongs to |
| `fmw:source` | One line for each source, assumption or illustrative value behind the figure |
| `<title>`, `<desc>` | The figure's name, and the text for its `fig-alt` |

- **Drafts are never built into `art/`**, so a page can't show a figure nobody approved.
- **A PNG records its master's SHA-256.** Change an approved master without rebuilding, and the check fails. Never edit
  the PNG.
- **Changing an approved master's content makes it a draft again** until the editor approves it.
- **Icons are vendors' own artwork, unaltered**, tagged with `data-icon-id` and `data-icon-sha256`. A product with no
  icon that may be used gets a plain label. A drawing made for the workbook is tagged `data-fmw-original`.
- **Ideas and on-premises servers use the workbook's color icons,** in the color of the panel they sit in: purple in a
  purple panel, slate in a gray one. Active Directory is a blue triangle with three linked circles, and a server is a
  dark tower. They are drawn in the master and tagged `data-fmw-original="fmw:color:..."`.
- **Where no color icon fits, use a Fluent icon** from [`assets/figure-icons/`](../../../assets/figure-icons/README.md),
  tagged with `data-fmw-icon` and `data-fmw-icon-sha256` and filled with the panel's color. `--check` compares its shapes
  with the file.
- **A product keeps its own logo, unaltered,** and the logo stands only for that product, never for an idea.

### Overviews and point images

A figure can be read at two sizes. The **overview** is the whole master, near the start of its section. A **point
image** is a close-up of it that makes one point, beside the paragraph it explains. The master records each one, and
`build_art.py` builds it beside the overview as `art/<name>--<point>.png`, so a correction reaches both:

```xml
<fmw:point id="ticket-outlives-decision" view="26 400 700 370" hide="connector-2">A ticket can outlive the decision behind it: ...</fmw:point>
```

`view` is the part to show (x, y, width, height in the master's units), `hide` lists ids to leave out, such as an arrow
the edge would cut, and the text is the caption. `--check` fails when an edge cuts through a word, a picture is stale,
or the page's caption differs from the master's.

- **One image, one claim.** The caption is a full sentence that states the point. If you can't write it, leave the
  image out.
- **Use one where it helps:** a sequence, a comparison, a limit or number, a cause and its effect, or a common mistake.
  Lists and definitions stay as text.
- **Keep it apart from its overview,** or it only says the same thing twice.
- **Keep it small:** about five elements, readable at half a page in Word. Set `width=` on the page so its lettering is
  close to the size of the text around it.
- **At most one in a section and about four in a chapter.**
- **The editor approves each new point image** by reviewing the pull request that adds it. The drawing's own approval
  doesn't cover it, so don't turn on auto-merge for that pull request.

## Corrected AI-generated images

Book 01 uses images in `b01-transformation-arc/art/` in place of most of its
drawn figures, and Book 02 uses images in `b02-identity/art/`, mostly beside its
drawn figures ([WD-006](../../about/decision-register.md#wd-006)). Before one is
added or changed:

- Check every word, label, number and arrow against the chapter it sits in, and
  correct the image, not the chapter, where they differ.
- Write a caption and a `fig-alt` that describes the corrected image.
- Keep the drawn version in `src/`, `svg/` and `png/`. It is the text source for
  the same content, and its web address stays live.
- Check the owner's terms before showing a company or product logo. Icons whose terms
  are already checked are in the [icon library](../../../assets/icons/README.md).

The renderer doesn't touch `art/`. These images carry a title inside the image,
unlike the drawn figures.

## Rendering

```bash
python3 scripts/diagrams/render.py                          # every series in this folder
python3 scripts/diagrams/render.py ssot-network-physics     # one or more series
python3 scripts/diagrams/render.py --only ch03-propagation-floor   # named diagrams
python3 scripts/diagrams/render.py --dir docs/images/sql-server/diagrams   # any folder with src/
python3 scripts/diagrams/render.py --sheet /tmp/sheet.png   # also write a contact sheet
```

The script deletes outputs whose source no longer exists, and warns when a
diagram is wider than 800 px (wider figures are scaled down in Word until the
text is hard to read). The site build doesn't run it; it uses the committed
`svg/` and `png/` files.

Requirements: Graphviz (`dot`), `rsvg-convert` (`librsvg2-bin`), `pdftocairo`
(`poppler-utils`), Python 3 with PyYAML and Pillow, and the fonts **Inter** and
**IBM Plex Mono** installed so `fc-list` finds them.

## Source kinds

- **`*.flow.yaml`**: boxes and arrows, converted to Graphviz. Node kinds are
  `card` (optional `tag`, `title`, `body`, `foot`), `pill`, `text`, `table` and
  `point`. Clusters can be nested; `order` lists pin left-to-right order. A body
  line starting with `=` has no bullet; `` `code` `` is set in IBM Plex Mono.
- **`*.seq.yaml`**: sequence diagrams (participants, numbered steps, frames, notes).
- **`*.dot`**: hand-written Graphviz for anything the two above can't express.

## Style

The palette and type sizes are defined once at the top of the renderer. Never
override them in a source.

| Tone | Stroke | Fill | Meaning |
|---|---|---|---|
| blue | `#2563EB` | `#EFF6FF` | Microsoft Entra ID, tokens, the target path |
| green | `#059669` | `#ECFDF5` | Satisfied, recommended, done |
| amber | `#D97706` | `#FFFBEB` | Interim, conditional, needs a decision |
| red | `#DC2626` | `#FEF2F2` | Legacy risk, blocked, fails |
| slate | `#64748B` | `#F8FAFC` | Active Directory, neutral infrastructure |
| violet | `#7C3AED` | `#F5F3FF` | Monitoring, governance, delegation |

Every diagram has a white background and no title inside the image; the
caption carries the title.

## Naming and placement

- Folder: the series' folder name under `docs/` (for example
  `ssot-network-physics`). File names follow `series-00-topic` for an index or
  landing page and `chNN-topic` (or the page's own stem) for a chapter.
- Each figure is inserted with a one-sentence caption, which also becomes the
  Word caption, and a longer `fig-alt` describing what the diagram shows.
- Diagrams state only what the page itself argues or what the vendor
  documents. No organization-specific names; the environment is the commercial
  Microsoft cloud at FedRAMP Moderate.
