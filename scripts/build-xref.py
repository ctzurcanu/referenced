"""
Cross-references from OpenBible.info (CC BY, https://www.openbible.info/labs/cross-references/): the most voted ones of each verse.

Usage: python3 scripts/build-xref.py <cross_references.txt> public/bible-index.json src/data/references/openbible.json [max-per-verse] [min-votes]
Afterwards run scripts/build-references.py (the other sources) and scripts/build-backlinks.py (makes public/xref and public/xref-back).
Output: {book: {"C:V": [[target book, chapter, verse, end chapter, end verse, votes]]}}
"""
import json, re, sys
from collections import defaultdict

src, index, out = sys.argv[1:4]
top = int(sys.argv[4]) if len(sys.argv) > 4 else 3
min_votes = int(sys.argv[5]) if len(sys.argv) > 5 else 5
books = [b['book'] for b in json.load(open(index))]
OSIS = ['Gen', 'Exod', 'Lev', 'Num', 'Deut', 'Josh', 'Judg', 'Ruth', '1Sam', '2Sam', '1Kgs', '2Kgs', '1Chr', '2Chr', 'Ezra', 'Neh',
        'Esth', 'Job', 'Ps', 'Prov', 'Eccl', 'Song', 'Isa', 'Jer', 'Lam', 'Ezek', 'Dan', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic',
        'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal', 'Matt', 'Mark', 'Luke', 'John', 'Acts', 'Rom', '1Cor', '2Cor', 'Gal', 'Eph', 'Phil',
        'Col', '1Thess', '2Thess', '1Tim', '2Tim', 'Titus', 'Phlm', 'Heb', 'Jas', '1Pet', '2Pet', '1John', '2John', '3John', 'Jude', 'Rev']
name = dict(zip(OSIS, books))


def ref(r):
    b, c, v = r.split('.')
    return name[b], int(c), int(v)


by = defaultdict(list)
for line in open(src, encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if len(f) < 3 or not re.match(r'^-?\d+$', f[2]) or int(f[2]) < min_votes:
        continue
    by[ref(f[0])].append((int(f[2]), f[1]))
out_books = defaultdict(dict)
for (b, c, v), lst in by.items():
    row = []
    for votes, to in sorted(lst, key=lambda x: -x[0])[:top]:
        a, z = (to.split('-') + [to])[:2]
        tb, tc, tv = ref(a)
        zb, zc, zv = ref(z)
        if zb != tb:
            zc, zv = tc, tv
        row.append([tb, tc, tv, zc, zv, votes])
    out_books[b][f'{c}:{v}'] = row
with open(out, 'w', encoding='utf-8') as f:
    json.dump({b: out_books[b] for b in books}, f, ensure_ascii=False, separators=(',', ':'))
print('ok', len(out_books), sum(len(d) for d in out_books.values()), 'verses')
