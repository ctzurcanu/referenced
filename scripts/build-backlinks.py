"""
The parallels between The Quran and The Bible, seen from both sides. A parallel may cover several Bible verses: every one
of them links back, and all these entries carry the id of the one relationship ("19:3>Luke 1:5-13"), by which it is counted.

Usage: python3 scripts/build-backlinks.py (scripts/build-quran.py runs it at its end; run it after scripts/build-xref.py too)
  public/xref/<surah>.json       its links to The Bible get their id
  public/xref/<Bible book>.json  gets the links back, after its own references; those of an earlier run are replaced
Entry: [book, chapter, verse, end chapter, end verse, votes or note, text, folder, id, 1 if the passage began at an earlier verse]
"""
import json, os, re
from collections import defaultdict

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda p: json.load(open(os.path.join(root, p), encoding='utf-8'))
def dump(obj, p):
    json.dump(obj, open(os.path.join(root, p), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
slug = lambda b: b.lower().replace(' ', '-')
def short(t, n):
    t = re.sub(r'\s+', ' ', t).strip(' .;')
    return t if len(t) <= n else t[: n - 1].rsplit(' ', 1)[0] + '…'

back = defaultdict(lambda: defaultdict(list))  # Bible book -> verse -> (sort key, entry)
ids, entries = set(), 0
for surah in load('public/quran-index.json'):
    name, s = surah['book'], surah['n']
    path = f'public/xref/{slug(name)}.json'
    old = load(path)
    en = load(f'src/data/aligned/{slug(name)}.json')['verses']
    new = {}
    for k, refs in old.items():
        new[k] = []
        for r in refs:
            if len(r) > 7 and r[7] == 'quran':
                new[k].append(r)
                continue
            book, c, a, zc, z, why = r[:6]
            assert zc == c, (k, r)
            passage = f'{book} {c}:{a}' + (f'-{z}' if z > a else '')
            id = f'{k}>{passage}'
            assert id not in ids, id
            ids.add(id)
            new[k].append([*r[:7], 'bible', id])
            v = int(k.split(':')[1])
            shown = passage.replace('-', '–')
            cited = why.startswith('Cited')
            note = f'{shown} is cited at this verse in Maulana Muhammad Ali’s commentary, 1917' if cited else f'Parallel to {shown}, chosen for this site'
            text = short(''.join(w + (' ' if sp else '') for w, sp, *_ in en[k]['en']), 200)
            for x in range(a, z + 1):
                # Passages that begin at this verse come first, then those that began earlier.
                back[book][f'{c}:{x}'].append(((x > a, not cited, s, v, a), [name, s, v, s, v, note, text, 'quran', id] + [1] * (x > a)))
    if new != old: dump(new, path)

for b in load('public/bible-index.json'):
    book = b['book']
    path = f'public/xref/{slug(book)}.json'
    verses = load(f'src/data/aligned/{slug(book)}.json')['verses']
    old = load(path)
    new = {k: [r for r in refs if len(r) < 8] for k, refs in old.items()}
    new = {k: refs for k, refs in new.items() if refs}
    for k, links in back.pop(book, {}).items():
        assert k in verses, (book, k)
        links.sort(key=lambda x: x[0])
        new.setdefault(k, []).extend(r for _, r in links)
        entries += len(links)
    if new != old: dump(new, path)
assert not back, list(back)
print(len(ids), 'relationships between The Quran and The Bible,', entries, 'links back from Bible verses')
