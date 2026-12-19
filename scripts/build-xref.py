"""
Cross-references from OpenBible.info (CC BY, https://www.openbible.info/labs/cross-references/), with BSB text.

Usage: python3 scripts/build-xref.py <cross_references.txt> public/bible-index.json src/data/aligned public/xref [max-per-verse] [min-votes]
Afterwards run scripts/build-quran.py again: it adds the links to The Quran to these files.
Output: <out>/<book-slug>.json = {"C:V": [[target book, chapter, verse, end chapter, end verse, votes, BSB text]]}
"""
import json, os, re, sys
from collections import defaultdict

src, index, aligned, out = sys.argv[1:5]
top = int(sys.argv[5]) if len(sys.argv) > 5 else 3
min_votes = int(sys.argv[6]) if len(sys.argv) > 6 else 5
books = [b['book'] for b in json.load(open(index))]
slug = lambda b: b.lower().replace(' ', '-')
OSIS = ['Gen', 'Exod', 'Lev', 'Num', 'Deut', 'Josh', 'Judg', 'Ruth', '1Sam', '2Sam', '1Kgs', '2Kgs', '1Chr', '2Chr', 'Ezra', 'Neh',
        'Esth', 'Job', 'Ps', 'Prov', 'Eccl', 'Song', 'Isa', 'Jer', 'Lam', 'Ezek', 'Dan', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic',
        'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal', 'Matt', 'Mark', 'Luke', 'John', 'Acts', 'Rom', '1Cor', '2Cor', 'Gal', 'Eph', 'Phil',
        'Col', '1Thess', '2Thess', '1Tim', '2Tim', 'Titus', 'Phlm', 'Heb', 'Jas', '1Pet', '2Pet', '1John', '2John', '3John', 'Jude', 'Rev']
name = dict(zip(OSIS, books))
text = {}
for b in books:
    for k, v in json.load(open(os.path.join(aligned, slug(b) + '.json'), encoding='utf-8'))['verses'].items():
        text[(b, k)] = ''.join(w + (' ' if s else '') for w, s, _ in v['en']).strip()


def ref(r):
    b, c, v = r.split('.')
    return name[b], int(c), int(v)


def passage(b, c, v, c2, v2, n=200):
    parts, (cc, vv) = [], (c, v)
    while (cc, vv) <= (c2, v2) and len(' '.join(parts)) < n:
        t = text.get((b, f'{cc}:{vv}'))
        if t is None:
            if cc == c2:
                break
            cc, vv = cc + 1, 1
            continue
        parts.append(t)
        vv += 1
    t = ' '.join(parts)
    return t if len(t) <= n else t[: n - 1].rsplit(' ', 1)[0] + '…'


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
        row.append([tb, tc, tv, zc, zv, votes, passage(tb, tc, tv, zc, zv)])
    out_books[b][f'{c}:{v}'] = row
os.makedirs(out, exist_ok=True)
for b, d in out_books.items():
    json.dump(d, open(os.path.join(out, slug(b) + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(out_books), sum(len(d) for d in out_books.values()), 'verses')
