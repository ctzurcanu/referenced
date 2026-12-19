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
