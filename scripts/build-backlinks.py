"""
Makes the files behind the Cross-References column from the collections in src/data/references/, seen from both ends.
A link that several sources share is one relationship, with all of its sources; it has one id, by which it is counted once.

Usage: python3 scripts/build-backlinks.py (scripts/build-quran.py runs it at its end; run it after build-xref.py and build-references.py too)
  public/xref/<book>.json       every verse -> its references
     [book, chapter, verse, end chapter, end verse, sources, text, type, id, flags, note], without the empty ones at the end
     sources: keys of src/data/reference-sources.json; type: 0 = cross-reference, or an id of src/data/relations.json
     flags: 1 = the passage at this end began at an earlier verse, 2 = shown short, without its text, 4 = seen from the end it points to
     A general cross-reference has no id here: the page builds it, the same at both ends
  public/xref-back/<Bible book>.json   the general cross-references seen from the verses they point to:
     [book, chapter, verse, sources, + chapter, verse, end chapter, end verse of the passage when it is a range], most voted first.
     A verse that already lists the other one itself gets no second link
  public/xref-words/<New Testament book>.json   the words two passages share: id -> chapter:verse -> [[word, how, chapter, verse, word there], ...]
     word: its place among the Greek words of the verse; how: 2 = the same form, 1 = another form, 0 = a match whose word there is not known
"""
import json, os, re
from collections import Counter, defaultdict

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda p: json.load(open(os.path.join(root, p), encoding='utf-8'))
def dump(obj, p):
    json.dump(obj, open(os.path.join(root, p), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
slug = lambda b: b.lower().replace(' ', '-')

bible, quran = load('public/bible-index.json'), load('public/quran-index.json')
sizes = {b['book']: b['chapters'] for b in bible}
surah = {b['book']: b['n'] for b in quran}
order = {b['book']: i for i, b in enumerate(bible + quran)}
part = {b: 'quran' if b in surah else 'new' if order[b] >= 39 else 'hebrew' for b in order}
verses = {b: load(f'src/data/aligned/{slug(b)}.json')['verses'] for b in order}

def count(b, c):
    return quran[c - 1]['chapters'][0] if b in surah else sizes[b][c - 1]
def covered(p):
    b, c, v, zc, zv = p
    while (c, v) <= (zc, zv):
        yield b, c, v
        v += 1
        if v > count(b, c): c, v = c + 1, 1
def parse(t):
    b, c, v, x, y = re.fullmatch(r'(.+) (\d+):(\d+)(?:-(?:(\d+):)?(\d+))?', t).groups()
    return b, int(c), int(v), int(x or c), int(y or v)
def show(p):
    b, c, v, zc, zv = p
    return f'{b} {c}:{v}' + ('' if (zc, zv) == (c, v) else f'-{zv}' if zc == c else f'-{zc}:{zv}')
def passage(p, n):
    parts = []
    for b, c, v in covered(p):
        t = verses[b].get(f'{c}:{v}')
        if t: parts.append(''.join(w + (' ' if s else '') for w, s, *_ in t['en']).strip())
        if len(' '.join(parts)) >= n: break
    t = re.sub(r'\s+', ' ', ' '.join(parts))
    return t if len(t) <= n else t[: n - 1].rsplit(' ', 1)[0] + '…'

# A few verses have a number but no text in this Bible (Mark 15:28): nothing can link to them.
shown = lambda p: p[0] in surah or f'{p[1]}:{p[2]}' in verses[p[0]]

# ---- One list of relationships ----
class Link:
    def __init__(self, a, b, kind, source, note='', votes=0):
        self.a, self.b, self.kind, self.sources, self.notes, self.votes = a, b, kind, source, [note] if note else [], votes
    def join(self, source, note=''):
        self.sources += ''.join(s for s in source if s not in self.sources)
        # A general reference adds no note to a typed one, and "A is a variant of B" is not said again the other way round.
        if note and note not in self.notes and not (self.notes and ('variant' in note or 'called' in note)): self.notes.append(note)
inside = lambda p, q: p[0] == q[0] and q[1:3] <= p[1:3] and p[3:] <= q[3:]
nested = lambda p, q: inside(p, q) or inside(q, p)
wider = lambda p, q: p if inside(q, p) else q
length = lambda p: sum(1 for _ in covered(p))
def close(p, q):
    return nested(p, q) and 2 * min(length(p), length(q)) >= max(length(p), length(q))

shared = lambda p, q: min(length(p), length(q)) / max(length(p), length(q))

links, merged = [], set()
exact, near = {}, defaultdict(list)  # (a, b) -> link; verse of a, verse of b -> typed links that cover them
beside = defaultdict(list)  # surah, book of The Bible -> links between them
def register(l):
    exact[l.a, l.b] = l
    if l.kind in ('quotes', 'alludes', 'parallel'):
        for x in covered(l.a):
            if l not in near[x, l.b[0]]: near[x, l.b[0]].append(l)
        for x in covered(l.b):
            if l not in near[x, l.a[0]]: near[x, l.a[0]].append(l)
def add(a, b, kind, source, note='', votes=0):
    l = exact.get((a, b))
    # Two general references in opposite directions, both given by OpenBible.info, stay two.
    if not l and (r := exact.get((b, a))) and not (source[0] == 'o' and r.kind == 'cross-reference'): l = r
    if not l and kind not in ('wording', 'same-name', 'cited', 'quran-bible'):
        for x in [x for x in near.get((a[:3], b[0]), ()) if x not in merged]:
            if not l or l in merged: l = same(x, a, b, kind) and x
            elif x is not l and same(x, l.a, l.b, l.kind):  # now that l is wider
                if l in merged: l = x  # x became as wide, and took l in
                else: absorb(l, x)
    if not l and kind == 'quran-bible':  # another outline of the same parallel; the first one keeps its passages and id
        l = max((x for x in beside[a[0], b[0]] if close(a, x.a) and close(b, x.b)), key=lambda x: shared(a, x.a) * shared(b, x.b), default=None)
    if l:
        while l in merged: l = l.into
        l.join(source, '' if kind == 'cross-reference' and l.kind != kind else note)
        l.votes = max(l.votes, votes)
        return l
    l = Link(a, b, kind, source, note, votes)
    links.append(l)
    register(l)
    if kind in ('quran-bible', 'cited'): beside[a[0], b[0]].append(l)
    return l
def same(x, a, b, kind):
    """Is a > b (or b > a) the relationship x? If so, x takes the wider passages, unless a > b is a general reference."""
    for p, q in ((a, b), (b, a)):
        if kind == 'parallel':  # two outlines of the same parallel, but not a verse in a long one
            yes = x.kind == 'parallel' and close(p, x.a) and close(q, x.b)
        elif x.kind == 'parallel':  # from a verse of one passage to the whole of the other
            yes = kind == 'cross-reference' and (inside(p, x.a) and close(q, x.b) or close(p, x.a) and inside(q, x.b))
        else:  # verses of one quotation
            yes = nested(p, x.a) and nested(q, x.b)
        if not yes: continue
        wide = (x.a, x.b) if kind == 'cross-reference' else (wider(p, x.a), wider(q, x.b))
        if wide != (x.a, x.b):
            del exact[x.a, x.b]
            x.a, x.b = wide
            y = exact.get(wide) or exact.get(wide[::-1])
            register(x)
            if y and y is not x: absorb(x, y)
        return True
    return False
def absorb(l, y):
    l.join(y.sources, *y.notes[:1])
    l.votes = max(l.votes, y.votes)
    merged.add(y)
    y.into = l
    for k in ((y.a, y.b), (y.b, y.a)):
        if exact.get(k) is y: del exact[k]

given, confirms = [], []
for s in load('src/data/reference-sources.json'):
    if os.path.exists(os.path.join(root, f'src/data/references/{s["id"]}.json')) and s['id'] != 'openbible':
        file = load(f'src/data/references/{s["id"]}.json')
        given += [(kind, s['key'], parse(a), parse(b), note) for a, b, kind, note in file['links']]
        confirms += [(s['key'], parse(a), parse(b)) for a, b, *_ in file.get('confirms', [])]
for name, refs in load('src/data/references/quran.json').items():
    for k, l in refs.items():
        c, v = map(int, k.split(':'))
        given += [(kind, sources, (name, c, v, c, v), tuple(r), note and 'shares the words ' + note) for *r, sources, kind, note, _ in l]
print('to or from a verse without text, left out:', sum(not (shown(g[2]) and shown(g[3])) for g in given))
given = [g for g in given if shown(g[2]) and shown(g[3])]
# The best founded type first: it stays the type of a link that others give without one.
RANK = ['quotes', 'alludes', 'parallel', 'same-name', 'cited', 'quran-bible', 'wording', 'cross-reference']
typed = sorted((g for g in given if g[0] != 'cross-reference'), key=lambda g: (RANK.index(g[0]), g[1] == 'a', g[1] != 'w'))  # a (Corpus Coranicum) after the site's own parallels, which it may confirm
words_of = defaultdict(list)  # passages > passages -> links that UBS gives for them
for kind, sources, a, b, note in typed:
    l = add(a, b, kind, sources, note)
    if sources == 'p': words_of[a, b].append(l)
for name, refs in load('src/data/references/openbible.json').items():
    for k, l in refs.items():
        c, v = map(int, k.split(':'))
        for *r, votes, in_treasury in ([*x, 0][:7] for x in l):
            add((name, c, v, c, v), tuple(r), 'cross-reference', 'o' + 't' * bool(in_treasury), '', votes)
for kind, sources, a, b, note in given:
    if kind == 'cross-reference': add(a, b, kind, sources, note)
links = [l for l in links if l not in merged]
# What a source says too broadly to make a link of its own is added to the links that exist.
for source, a, b in confirms:
    if l := exact.get((a, b)) or exact.get((b, a)):
        l.join(source)
        words_of[a, b].append(l)

# ---- The words that passages of the New Testament share ----
LIKE, LEAST = .5, 5  # similar wording: at least half of the words of both passages, and five of them, stand in the other in the same form
shared_words = defaultdict(dict)  # link -> (book, chapter, verse, word) -> (how, the same there)
for key, (pairs, alone) in load('src/data/references/ubs-words.json').items():
    a, b = map(parse, key.split('>'))
    for l in words_of.get((a, b)) or words_of.get((b, a), ()):
        while l in merged: l = l.into
        found = shared_words[l]
        for *x, how in pairs:
            p, q = (a[0], *x[:3]), (b[0], *x[3:])
            for p, q in ((p, q), (q, p)):
                if how > found.get(p, (0,))[0]: found[p] = how, q
        for side, *x in alone: found.setdefault(((a, b)[side][0], *x), (0, None))
greek = lambda p: sum(len(verses[b].get(f'{c}:{v}', {'src': ()})['src']) for b, c, v in covered(p))
for l, found in shared_words.items():
    # Not further than a word that stands at the verse beside in this text.
    reach = lambda x, p: x[0] == p[0] and (p[1], p[2] - 1) <= x[1:3] <= (p[3], p[4] + 1) or x[0] == p[0] and x[1] in (p[1] - 1, p[3] + 1)
    same_form = [sum(how == 2 and reach(x, p) for x, (how, _) in found.items()) for p in (l.a, l.b)]
    size = greek(l.a), greek(l.b)
    n = min(same_form)
    if n: l.notes.append(f'{n} words stand in both in the same form, of {size[0]} and {size[1]} in Greek' if n > 1 else f'1 word stands in both in the same form, of {size[0]} and {size[1]} in Greek')
    # Editors who set the passages side by side (section headings, Eusebius) call them parallel; what UBS alone lists may be a mere phrase, and is called by what its marks show.
    if l.kind == 'parallel' and not set(l.sources) & set('bu') and n >= LEAST and n >= LIKE * max(size): l.kind = 'wording'

ids = [f'{show(l.a)}>{show(l.b)}' for l in links]
assert len(set(ids)) == len(ids)

# ---- Every verse with its references ----
FULL = 3  # references shown with their text, per verse
SHORT = {'parallel', 'same-name'}  # these lines name passages only
rows, back, listed = defaultdict(list), defaultdict(list), defaultdict(set)
for i, (l, id) in enumerate(zip(links, ids)):
    general = l.kind == 'cross-reference'
    ends = [(l.a, l.b, 0)] if general else [(l.a, l.b, 0), (l.b, l.a, 4)]
    for here, there, flag in ends:
        for at in covered(here):
            began = at != here[:3]
            order_key = (began, there[0] in surah and at[0] not in surah, RANK.index(l.kind) if there[0] in surah or flag or l.kind in SHORT else 0, 'm' not in l.sources, -l.votes, order[there[0]], there[1:3], i)
            rows[at].append((order_key, l, id, there, flag | began))
            listed[at].update(covered(there))
for i, l in enumerate(links):
    if l.kind != 'cross-reference': continue
    a = l.a
    for at in covered(l.b):
        if at != a[:3] and a[:3] not in listed[at]:
            back[at].append(((-l.votes, i), [*a[:3], l.sources] + (list(l.b[1:]) if l.b[1:3] != l.b[3:] else [])))

files, backs, stats = defaultdict(dict), defaultdict(dict), Counter()
for at in sorted(rows, key=lambda x: (order[x[0]], x[1:])):
    out, full = [], 0
    for _, l, id, there, flags in sorted(rows[at], key=lambda x: x[0]):
        own = at[0] in surah and l.kind != 'wording' or part[there[0]] == 'quran' and part[at[0]] != 'quran'  # The Quran's parallels are few: all with their text
        if flags & 1 or l.kind in SHORT or l.kind == 'wording' and part[at[0]] == 'new' or not own and (flags & 4 or full == FULL + 2 * (at[0] in surah)): flags |= 2
        elif not own: full += 1
        general = l.kind == 'cross-reference'
        row = [*there, l.sources, '' if l.kind in ('parallel', 'wording') and flags & 1 else passage(there, 100 if flags & 2 else 200), 0 if general else l.kind, 0 if general else id, flags, '; '.join(l.notes)]
        while not row[-1]: row.pop()
        out.append(row)
    files[at[0]][f'{at[1]}:{at[2]}'] = out
for at in sorted(back, key=lambda x: (order[x[0]], x[1:])):
    backs[at[0]][f'{at[1]}:{at[2]}'] = [r for _, r in sorted(back[at], key=lambda x: x[0])]
os.makedirs(os.path.join(root, 'public/xref-back'), exist_ok=True)
for b in order:
    assert all(k in verses[b] or b not in surah for k in files[b]), b
    dump(files[b], f'public/xref/{slug(b)}.json')
    if b in sizes: dump(backs[b], f'public/xref-back/{slug(b)}.json')
at_book = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
for l, id in zip(links, ids):
    if l.kind == 'cross-reference': continue  # these have no id
    for (b, c, v, i), (how, there) in sorted(shared_words.get(l, {}).items(), key=lambda x: x[0]):
        at_book[b][id][f'{c}:{v}'].append([i, how, *(there[1:] if there else ())])
os.makedirs(os.path.join(root, 'public/xref-words'), exist_ok=True)
for b in order:
    if part[b] == 'new': dump(at_book[b], f'public/xref-words/{slug(b)}.json')
print('links with shared words:', sum(bool(shared_words.get(l)) for l in links))
print(len(links), 'relationships:', dict(Counter(l.kind for l in links)))
print('given by more than one source:', sum(len(l.sources) > 1 for l in links), dict(Counter(l.sources for l in links).most_common(24)))
print('links back from', sum(map(len, back.values())), 'verses that do not list the other one themselves')
