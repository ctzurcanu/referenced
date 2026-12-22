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

## Recipe: a site like the Bible one

1. Put each text in a text column: Bible references, passage files, or a `.md` surface's body.
2. Add an `original` column for the Greek or Hebrew, an `xref` column for cross-references, and `image` columns for manuscripts.
3. Add `map` and `time` columns for places and dates.
4. Mark the words that matter (`marks` or `[words]{#id}`) and join them with `links`, choosing or adding a relation type.
5. Run `npm run dev`. The new surface appears under **Other Texts**. Run `npm run build` to publish.
