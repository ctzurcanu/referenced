# The Quran, with the same treatment as The Bible

- [x] Rename "Bible" to "The Bible" in the sidebar
- [x] Arabic (Tanzil) and English (ClearQuran), aligned word by word, with hover lexicon
- [x] References: parallels in The Bible, related verses in The Quran
- [x] Map and timeline for every surah
- [x] Sidebar tree, one page per surah, references page with licences

## Review

- Full build passes (1380 pages); every one of the 4319 reference links has a target.
- Bible pages compared with a build from before the change: same content.
- To check by a person: the parallels in `src/data/quran.json` ("bible") and the computed word alignment.

# Better word mapping and Bible links

- [x] New word-mapping model: every English word now has an Arabic word
- [x] Surahs 1, 36, 67, 78-114, 2:255, 2:285-286 and 44 test verses matched word by word (`src/data/quran-words.json`)
- [x] 184 Bible passages cited in a published 1917 commentary added; 75 of them confirm parallels already listed
- [ ] Match the other 5,506 verses word by word, if wanted

On the matched verses the model agrees for 90.1% of 7,453 words. No openly licensed human word mapping was found.

# References tree in the sidebar

- [x] Every parent opens and closes, and has a checkbox (the root too)
- [x] Root renamed from "Relations" to "References"
- [x] Every type shows its count for the text now shown; a parent shows the sum of its children
- [x] Checked in the browser; full build passes (1380 pages)

# Reference totals in the References chapters

- [x] Hebrew Bible, New Testament and Quran: totals by type (subtypes first, then the parent's sum) and by book
- [x] Chapter title and sidebar entry carry the total ("References: 18203")
- [x] Checked: totals for Acts match its page; The Quran's 4319 cross-references match the earlier count; full build passes (1382 pages)
- [x] Word translations: a section of their own with the total and a count per book, not part of the title's number

# Links, votes and logo

- [x] OpenBible.info vote counts are no longer shown
- [x] Logo links to the GitHub repository in another tab (`src/components/SiteTitle.astro`)
- [x] Highlighting a link leaves the others as they are; lines are 1px, highlighted 2px

# Menu of links on a verse

- [x] Clicking a verse (English or original) opens links to it on other sites, in new tabs
- [x] Sources in `src/data/verse-sources.json`; Hebrew verse numbers in `src/data/verse-numbering.json`
- [x] Checked: the Hebrew numbering against Sefaria's text in every chapter where it differs; book names of Bible Hub, Blue Letter Bible (Vulgate) and YouVersion for all 66 books

# Addresses that name each level

- [x] /h-bible/genesis#1:13, /new-testament/acts#7:9, /quran/12#4 (surah number), /docs/p52 (built in `src/lib/scripture.ts`)
- [x] References under each part: /h-bible/references, /new-testament/references, /quran/references
- [x] Old addresses, with their verse links, lead to the new ones (`src/components/Moved.astro`)
- [x] Full build (1570 pages, 1378 of them old addresses): 60,951 internal links all have a target; checked in the browser

# Faster surfaces

- [x] Surfaces no longer sit in Starlight's `.sl-markdown-content` (`src/components/MarkdownContent.astro`): its `:has()` styles made every change restyle the whole book. Keep `:has()` off anything that holds a surface
- [x] Lines are kept and moved, not redrawn (`draw` in `StudySurface.astro`); changing counts and headers edit their text in place (`src/lib/set-text.ts`)
- [x] Words are written as short plain HTML; `data-w` is the word's group within its verse
- [x] Italics are asked for before the text, so a late font does not lay out the book twice
- [x] Genesis, built site: a scroll step 542 → 17 ms, first lines 2.5 → 0.8 s, page 6.0 → 3.2 MB
- [x] Checked: text, links and word groups of all 1570 pages unchanged; same styles on 7 pages; same lines, counts, highlights and menu in 12 runs on Genesis and Acts

# English only

- [x] Language dropdown and Romanian pages removed; old /ro/ addresses lead to the English pages (`src/pages/ro/[...old].astro`)
- [x] Romanian translations stay as sources in the verse menu
- [x] Full build passes; no page has a language dropdown or a link to /ro/

# Page title follows the verse

- [x] "The Hebrew Bible - Genesis 1:13 | referenced", changed together with the address (`nameVerse` in `StudySurface.astro`)
- [x] Same form for the New Testament, the Quran, the references pages and Other Texts

# Links back from every verse of a parallel

- [x] A parallel that covers several Bible verses is listed at each of them under one id: 966 relationships, 1,983 links back (`scripts/build-backlinks.py`, run by `scripts/build-quran.py`; data entries carry the id)
- [x] At the later verses of a passage the links share one short line; the note and text show when you point at them
- [x] Counts are by id: column header, References tree, totals (`counts` in `StudySurface.astro`, `reference-totals.ts`)
- [x] Checked: totals and static text of all 1570 pages unchanged; counts match the data at 25 scroll positions in Genesis, Exodus, Luke and Maryam; a scroll step takes as long as before

# The Bible's own cross-references, both ways

- [x] Every verse a reference covers links back: 46,353 references, 56,724 links back (`public/xref-back/`, built by `scripts/build-backlinks.py`); a verse that already lists the other one gets no second link
- [x] They open with the arrow under the verse number ("←7"); shown as a line on every card, they pushed the cards of Psalms thousands of pixels from their verses. Crowded cards touch, for the same reason
- [x] The column and tree counts include them, once each; the totals of the References chapters do not change (each counts at the verse it starts from)
- [x] Checked in Genesis, Psalms, Luke and 1 Peter: counts match the data at 25 scroll positions
- [x] Published 2026-12-22

# More sources and types of cross-references

- [x] Seven collections added, all free to republish: Berean Standard Bible (headings and footnotes), World English Bible, Joel Kalvesmaki's quotations, Eusebian canons, ETCBC parallels, Treasury of Scripture Knowledge, Quran Mutashabihat Data (`scripts/build-references.py`, credits in `src/data/reference-sources.json`)
- [x] Left out: QurSim (no licence found) and the bible-researcher.com list (licence not confirmed; mixes likenesses with quotations)
- [x] Types under Cross-references: quotes, possible quote (named by a source without saying whether it is a quotation or an allusion), parallel passage, similar wording, name variant, Quran–Bible, cited in notes, general. Each rests on what a source states or a measurement
- [x] A link several sources share is one relationship with all its sources (`scripts/build-backlinks.py`, now the only writer of `public/xref`)
- [x] A card has two or three lines; the rest opens with the button under the verse number ("+3")
- [x] Checked: every link has a target and a way back; tree counts match the data at 20 scroll positions in Matthew, 2 Samuel, Psalms, Isaiah and Al-Baqarah; a scroll step takes as long as before; cards of Psalms and Proverbs are nearer to their verses than before
- [x] Published 2026-12-22, together with the change above

# Examples beside the Guide

- [x] A column like Cross-References on /docs/referenced-guide, each section level with its examples (`src/components/GuideExamples.astro`, `src/data/guide-examples.json`)
- [x] A wrong heading, verse, surface or relation type fails the build
- [x] Checked: every link opens its verse and shows the feature; full build with BASE_PATH passes; dark theme and phone width

# Corpus Coranicum and United Bible Societies

- [x] 694 links from Corpus Coranicum and 3,446 parallels from the UBS Paratext database added to the merged references (`scripts/build-parallels.py`, credits in `src/data/reference-sources.json`); records on a motif (more than ten passages of The Quran) left out, UBS groups of more than five passages only confirm existing links
- [x] 20 of the 694 are another outline of a parallel already listed: it keeps its id and passages and gains the source
- [x] The References chapters say that the merged references are offered under CC BY-SA 4.0
- [x] On a verse's card the parallels with The Quran are limited too; the rest open with its button. Without this, cards of Psalms moved up to 1,600 px from their verses
- [x] Checked: 108,957 lines all have a target and typed ones a way back; the 966 earlier Quran–Bible links keep their ids; cards of Psalms, Genesis, Matthew, Luke and Exodus against the old site; build with BASE_PATH passes
- [x] Published 2026-12-22

# Papyrus 46, Galatians (trial of manuscript pages)

- [x] /docs/p46-galatians, made by `scripts/build-manuscript.py` from the IGNTP transcription: 139 verses, each joined to its verse; 111 words that differ from the SBLGNT in bold, and the words it lacks
- [ ] Decide on more manuscripts after she has seen it
- [x] Published 2026-12-22

# Words that parallels of the New Testament share

- [x] The word marks of the UBS database laid on the SBLGNT and joined word to word (`scripts/build-parallel-words.py`, `src/data/references/ubs-words.json`, `public/xref-words/`)
- [x] "Similar wording" in the New Testament: 331 pairs that UBS alone lists as parallel and of which at least half of the words, and five, are the same in both; pairs that headings or Eusebius call parallel stay parallel passages, with their words marked too
- [x] Pointing at such a reference marks its words in Greek and English; following it marks them in the other passage
- [x] Fixed in `scripts/build-backlinks.py`: two outlines that took each other in both vanished (6 quotations are back)
- [ ] The same rule for the Hebrew Bible: its 772 pairs called parallel by UBS were similar wording before
- [x] Published 2026-12-22

# Calendar column

- [x] Column kind `calendar`: words that tell of a day that comes back are linked to it, by arrow and by highlight (the → button turns the arrows off)
- [x] Calendars are JSON files of rules (`src/data/calendars/`, `src/lib/calendar-rules.ts`): Christian, Hebrew, Islamic; Julian for the Orthodox dates
- [x] Checked: every day of 1900–2099 against the standard calendars, Easter West and East, sun and moon (`scripts/test-calendars.ts`)
- [x] Any of the calendars, by name, as the sheet of a year: its own months on the left, seven weekday columns, colours by kind of day (holy day, fast, remembrance), details in a tooltip that a click keeps open
- [ ] Loredana to look over the list of days and passages
- [x] Published 2026-12-25

# Anatomy column

- [x] Column kind `anatomy`, two text columns wide: Human Atlas in a frame (`src/lib/atlas.ts`), the names of the parts beside it, words of a text joined to them
- [x] On the published site the model turns to a part without loading again (same address as Human Atlas); on a local server each click loads the model anew from the browser's store
- [x] /docs/human-body, "The Human Body": 32 words joined to 32 parts, facts checked against OpenStax Anatomy and Physiology 2e
- [x] Publish

# Joan of Arc, a comic

- [x] /docs/joan-of-arc, from https://ctzurcanu.github.io/joan-comic/ (English): 196 pictures one under the other, by address only, each level with its text
- [x] 147 speeches with the name of the speaker, each joined to the speaker's mouth (relation `spoken-by`)
- [x] Image columns: `span`, `boxes`, `size`, `at`, `point`; pictures and text scroll as one
- [ ] Loredana to look over the names of the speakers
- [ ] French
- [ ] Publish

# Math

- [x] LaTeX in every `.md` file: `$…$` and `$$…$$` (remark-math, rehype-katex), drawn when the site is built
- [x] A mark may hold a formula: `[energy $E = mc^2$]{#energy}`
- [x] Publish

# Diagrams

- [x] ```` ```mermaid ```` blocks in every `.md` file (Mermaid 13), drawn when the site is built, in light and dark
- [x] Publish

# About Menorah

- [x] /docs/about-menorah, from https://ctzurcanu.github.io/ritual/temple/menorah/: the table of correspondence, its lamps joined to the photo and to Human Atlas
- [x] Menorah on a transparent background; digestive tract, buccal cavity and stomach (stand base); `isolate` in Anatomy columns: only the parts named
- [x] Cross-References column with passages chosen for a surface (`items` of an `xref` column)
- [x] Publish
