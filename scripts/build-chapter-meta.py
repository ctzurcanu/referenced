"""Per-chapter places and events from Theographic (CC BY-SA 4.0).
Usage: python3 -I scripts/build-chapter-meta.py <theographic/json> <bible-index.json> <out dir>
Writes <out>/<book-slug>.json = {"<chapter>": {"places": [...], "events": [...]}}."""
import json, os, re, sys
src, index_path, out = sys.argv[1:4]
load = lambda n: json.load(open(os.path.join(src, n + '.json')))
books = {b['id']: b['fields']['bookName'] for b in load('books')}
books = {k: ('Song of Songs' if v == 'Song of Solomon' else v) for k, v in books.items()}
index = json.load(open(index_path))
known = {b['book'] for b in index}
slug = lambda b: re.sub(r'[^a-z0-9]+', '-', b.lower()).strip('-')
verses = {}
for v in load('verses'):
    f = v['fields']
    b, c, n = f['osisRef'].split('.')
    verses[v['id']] = (books[f['book'][0]], int(c), int(n))
meta = {}
def chap(b, c):
    return meta.setdefault(b, {}).setdefault(str(c), {'places': [], 'events': []})
for p in load('places'):
    f = p['fields']
    lat, lon = f.get('latitude'), f.get('longitude')
    names = [x for x in {f.get('displayTitle'), f.get('esvName'), f.get('kjvName')} if x]
    names = sorted({re.sub(r'\s*\(.*\)$', '', x) for x in names}, key=len, reverse=True)
    by = {}
    for vid in f.get('verses', []):
        if vid in verses:
            b, c, n = verses[vid]
            by.setdefault((b, c), []).append(n)
    for (b, c), ns in by.items():
        chap(b, c)['places'].append({'id': f['slug'], 'name': re.sub(r'\s*\(.*\)$', '', f['displayTitle']), 'names': names,
            'type': f.get('featureType'), 'lat': float(lat) if lat else None, 'lon': float(lon) if lon else None, 'verses': sorted(set(ns))})
for e in load('events'):
    f = e['fields']
    by = {}
    for vid in f.get('verses', []):
        if vid in verses:
            b, c, n = verses[vid]
            by.setdefault((b, c), []).append(n)
    for (b, c), ns in by.items():
        chap(b, c)['events'].append({'id': 'ev%d' % f['eventID'], 'title': f['title'], 'start': f['startDate'].lstrip('0') if not f['startDate'].startswith('-') else f['startDate'],
            'duration': f.get('duration', ''), 'verses': sorted(set(ns))})
os.makedirs(out, exist_ok=True)
for b, d in meta.items():
    if b not in known: print('skip', b); continue
    for c in d.values():
        c['places'].sort(key=lambda p: (p['verses'][0], p['name']))
        c['events'].sort(key=lambda p: (p['verses'][0], p['title']))
    json.dump(d, open(os.path.join(out, slug(b) + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(meta))
