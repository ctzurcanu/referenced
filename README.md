# referenced

This app is for creating networks between .md documents.

## stack

- Typescript
- github pages
- a good .md HTML renderer

## behaviour

- using a set of .md files
- JSON files
- optional SQLite db
- accept multiple languages
- have 2 themes: light and dark, and system-dependent

- provide a linked surface of study
- some features similar to Docusaurus:
  - header
  - footer
  - TOC
  - ability to build for github pages
  - define the order on the left list for docs
- have multiple columns:
  - text/md columns
  - map
  - time
  - a text in the first column may link to some content in the second column or third:
    - links are lines between rectangles for text, polylines for map, etc
    - a text may link to itself
    - links are semantic, grouped by type of relationship, directional

    




## development

Built with [Astro](https://astro.build) + [Starlight](https://starlight.astro.build), with [Leaflet](https://leafletjs.com) for maps.

```sh
npm install
node scripts/fetch-bible.mjs   # once: downloads the Bible text
npm run dev      # http://localhost:4321
npm run build    # static site in dist/
```

- Docs pages: `src/content/docs/`. Site settings: `astro.config.mjs`.
- Linked study surfaces: `src/content/surfaces/*.json` (columns + typed links), texts in `src/content/passages/<lang>/`, relation types in `src/data/relations.json`. Bible text items use references like `"ref": "Acts 13:1-4"`. Sample: `/docs/first-missionary-journey`.
- The Quran: one page per surah at `/quran/<number>`, a verse at `/quran/<number>#<verse>`. Names, headings, places, events and Bible parallels are edited in `src/data/quran.json`; then `scripts/build-quran.py` (sources listed at its top) rebuilds the data files. The built files are kept in the repository. A parallel that covers several Bible verses is listed at each of them with one id and counts once (`scripts/build-backlinks.py`).
- Math: `$…$` in a line, `$$` on lines of its own, in any `.md` file (LaTeX, drawn by KaTeX at build time; `\$` for a plain dollar sign).
- Diagrams: a ```` ```mermaid ```` block in any `.md` file, drawn by Mermaid at build time for both themes (`src/lib/remark-mermaid.mjs`).
- Calendars: `src/data/calendars/*.json`, one file per calendar, with rules for its year, its months and the days that come back (Easter, weekdays, moon, sun). The rule language is described at the top of `src/lib/calendar-rules.ts` and in the Guide. Check: `node scripts/test-calendars.ts`.
- Anatomy: the column kind `anatomy` shows the 3D model of Human Atlas (https://ctzurcanu.github.io/human-atlas/) in a frame, by the addresses in `src/lib/atlas.ts`. Sample: `/docs/human-body`.
- Pictures, anatomy and Bible passages together: `/docs/about-menorah`. An `xref` column without `source` shows the passages listed in its `items`.
- Comics: `/docs/joan-of-arc` has its pictures (addresses only) and the speakers' heads and mouths in `src/content/surfaces/joan-of-arc.md`, its text in `src/content/passages/en/joan-of-arc.md`.
- GitHub Pages: every push to `main` runs `.github/workflows/deploy.yml`, which downloads the Bible text, builds and deploys. In the repo settings, set Pages source to "GitHub Actions".

## data credits

- Scripture: The Anselm Project Bible (anselm-project.com), CC BY 4.0, from https://huggingface.co/datasets/misterprmiller/anselm-project-bible (downloaded by `npm run fetch:bible`, not committed).
- Section headings (sidebar, chapter pages): Berean Standard Bible, public domain, stored in `public/bible-index.json`.
- Anatomy model: Human Atlas (https://github.com/ctzurcanu/human-atlas), GPL-3.0, shown from its own site; the licences of its data are in its ATTRIBUTION.md.
- Joan of Arc: pictures and text from https://github.com/ctzurcanu/joan-comic; the pictures are shown from its own site.
- About Menorah: text from https://github.com/ctzurcanu/ritual, partly from Wikipedia (Temple menorah), CC BY-SA 4.0; photo by Ariely, Wikimedia Commons, public domain, with its background removed after the outline by GalaxyNite.
- Places: OpenBible.info Bible Geocoding Data, CC BY 4.0.
- Dates in the sample: adapted from Theographic Bible Metadata, CC BY-SA 4.0.
- The Quran, Arabic: Tanzil Quran Text (Uthmani 1.1), © Tanzil Project (https://tanzil.net), CC BY 3.0, unchanged.
- The Quran, English: translation by Talal Itani, https://clearquran.com, CC BY-ND 4.0, wording unchanged.
- The Quran, section headings: Maulana Muhammad Ali, *The Holy Qur-án*, 1917, public domain.
- The Quran, grammar: Quranic Arabic Corpus 0.4 (https://corpus.quran.com), GNU GPL, via https://github.com/mustafa0x/quran-morphology. Word meanings: Wiktionary, CC BY-SA 4.0, via https://kaikki.org.
- Cross-references: every collection, with its licence, is listed in `src/data/reference-sources.json` and in the References chapters. The merged list (`public/xref`, `public/xref-back`, `public/xref-words`) is offered under CC BY-SA 4.0, as the Paratext Parallel Passages Database (© 2023 United Bible Societies) asks.
- The Quran, references to The Bible: from Corpus Coranicum (CC BY 4.0), cited in Muhammad Ali's 1917 notes (public domain) or chosen for this site with an AI assistant; the note on each link says which. References inside The Quran: computed. Word alignment: computed, except the verses in `src/data/quran-words.json`, matched word by word with an AI assistant. Full list at `/quran/references`.
