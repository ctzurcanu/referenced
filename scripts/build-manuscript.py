"""
Makes a study surface (src/content/surfaces/<id>.md) from a manuscript transcription of the International Greek New Testament Project:
its text by page and verse, each verse joined to the same verse of the site ("transcribes"), with the words that differ from the SBLGNT in bold.

Usage: python3 -I scripts/build-manuscript.py <NT_GRC_P46_Gal.xml> <id> <title>
  transcriptions: https://edata.bham.ac.uk/1107/ (Galatians), CC BY 4.0
"""
import json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET

path, name, title = sys.argv[1:4]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = {'Gal': 'Galatians', 'Eph': 'Ephesians', 'Rom': 'Romans'}
N = '{http://www.tei-c.org/ns/1.0}'
bare = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) == 'Ll').replace('ς', 'σ')

# ---- The manuscript: pages > verses > words. A word: [(letters, 'sure' | 'unclear' | 'restored')], abbreviated?, correction ----
pages, verse = [], None
def letters(e, state='sure', out=None):
    out = [] if out is None else out
    state = {'supplied': 'restored', 'unclear': 'unclear'}.get(e.tag.replace(N, ''), state)
    if e.tag == N + 'gap' or e.tag == N + 'note': pass
    elif e.text and e.text.strip(): out.append((e.text.strip(), state))
    for c in e:
        letters(c, state, out)
        if c.tail and c.tail.strip(): out.append((c.tail.strip(), state))
    return out
def word(e): return {'parts': letters(e), 'short': e.find(f'.//{N}abbr') is not None}
def walk(e):
    global verse
    tag = e.tag.replace(N, '')
    if tag == 'pb':
        n, side = re.fullmatch(r'0*(\d+)([rv])', e.get('n')).groups()
        pages.append((f'{n}{side}', f'Folio {n} {"recto" if side == "r" else "verso"}', []))
        if verse: pages[-1][2].append((verse, []))
    elif tag == 'ab':
        m = re.fullmatch(r'(\w+)\.(\d+)\.(\d+)', e.get('n') or '')
        if not m: return
        verse = tuple(map(int, m.groups()[1:]))
        if pages[-1][2] and pages[-1][2][-1][0] == verse: pass
        else: pages[-1][2].append((verse, []))
        for c in e: walk(c)
        verse = None
    elif tag == 'w':
        if verse and (w := word(e))['parts']: pages[-1][2][-1][1].append(w)
        for b in e.iter(N + 'pb'): walk(b)
    elif tag == 'gap' and verse: pages[-1][2][-1][1].append(None)
    elif tag == 'app' and verse:
        readings = {r.get('type'): [word(w) for w in r.iter(N + 'w')] for r in e.findall(N + 'rdg')}
        first = readings.get('orig', [])
        pages[-1][2][-1][1].extend(first)
        fixed = ' '.join(''.join(t for t, _ in w['parts']) for w in readings.get('corr', []))
        pages[-1][2][-1][1].append({'note': f'corrected to {fixed}' if fixed and first else f'added by a corrector: {fixed}' if fixed else 'deleted by a corrector'})
    elif tag not in ('fw', 'note'):
        for c in e: walk(c)
tei = ET.parse(path).getroot()
walk(tei.find(f'.//{N}body'))
book = BOOKS[re.search(r'n="(\w+)\.\d+\.\d+"', open(path, encoding='utf-8').read())[1]]
site = json.load(open(os.path.join(root, f'src/data/aligned/{book.lower()}.json'), encoding='utf-8'))['verses']

# ---- Compared with the SBLGNT: only words of which nothing is restored ----
NOT = {'ουκ': 'ου', 'ουχ': 'ου'}  # the site's Greek has one form of "not"
def compare(stream):
    """The whole text at once: the site keeps each Greek word at its English verse, so some stand a verse earlier or later."""
    theirs = [NOT.get(bare(t), bare(t)) for at in sorted(site, key=lambda k: tuple(map(int, k.split(':')))) for t, *_ in site[at]['src']]
    raw = [t for at in sorted(site, key=lambda k: tuple(map(int, k.split(':')))) for t, *_ in site[at]['src']]
    known = {}
    for t in theirs: known.setdefault((t[:1], t[-1:]), set()).add(t)
    def keys(w):
        a = bare(''.join(t for t, _ in w['parts']))
        a = NOT.get(a, a)
        if w['short']: return {t for t in known.get((a[:1], a[-1:]), ()) if t.startswith(SACRED)} or {a}  # a sacred name, written with its first and last letters
        return {a, a + 'ν', a[:-1]} if a[-1:] in 'ειν' else {a}  # a movable ν is no difference
    # Classic edit distance, with sets of possible words on the manuscript's side; a gap costs nothing to skip over.
    n, m = len(stream), len(theirs)
    ks = [keys(w) if w else None for w in stream]
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    for j in range(1, m + 1): cost[0][j] = j
    for i in range(1, n + 1):
        gap = ks[i - 1] is None
        row, up = cost[i], cost[i - 1]
        row[0] = up[0] + (0 if gap else 1)
        for j in range(1, m + 1):
            if gap: row[j] = min(up[j], row[j - 1])
            else: row[j] = min(up[j - 1] + (0 if theirs[j - 1] in ks[i - 1] else 1.5), up[j] + 1, row[j - 1] + 1)
    i, j = n, m
    while i:
        w = stream[i - 1]
        if w is None:
            if j and cost[i][j] == cost[i][j - 1]: j -= 1
            else: i -= 1
            continue
        same = j and theirs[j - 1] in ks[i - 1]
        if j and cost[i][j] == cost[i - 1][j - 1] + (0 if same else 1.5):
            if not same: w['differs'] = True
            i, j = i - 1, j - 1
        elif cost[i][j] == cost[i - 1][j] + 1: w['differs'] = True; i -= 1
        else:
            w.setdefault('lacks', []).insert(0, raw[j - 1]); j -= 1
    for w in stream:
        if w and any(x == 'restored' for _, x in w['parts']): w.pop('differs', None)
SACRED = ('θε', 'κυρι', 'ιησου', 'χριστ', 'υι', 'πνευμα', 'πατ', 'πατρ', 'σταυρ', 'ανθρωπ', 'ιερουσαλημ', 'μητ', 'ουραν', 'ισραηλ', 'εσταυρ', 'συνεσταυρ')
def text(w):
    if w is None: return '[…]'
    if 'note' in w: return f'*({w["note"]})*'
    s = ''.join(('[' + t + ']' if state == 'restored' else ''.join(c + '\u0323' for c in t) if state == 'unclear' else t) for t, state in w['parts']).replace('][', '')
    s = s.replace('[', '\\[').replace(']', '\\]')
    return (f'**{s}**' if w.get('differs') else s) + (f' *(lacks: {" ".join(w["lacks"])})*' if w.get('lacks') else '')

items, links, body, differing, seen = [], [], [], 0, set()
stream, last = [], None
for *_, verses in pages:
    for k, ws in verses:
        if last and k not in (last, (last[0], last[1] + 1)) and not (k[0] == last[0] + 1 and k[1] == 1): stream.append(None)  # verses lost between two pages
        stream += [w for w in ws if w is None or 'parts' in w]
        last = k
compare(stream)
for id, label, verses in pages:
    verses = [(k, ws) for k, ws in verses if ws and f'{k[0]}:{k[1]}' in site]
    if not verses: continue
    body.append(f'\n**{label}**\n')
    for (c, v), ws in verses:
        differing += sum(bool(w and w.get('differs')) for w in ws)
        out = re.sub(r'(\\\[…\\\] ?|\[…\] ?)+', '\\\\[…\\\\] ', ' '.join(text(w) for w in ws)).replace('\\] \\[', ' ').strip()
        again = (c, v) in seen
        seen.add((c, v))
        mark = f'v{c}-{v}' + ('b' if again else '')
        body.append(f'[{c}\\:{v}]{{#{mark}}} {out}\n')  # a bare ":1" would be read as a directive
        if not again: items.append(f"      - {{ id: g{c}-{v}, ref: '{book} {c}:{v}' }}")
        links.append(f'  - {{ from: {mark}, to: g{c}-{v}, type: transcribes }}')
place = '; '.join(dict.fromkeys(f"{m.findtext(f'.//{N}repository')}, {m.findtext(f'.//{N}settlement')} ({m.findtext(f'.//{N}idno')})" for m in tei.iter(N + 'msIdentifier')))
nl = '\n'
page = f"""---
# Made by scripts/build-manuscript.py: change the script, not this file.
title: {title}
columns:
  - kind: text
    id: tr
    title: Transcription
    items:
      - {{ id: body, body: true, title: Transcription }}
  - kind: original
    id: orig
    title: Greek (SBLGNT)
    source: en
  - kind: text
    id: en
    title: English (BSB)
    items:
{nl.join(items)}
links:
{nl.join(links)}
---

{place}. Letters in [brackets] are lost and restored by the editors from a modern edition (Nestle-Aland, 28th edition); a dot under a letter means it is hard to read; […] marks a gap. Words in **bold** differ from the SBLGNT, in spelling or in wording, and “lacks” names words of the SBLGNT that are not there. This comparison was computed; restored words are not marked.

Transcription: The International Greek New Testament Project and the Institut für neutestamentliche Textforschung, [Transcriptions of Greek manuscripts](https://edata.bham.ac.uk/1107/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); line breaks left out.
{nl.join(body)}"""
open(os.path.join(root, f'src/content/surfaces/{name}.md'), 'w', encoding='utf-8').write(page)
print(name, len(items), 'verses on', len(pages), 'pages;', differing, 'words differ from the SBLGNT;', len(page) // 1024, 'KB')
