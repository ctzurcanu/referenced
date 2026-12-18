---
title: Getting started
---

## Where things live

| What | Where |
| --- | --- |
| Normal doc pages | `src/content/docs/` (`ro/` for Romanian) |
| Bible text (downloaded) | `src/data/bible/apb.jsonl` |
| Other short texts | `src/content/passages/<lang>/*.md` |
| Relationship types | `src/data/relations.json` |
| Study surfaces (columns + links) | `src/content/surfaces/*.json` |
| Sidebar order, languages | `astro.config.mjs` |

## Make a surface

1. Create `src/content/surfaces/<name>.json` with `text`, `map` and `time` columns. A text item is a Bible reference (`"ref": "Acts 13:13-14, 33-35"`) or a passage file (`"passage": "my-note"`) and a `links` list. Each link has `from`, `to` and a relation `type`. `from` and `to` can be the same item.
2. Add a page that renders it:

```mdx
import StudySurface from '../../../components/StudySurface.astro';

<StudySurface surface="<name>" lang="en" />
```

Unknown ids or relation types fail the build.

## Link words, not just boxes

Add `marks` to a surface: each is a run of words inside one verse, e.g.
`{ "id": "w-psalm", "ref": "Acts 13:33", "text": "You are my Son" }`
(use `"occurrence": 2` for the second match). Links can then go from or to `w-psalm`.
Marked words get a rounded, tinted background in the colour of their relation.

## Dates

Time items take `start` and optional `end` as `YYYY`, `YYYY-MM`, `YYYY-MM-DD`,
`YYYY-MM-DDThh`, `YYYY-MM-DDThh:mm` or `YYYY-MM-DDThh:mm:ss`. Negative years are BC.
Without `end`, an item lasts the period its `start` names (a month, a day, …).

## Relation types

`src/data/relations.json` is a tree: entries with `parent` and a `color` are the types links use;
entries without a colour are groups. The tree appears in the sidebar, where checkboxes hide or show types.
