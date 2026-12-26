---
title: referenced Guide
head:
  - tag: title
    content: Other Texts - referenced Guide | referenced
description: How to install and run referenced, and how to build linked study sites like the Bible from .md and .json files.
# The examples column (src/data/guide-examples.json) takes the place of the list of sections; the sidebar has them.
tableOfContents: false
---

referenced turns plain `.md` and `.json` files into a linked study site: columns of text, original language, images, maps and timelines, joined by typed, coloured links. The Bible pages and every entry under **Other Texts** are built this way.

## Install and run

You need [Node.js](https://nodejs.org) 20 or later.

```sh
npm install
node scripts/fetch-bible.mjs   # once: downloads the Bible text to src/data/bible/apb.jsonl
npm run dev                    # http://localhost:4321
```

```sh
npm run build     # static site in dist/
npm run preview   # serve dist/ locally
```

Publishing to GitHub Pages: the deploy workflow sets `SITE` and `BASE_PATH`, which `astro.config.mjs` reads. In the repository settings, set the Pages source to "GitHub Actions".

The other files in `scripts/` (`build-aligned.py`, `build-lex.py`, `build-xref.py`, `build-references.py`, `build-parallels.py`, `build-parallel-words.py`, `build-backlinks.py`, `build-chapter-meta.py`) rebuild the word alignment, lexicon, cross-reference and per-chapter data from their open sources. You only need them to refresh that data; each script's header says how to run it.

## Where things live

| What | Where |
| --- | --- |
| Study surfaces (one page each, under Other Texts) | `src/content/surfaces/*.json` or `*.md` |
| Short Markdown texts used in text columns | `src/content/passages/<lang>/*.md` |
| Images (manuscripts, photos) | `public/…` (e.g. `public/texts/p52/recto.jpg`) |
| Relation types (link kinds and colours) | `src/data/relations.json` |
| Bible text, alignment, chapter data | `src/data/bible/`, `src/data/aligned/`, `src/data/chapter-meta/` |
| Normal doc pages, like this one | `src/content/docs/` |
| Examples beside this Guide, by section | `src/data/guide-examples.json` |
| Calendars and their days | `src/data/calendars/*.json` |
| Schema of every column kind | `src/content.config.ts` |

## A study surface

A surface is one file in `src/content/surfaces/`. Its file name is its id, and it appears at `/docs/<id>` and in the sidebar under **Other Texts** without any other step. It has four parts:

- `title`: a string.
- `columns`: the columns, left to right. Each has a `kind`, an `id`, a `title` and `items`.
- `marks` (optional): runs of words inside Bible verses that links can join.
- `links`: typed connections between any two ids (items, marks, image regions, Markdown marks).

A minimal `.json` surface:

```json
{
  "title": "Sent out from Antioch",
  "columns": [
    { "kind": "text", "id": "acts", "title": "Acts 13",
      "items": [{ "id": "a-sent", "ref": "Acts 13:1-4", "title": "Sent out" }] },
    { "kind": "map", "id": "map", "title": "Map",
      "items": [{ "id": "m-seleucia", "label": "Seleucia", "path": [[36.124, 35.922]] }] }
  ],
  "marks": [{ "id": "w-seleucia", "ref": "Acts 13:4", "text": "Seleucia" }],
  "links": [{ "from": "w-seleucia", "to": "m-seleucia", "type": "located-at" }]
}
```

Unknown ids or relation types fail the build, so mistakes show up at once.

## Column kinds

### text

Each item is one of:

- a Bible reference: `{ "id": "a-cyprus", "ref": "Acts 13:5-6, 12", "title": "Cyprus" }` (ranges and comma lists work);
- a passage file: `{ "id": "note", "passage": "my-note" }`, read from `src/content/passages/<lang>/my-note.md` (front matter `title:`), falling back to English;
- the surface's own Markdown body: `{ "id": "body", "body": true, "title": "Transcription" }`, only in a `.md` surface (see below).

### original

The Greek (NT) or Hebrew (OT) of a text column's verses, word-aligned to it. Hovering a word shows its lexicon entry.

```json
{ "kind": "original", "id": "orig", "title": "Greek (SBLGNT)", "source": "acts" }
```

`source` is the id of the text column it mirrors. It has no `items`.

### xref

Cross-references for the verses of a text column. They come from the collections in `src/data/references/` (credits in `src/data/reference-sources.json`); `scripts/build-backlinks.py` merges the links several sources share:

```json
{ "kind": "xref", "id": "xr", "title": "Cross-references", "source": "acts" }
```

For a text that is not a Bible text, leave out `source` and choose the passages yourself. Each becomes a card with its text and a link to its page; join it to words with links of the type `cross-reference`:

```yaml
- kind: xref
  id: xr
  title: Cross-References
  items:
    - { id: x-ex25, ref: 'Exodus 25:31-40', note: The pattern }
```

### image (manuscripts and photos)

Images with boxed regions that links can join to words:

```yaml
- kind: image
  id: img
  title: Manuscript
  items:
    - id: recto
      src: texts/p52/recto.jpg        # a path under public/, or a full URL
      caption: Recto (John 18:31–33)
      credit: John Rylands Library, public domain
      regions:
        - { id: g-r1a, box: [0.178, 0.288, 0.438, 0.055], label: 'ΟΙ ΙΟΥΔΑΙ' }
```

`box` is `[left, top, width, height]` as fractions of the image (0 to 1), so it stays right at any size.

For a story in pictures, `span: 2` makes the column as wide as two text columns, and `boxes: false` hides the boxes. On a region, `point: [left, top]` is where its links end, such as a mouth. On a picture, `size: [width, height]` in pixels keeps its room before it loads, and `at: n12` keeps it level with the text that begins at the mark `[12]{#n12}`, without a line.

### map

One point makes a marker, several points make a line. `center` and `zoom` are optional: without them the map fits its items.

```json
{ "kind": "map", "id": "map", "title": "Map",
  "items": [
    { "id": "m-antioch", "label": "Antioch (Syria)", "path": [[36.2267, 36.1717]] },
    { "id": "m-cyprus", "label": "Seleucia → Salamis → Paphos",
      "path": [[36.124, 35.922], [35.185, 33.902], [34.756, 32.404]] }
  ] }
```

`"style": "mythic"` draws a stylised map with no real tiles, for texts before datable history.

### time

```json
{ "kind": "time", "id": "time", "title": "Timeline",
  "items": [{ "id": "y-cyprus", "label": "Cyprus", "start": "45-04", "end": "45-06", "when": "spring AD 45" }] }
```

`start` and `end` take `YYYY`, `YYYY-MM`, `YYYY-MM-DD`, then optionally `Thh`, `Thh:mm`, `Thh:mm:ss`. Negative years are BC. Without `end`, an item lasts the period its `start` names. `"scale": "relative"` with a `unit` counts plain numbers instead (Day 1, Year 130). `groups` stacks several timelines, each with its own scale.

### calendar

The days that come back every year, on the sheet of a year: the months on the left, the seven days of the week beside them. Words that tell of such a day are linked to its date.

```json
{ "kind": "calendar", "id": "cal", "title": "Calendar",
  "calendars": ["christian"],
  "items": [{ "id": "harvest", "name": "Harvest festival", "calendar": "christian", "on": "nth(4, Sunday, September)" }] }
```

`calendars` shows whole calendars from `src/data/calendars/` (`christian`: the Gregorian calendar with the Christian days, `hebrew`, and `islamic`: the Hijri calendar); their days have ids such as `christian.easter`. `items` adds days of the surface's own. Link to either with the type `commemorated-on`.

A day is highlighted while a passage that tells of it is on screen, and pointing at the words or at the day highlights both. The → button in the column's header turns the arrows on and off.

The list at the top of the column names the calendars it can show; each has its own months and years, and all the days stand in it at their dates. This year comes first; choose any other beside the list. Point at a coloured date for its details, or click it to keep them open and follow their links.

### anatomy

A 3D model of the body, two text columns wide, that links join to words. It is [Human Atlas](https://github.com/ctzurcanu/human-atlas), shown in a frame.

```json
{ "kind": "anatomy", "id": "an", "title": "Anatomy",
  "items": [{ "id": "heart", "label": "Heart", "latin": "cor", "select": ["TA98HEART:male:whole"], "view": "front" }] }
```

The names of the `items` stand beside the model. Clicking one, or words linked to it, turns the model to that part; clicking the name again brings back the whole body. Use the link type `shown-on-body`.

- `select`: one or more ids of Human Atlas. The [plugin of Human Atlas](https://claude.ai/plugins/id/plugin_01RGt31PspbEfNFQEGwLDAVK) finds them: ask Claude for the ids of a part.
- `view` (optional): `three-quarter`, `front`, `back`, `side`, `right`, `superior` or `inferior`.
- `around` (optional): the systems drawn faintly around the part, `["skeletal"]` when left out. Others are `cardiac`, `digestive`, `muscular`, `nervous`, `urinary`.
- `skin: true` (optional): needed when the part belongs to the skin, such as the nose.
- `cut` (optional): cuts the part to show one side of it, as in `{ "plane": "axial", "at": 0.55 }`. `plane` is `axial`, `sagittal` or `coronal`, `at` goes from 0 to 1, and `"flip": true` keeps the other side. The model then has no `sections` button.
- `isolate: true` (optional, for the column): shows only the parts of the `items`, without the rest of the body; all of them together until one is chosen. `around` then has no effect.
- `model` and `controls` (optional, for the column): another model, such as `female-ta98`, whose ids are its own; and the buttons on the model: `model`, `search`, `sections`, `systems`, `open`, `details`, `camera`, `explode`, `study`, `download`.

The model is about 220 MB the first time and is then kept in the browser. On phones it loads after a tap.

## Calendar rules

A calendar is one file in `src/data/calendars/`. It says when its year starts, how long its months are, and which days come back, all in short rules. The dates of every year are worked out from them. This is a whole calendar, the Persian one, whose year starts at the March equinox in Tehran:

```json
{ "id": "persian", "title": "Persian calendar",
  "start": "sun(0, 226886 + floor(365.2422 * (y - 1)), 15.5)",
  "months": [
    { "name": "Farvardin", "days": 31 }, { "name": "Ordibehesht", "days": 31 }, { "name": "Khordad", "days": 31 },
    { "name": "Tir", "days": 31 }, { "name": "Mordad", "days": 31 }, { "name": "Shahrivar", "days": 31 },
    { "name": "Mehr", "days": 30 }, { "name": "Aban", "days": 30 }, { "name": "Azar", "days": 30 },
    { "name": "Dey", "days": 30 }, { "name": "Bahman", "days": 30 },
    { "name": "Esfand", "days": "start(y + 1) - start - 336" }
  ],
  "days": [{ "id": "nowruz", "name": "Nowruz", "on": "1 Farvardin" }] }
```

What a rule can say (`y` is the year; days are counted in whole numbers from 1 January of the year 1):

| Rule | Meaning |
| --- | --- |
| `25 December` | a date of this calendar; a month alone is its first day |
| `easter + 49` | a name from the calendar's `define`, and days after it |
| `start(y + 1) - start` | the same name for another year |
| `nth(4, Thursday, November)` | the 4th Thursday on or after a day |
| `nth(-4, Sunday, 25 December)` | the 4th Sunday before a day |
| `next("julian", "25 December", 1 January)` | the first such day of another calendar, on or after a day |
| `moon(0, 1 March, 8)` | the first new moon on or after a day, at UTC+8 (`0.5`: full moon) |
| `sun(90, 1 June)` | the day the sun reaches 90°, the June solstice (`0`: March equinox) |
| `weekday(day) = Saturday ? day + 1 : day` | a condition |

Also `+ - * / mod`, `= != < <= > >=`, `and or not`, `floor`, `min`, `max`.

- `define`: names for longer rules. In `christian.json`, `easter` is `nth(1, Sunday, paschalMoon + 1)`, and the days from Ash Wednesday to Trinity Sunday are counted from it.
- `months`: `days` is a number or a rule; `when` is a rule for a month that only some years have. `short` is a shorter name for the sheet.
- `days`: each has an `id`, a `name` and `on`, its rule. Optional: `kind`, which gives its colour (`feast`, `fast` or `remembrance`; `feast` when left out), `days` (how long it lasts), `observed` (the day it is kept, when that is another; `day` is the day of `on`), `also` (the same day by another reckoning), `note`, and `passages`: `["Exodus 12:14", "a memorial"]` links those words to the day on the page of that book.
- `evening`: `true` when a day begins at sunset the evening before.
- `approximate`: `true` when the true date can be a day off, as when the moon must be seen.

A rule with a mistake fails the build and is named in the message. `node scripts/test-calendars.ts` (Node.js 22.18 or later) checks the calendars against known dates.

## Marks: linking words, not just boxes

**In Bible text**, add `marks` to the surface. Each is a run of words inside one verse:

```json
{ "id": "w-set-apart", "ref": "Acts 13:2", "text": "Set apart for Me Barnabas and Saul" }
```

Add `"occurrence": 2` for the second match in that verse.

**In Markdown** (a `.md` surface body or a passage file), write `[some words]{#id}`. The words become a tinted, linkable mark with that id. Ids start with a letter and may use letters, digits, `_ : . -`.

Marked words take the colour of the relation they are linked by.

## Links

```json
{ "from": "r1a", "to": "g-r1a", "type": "transcribes", "note": "first line" }
```

`from` and `to` are any ids on the surface: items, marks, image regions or map and time items. They may be the same id (a text linking to itself). `type` is a relation id from `src/data/relations.json`; `note` is optional and shown on hover.

## Relation types

`src/data/relations.json` is a tree. Entries without `color` are groups; entries with a `parent` and a `color` are the types links use. `directional: false` draws a link without an arrow.

```json
{ "id": "translates", "parent": "textual", "label": "translated as",
  "color": "#5f3dc4", "directional": true }
```

The tree appears in the sidebar under **References**, where checkboxes hide or show each type, or everything under a parent, on every surface. The numbers count the entries that belong to the text now shown; a parent's number is the sum of its children's.

## Links from a verse to other sites

Clicking a verse, or its number in the Cross-References column, opens a menu of links to that verse on other sites, each in a new tab. The links come from `src/data/verse-sources.json`; to add one, add an entry to `sources`:

```json
{ "name": "Septuagint (Blue Letter Bible)", "languages": ["grc"], "texts": ["hebrew"],
  "url": "https://www.blueletterbible.org/lxx/{book}/{chapter}/{verse}/" }
```

- `url`: `{book}`, `{chapter}` and `{verse}` are filled in. For The Quran, `{chapter}` is the number of the surah.
- `texts`: where the link is shown: `hebrew`, `new`, `quran`, or names of single books.
- `languages`: language codes, shown beside the name.
- `books` (optional): a list from `bookNames` in the same file, for a site with its own book names, such as `GEN`. A book not in the list keeps its English name.
- `space` and `lowercase` (optional): what replaces spaces in a book name, and whether it is written in small letters: `"_"` and `true` give `1_samuel`.
- `numbering` (optional): `hebrew` for a site that numbers verses as the Hebrew Bible does, where Joel 2:28 is 3:1. The rules are in `src/data/verse-numbering.json`.

## Writing a surface in Markdown

A `.md` surface puts the surface in its front matter (YAML) and a text in its body. The body is shown by any text item with `body: true`, and its `[words]{#id}` marks can be linked like anything else. This is how the Papyrus 52 page is made (`src/content/surfaces/p52.md`):

```md
---
title: Papyrus 52 (John 18)
columns:
  - kind: text
    id: tr
    title: Transcription
    items:
      - { id: body, body: true, title: Transcription }
  - kind: image
    id: img
    title: Manuscript
    items:
      - id: recto
        src: texts/p52/recto.jpg
        regions:
          - { id: g-r1a, box: [0.178, 0.288, 0.438, 0.055] }
  - kind: text
    id: en
    title: English (BSB)
    items:
      - { id: john-18-31, ref: 'John 18:31-33' }
links:
  - { from: r1a, to: g-r1a, type: transcribes }
  - { from: r1a, to: john-18-31, type: translates }
---

1. [ΟΙ ΙΟΥΔΑΙ]{#r1a}[ΟΙ] …
```

Use `.json` when the surface is mostly references and data, and `.md` when it carries its own text.

## Math

Any `.md` file (a passage, a surface's body, a page like this one) can hold LaTeX, drawn by [KaTeX](https://katex.org/docs/supported.html). Write a formula inside a line between single dollars, and one on its own lines between double dollars:

```md
The roots of $ax^2 + bx + c = 0$ are

$$
x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}
$$
```

The roots of $ax^2 + bx + c = 0$ are

$$
x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}
$$

- A formula can be, or be part of, a mark: `[energy $E = mc^2$]{#energy}`. Links join it like any other words.
- A dollar sign that is not math is written `\$`: `\$5 and \$10`.
- A formula with a mistake in it is shown in red, as it was written.

## Diagrams

Any `.md` file can hold diagrams, written as text in a `mermaid` block and drawn by [Mermaid](https://mermaid.js.org/intro/) when the site is built:

````md
```mermaid
flowchart LR
  P[Paul] -->|sends| T(Timothy)
  P -->|writes to| C{{Corinth}}
  T -->|visits| C
```
````

```mermaid
flowchart LR
  P[Paul] -->|sends| T(Timothy)
  P -->|writes to| C{{Corinth}}
  T -->|visits| C
```

- The first word chooses the kind: `flowchart`, `sequenceDiagram`, `timeline`, `mindmap`, `gantt`, `classDiagram`, `erDiagram`, `stateDiagram-v2`, `pie`, `sankey`, `quadrantChart` and [more](https://mermaid.js.org/intro/).
- Colours follow the light or dark theme of the page.
- `click P "/new-testament/acts#13:9"` on a line of a flowchart makes the box a link.
- A diagram wider than its column shrinks a little, then scrolls sideways.
- A diagram with a mistake in it is replaced by the message, in red, with the text as it was written.

## Recipe: a site like the Bible one

1. Put each text in a text column: Bible references, passage files, or a `.md` surface's body.
2. Add an `original` column for the Greek or Hebrew, an `xref` column for cross-references, and `image` columns for manuscripts.
3. Add `map` and `time` columns for places and dates.
4. Mark the words that matter (`marks` or `[words]{#id}`) and join them with `links`, choosing or adding a relation type.
5. Run `npm run dev`. The new surface appears under **Other Texts**. Run `npm run build` to publish.
