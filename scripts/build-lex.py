"""
Hover lexicon for the original-language words, from STEPBible-Data (CC BY 4.0, Tyndale House Cambridge):
- TBESH / TBESG: brief lexicons of extended Strong's numbers (Hebrew / Greek)
- TEHMC / TEGMC: expansions of the morphology codes
- TAHOT: tagged Hebrew OT (WLC), for Hebrew grammar and roots; the Greek grammar comes from SBLGNT.tsv (Clear-Bible).

Called by scripts/build-aligned.py (which knows the order of the source words in every verse):
  python3 scripts/build-aligned.py <Alignments/data> src/data/aligned public/bible-index.json <STEPBible-Data> public/lex
Output: <lex-out>/<book-slug>.json =
  {"lang", "t": {"C:V": [combo index per source word]}, "k": [[strong, morph, root]], "lex": {strong: [lemma, translit, gloss, meaning]},
   "morph": {code: description}}
"""
import csv, glob, json, os, re


def _rows(path):
    for line in open(path, encoding='utf-8'):
        yield line.rstrip('\n').split('\t')


def _clean(html, n=260):
    t = re.sub(r'<br\s*/?>', '; ', html, flags=re.I)
    t = re.sub(r'<[^>]+>', '', t)
    t = t.replace('__', '')
    t = re.sub(r'\s+', ' ', t).strip(' ;')
    t = re.sub(r'(; )+', '; ', t)
    return t if len(t) <= n else t[: n - 1].rsplit(' ', 1)[0] + '…'


def _lexicon(path):
    by_d, by_e = {}, {}
    for r in _rows(path):
        if len(r) < 8 or not re.match(r'^[HG]\d{4}', r[0]):
            continue
        d = r[1].split(' ')[0].strip()
        entry = [r[3].strip(), r[4].strip(), r[6].strip(), _clean(r[7])]
        by_d.setdefault(d, entry)
        by_e.setdefault(r[0].strip(), entry)
    return by_d, by_e


def _morph(path, prefix):
    out = {}
    for r in _rows(path):
        if len(r) >= 2 and r[0].startswith(prefix) and '=' in r[1] and ' ' not in r[0].strip():
            desc = re.sub(r'\([^)]*\)', '', r[1])
            vals = [p.split('=', 1)[1].strip() for p in desc.split(';') if '=' in p]
            out.setdefault(r[0].strip(), ' · '.join(v for v in vals if v))
    return out


def build(data, step, out, lexkeys):
    os.makedirs(out, exist_ok=True)
    one = lambda pat: glob.glob(os.path.join(step, pat))[0]
    hlex = _lexicon(one('Lexicons/TBESH*'))
    glex = _lexicon(one('Lexicons/TBESG*'))
    hmorph = _morph(one('Morphology codes/TEHMC*'), 'H')
    gmorph = _morph(one('Morphology codes/TEGMC*'), '')

    # Greek: strong + morph straight from SBLGNT.tsv
    tag = {}
    for r in csv.DictReader(open(os.path.join(data, 'sources/SBLGNT.tsv'), encoding='utf-8'), delimiter='\t'):
        tag[r['id']] = (r['strongs'], r['morph'], '')

    # Hebrew: WLCM words and TAHOT word lines are the same WLC words, verse by verse.
    letters = lambda t: re.sub(r'[^\u05d0-\u05ea]', '', t)
    wlc = {}  # verse id -> [(morpheme ids, consonants)]
    for r in csv.DictReader(open(os.path.join(data, 'sources/WLCM.tsv'), encoding='utf-8'), delimiter='\t'):
        ws = wlc.setdefault(r['id'][:9], [])
        if not ws or ws[-1][0][0][:12] != r['id'][:12]:
            ws.append(([], ''))
        ws[-1] = (ws[-1][0] + [r['id']], ws[-1][1] + letters(r['text']))
    tahot = []  # per verse, in order: [(hebrew, strongs, grammar, root)]
    for part in ['Gen-Deu', 'Jos-Est', 'Job-Sng', 'Isa-Mal']:
        key = None
        for r in _rows(one(f'Translators Amalgamated OT+NT/TAHOT {part}*')):
            m = re.match(r'^[0-9A-Za-z]+\.(\d+)\.(\d+)(?:\((\d+)\.(\d+)\))?#\d+=(\S*)', r[0])
            if not m or len(r) < 9 or m.group(5).startswith('X'):
                continue
            k = (m.group(3) or m.group(1), m.group(4) or m.group(2))
            if k != key:
                tahot.append([])
                key = k
            # a Qere of two words (a//b) stands for two WLC words
            hs, ss, gs = r[1].split('//'), r[4].split('//'), r[5].strip().split('//')
            roots = [x.strip().split('_')[0] for x in r[8].split(',')]
            for i, h in enumerate(hs):
                tahot[-1].append((h, ss[i] if i < len(ss) else ss[-1], gs[i] if i < len(gs) else gs[-1], roots[min(i, len(roots) - 1)]))
    assert len(tahot) == len(wlc), (len(tahot), len(wlc))
    miss = 0
    for words, tw in zip(wlc.values(), tahot):
        pairs = list(zip(words, tw)) if len(words) == len(tw) else []
        if not pairs:  # match by consonants
            j = 0
            for w in words:
                for d in range(4):
                    if j + d < len(tw) and letters(tw[j + d][0]) == w[1]:
                        pairs.append((w, tw[j + d]))
                        j += d + 1
                        break
        for (parts, _), (h, st, gr, root) in pairs:
            strongs = [x.split('\\')[0].strip('{}+ ') for x in st.split('/')]
            gram = [x.split('\\')[0] for x in gr.split('/')]
            gram = [('H' + g if i and g and not g.startswith('H') else g) for i, g in enumerate(gram)]
            mi = next((i for i, x in enumerate(st.split('/')) if x.startswith('{')), len(strongs) - 1)
            if len(strongs) != len(parts) or len(gram) != len(strongs):
                miss += 1
                # suffixes etc. split differently: tag the whole word with its main entry
                for p in parts:
                    tag[p] = (strongs[mi], gram[mi] if mi < len(gram) else '', '')
                continue
            for i, p in enumerate(parts):
                tag[p] = (strongs[i], gram[i], root if i == mi and root != strongs[i] else '')
    print(f'hebrew words tagged as a whole: {miss}; untagged morphemes: {sum(len(w[0]) for ws in wlc.values() for w in ws) - sum(1 for k in tag if k[0] == "o")}')

    for slug, (lang, verses) in lexkeys.items():
        lexd, lexe = (hlex if lang == 'hbo' else glex)
        morph = hmorph if lang == 'hbo' else gmorph
        combos, cidx, lex, mo = [], {}, {}, {}

        def entry(s):
            if not s:
                return None
            e = lexd.get(s) or lexe.get(s[:5]) or lexe.get(re.sub(r'[A-Za-z]$', '', s))
            if e:
                lex[s] = e
            return e

        t = {}
        for k, sids in verses.items():
            row = []
            for sid in sids:
                s, m, root = tag.get(sid, ('', '', ''))
                if not entry(s):
                    s = ''
                if root and not entry(root):
                    root = ''
                if m in morph:
                    mo[m] = morph[m]
                c = (s, m, root)
                if c not in cidx:
                    cidx[c] = len(combos)
                    combos.append(list(c))
                row.append(cidx[c])
            t[k] = row
        json.dump({'lang': lang, 't': t, 'k': combos, 'lex': lex, 'morph': mo},
                  open(os.path.join(out, slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('lex ok', len(lexkeys))
