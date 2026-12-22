"""
Reads the open reference collections and writes each one, in one common form, to src/data/references/<source>.json:
  {"links": [[from, to, type, note]]}     from and to: "Matthew 12:18-21"; note: what the source itself says, when that adds something
The type is what the source states (or, for wording, what can be measured), never a guess: a link without such a basis is a plain "cross-reference".
Afterwards run scripts/build-backlinks.py: it merges links that several sources share and writes public/xref and public/xref-back.

Usage: python3 -I scripts/build-references.py <folder with the downloads below> (credits and licences: src/data/reference-sources.json)
  bsb/*.usfm    https://bereanbible.com/bsb_usfm.zip                              public domain
  web/*.usfm    https://ebible.org/Scriptures/engwebp_usfm.zip                    public domain
  plant/        https://github.com/spookylukey/bible-quotation-database          public domain; the list used is CC BY 4.0
  eus2/         https://github.com/adamb924/eusebian-canons                      public domain
  tsk/          https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/TSK.zip public domain
  etcbc.csv     shebanq/2021/crossrefNotes.csv of https://github.com/ETCBC/parallels   MIT
  mut/          https://github.com/Waqar144/Quran_Mutashabihat_Data              CC0
src/data/references/openbible.json comes from scripts/build-xref.py; here its links that the Treasury of Scripture Knowledge has too get a mark.
"""
import csv, glob, json, os, re, struct, sys, zlib
from collections import Counter, defaultdict

src = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda p: json.load(open(os.path.join(root, p), encoding='utf-8'))
books = load('public/bible-index.json')
sizes = {b['book']: b['chapters'] for b in books}
names = list(sizes)
new = set(names[39:])
CODES = 'GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split()
code = dict(zip(CODES, names))
TSK = 'Ge Ex Le Nu De Jos Jud Ru 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Ne Es Job Ps Pr Ec So Isa Jer La Eze Da Ho Joe Am Ob Jon Mic Na Hab Zep Hag Zec Mal Mt Mr Lu Joh Ac Ro 1Co 2Co Ga Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jo 2Jo 3Jo Jude Re'.split()
tsk_book = dict(zip(TSK, names))
LATIN = 'Genesis Exodus Leviticus Numeri Deuteronomium Josua Judices Ruth Samuel_I Samuel_II Reges_I Reges_II Chronica_I Chronica_II Esra Nehemia Esther Iob Psalmi Proverbia Ecclesiastes Canticum Jesaia Jeremia Threni Ezechiel Daniel Hosea Joel Amos Obadia Jona Micha Nahum Habakuk Zephania Haggai Sacharia Maleachi'.split()
latin = dict(zip(LATIN, names))
psalm = names[18]

dropped = Counter()
def ref(book, c, v, zc=None, zv=None):
    """A checked passage, or None when this Bible has no such verse."""
    book = psalm if book in ('Psalm', 'Psalms') else {'Song of Solomon': names[21]}.get(book, book)
    zc, zv = zc or c, zv or v
    ok = lambda c, v: 1 <= c <= len(sizes[book]) and 1 <= v <= sizes[book][c - 1]
    if book not in sizes or not ok(c, v) or not ok(zc, zv) or (zc, zv) < (c, v):
        return None
    return book, c, v, zc, zv
def show(r):
    b, c, v, zc, zv = r
    return f'{b} {c}:{v}' + ('' if (zc, zv) == (c, v) else f'-{zv}' if zc == c else f'-{zc}:{zv}')
def parse(text):
    """"Genesis 18:10,14" -> its passages."""
    m = re.fullmatch(r'\s*(.+?) (\d.*?)\s*', text)
    out = []
    for part in m[2].split(','):
        n = re.fullmatch(r'\s*(?:(\d+):)?(\d+)(?:[-–](?:(\d+):)?(\d+))?\s*', part)
        c = int(n[1]) if n[1] else out[-1][1] if out else 1  # "Jude 17-23": a book of one chapter
        out.append((m[1], c, int(n[2]), int(n[3] or c), int(n[4] or n[2])))
    return out
links = defaultdict(dict)  # source -> (from, to, type) -> note
def add(source, a, b, kind, note=''):
    a, b = ref(*a), ref(*b)
    if not a or not b or a == b:
        dropped[source] += 1
        return
    if kind in ('quotes', 'alludes') and not (a[0] in new and b[0] not in new):
        kind = 'cross-reference'
    links[source].setdefault((a, b, kind), note)

# ---- Berean Standard Bible: the passages under its headings, and what its footnotes say ----
REF = re.compile(r'\\ref [^|]*?\|(\w{3}) ([^\\]*?)\\ref\*')
def marked(text):
    return [p for m in REF.finditer(text) for p in parse(f'{code[m[1]]} {m[2]}')] 
for path in glob.glob(os.path.join(src, 'bsb', '*.usfm')):
    text = open(path, encoding='utf-8-sig').read()
    book = code[re.search(r'\\id (\w{3})', text)[1]]
    c = v = 0
    heads = []  # (first verse of the section, passages)
    starts = []
    waiting = None
    for m in re.finditer(r'\\c (\d+)|\\v (\d+)|\\s\d? |\\r (.*)|\\f \+ (.*?)\\f\*', text):
        if m[1]: c, v = int(m[1]), 0
        elif m[2]:
            v = int(m[2])
            if waiting is not None:
                starts.append((c, v)); heads.append(waiting); waiting = None
        elif m[0].startswith('\\s'): waiting = []
        elif m[3] is not None:
            waiting = (waiting or []) + marked(m[3])
        else:
            note = re.sub(r'^\\fr \S+ ', '', m[4])
            here = (book, c, max(v, 1))
            # "X is a variant of Y; see <passage>", "also called"
            plain = re.sub(r'\s+', ' ', re.sub(r'\\\+?\w+\*?', '', REF.sub('@', note))).strip()
            for part in re.split(r'(?<=\\ref\*)[.;]\s*|;\s+(?=(?:\\\w+ )?(?:see|cited|Cited|See))', note):
                there = marked(part)
                if not there: continue
                says = re.sub(r'\s+', ' ', re.sub(r'\\\+?\w+\*?', '', REF.sub('@', part))).strip()
                if re.search(r'\bcited in\b', says, re.I):
                    for t in there: add('bsb', t, here, 'quotes')
                elif re.match(r'^@(?:(?:,| and|, and) @)*\s*(?:\(see also (?:LXX|DSS)[^)]*\))?$', says) and not re.search(r'\bsee\b(?! also (?:LXX|DSS))', plain.split('@')[0], re.I) and book in new and all(t[0] not in new for t in there):
                    for t in there: add('bsb', here, t, 'alludes')
                elif (n := re.search(r'(\S[^;.@]*? (?:is a variant(?: spelling)? of|is another name for|was also called|is also called|also called|, a variant of) [^;.,@()]*)', plain)) and len(n[1]) < 90:
                    for t in there: add('bsb', here, t, 'same-name', n[1].strip(' .,;“”'))
                else:
                    for t in there: add('bsb', here, t, 'cross-reference')
    for i, (s, there) in enumerate(zip(starts, heads)):
        if not there: continue
        if i + 1 < len(starts):
            nc, nv = starts[i + 1]
            e = (nc, nv - 1) if nv > 1 else (nc - 1, sizes[book][nc - 2])
        else: e = (len(sizes[book]), sizes[book][-1])
        for t in there: add('bsb', (book, *s, *e), t, 'parallel')

# ---- World English Bible: the sources named at its quotations ----
for path in glob.glob(os.path.join(src, 'web', '*.usfm')):
    for m in re.finditer(r'\\id (\w{3})|\\c (\d+)|\\v (\d+)|\\x .*?\\xt (.*?)\\x\*', open(path, encoding='utf-8-sig').read()):
        if m[1]: book = code.get(m[1])
        elif m[2]: c, v = int(m[2]), 1
        elif m[3]: v = int(m[3])
        elif book:
            last = None
            for part in m[4].split(';'):
                see = 'See ' in part
                part = part.replace('See ', '').replace('LXX', '').replace('—', '-').strip().rstrip('.')
                if not re.match(r'(\d )?[A-Z]', part): part = f'{last} {part}'
                last = re.match(r'(.+?) \d+:', part)[1]
                for t in parse(part): add('web', (book, c, v), t, 'cross-reference' if see else 'alludes')

# ---- Joel Kalvesmaki's table of quotations ("all obvious quotes"), as collected by Luke Plant ----
# The other list in that collection (bible-researcher.com) is left out: it mixes in likenesses, and its own licence could not be confirmed.
for row in csv.DictReader(open(os.path.join(src, 'plant', 'quotations_range.csv'), encoding='utf-8')):
    if row['source'] == 'kalvesmaki.com':
        for a in parse(row['scripture_reference']):
            for b in parse(row['quoted_from']): add('kalvesmaki', a, b, 'quotes')

# ---- Eusebius: sections of the four Gospels that tell or say the same ----
GOSPEL = {'Mt': 'MAT', 'Mk': 'MRK', 'Lk': 'LUK', 'Jn': 'JHN'}
section = {}
for g in GOSPEL.values():
    for line in open(os.path.join(src, 'eus2/data', f'{g}-sections-aligned.txt'), encoding='utf-8'):
        f = line.rstrip('\n').split('\t')
        if len(f) < 5: continue
        a, b = (list(map(int, x.split(' ')[1].split(':'))) for x in f[3:5])
        section[g, f[0]] = (code[g], *a, *b)
ROMAN = 'I II III IV V VI VII VIII IX'.split()
for n in range(1, 10):
    rows = [l.split() for l in open(os.path.join(src, 'eus2/data', f'canon-{n}.txt'), encoding='utf-8') if l.strip()]
    for row in rows[1:]:
        cells = [(GOSPEL[g], x) for g, x in zip(rows[0], row)]
        for i, a in enumerate(cells):
            for b in cells[i + 1:]:
                if a not in section or b not in section: dropped['eusebius'] += 1; continue
                add('eusebius', section[a], section[b], 'parallel', f'Canon {ROMAN[n - 1]}')

# ---- ETCBC: verses of the Hebrew Bible with similar wording, measured ----
other = {}  # (book, Hebrew chapter, verse) -> English one
for book, rules in load('src/data/verse-numbering.json')['hebrew'].items():
    for rule in rules:
        m = re.fullmatch(r'(\d+):(\d+)(?:-(\d+))?=(\d+):(\d+)', rule)
        c, a, z, hc, hv = int(m[1]), int(m[2]), int(m[3] or m[2]), int(m[4]), int(m[5])
        for i in range(z - a + 1): other.setdefault((book, hc, hv + i), (c, a + i))
def english(name, c, v):
    book = latin[name]
    return (book, *other.get((book, c, v), (c, v)))
similar = defaultdict(dict)
for f in csv.reader(open(os.path.join(src, 'etcbc.csv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
    if f[0] == 'version': continue
    a = english(f[1], int(f[2]), int(f[3]))
    for pc, to in re.findall(r'~(\d+)%\]\(([^)]+)\)', f[9]):
        name, _, cv = to.rpartition(' ')
        b = english(name.replace(' ', '_'), *map(int, cv.split(':')))
        if b != a: similar[a][b] = similar[b][a] = max(int(pc), similar[a].get(b, 0))
WORDING, FORMULA, KEEP = 80, 10, 3
for a, to in similar.items():
    # A sentence repeated in more than ten verses ("The LORD spoke to Moses") is a formula, not a relation between two verses.
    if len(to) > FORMULA: continue
    best = sorted(to.items(), key=lambda x: (-x[1], names.index(x[0][0]), x[0][1:]))
    for b, pc in best[:KEEP]:
        if pc >= WORDING and len(similar[b]) <= FORMULA:
            x, y = sorted((a, b), key=lambda r: (names.index(r[0]), r[1:]))
            add('etcbc', x, y, 'wording', f'{pc}% alike in Hebrew')

# ---- Treasury of Scripture Knowledge: marks the links it shares with OpenBible.info, and serves the verses that have none ----
def entries(testament):
    p = os.path.join(src, 'tsk/modules/comments/zcom/tsk', testament)
    s, v, z = (open(f'{p}.{x}', 'rb').read() for x in ('bzs', 'bzv', 'bzz'))
    blocks = [zlib.decompress(z[o:o + n]) for o, n, _ in struct.iter_unpack('<III', s)]
    return [blocks[b][o:o + n].decode('latin1') if n else '' for b, o, n in struct.iter_unpack('<IIH', v)]
treasury = {}  # verse -> [(keyword, passage)]
for testament, part in (('ot', names[:39]), ('nt', names[39:])):
    e = iter(entries(testament)); next(e); next(e)  # module and testament
    i = 0
    for book in part:
        next(e)
        for c, n in enumerate(sizes[book], 1):
            next(e)
            for v in range(1, n + 1):
                word, out, last = '', [], None
                for m in re.finditer(r'<scripRef>(.*?)</scripRef>|<scripRef [^>]*>.*?</scripRef>[^<]*|([^<>]+)(?=<|$)', next(e), re.S):
                    if m[2] is not None and m[2].strip(): word, last = m[2].strip().rstrip('.:'), None
                    if m[1] is None: continue
                    for part2 in m[1].split(';'):
                        n2 = re.fullmatch(r'\s*((?:\d)?[A-Z][a-z]+)?\s*(\d+:[\d,:\- ]*\d)\s*', part2)
                        if not n2 or (n2[1] and n2[1] not in tsk_book): continue
                        last = tsk_book[n2[1]] if n2[1] else last or book
                        try: found = parse(f'{last} {n2[2]}')
                        except (TypeError, IndexError): continue
                        out += [(word, r) for r in (ref(*x) for x in found) if r and r[:3] != (book, c, v)]
                treasury[book, c, v] = out
    assert next(e, None) is None, 'the verse numbering of the module does not fit'
openbible = load('src/data/references/openbible.json')
shared = total = 0
for book, verses in openbible.items():
    for k, refs in verses.items():
        has = treasury[(book, *map(int, k.split(':')))]
        for r in refs:
            total += 1
            both = any(t[0] == r[0] and t[1:3] <= tuple(r[1:3]) <= t[3:] for _, t in has)
            r[6:] = [1] if both else []
            shared += both
for at, has in treasury.items():
    if openbible.get(at[0], {}).get(f'{at[1]}:{at[2]}'): continue
    seen = set()
    for word, r in has:  # the first passage under each of the verse's first three keywords
        if word in seen or len(seen) == 3: continue
        seen.add(word)
        word = re.split(r'\.\s*(?:or|Heb|Gr|Chal|etc)\b|\s{2,}', word)[0].strip(' .,;:')
        add('tsk', at, r, 'cross-reference', f'at “{word}”' if 0 < len(word) <= 60 else '')

# ---- Verses of The Quran that readers who know it by heart confuse, for their like wording ----
surahs = load('public/quran-index.json')
numbered = [(s['n'], v) for s in surahs for v in range(1, s['chapters'][0] + 1)]  # the file counts the verses of the whole book from 0
def ayahs(x):
    x = x['ayah'] if isinstance(x['ayah'], list) else [x['ayah']]
    a, z = numbered[x[0]], numbered[x[-1]]
    assert a[0] == z[0] and a <= z, x
    return a, z
mut = {}
for part in json.load(open(os.path.join(src, 'mut/mutashabiha_data.json'), encoding='utf-8')).values():
    for entry in part:
        for b in entry['muts']:
            x, y = sorted((ayahs(entry['src']), ayahs(b)))
            if x != y: mut[x, y] = 1
def show_q(r):
    (s, v), (_, z) = r
    assert 1 <= v <= z <= surahs[s - 1]['chapters'][0], r
    return f"{surahs[s - 1]['book']} {s}:{v}" + (f'-{z}' if z > v else '')

out = {s: [[show(a), show(b), kind, note] for (a, b, kind), note in l.items()] for s, l in links.items()}
out['mutashabihat'] = [[show_q(a), show_q(b), 'wording', ''] for a, b in mut]
for s, rows in out.items():
    with open(os.path.join(root, f'src/data/references/{s}.json'), 'w', encoding='utf-8') as f:
        f.write('{"links": [\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
    print(s, len(rows), dict(Counter(r[2] for r in rows)), 'left out:', dropped[s])
json.dump(openbible, open(os.path.join(root, 'src/data/references/openbible.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('openbible', total, 'of them in the Treasury too:', shared)
