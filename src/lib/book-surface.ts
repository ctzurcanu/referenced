/**
 * Builds a study surface for one Bible book: English (BSB) by section, the original
 * (Hebrew for the OT, Greek for the NT), a map of the places it names and a timeline of
 * its events (Theographic), and the calendars in which days it tells of come back every year. Genesis 1–11 get a mythical map and time counted from creation.
 */
import fs from 'node:fs';
import path from 'node:path';
import { bookData, bookSlug, lookup, parseRef } from './bible';
import { calendarDefs, dayId } from './calendars';
import { signOf } from './scripture';
import mythic from '../data/mythic.json';

type Localized = string | Record<string, string>;
type Place = { id: string; name: string; names: string[]; lat: number | null; lon: number | null; verses: number[] };
type Event = { id: string; title: string; start: string; duration: string; verses: number[] };
type Meta = Record<string, { places: Place[]; events: Event[] }>;

const metaCache = new Map<string, Meta>();
function meta(book: string): Meta {
	const slug = bookSlug(book);
	if (!metaCache.has(slug)) {
		const file = path.join(process.cwd(), 'src/data/chapter-meta', `${slug}.json`);
		metaCache.set(slug, fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {});
	}
	return metaCache.get(slug)!;
}

const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
/** The n-th indexOf occurrence (1-based) of `text` at the first whole-word match, or undefined. */
function findWord(verse: string, text: string): number | undefined {
	const m = new RegExp(`(?<![\\p{L}])${escape(text)}(?![\\p{L}])`, 'u').exec(verse);
	if (!m) return undefined;
	let n = 0;
	for (let at = -1; (at = verse.indexOf(text, at + 1)) !== -1 && at <= m.index; ) n++;
	return n;
}

const yearOf = (start: string) => Number(start.match(/^-?\d+/)![0]);

type Section = { c: number; v: number; title: string };

/**
 * A study surface for a whole book: chapters follow each other in every column.
 * `first`: the number of its first chapter (a surah of The Quran is a book whose one chapter has the surah's number).
 */
export function bookSurface(book: string, chapterSizes: number[], sections: Section[], first = 1) {
	const lang = bookData(book).lang;
	const mythicChapters = book === mythic.book ? Array.from({ length: mythic.lastChapter }, (_, i) => i + 1) : [];
	const isMythic = (c: number) => mythicChapters.includes(c);
	const key = (c: number, v: number) => `${c}:${v}`;
	const text = new Map<string, string>();
	const items: { id: string; c: number; from: number; to: number; ref: string; title: string }[] = [];
	chapterSizes.forEach((count, ci) => {
		const c = ci + first;
		for (const v of lookup(`${book} ${c}:1-${count}`, { skipMissing: true })[0]) text.set(key(c, v.verse), v.text);
		const own = sections.filter((s) => s.c === c);
		const starts = own.length && own[0].v === 1 ? own : [{ c, v: 1, title: `${book} ${c}` }, ...own];
		starts.forEach((s, i) => {
			const to = i + 1 < starts.length ? starts[i + 1].v - 1 : count;
			items.push({ id: `c${c}s${s.v}`, c, from: s.v, to, ref: `${book} ${c}:${s.v}${to > s.v ? `-${to}` : ''}`, title: s.title });
		});
	});
	const sectionOf = (c: number, v: number) => items.findLast((i) => i.c === c && i.from <= v)!.id;

	const marks: { id: string; ref: string; text: string; occurrence: number }[] = [];
	const links: { from: string; to: string; type: string }[] = [];
	const claimed = new Map<string, [number, number][]>();
	const linkSet = new Set<string>();
	const link = (from: string, to: string, type: string) => {
		const k = `${from}>${to}`;
		if (!linkSet.has(k)) linkSet.add(k), links.push({ from, to, type });
	};
	/** Mark `words` in verse c:v and link the mark to `to`; else link the verse's section. */
	function anchor(c: number, v: number, words: string[], to: string, type: string) {
		const vt = text.get(key(c, v));
		for (const w of vt ? words : []) {
			const occ = findWord(vt!, w);
			if (occ === undefined) continue;
			let at = -1;
			for (let n = 0; n < occ; n++) at = vt!.indexOf(w, at + 1);
			const span: [number, number] = [at, at + w.length];
			const taken = claimed.get(key(c, v)) ?? [];
			if (taken.some(([a, b]) => a < span[1] && b > span[0])) continue;
			claimed.set(key(c, v), [...taken, span]);
			const id = `m-${to}-${c}-${v}`;
			marks.push({ id, ref: `${book} ${c}:${v}`, text: w, occurrence: occ });
			return link(id, to, type);
		}
		if (vt) link(sectionOf(c, v), to, type);
	}

	// ---- Map: one item per place and mode (mythic/real), with the chapters it appears in ----
	const mapItems = new Map<string, { id: string; label: Localized; path: [number, number][]; chapters: number[]; mythic: boolean }>();
	const addPlace = (id: string, label: Localized, path: [number, number][], c: number, m: boolean) => {
		const it = mapItems.get(id) ?? { id, label, path, chapters: [], mythic: m };
		if (!it.chapters.includes(c)) it.chapters.push(c);
		mapItems.set(id, it);
	};
	// ---- Time: one group per chapter (in The Quran, per section: a surah is one chapter, some of them very long) ----
	type TimeItem = { id: string; label: Localized; start: string | number; end?: string | number };
	const groups: { id: string; title: Localized; chapter: number; at?: string; scale: 'calendar' | 'relative'; unit?: Localized; items: TimeItem[] }[] = [];

	const bookMeta = meta(book);
	chapterSizes.forEach((_, ci) => {
		const c = ci + first;
		const m = bookMeta[String(c)] ?? { places: [], events: [] };
		const my = isMythic(c);
		if (my && mythic.cosmos.chapters.includes(c))
			for (const k of mythic.cosmos.items) {
				const ms = k.marks.filter(([r]) => Number(r.split(':')[0]) === c);
				if (!ms.length) continue;
				addPlace(`p-${k.id}`, k.label, [k.at as [number, number]], c, true);
				for (const [r, w] of ms) anchor(c, Number(r.split(':')[1]), [w], `p-${k.id}`, 'located-at');
			}
		for (const p of m.places) {
			const override = my ? (mythic.places as Record<string, number[][]>)[p.id] : undefined;
			const pts = (override ?? (p.lat !== null && p.lon !== null ? [[p.lat, p.lon]] : [])) as [number, number][];
			if (!pts.length) continue;
			const id = my ? `p-myth-${p.id}` : `p-${p.id}`;
			addPlace(id, p.name, pts, c, my);
			const names = [...((mythic.aliases as Record<string, string[]>)[p.id] ?? []), ...p.names];
			for (const v of p.verses) anchor(c, v, names, id, 'located-at');
		}

		const g = { id: `t${c}`, title: `${signOf(book)} ${book} ${c}`, chapter: c, scale: 'calendar' as 'calendar' | 'relative', unit: undefined as Localized | undefined, items: [] as TimeItem[] };
		if (my && c === 1) {
			g.scale = 'relative';
			g.unit = { en: 'Day', ro: 'Ziua' };
			g.title = { en: `${signOf(book)} ${book} ${c} · days of creation`, ro: `${signOf(book)} ${book} ${c} · zilele creației` };
			for (const d of mythic.days.items) {
				const [r, w] = d.mark;
				const [dc, v] = r.split(':').map(Number);
				if (dc !== c) continue;
				g.items.push({ id: `day${d.n}`, label: { en: `Day ${d.n}`, ro: `Ziua ${d.n}` }, start: d.n });
				anchor(c, v, [w], `day${d.n}`, 'happened-during');
			}
		} else {
			if (my) {
				g.scale = 'relative';
				g.unit = { en: 'Year', ro: 'Anul' };
				g.title = { en: `${signOf(book)} ${book} ${c} · years from creation`, ro: `${signOf(book)} ${book} ${c} · ani de la creație` };
			}
			for (const e of m.events) {
				const y = yearOf(e.start);
				const n = Number(e.duration.slice(0, -1)) || 1;
				const years = e.duration.endsWith('Y') && n >= 1.5 ? Math.round(n) : 0;
				const id = `e-${e.id}-c${c}`;
				if (my) {
					const am = y - mythic.creationYear;
					g.items.push({ id, label: e.title, start: am, ...(years ? { end: am + years - 1 } : {}) });
				} else {
					let end = y + years - 1;
					if (y < 0 && end >= 0) end += 1; // no year 0
					g.items.push({ id, label: e.title, start: e.start, ...(years ? { end: String(end) } : {}) });
				}
				if (lang !== 'ar') link(sectionOf(c, e.verses[0]), id, 'happened-during');
			}
		}
		if (lang === 'ar')
			for (const s of items) {
				const own = m.events.filter((e) => e.verses.some((v) => v >= s.from && v <= s.to));
				if (!own.length) continue;
				groups.push({
					...g,
					id: `t${s.id}`,
					at: s.id,
					title: `${signOf(book)} ${s.ref}`,
					items: own.map((e) => {
						const { id, label, start, end } = g.items.find((i) => i.id === `e-${e.id}-c${c}`)!;
						const here = `${id}-${s.id}`;
						link(s.id, here, 'happened-during');
						return { id: here, label, start, ...(end === undefined ? {} : { end }) };
					}),
				});
			}
		else if (g.items.length) groups.push(g);
	});

	// ---- Calendar: the days that recall a passage of this book (src/data/calendars/); a calendar that has one is shown whole ----
	const calendars: { id: string; n: number }[] = [];
	for (const def of calendarDefs) {
		let n = 0;
		for (const day of def.days ?? [])
			for (const [ref, words] of day.passages ?? []) {
				const r = parseRef(ref);
				if (r?.book !== book) continue;
				const { chapter: c, from: v } = r.ranges[0];
				if (!text.get(key(c, v))?.includes(words)) throw new Error(`Calendar "${def.id}", day "${day.id}": "${words}" not found in ${ref}`);
				anchor(c, v, [words], dayId(def.id, day.id), 'commemorated-on');
				n++;
			}
		if (n) calendars.push({ id: def.id, n });
	}
	calendars.sort((a, b) => b.n - a.n);

	const columns: unknown[] = [
		{ kind: 'text', id: 'en', title: book, items: items.map(({ id, ref, title }) => ({ id, ref, title })) },
		{
			kind: 'original',
			id: 'orig',
			title: lang === 'ar' ? { en: 'Arabic (Tanzil)', ro: 'Arabă (Tanzil)' } : lang === 'hbo' ? { en: 'Hebrew (WLC)', ro: 'Ebraică (WLC)' } : { en: 'Greek (SBLGNT)', ro: 'Greacă (SBLGNT)' },
			source: 'en',
			items: [],
		},
		{ kind: 'xref', id: 'xref', title: { en: 'Cross-References', ro: 'Trimiteri' }, source: 'en', items: [] },
	];
	if (mapItems.size)
		columns.push({
			kind: 'map',
			id: 'map',
			title: { en: 'Map', ro: 'Hartă' },
			style: 'real',
			mythicChapters,
			items: [...mapItems.values()],
		});
	if (groups.length)
		columns.push({ kind: 'time', id: 'time', title: { en: 'Timeline', ro: 'Cronologie' }, scale: 'calendar', items: [], groups });
	if (calendars.length) columns.push({ kind: 'calendar', id: 'calendar', title: 'Calendar', calendars: calendars.map((c) => c.id), items: [] });
	return { title: book, columns, marks, links };
}
