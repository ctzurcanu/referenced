"""
Builds every data file of The Quran, in the same formats the Bible books use (each surah is one "book"):
  src/data/aligned/<surah>.json       English and Arabic words with their alignment
  src/data/chapter-meta/<surah>.json  places and events
  public/lex/<surah>.json             hover lexicon of the Arabic words
  public/xref/<surah>.json            parallels in The Bible, then related verses in The Quran
  public/xref/<Bible book>.json       gets the same parallels in the other direction, after its own references
  public/quran-index.json             surah list with section headings (sidebar)

Usage: python3 -I scripts/build-quran.py <tanzil-uthmani.txt> <clearquran.txt> <quran-morphology.txt> <wiktionary-arabic.jsonl>
  1. Arabic: Tanzil Uthmani text, CC BY 3.0, unchanged. https://tanzil.net/download (Uthmani, "text with aya numbers", pause marks on)
  2. English: ClearQuran (God edition) by Talal Itani, CC BY-ND 4.0, wording unchanged. https://clearquran.com/download/
  3. Grammar: Quranic Arabic Corpus 0.4 (GNU GPL), corrected fork: https://github.com/mustafa0x/quran-morphology
  4. Meanings: English Wiktionary, CC BY-SA 4.0, extracted by https://kaikki.org/dictionary/Arabic/
Names, headings, places, events and Bible parallels are kept by hand in src/data/quran.json.
The word alignment is computed here (a hidden Markov model with dictionary evidence); verses in src/data/quran-words.json were checked by hand.
  That file holds, for each English word of a verse, the number of its Arabic word (from 0, without pause marks and the opening basmala).
"""
import hashlib, json, math, multiprocessing, os, re, sys
from collections import Counter, defaultdict

tanzil, itani, morphology, wiktionary = sys.argv[1:5]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
at = lambda *p: os.path.join(root, *p)
load = lambda p: json.load(open(p, encoding='utf-8'))
def dump(obj, *p):
    json.dump(obj, open(at(*p), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
slug = lambda b: b.lower().replace(' ', '-')

cur = load(at('src/data/quran.json'))
surahs = cur['surahs']
name = lambda s: surahs[s - 1][0]
bible_slugs = {slug(b['book']) for b in load(at('public/bible-index.json'))}
assert len({slug(n) for n, _ in surahs} | bible_slugs) == 114 + 66, 'a surah and a Bible book share an address'

# ---- Texts ----
def verses(path):
    out = {}
    for line in open(path, encoding='utf-8'):
        p = line.rstrip('\r\n').split('|', 2)
        if len(p) == 3 and p[0].isdigit():
            out[int(p[0]), int(p[1])] = p[2]
    assert len(out) == 6236, (path, len(out))
    return out
ar, en = verses(tanzil), verses(itani)

morph = defaultdict(lambda: defaultdict(list))  # verse -> word -> [(form, part of speech, tags)]
for line in open(morphology, encoding='utf-8'):
    ref, form, pos, tags = line.rstrip('\n').split('\t')
    s, v, w, _ = map(int, ref.split(':'))
    morph[s, v][w].append((form, pos, tags.split('|')))

MARKS = set('ۖۗۘۙۚۛۜ۩۞')
BASMALA = 4
def arabic_words(s, v):
    """Tanzil's words in order, each with its morphology (None for pause marks)."""
    words = ar[s, v].split(' ')
    m = [morph[s, v][w] for w in sorted(morph[s, v])]
    if v == 1 and s not in (1, 9):  # Tanzil opens these surahs with the basmala inside verse 1
        m = [morph[1, 1][w] for w in sorted(morph[1, 1])] + m
    out, i = [], 0
    plain = [w for w in words if not set(w) <= MARKS]
    if len(plain) == len(m) + 1:  # four verses: the corpus writes as one what Tanzil writes as two words
        j = next(j for j, x in enumerate(m) if ''.join(y[0] for y in x).replace(' ', '') == plain[j] + plain[j + 1])
        m[j:j + 1] = [m[j][:1], m[j][1:] or m[j]]
    for w in words:
        if set(w) <= MARKS:
            out.append((w, None))
        else:
            out.append((w, m[i])); i += 1
    assert i == len(m), (s, v, i, len(m))
    return out

tag = lambda tags, k: next((t[len(k) + 1:] for t in tags if t.startswith(k + ':')), '')
TOKEN = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*|\S")
def english_tokens(text):
    toks = [(m[0], m.end() < len(text) and text[m.end()] == ' ') for m in TOKEN.finditer(text)]
    assert ''.join(t + (' ' if sp else '') for t, sp in toks) == text, text
    return toks

# ---- Word alignment ----
def stem(w):
    w = w.lower().replace('’', "'")
    for suf, keep in (("'s", 1), ('ingly', 3), ('ing', 3), ('ness', 4), ('edly', 3), ('ies', 2), ('ied', 2), ('ed', 3), ('es', 3), ('ly', 3), ('s', 3), ('e', 3)):
        if w.endswith(suf) and len(w) - len(suf) >= keep and not w.endswith('ss'):
            return w[: -len(suf)]
    return w

def segment_key(form, pos, tags):
    lemma = tag(tags, 'LEM')
    person = next((t for t in tags if re.fullmatch(r'[123](?:[MF]?[SDP])', t)), '')
    if 'PRON' in tags:
        return 'PRON:' + person
    return f'{pos}:{lemma or form}'

# ---- Wiktionary meanings ----
bare = lambda t: re.sub('[\u064b-\u065f\u0670\u0640\u06d6-\u06ed]', '', t).replace('ٱ', 'ا')
def vocal(t):
    """Vocalised spelling made comparable: no superscript alif, sukun, tatweel or final case vowel; marks in a fixed order."""
    t = t.replace('ٱ', 'ا').replace('\u0670', '').replace('\u0652', '').replace('\u0640', '')
    t = re.sub('[\u064b-\u0651]+', lambda m: ''.join(sorted(m[0], reverse=True)), t)
    t = re.sub('\u064e(?=ا)|\u0650(?=ي)|\u064f(?=و)|\u064e(?=ى)', '', t)
    return re.sub('[\u064b-\u0650]+$', '', t)
dictionary = defaultdict(list)
for line in open(wiktionary, encoding='utf-8'):
    d = json.loads(line)
    senses = [x for x in d.get('senses', []) if x.get('glosses')]
    if not senses or d.get('pos') in ('character', 'symbol', 'romanization'): continue
    forms = d.get('forms', [])
    canon = next((f['form'] for f in forms if 'canonical' in f.get('tags', [])), d['word'])
    roman = next((f['form'] for f in forms if 'romanization' in f.get('tags', [])), '')
    real = [x for x in senses if not x.get('form_of') and not x.get('alt_of')] or senses
    dictionary[bare(d['word'])].append((canon, roman, d['pos'], [x['glosses'][-1] for x in real], real is senses and bool(senses[0].get('form_of') or senses[0].get('alt_of'))))

pairs = {}  # verse -> (Arabic words with marks, indexes of the real words, English tokens, indexes of the English words)
for k in en:
    words = arabic_words(*k)
    off = BASMALA if k[1] == 1 and k[0] not in (1, 9) else 0
    real = [i for i, (_, m) in enumerate(words) if m is not None][off:]
    toks = english_tokens(en[k])
    pairs[k] = (words, real, toks, [i for i, (t, _) in enumerate(toks) if t[0].isalnum()])

PERSON_TAG = re.compile('[123](?:[MF]?[SDP])')
FILLER = {stem(w) for w in 'a an the of to in on at by for from with and or is are be been it its he she they his her their you your we our i my this that these those who which what not no as so if then when one all any some into out up something someone used form verbal noun plural etc'.split()}
meant = defaultdict(set)  # vocalised lemma -> the content words of its dictionary meanings
for entries in dictionary.values():
    for canon, _, _, glosses, derived in entries:
        if not derived:
            for g in glosses[:8]:
                meant[vocal(canon)] |= {stem(x) for x in re.findall("[A-Za-z']+", re.sub(r'\([^)]*\)', '', g))[:10]} - FILLER

def word_keys(m):
    """What a word offers to the English side: its parts, the person of a verb, and a few grammatical marks."""
    out = []
    for form, pos, tags in m:
        out.append(segment_key(form, pos, tags))
        if pos == 'V':
            out += ['SUBJ:' + t for t in tags if PERSON_TAG.fullmatch(t)][:1] + [t for t in tags if t in ('IMPF', 'PERF', 'IMPV', 'PASS')]
        out += [t for t in tags if t in ('INDEF', 'SUP', 'VN')]
    return list(dict.fromkeys(out))
sides = {}
for k, (words, real, toks, eng) in pairs.items():
    gloss = [set().union(*(meant.get(vocal(tag(t, 'LEM')), set()) for _, _, t in words[i][1] if tag(t, 'LEM') and 'PREF' not in t)) for i in real]
    sides[k] = ([word_keys(words[i][1]) for i in real], gloss, [stem(toks[i][0]) for i in eng])

# A hidden Markov model walks through the English words; its states are the Arabic words. Trained four times with
# different weights; the four sets of probabilities are added up.
JUMP = {0: 0.45, 1: 0.35, 2: 0.10, -1: 0.05, -2: 0.02, 3: 0.04}
WEIGHTS = [(0, 0, 1e-7, 1), (0.5, 0.05, 1e-3, 1), (0.3, 0.1, 1e-3, 3), (0.5, 0, 1e-5, 1)]  # reverse share, dictionary bonus, floor, smoothing
fwd, rev, weights = {}, {}, WEIGHTS[0]
def posterior(k):
    keys, gloss, words = sides[k]
    n, m = len(keys), len(words)
    back, bonus, floor, _ = weights
    emit = []
    for j, y in enumerate(words):
        if not fwd:
            emit.append([math.exp(-6 * abs((i + .5) / n - (j + .5) / m)) for i in range(n)])
            continue
        f, r = fwd.get(y, {}), rev.get(y, {})
        emit.append([max(f.get(x, 0) ** (1 - back) * r.get(x, 0) ** back * (1 if ':' in x and not x.startswith('SUBJ') else .7) for x in ks)
            + (bonus if y in gl else 0) + floor for ks, gl in zip(keys, gloss)])
    move = [[JUMP.get(b - a, 0.02 / (1 + abs(b - a) * .5)) for b in range(n)] for a in range(n)]
    move = [[x / sum(row) for x in row] for row in move]
    unit = lambda row: [x / sum(row) for x in row]
    ahead = [unit([emit[0][i] * math.exp(-i) for i in range(n)])]
    for j in range(1, m):
        ahead.append(unit([emit[j][b] * sum(ahead[-1][a] * move[a][b] for a in range(n)) for b in range(n)]))
    behind, out = [1.0] * n, [None] * m
    for j in range(m - 1, -1, -1):
        out[j] = unit([x * y for x, y in zip(ahead[j], behind)])
        if j: behind = unit([sum(move[a][b] * emit[j][b] * behind[b] for b in range(n)) for a in range(n)])
    return out
def count(ks):
    c = defaultdict(lambda: defaultdict(float))
    for k in ks:
        for y, row in zip(sides[k][2], posterior(k)):
            f = fwd.get(y, {})
            for keys, p in zip(sides[k][0], row):
                if p < .01: continue
                w = [f.get(x, 1e-7) if fwd else 1 for x in keys]
                for x, q in zip(keys, w): c[y][x] += p * q / sum(w)
    return {y: dict(r) for y, r in c.items()}
def posteriors(ks): return [(k, posterior(k)) for k in ks]
workers = max(1, min(8, (os.cpu_count() or 2) - 1))
shares = [list(sides)[i::workers] for i in range(workers)]
def spread(f):
    with multiprocessing.get_context('fork').Pool(workers) as pool: return pool.map(f, shares)
# The result is kept in .cache/ (not in git) until a text, the dictionary or this script changes.
stamp = hashlib.sha256(b''.join(open(p, 'rb').read() for p in (tanzil, itani, morphology, wiktionary, os.path.abspath(__file__)))).hexdigest()[:16]
cache = at('.cache', f'quran-words-{stamp}.json')
belief = {tuple(k): g for k, g in load(cache)} if os.path.exists(cache) else {}
for weights in [] if belief else WEIGHTS:
    fwd, rev = {}, {}
    for _ in range(4):
        c, total = defaultdict(lambda: defaultdict(float)), defaultdict(float)
        for part in spread(count):
            for y, row in part.items():
                for x, v in row.items(): c[y][x] += v; total[x] += v
        smooth = weights[3]
        fwd = {y: {x: v / (total[x] + smooth) for x, v in row.items()} for y, row in c.items()}
        rev = {y: {x: v / (sum(row.values()) + smooth) for x, v in row.items()} for y, row in c.items()}
    for part in spread(posteriors):
        for k, g in part:
            belief[k] = [[a + b for a, b in zip(x, y)] for x, y in zip(belief[k], g)] if k in belief else g
if not os.path.exists(cache):
    os.makedirs(at('.cache'), exist_ok=True)
    dump([[k, [[round(p, 3) for p in row] for row in g]] for k, g in belief.items()], cache)

NEGATIVE = {'لا', 'ما', 'لم', 'لن', 'غير', 'ليس'}
OWNER = {'his': '3', 'their': '3', 'her': '3', 'him': '3', 'them': '3', 'our': '1', 'my': '1', 'us': '1', 'me': '1', 'your': '2'}
def align(k):
    """For each English word, the index of its Arabic word, after a few grammar rules."""
    words, real, toks, eng = pairs[k]
    g, n = belief[k], len(real)
    t = [toks[i][0].lower() for i in eng]
    best = [max(range(n), key=r.__getitem__) for r in g]
    lemmas = [{bare(tag(x, 'LEM')) for _, _, x in words[i][1]} for i in real]
    endings = [{q[0] for _, _, x in words[i][1] if 'PRON' in x for q in x if PERSON_TAG.fullmatch(q)} for i in real]
    def near(j, ok):
        c = [i for i in range(n) if ok(i) and abs(i - best[j]) <= 4]
        return max(c, key=lambda i: (g[j][i] + .02) / (1 + abs(i - best[j])), default=best[j])
    for j, w in enumerate(t):
        if w in ('not', 'no', 'never', 'cannot', 'nor', 'none') and not lemmas[best[j]] & NEGATIVE: best[j] = near(j, lambda i: lemmas[i] & NEGATIVE)
        if w in OWNER and OWNER[w] not in endings[best[j]]: best[j] = near(j, lambda i: OWNER[w] in endings[i])
    for j in range(len(t) - 2, -1, -1):
        # articles, "of" and an unsure "to" belong to the word they introduce
        if t[j] in ('the', 'a', 'an') or (t[j] == 'of' and not lemmas[best[j]] & {'من', 'عن'}) or (t[j] == 'to' and g[j][best[j]] < 3): best[j] = best[j + 1]
    return best

# src/data/quran-words.json: verses whose mapping was checked word by word; they replace the computed one.
checked = {tuple(map(int, r.split(':'))): row for r, row in load(at('src/data/quran-words.json')).items()}
alignments, unsure = {}, {}  # per English token: index of its Arabic word (-1 for punctuation); tokens the model was not sure of
right = compared = 0
for k, (words, real, toks, eng) in pairs.items():
    row = align(k)
    if k in checked:
        assert len(checked[k]) == len(row), k
        compared += len(row); right += sum(a == b for a, b in zip(row, checked[k]))
        row = checked[k]
    alignments[k] = [-1] * len(toks)
    for j, i in zip(eng, row): alignments[k][j] = real[i]
    unsure[k] = set() if k in checked else {j for j, i, b in zip(eng, row, belief[k]) if b[i] < 3}
print(f'computed mapping agrees with the checked verses for {right / compared:.1%} of {compared} words')
# How the translation renders each lemma: picks the fitting dictionary sense (kāfir: "disbeliever", not "farmer").
STOP = {stem(w) for w in 'a an the of to in on at by for from with and or but is are was were be been it its he she they them his her their you your we us our i me my this that these those who which what not no as so if then when there will would do does did has have had one all any some upon into'.split()}
rendered = defaultdict(Counter)
for k, a in alignments.items():
    words, _, toks, _ = pairs[k]
    for (t, _), i in zip(toks, a):
        if i < 0 or stem(t) in STOP or not t[0].isalnum(): continue
        for form, pos, tags in words[i][1]:
            if 'PREF' not in tags and 'SUFF' not in tags and tag(tags, 'LEM'): rendered[pos, tag(tags, 'LEM')][t if 'PN' in tags else stem(t)] += 1
spoken = defaultdict(Counter)
for v in en.values():
    for t, _ in english_tokens(v): spoken[stem(t)][t.lower()] += 1
def by_use(glosses, use):
    """Dictionary senses, the one closest to the translation's own words first."""
    def score(g):
        ws = [stem(w) for w in re.findall(r"[A-Za-z'’]+", re.sub(r'\([^)]*\)', '', g))][:14]
        return sum(use[w] for w in set(ws) - STOP) / (4 + len(ws))
    top = max(glosses, key=score)
    return [top] + [g for g in glosses if g is not top] if score(top) > 0 else glosses

# ---- Choosing a meaning for each lemma ----
KIND = {'V': {'verb'}, 'N': {'noun', 'adj', 'name', 'pron', 'det', 'num', 'adv'}, 'P': {'prep', 'conj', 'particle', 'adv', 'pron', 'det', 'intj', 'prefix', 'article'}}
def spellings(lemma, pos):
    """The corpus lemma, then the dictionary spellings it may stand for."""
    l = re.sub('ىْ(?=.)', 'يْ', lemma).replace('ءَا', 'آ').replace('ءا', 'آ').replace('ىٓ', 'ى')
    out = [lemma, l]
    if pos == 'N': out += [re.sub('ي$', '', l), re.sub('اة$', 'ا', l), l + 'ة', re.sub('ة$', '', l), re.sub('^ال', '', l)]
    if pos == 'V':
        out += [re.sub('َتْ?$', 'َ', l), re.sub('(و|ي)ْ?$', 'ى', l), re.sub('(و|ي)ْ?$', 'ا', l), re.sub('(.)َ\\1ْ?$', '\\1َّ', l), l[:-1] + 'َ' if l.endswith('ُ') else l]
    return list(dict.fromkeys(out))
def look_up(lemma, pos, proper):
    use = rendered[pos, lemma]
    for i, sp in enumerate(spellings(lemma, pos)):
        hit = find(sp, pos, proper, use)
        if hit and (i < 2 or hit[0] >= 6): return hit
    top = [w for w, n in use.most_common(2) if n >= 2 and n >= 0.2 * sum(use.values())]
    if top: return (0, '', ['“' + '”, “'.join(spoken[w].most_common(1)[0][0] if w in spoken else w for w in top) + '” in this translation'])
def find(lemma, pos, proper, use):
    best = None
    for canon, roman, kind, glosses, derived in dictionary.get(bare(lemma), []):
        same = vocal(canon) == vocal(lemma)
        glosses = by_use(glosses, use)
        fit = len(set(map(stem, re.findall('[a-z]+', glosses[0]))) & set(use)) > 0
        sc = (4 if same else 0) + (1.5 if fit else 0) + (2 if kind in KIND[pos] else 0) + (1 if (kind == 'name') == proper else 0) - (1 if derived else 0)
        if not same and kind not in KIND[pos]: continue
        if best is None or sc > best[0]: best = (sc, roman, glosses, same)
    # a different vocalisation is a different word: only trust it when it is the single candidate
    if best and not best[3] and len(dictionary[bare(lemma)]) > 1: return None
    return best
if len(sys.argv) > 5:  # print the dictionary spellings to look for, for a filtered copy of the 870 MB Wiktionary file
    lemmas = {(tag(t, 'LEM'), p) for v in morph.values() for w in v.values() for _, p, t in w if tag(t, 'LEM')}
    open(sys.argv[5], 'w').write('\n'.join(sorted({bare(x) for l, p in lemmas for x in spellings(l, p)})))
def short(t, n):
    t = re.sub(r'\s+', ' ', t).strip(' .;')
    return t if len(t) <= n else t[: n - 1].rsplit(' ', 1)[0] + '…'

PARTICLE = {'و': ('wa', 'and'), 'ف': ('fa', 'so, then, and'), 'ب': ('bi', 'with, by, in'), 'ل': ('li', 'to, for; indeed'), 'ك': ('ka', 'like, as'), 'س': ('sa', 'will (future)'), 'أ': ('ʔa', 'question marker'), 'ت': ('ta', 'by (oath)'), 'ما': ('mā', 'what, that which; not'), 'ها': ('hā', 'here! (attention)'), 'يا': ('yā', 'O (calling)')}
# Small words, where a dictionary's first sense misleads: (part of speech, spelling) → transliteration, meaning
SMALL = {('P', 'من'): ('min', 'from, of; than'), ('N', 'من'): ('man', 'who, whoever'), ('P', 'في'): ('fī', 'in, within, about'), ('P', 'لا'): ('lā', 'no, not'), ('P', 'أن'): ('ʔan / ʔanna', 'that, to'), ('P', 'إن'): ('ʔin / ʔinna', 'if; indeed'),
    ('P', 'إلى'): ('ʔilā', 'to, towards, until'), ('P', 'عن'): ('ʕan', 'from, about'), ('P', 'قد'): ('qad', 'already, indeed; may'), ('P', 'ثم'): ('ṯumma', 'then'), ('P', 'أو'): ('ʔaw', 'or'), ('P', 'أم'): ('ʔam', 'or (in questions)'),
    ('P', 'لو'): ('law', 'if (contrary to fact)'), ('P', 'ن'): ('ni', 'joins "me" to a verb; or emphasis'), ('P', 'ه'): ('hu', 'him, it'), ('P', 'ي'): ('yā', 'O (calling)'), ('N', 'إذ'): ('ʔiḏ', 'when'), ('N', 'إذا'): ('ʔiḏā', 'when, if'), ('N', 'أ'): ('ʔa', 'question marker'),
    ('N', 'يوم'): ('yawm', 'day'), ('N', 'عند'): ('ʕinda', 'with, at, near'), ('N', 'دون'): ('dūna', 'besides, other than, below'), ('N', 'بين'): ('bayna', 'between, among'), ('N', 'لما'): ('lammā', 'when; not yet'), ('N', 'كل'): ('kull', 'all, every'),
    ('N', 'بعد'): ('baʕda', 'after'), ('N', 'قبل'): ('qabla', 'before'), ('N', 'بني'): ('banī', 'children (sons) of; my son'), ('N', 'قرءان'): ('qurʔān', 'recitation; the Quran'), ('N', 'أي'): ('ʔayy', 'which, any; (after "O") calling')}
PRONOUN = {'1S': 'I, me, my', '1P': 'we, us, our', '2MS': 'you, your', '2FS': 'you, your', '2MP': 'you, your', '2FP': 'you, your', '2D': 'you both', '2MD': 'you both', '2FD': 'you both',
    '3MS': 'he, him, his; it', '3FS': 'she, her; it', '3MP': 'they, them, their', '3FP': 'they, them, their', '3D': 'they both', '3MD': 'they both', '3FD': 'they both'}
LABEL = {'V': 'verb', 'N': 'noun', 'P': 'particle', 'PERF': 'perfect', 'IMPF': 'imperfect', 'IMPV': 'imperative', 'ACT_PCPL': 'active participle', 'PASS_PCPL': 'passive participle',
    'VN': 'verbal noun', 'PASS': 'passive', 'NOM': 'nominative', 'ACC': 'accusative', 'GEN': 'genitive', 'INDEF': 'indefinite', 'MOOD:IND': 'indicative', 'MOOD:SUBJ': 'subjunctive',
    'MOOD:JUS': 'jussive', 'CONJ': 'conjunction', 'REM': 'resumption', 'NEG': 'negative', 'REL': 'relative pronoun', 'DEM': 'demonstrative', 'COND': 'conditional', 'INTG': 'interrogative',
    'EMPH': 'emphasis', 'VOC': 'vocative', 'CERT': 'certainty', 'FUT': 'future', 'LOC': 'place', 'T': 'time', 'INL': 'disconnected letters', 'PREF': 'prefix', 'SUFF': 'suffix', 'RES': 'restriction', 'SUB': 'subordinating'}
FORM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
PERSON = {'1': '1st person', '2': '2nd person', '3': '3rd person', 'M': 'masculine', 'F': 'feminine', 'S': 'singular', 'D': 'dual', 'P': 'plural'}
def describe(pos, tags):
    head = 'pronoun' if 'PRON' in tags else 'proper noun' if 'PN' in tags else 'adjective' if 'ADJ' in tags else 'article' if 'DET' in tags else 'preposition' if pos == 'P' and 'P' in tags else LABEL[pos]
    out = [head]
    for t in tags:
        if t.startswith('VF:'): out.append('form ' + FORM[int(t[3:])])
        elif re.fullmatch(r'[123]?[MF]?[SDP]?', t) and t not in ('', 'P'): out.append(' '.join(PERSON[c] for c in t))
        elif t in LABEL and t not in ('P', 'N', 'V') and not (head == 'pronoun' and t == 'PRON'): out.append(LABEL[t])
    return ' · '.join(out)
TR = dict(zip('ابتثجحخدذرزسشصضطظعغفقكلمنهويءأإآؤئىة', ['ʔ', 'b', 't', 'ṯ', 'j', 'ḥ', 'ḵ', 'd', 'ḏ', 'r', 'z', 's', 'š', 'ṣ', 'ḍ', 'ṭ', 'ẓ', 'ʕ', 'ḡ', 'f', 'q', 'k', 'l', 'm', 'n', 'h', 'w', 'y', 'ʔ', 'ʔ', 'ʔ', 'ʔ', 'ʔ', 'ʔ', 'y', 'h']))

# ---- Related verses inside The Quran: shared distinctive words (tf-idf over lemmas) ----
content = {k: Counter(tag(t, 'LEM') for w in morph[k].values() for _, p, t in w if p in 'NV' and tag(t, 'ROOT') and tag(t, 'LEM') not in ('اللَّه', 'قالَ', 'كانَ', 'رَبّ')) for k in en}
df = Counter(l for c in content.values() for l in c)
idf = {l: math.log(6236 / n) for l, n in df.items()}
norm = {k: math.sqrt(sum((c * idf[l]) ** 2 for l, c in v.items())) for k, v in content.items()}
index = defaultdict(list)
for k, v in content.items():
    for l in v: index[l].append(k)
def related(k, limit=2):
    acc = defaultdict(float)
    for l, c in content[k].items():
        for o in index[l]: acc[o] += c * content[o][l] * idf[l] ** 2
    found = []
    for o, x in acc.items():
        if o == k or (o[0] == k[0] and abs(o[1] - k[1]) < 3): continue
        if o[0] == k[0] and en[o] == en[k]: continue  # a refrain
        shared = set(content[k]) & set(content[o])
        cos = x / (norm[k] * norm[o])
        if cos >= 0.42 and len(shared) >= 3: found.append((-round(cos, 4), o, sorted(shared, key=lambda l: -idf[l])[:5]))
    return [(o, sh) for _, o, sh in sorted(found)[:limit]]

# ---- Bible parallels ----
aligned = {}
def bible_text(book, c, a, z):
    b = aligned.setdefault(book, load(at('src/data/aligned', slug(book) + '.json'))['verses'])
    return short(' '.join(''.join(w + (' ' if sp else '') for w, sp, _ in b[f'{c}:{v}']['en']).strip() for v in range(a, z + 1)), 200)
def parallels(ref):
    cited = [r for r in cur['cited'].get(ref, '').split('; ') if r]
    for r in cited + [r for r in cur['bible'].get(ref, '').split('; ') if r and r not in cited]:
        book, c, a, z = re.fullmatch(r'(.+) (\d+):(\d+)(?:-(\d+))?', r).groups()
        c, a, z = int(c), int(a), int(z or a)
        yield [book, c, a, c, z, 'Cited here in Maulana Muhammad Ali’s commentary, 1917' if r in cited else 'Parallel in The Bible, chosen for this site', bible_text(book, c, a, z)]
for group in ('bible', 'cited', 'headings'):
    for ref in cur[group]: assert tuple(map(int, ref.split(':'))) in en, ref

# ---- Dates shared with the Bible pages ----
shared_events = {}
for b in bible_slugs:
    p = at('src/data/chapter-meta', b + '.json')
    if os.path.exists(p):
        for ch in load(p).values():
            for e in ch['events']: shared_events[e['id']] = e

has = lambda w, t: re.search(rf'(?<!\w){re.escape(w)}(?!\w)', t)
out_index, stats = [], Counter()
back = defaultdict(lambda: defaultdict(list))  # Bible book -> verse -> the Quran verses that point to it
for s, (title, english) in enumerate(surahs, 1):
    count = max(v for a, v in en if a == s)
    book = {'lang': 'ar', 'verses': {}}
    lex = {'lang': 'ar', 't': {}, 'k': [], 'lex': {}, 'morph': {}}
    combos, xref = {}, {}
    for v in range(1, count + 1):
        words, _, toks, _ = pairs[s, v]
        a = alignments[s, v]
        group = {w: g for g, w in enumerate(sorted({x for x in a if x >= 0}))}
        book['verses'][f'{s}:{v}'] = {
            'en': [[t, int(sp), group.get(x, -1)] + [1] * (j in unsure[s, v]) for j, ((t, sp), x) in enumerate(zip(toks, a))],
            'src': [[w, group.get(i, -1), 1] for i, (w, _) in enumerate(words)],
        }
        stats['en words'] += sum(t[0].isalnum() for t, _ in toks); stats['en aligned'] += sum(x >= 0 for x in a)
        stats['ar words'] += sum(m is not None for _, m in words); stats['ar aligned'] += len(group)
        row = []
        for _, m in words:
            ids = []
            for form, pos, tags in m or []:
                # no card for "the", nor for the l and k inside "that" (dhālika)
                if 'DET' in tags or 'DIST' in tags or 'ADDR' in tags: continue
                lemma, rt, desc = tag(tags, 'LEM'), tag(tags, 'ROOT'), describe(pos, tags)
                person = next((t for t in tags if t in PRONOUN), '') if 'PRON' in tags else ''
                key = f'{pos}:{lemma or form}{":" + person if person else ""}'
                if key not in lex['lex']:
                    if person: hit = (9, '', [PRONOUN[person]])
                    elif (pos, bare(lemma)) in SMALL: hit = (9, SMALL[pos, bare(lemma)][0], [SMALL[pos, bare(lemma)][1]])
                    elif (pos == 'P' or 'REL' in tags) and bare(lemma) in PARTICLE: hit = (9, PARTICLE[bare(lemma)][0], [PARTICLE[bare(lemma)][1]])
                    else: hit = look_up(lemma or form, pos, 'PN' in tags)
                    lex['lex'][key] = [lemma or form, hit[1] if hit else '', short(hit[2][0], 90) if hit else '', short('; '.join(hit[2][1:]), 220) if hit else '']
                    stats['lemmas'] += 1; stats['with meaning'] += bool(hit)
                root_key = ''
                if rt:
                    root_key = 'root:' + rt
                    lex['lex'].setdefault(root_key, [' '.join(rt), '-'.join(TR.get(c, c) for c in rt), '', ''])
                lex['morph'].setdefault(desc, desc)
                combo = (key, desc, root_key)
                if combo not in combos: combos[combo] = len(combos); lex['k'].append(list(combo))
                ids.append(combos[combo])
            row.append(ids[0] if len(ids) == 1 else ids)
        lex['t'][f'{s}:{v}'] = row
        refs = list(parallels(f'{s}:{v}'))
        stats['bible refs'] += len(refs)
        for book_, c, a, _, z, why, _ in refs: back[book_][f'{c}:{a}'].append((s, v, z, why))
        for (rs, rv), sh in related((s, v)):
            refs.append([name(rs), rs, rv, rs, rv, 'Shares the words ' + '، '.join(sh), short(en[rs, rv], 200), 'quran'])
            stats['quran refs'] += 1
        if refs: xref[f'{s}:{v}'] = refs

    places = []
    for p in cur['places']:
        listed = {int(r.split(':')[1]) for r in p['verses'] if int(r.split(':')[0]) == s}
        named = {v for v in range(1, count + 1) if any(has(w, en[s, v]) for w in p['match'])}
        if s == 1: assert not named
        for v in listed:
            if not any(has(w, en[s, v]) for w in p['match'] + p['words']): print(f'  note: {p["id"]} {s}:{v} links the section, no word found')
        if listed | named:
            places.append({'id': 'q-' + p['id'], 'name': p['name'], 'names': p['match'] + (p['words'] if listed else []), 'type': None, 'lat': p['lat'], 'lon': p['lon'], 'verses': sorted(listed | named)})
    meccan = cur['meccan'][s - 1]
    revealed = next(p for p in cur['places'] if p['id'] == ('mecca' if meccan else 'medina'))
    if not any(p['id'] == 'q-' + revealed['id'] for p in places):
        places.append({'id': 'q-' + revealed['id'], 'name': revealed['name'], 'names': [], 'type': None, 'lat': revealed['lat'], 'lon': revealed['lon'], 'verses': [1]})
    events = [{'id': 'q-revealed', 'title': f'Revealed in {"Mecca" if meccan else "Medina"}, number {cur["order"][s - 1]} in the traditional order', 'start': '610' if meccan else '622', 'duration': '13Y' if meccan else '11Y', 'verses': [1]}]
    for e in cur['events']:
        vs = sorted(int(r.split(':')[1]) for r in e['verses'] if int(r.split(':')[0]) == s)
        if vs:
            d = shared_events[e['theographic']] if 'theographic' in e else e
            events.append({'id': 'q-' + e['id'], 'title': e['title'], 'start': d['start'], 'duration': d['duration'], 'verses': vs})
    for x in places + events: assert all(v <= count for v in x['verses']), (s, x)

    sections = [{'c': s, 'v': int(r.split(':')[1]), 'title': h} for r, h in cur['headings'].items() if r.startswith(f'{s}:')] or [{'c': s, 'v': 1, 'title': english}]
    out_index.append({'book': title, 'n': s, 'english': english, 'chapters': [count], 'sections': sections})
    dump(book, 'src/data/aligned', slug(title) + '.json')
    dump({str(s): {'places': places, 'events': events}}, 'src/data/chapter-meta', slug(title) + '.json')
    dump(lex, 'public/lex', slug(title) + '.json')
    dump(xref, 'public/xref', slug(title) + '.json')
dump(out_index, 'public/quran-index.json')

# ---- The same parallels seen from The Bible (run again after scripts/build-xref.py, which rewrites these files) ----
for b in load(at('public/bible-index.json')):
    path = f'public/xref/{slug(b["book"])}.json'
    old = load(at(path))
    new = {k: [r for r in refs if len(r) < 8] for k, refs in old.items()}  # drop the links of an earlier run
    new = {k: refs for k, refs in new.items() if refs}
    for k, links in back[b['book']].items():
        c, a = k.split(':')
        for s, v, z, why in sorted(links, key=lambda x: (not x[3].startswith('Cited'), x[:2])):
            passage = f'{b["book"]} {k}' + (f'–{z}' if z > int(a) else '')
            note = f'{passage} is cited at this verse in Maulana Muhammad Ali’s commentary, 1917' if why.startswith('Cited') else f'Parallel to {passage}, chosen for this site'
            new.setdefault(k, []).append([name(s), s, v, s, v, note, short(en[s, v], 200), 'quran'])
            stats['links back from The Bible'] += 1
    if new != old: dump(new, path)
print(dict(stats))
