"""
Build per-book word alignment files from Clear-Bible/Alignments (CC BY 4.0):
Berean Standard Bible (public domain) <-> SBLGNT Greek (CC BY 4.0) / WLC Hebrew.

Usage: python3 scripts/build-aligned.py <path-to-Alignments/data> <out-dir> <bible-index.json> [<STEPBible-Data> <lex-out-dir>]
Output: <out-dir>/<book-slug>.json = {"lang": "grc"|"hbo", "verses": {"C:V": {"en": [[text, space, group]], "src": [[text, group, space]]}}}
group is the alignment record number within the verse (-1 = not aligned).
"""
import csv, json, os, sys
from collections import defaultdict

data, out, index = sys.argv[1:4]
# optional: STEPBible-Data folder and output folder for hover lexicon files (scripts/build-lex.py)
lex_out = sys.argv[5] if len(sys.argv) > 5 else None
lexkeys = {}
books = [b['book'] for b in json.load(open(index))]
slug = lambda b: b.lower().replace(' ', '-')
os.makedirs(out, exist_ok=True)

def load(testament, src_file, align_file, lang):
    src = {}
    for r in csv.DictReader(open(os.path.join(data, 'sources', src_file), encoding='utf-8'), delimiter='\t'):
        src[r['id']] = r['text']
    en = [r for r in csv.DictReader(open(os.path.join(data, 'eng/targets/BSB', f'{testament}_BSB.tsv'), encoding='utf-8'), delimiter='\t')]
    recs = json.load(open(os.path.join(data, 'eng/alignments/BSB', align_file), encoding='utf-8'))['records']
    en_group, src_group = {}, {}
    per_verse_count = defaultdict(int)
    for rec in recs:
        if not rec['target'] or not rec['source']:
            continue
        v = rec['target'][0][:8]
        g = per_verse_count[v]
        per_verse_count[v] += 1
        for t in rec['target']: en_group[t] = g
        for s in rec['source']: src_group[s] = (v, g)
    verses = defaultdict(lambda: {'en': [], 'src': []})
    for r in en:
        # key by the English verse (BSB versification), not the source verse
        verses[r['id'][:8]]['en'].append([r['text'], 0 if r['skip_space_after'] else 1, en_group.get(r['id'], -1)])
    # source tokens grouped by verse; source verse key from id: n + BBCCCVVV or o + BBCCCVVV
    prev_word = None
    cur_v = None
    for sid, text in src.items():
        # put each source word under the English verse it is aligned to; unaligned words stay with their neighbours
        if sid in src_group:
            v, g = src_group[sid]
        else:
            g = -1
            v = cur_v if cur_v and cur_v[:5] == sid[1:6] else sid[1:9]
        cur_v = v
        # Hebrew ids carry a morpheme part digit (o + BBCCCVVVWWW + p): join parts of one word without a space
        word = sid[:12]
        toks = verses[v]['src']
        if toks and lang == 'hbo' and word == prev_word:
            toks[-1][2] = 0
        toks.append([text, g, 1])
        verses[v].setdefault('sid', []).append(sid)
        prev_word = word
    byb = defaultdict(dict)
    # source words whose verse has no English verse (versification) join the previous English verse
    for v in sorted(verses):
        if not verses[v]['en'] and verses[v]['src']:
            prev = max((k for k in verses if k < v and verses[k]['en'] and k[:2] == v[:2]), default=None)
            if prev:
                verses[prev]['src'].extend(verses[v]['src'])
                verses[prev].setdefault('sid', []).extend(verses[v].get('sid', []))
            verses[v]['src'] = []
    for v, d in verses.items():
        if not d['en']:
            continue
        b, c, vv = int(v[:2]), int(v[2:5]), int(v[5:8])
        if 1 <= b <= 66:
            byb[b][f'{c}:{vv}'] = d
    for b, vs in byb.items():
        if lex_out:
            lexkeys[slug(books[b - 1])] = (lang, {k: d.pop('sid', []) for k, d in vs.items()})
        for d in vs.values():
            d.pop('sid', None)
        json.dump({'lang': lang, 'verses': vs}, open(os.path.join(out, slug(books[b - 1]) + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

load('nt', 'SBLGNT.tsv', 'SBLGNT-BSB-manual.json', 'grc')
load('ot', 'WLCM.tsv', 'WLCM-BSB-manual.json', 'hbo')
if lex_out:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from importlib import import_module
    import_module('build-lex').build(data, sys.argv[4], lex_out, lexkeys)
print('ok')
