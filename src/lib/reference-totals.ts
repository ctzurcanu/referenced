/**
 * Whole-book totals of the references, by relation type: the same entries the sidebar tree and the
 * column headers count for the text on screen (each cross-reference; a place once per book, an event once per timeline).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { bibleIndex, quranIndex } from './bible-index';
import { bookData, bookSlug } from './bible';
import { bookSurface } from './book-surface';
import { bookPath, signOf } from './scripture';

/** Relation type → number of references. */
export type Totals = Record<string, number>;
export type Part = 'hebrew' | 'new' | 'quran';
/** `words`: matches between a word (or short phrase) and its original; counted apart, not part of `totals`. */
/** `sources`: cross-references each source gives (a key of reference-sources.json); one that several give counts for each of them. */
export type BookTotals = { title: string; href: string; totals: Totals; sources: Totals; words: number };

export const sum = (t: Totals) => Object.values(t).reduce((a, b) => a + b, 0);
export function addUp(list: Totals[]): Totals {
	const out: Totals = {};
	for (const t of list) for (const [type, n] of Object.entries(t)) out[type] = (out[type] ?? 0) + n;
	return out;
}

function countBook(book: string, chapters: number[], sections: { c: number; v: number; title: string }[], first?: number): { totals: Totals; sources: Totals } {
	const out: Totals = {};
	const sources: Totals = {};
	const seen = new Set<string>();
	for (const l of bookSurface(book, chapters, sections, first).links) {
		const key = `${l.type}|${l.to}`;
		if (seen.has(key)) continue;
		seen.add(key);
		out[l.type] = (out[l.type] ?? 0) + 1;
	}
	const { verses } = bookData(book);
	const xref: Record<string, [string, number, number, number, number, string, string?, (string | 0)?, (string | 0)?, number?][]> = JSON.parse(readFileSync(join(process.cwd(), 'public/xref', `${bookSlug(book)}.json`), 'utf8'));
	const ids = new Set<string>();
	for (const [verse, refs] of Object.entries(xref)) {
		if (!verses[verse]) continue;
		refs.forEach(([target, , , , , from, , type, id, flags = 0], i) => {
			// Seen from the end it points to (4), it counts only when it comes from another part of the site.
			if (flags & 4 && signOf(target) === signOf(book)) return;
			// A relationship that covers several verses is listed at each of them, under one id.
			const key = id || `${verse}#${i}`;
			if (ids.has(key)) return;
			ids.add(key);
			out[type || 'cross-reference'] = (out[type || 'cross-reference'] ?? 0) + 1;
			for (const s of from) sources[s] = (sources[s] ?? 0) + 1;
		});
	}
	return { totals: out, sources };
}

function countWords(book: string): number {
	let n = 0;
	for (const { en, src } of Object.values(bookData(book).verses)) {
		const original = new Set(src.map(([, group]) => group));
		n += new Set(en.map(([, , group]) => group).filter((group) => group >= 0 && original.has(group))).size;
	}
	return n;
}

const cache = new Map<Part, BookTotals[]>();
/** Every book of a part (or surah of The Quran), in order, with its totals. */
export function partTotals(part: Part): BookTotals[] {
	let list = cache.get(part);
	if (!list) {
		if (part === 'quran')
			list = quranIndex().map((s) => ({ title: `${s.n}. ${s.book}`, href: bookPath(s.book, s.n), ...countBook(s.book, s.chapters, s.sections, s.n), words: countWords(s.book) }));
		else {
			const all = bibleIndex();
			const split = all.findIndex((b) => b.book === 'Matthew');
			list = all
				.slice(...(part === 'hebrew' ? [0, split] : [split]))
				.map((b) => ({ title: b.book, href: bookPath(b.book, 1), ...countBook(b.book, b.chapters, b.sections), words: countWords(b.book) }));
		}
		cache.set(part, list);
	}
	return list;
}
export const partTotal = (part: Part) => sum(addUp(partTotals(part).map((b) => b.totals)));
