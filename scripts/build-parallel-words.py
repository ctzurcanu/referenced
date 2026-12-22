"""
The words that two parallel passages of the New Testament share, from the marks of the UBS Parallel Passages Database:
  src/data/references/ubs-words.json   {"<from>><to>": [[[c, v, word, c, v, word, how], ...], [[side, c, v, word], ...]]}
     Pairs of words: chapter, verse and place among the Greek words of src/data/aligned, at both ends; how: 2 = the same form, 1 = another form of the word.
     Then the words marked as a partial match whose counterpart cannot be told (a synonym, say); only for groups of two passages.
Afterwards run scripts/build-backlinks.py.

The database has one digit for each word of the UBS Greek New Testament (5th ed.), not the words themselves, and this site has the SBLGNT. So:
  1. the digits are laid on the words of NA28, which has the same text, as listed by STEPBible (TAGNT). They fit exactly for most passages; in
     others the digits go on through the heading of the next section, or an edition differs by a word: there they are aligned (see lay)
  2. the words of NA28 are matched with those of the site, a whole book at a time, since the site keeps some words at the verse beside
  3. the marks say only that a word has a match, so its counterpart is looked for among the marked words of the other passage

Usage: python3 -I scripts/build-parallel-words.py <folder with ubs-parallels.xml, tagnt-mat-jhn.txt and tagnt-act-rev.txt>
  tagnt-*.txt   "TAGNT ..." in "Translators Amalgamated OT+NT" of https://github.com/STEPBible/STEPBible-Data   CC BY 4.0 (used for the word order and dictionary forms only)
"""
import json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from difflib import SequenceMatcher

src = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda p: json.load(open(os.path.join(root, p), encoding='utf-8'))
new = [b['book'] for b in load('public/bible-index.json')][39:]
code = dict(zip('MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split(), new))
bare = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) == 'Ll').replace('ς', 'σ')
def form(s):
    """Written the same but for accents, a movable ν and the last letter before a vowel."""
    s = bare(s)
    s = {'ουκ': 'ου', 'ουχ': 'ου', 'αλλ': 'αλλα', 'δ': 'δε', 'εξ': 'εκ', 'απ': 'απο', 'αφ': 'απο', 'επ': 'επι', 'εφ': 'επι', 'κατ': 'κατα', 'καθ': 'κατα', 'μετ': 'μετα', 'μεθ': 'μετα', 'παρ': 'παρα', 'υπ': 'υπο', 'υφ': 'υπο', 'δι': 'δια', 'ουδ': 'ουδε', 'ουτω': 'ουτωσ'}.get(s, s)
    return s[:-1] if len(s) > 3 and s[-2:] in ('εν', 'ιν') else s

# ---- 1. The words of NA28, by verse: (form, dictionary number) ----
na = defaultdict(list)
for f in ('mat-jhn', 'act-rev'):
    for line in open(os.path.join(src, f'tagnt-{f}.txt'), encoding='utf-8'):
        m = re.match(r'(\w{3})\.(\d+)\.(\d+)\S*?#\d+=\S+\t', line)
        if not m: continue
        row = line.split('\t')
        if 'NA28' in row[5]: na[code[m[1].upper()], int(m[2]), int(m[3])].append((form(row[1].split(' (')[0]), re.match(r'G\d+', row[3])[0]))

# ---- 2. Each word of NA28 -> its place in the site's Greek ----
place, unplaced = {}, 0
for book in new:
    verses = load(f'src/data/aligned/{book.lower().replace(" ", "-")}.json')['verses']
    here = [(c, v, i, form(w[0])) for c, v, k in sorted((*map(int, k.split(':')), k) for k in verses) for i, w in enumerate(verses[k]['src'])]
    there = [(at, i, w[0]) for at in sorted(k for k in na if k[0] == book) for i, w in enumerate(na[at])]
    for tag, a, z, x, y in SequenceMatcher(None, [w[3] for w in here], [w[2] for w in there], autojunk=False).get_opcodes():
        for q in range(x, y):
            p = q - x + a
            # Between equal words, as many others: the same ones if they are spelled much alike.
            if tag == 'equal' or tag == 'replace' and z - a == y - x and SequenceMatcher(None, here[p][3], there[q][2]).ratio() > .6: place[there[q][:2]] = here[p][:3]
            else: unplaced += 1

def lay(digits, words, others):
    """The digits on the words: as they are when there are as many, else aligned so that marks fall on words that the other passages do have."""
    if len(digits) == len(words): return [int(d) % 3 for d in digits]
    has = [2 if w[0] in others[0] else 1 if w[1] in others[1] else 0 for w in words]
    n, m = len(digits), len(words)
    INF = 10 ** 9
    # best[i][j][k]: the first i digits on the first j words; k: 0 = the last digit is on the last word, 1 = in a run of digits without words, 2 = of words without digits
    best = [[[INF] * 3 for _ in range(m + 1)] for _ in range(n + 1)]
    came = [[[0] * 3 for _ in range(m + 1)] for _ in range(n + 1)]
    best[0][0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            for k, (pi, pj) in enumerate(((1, 1), (1, 0), (0, 1))):
                if i < pi or j < pj: continue
                if k == 0: d = int(digits[i - 1]) % 3; cost = [abs(d - has[j - 1])] * 3 if d else [.4 * has[j - 1]] * 3  # a word may be found elsewhere in the passage without being a match
                else: cost = [2 if prev != k else .1 for prev in range(3)]
                step = min((best[i - pi][j - pj][prev] + cost[prev], prev) for prev in range(3))
                if step[0] < best[i][j][k]: best[i][j][k], came[i][j][k] = step
    marks, i, j = [None] * m, n, m
    k = min(range(3), key=lambda k: best[n][m][k])
    while i or j:
        prev = came[i][j][k]
        if k == 0: marks[j - 1] = int(digits[i - 1]) % 3
        i, j, k = i - (k != 2), j - (k != 1), prev
    full = [h for d, h in zip(marks, has) if d == 2]
    return marks if len(full) > 1 and sum(h == 2 for h in full) >= .9 * len(full) else None  # else the digits belong to some other text

def counterparts(x, y):
    """Marked words of x and y that are the same word: first those in the same order, then the rest, nearest first."""
    how = lambda p, q: 0 if not (p[1] and q[1]) else 2 if p[0][0] == q[0][0] else 1 if p[0][1] == q[0][1] else 0
    n, m = len(x), len(y)
    best = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            h = how(x[i], y[j])
            best[i][j] = max(best[i + 1][j], best[i][j + 1], best[i + 1][j + 1] + (h and h + .5))
    out, i, j = [], 0, 0
    while i < n and j < m:
        h = how(x[i], y[j])
        if h and best[i][j] == best[i + 1][j + 1] + h + .5: out.append((i, j, h)); i += 1; j += 1
        elif best[i][j] == best[i + 1][j]: i += 1
        else: j += 1
    left, right = {i for i, _, _ in out}, {j for _, j, _ in out}
    for _, _, i, j in sorted((-how(x[i], y[j]), abs(i / n - j / m), i, j) for i in range(n) if i not in left for j in range(m) if j not in right and how(x[i], y[j])):
        if i not in left and j not in right: left.add(i); right.add(j); out.append((i, j, how(x[i], y[j])))
    return sorted(out)

stats, out, refused = Counter(), {}, []
show = lambda b, c, a, z: f'{b} {c}:{a}' + (f'-{z}' if z != a else '')
for group in ET.parse(os.path.join(src, 'ubs-parallels.xml')).getroot():
    items = []
    for v in group:
        if 'GRK' not in v.attrib: continue
        b, c, rest = re.match(r'(\w+) (\d+):(.*)', v.text).groups()
        spans = [(int(a), int(z or a)) for a, z in re.findall(r'(\d+)(?:-(\d+))?', rest)]
        at = [(k, i) for a, z in spans for n in range(a, z + 1) for k in [(code[b], int(c), n)] for i in range(len(na.get(k, ())))]
        items.append((show(code[b], c, *spans[0]), at, [na[k][i] for k, i in at], v.get('GRK')))
    laid = []
    for name, at, words, digits in items:
        others = [{w[n] for item in items if item[0] != name for w in item[2]} for n in (0, 1)]
        marks = lay(digits, words, others) if words else None
        stats['no text' if not words else 'fits' if len(words) == len(digits) else 'aligned' if marks else 'refused'] += 1
        if words and not marks: refused.append(name)
        laid.append((name, at, marks and list(zip(words, marks))))
    for i, x in enumerate(laid):
        for y in laid[i + 1:]:
            if x[0] == y[0] or not x[2] or not y[2]: continue
            p, q = sorted((x, y), key=lambda r: (new.index(r[0].rsplit(' ', 1)[0]), r[1][0]))
            pairs = counterparts(p[2], q[2])
            alone = []
            if len(group) == 2:
                for side, r in enumerate((p, q)):
                    found = {t[side] for t in pairs}
                    alone += [[side, *place[r[1][n]]] for n, (_, d) in enumerate(r[2]) if d and n not in found and r[1][n] in place]
            key = f'{p[0]}>{q[0]}'
            row = [[[*place[p[1][i]], *place[q[1][j]], h] for i, j, h in pairs if p[1][i] in place and q[1][j] in place], alone]
            if key not in out or len(row[0]) > len(out[key][0]): out[key] = row
with open(os.path.join(root, 'src/data/references/ubs-words.json'), 'w', encoding='utf-8') as f:
    f.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(r, separators=(",", ":"))}' for k, r in out.items()) + '\n}\n')
print(len(out), 'pairs of passages; how the marks fit:', dict(stats), refused)
print('words of NA28 without a place in the text of the site:', unplaced, 'of', sum(map(len, na.values())))
print('pairs of words:', sum(len(r[0]) for r in out.values()), 'words without a known counterpart:', sum(len(r[1]) for r in out.values()))
