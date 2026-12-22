"""
Two scholarly collections of parallels, written to src/data/references/ in the form of scripts/build-references.py:
  corpus-coranicum.json   The Quran > The Bible: the passages of The Bible that Corpus Coranicum sets beside passages of The Quran
  ubs.json                inside The Bible: the Paratext parallel passages of the United Bible Societies
     "links": [[from, to, type, note]]; "confirms": the same, but only to be added as a source to a link that exists already
Afterwards run scripts/build-parallel-words.py and scripts/build-backlinks.py.

Usage: python3 -I scripts/build-parallels.py <folder with the downloads below> (credits and licences: src/data/reference-sources.json)
  corpus-coranicum-intertexts.json   a list of the "data" of https://corpuscoranicum.org/api/data/intertexts/<id>, for every id listed at .../api/data/intertexts   CC BY 4.0
     (the TEI edition on GitHub has the same records, but not the verses of The Quran they belong to)
  ubs-parallels.xml                  "parallel passages" of https://github.com/ubsicap/ubs-open-license   CC BY-SA 4.0
Only references, record numbers and authors are taken: the translations inside the records have owners of their own.
"""
import json, os, re, sys
import xml.etree.ElementTree as ET
from collections import Counter

src = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda p: json.load(open(os.path.join(root, p), encoding='utf-8'))
sizes = {b['book']: b['chapters'] for b in load('public/bible-index.json')}
names = list(sizes)
new = set(names[39:])
surahs = {s['n']: s for s in load('public/quran-index.json')}
CODES = 'GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split()
code = dict(zip(CODES, names))
GERMAN = {'1 Chronik': '1CH', '1 Könige': '1KI', '2 Könige': '2KI', 'Deuteronomium': 'DEU', 'Ezechiel': 'EZK', 'Hebräische Bibel, Ezechiel': 'EZK', 'Hiob': 'JOB', 'Jeremia': 'JER', 'Jesaja': 'ISA', 'Jona': 'JON', 'Kohelet': 'ECC', 'Numeri': 'NUM', 'Psalm': 'PSA', 'Richter': 'JDG', 'Sacharja': 'ZEC', 'Sprüche': 'PRO', 'Zefanja': 'ZEP',
    '1. Brief an Timotheus': '1TI', '1. Brief an die Korinther': '1CO', '2. Brief an die Korinther': '2CO', '1. Brief an die Thessaloniker': '1TH', '1. Petrusbrief': '1PE', '2. Petrusbrief': '2PE', 'Apostelgeschichte': 'ACT', 'Brief an die Galater': 'GAL', 'Brief an die Kolosser': 'COL', 'Brief an die Philipper': 'PHP', 'Philipper': 'PHP', 'Brief an die Römer': 'ROM', 'Hebräerbrief': 'HEB', 'Jakobusbrief': 'JAS',
    'Johannes': 'JHN', 'Lukas': 'LUK', 'Markus': 'MRK', 'Matthäus': 'MAT', 'Offenbarung des Johannes': 'REV'}

# Both number the verses of the Hebrew Bible as it is printed; this site numbers them as in English.
other = {}
for book, rules in load('src/data/verse-numbering.json')['hebrew'].items():
    for rule in rules:
        c, a, z, hc, hv = re.fullmatch(r'(\d+):(\d+)(?:-(\d+))?=(\d+):(\d+)', rule).groups()
        for i in range(int(z or a) - int(a) + 1): other.setdefault((book, int(hc), int(hv) + i), (int(c), int(a) + i))
def passage(book, c, v, zc, zv):
    (c, v), (zc, zv) = other.get((book, c, v), (c, v)), other.get((book, zc, zv), (zc, zv))
    for x, y in ((c, v), (zc, zv)): assert 1 <= x <= len(sizes[book]) and 1 <= y <= sizes[book][x - 1], (book, x, y)
    assert (c, v) <= (zc, zv), (book, c, v, zc, zv)
    return book, c, v, zc, zv
def show(p):
    b, c, v, zc, zv = p
    return f'{b} {c}:{v}' + ('' if (zc, zv) == (c, v) else f'-{zv}' if zc == c else f'-{zc}:{zv}')
def write(name, obj, *report):
    with open(os.path.join(root, f'src/data/references/{name}.json'), 'w', encoding='utf-8') as f:
        f.write('{' + ',\n'.join(f'"{k}": [\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]' for k, rows in obj.items()) + '}\n')
    print(name, {k: len(rows) for k, rows in obj.items()}, *report)

# ---- Corpus Coranicum ----
MOTIF = 10  # a record set beside more passages of The Quran than this is about a motif ("God is great"), not about those verses
found, motifs = {}, 0
for r in sorted(json.load(open(os.path.join(src, 'corpus-coranicum-intertexts.json'), encoding='utf-8')), key=lambda r: r['id']):
    if (r['supercategory'] or r['category']) not in ('Hebräische Bibel', 'Neues Testament'): continue
    if len(r['passages']) > MOTIF: motifs += 1; continue
    title = re.sub(r'\(.*', '', r['title'].replace('1,18-25', '1:18-25').replace(' - 8:38', '-8:32')).replace(': ', ':').strip()
    book, there = None, []
    for part in re.split(r'[,;]\s*(?=\d+:)', title):  # "Exodus 3:7-10, 4:18-23"
        name, c, v, zc, zv = re.fullmatch(r'(?:(.*?)\s*)(\d+)(?::(\d+)(?:\s*[-–]\s*(?:(\d+):)?(\d+))?)?', part).groups()
        if name: book = code[GERMAN[name]] if name in GERMAN else name
        c = int(c)
        there.append(passage(book, c, int(v), int(zc or c), int(zv or v)) if v else (book, c, 1, c, sizes[book][c - 1]))
    for p in r['passages']:
        (s, a), (s2, z) = (p['start']['sura'], p['start']['verse']), (p['end']['sura'], p['end']['verse'])
        assert s == s2 and 1 <= a <= z <= surahs[s]['chapters'][0], (r['id'], p)
        for t in there: found.setdefault((show((surahs[s]['book'], s, a, s, z)), show(t)), []).append(r['id'])
write('corpus-coranicum', {'links': [[a, b, 'quran-bible', 'Corpus Coranicum, text ' + ' and '.join(map(str, ids))] for (a, b), ids in found.items()]}, 'records about a motif, left out:', motifs)

# ---- United Bible Societies ----
GROUP = 5  # larger groups are mostly set phrases ("The word of the LORD came to me"): their pairs only confirm links that others give
pairs = {}
for group in ET.parse(os.path.join(src, 'ubs-parallels.xml')).getroot():
    items = []
    for v in group:
        b, c, a, z = re.match(r'(\w+) (\d+):(\d+)(?:-(\d+))?', v.text).groups()  # "5:1-3,7": the verses after the comma are left out
        marks = next(iter(v.attrib.values()))
        items.append((passage(code[b], int(c), int(a), int(c), int(z or a)), sum(m in '258' for m in marks) / len(marks)))
    for i, x in enumerate(items):
        for y in items[i + 1:]:
            if x[0] == y[0]: continue
            quote = (x[0][0] in new) != (y[0][0] in new)
            # The New Testament quotes; the collection does not tell quotations from allusions.
            p, q = sorted((x, y), key=lambda r: ((r[0][0] not in new) if quote else names.index(r[0][0]), r[0][1:]))
            # The marks tell which words have a match in the group; only in a group of two is that the other passage. For the New Testament: scripts/build-parallel-words.py
            note = f'{round(100 * min(p[1], q[1]))}% of the words match in Hebrew' if len(items) == 2 and not quote and p[0][0] not in new else ''
            key = show(p[0]), show(q[0])
            if key not in pairs or len(items) < pairs[key][0]: pairs[key] = (len(items), 'alludes' if quote else 'parallel', note)
rows = lambda small: [[a, b, kind, note] for (a, b), (n, kind, note) in pairs.items() if (n <= GROUP) == small]
write('ubs', {'links': rows(True), 'confirms': rows(False)}, dict(Counter(r[2] for r in rows(True))))
