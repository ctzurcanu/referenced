/**
 * Whole-book totals of the references, by relation type: the same entries the sidebar tree and the
 * column headers count for the text on screen (each cross-reference; a place once per book, an event once per timeline).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { bibleIndex, quranIndex } from './bible-index';
import { bookData, bookSlug } from './bible';
import { bookSurface } from './book-surface';
import { bookPath } from './scripture';

/** Relation type → number of references. */
export type Totals = Record<string, number>;
export type Part = 'hebrew' | 'new' | 'quran';
/** `words`: matches between a word (or short phrase) and its original; counted apart, not part of `totals`. */
export type BookTotals = { title: string; href: string; totals: Totals; words: number };

export const sum = (t: Totals) => Object.values(t).reduce((a, b) => a + b, 0);
export function addUp(list: Totals[]): Totals {
	const out: Totals = {};
	for (const t of list) for (const [type, n] of Object.entries(t)) out[type] = (out[type] ?? 0) + n;
	return out;
}

function countBook(book: string, chapters: number[], sections: { c: number; v: number; title: string }[], first?: number): Totals {
	const out: Totals = {};
	const seen = new Set<string>();
	for (const l of bookSurface(book, chapters, sections, first).links) {
		const key = `${l.type}|${l.to}`;
		if (seen.has(key)) continue;
		seen.add(key);
		out[l.type] = (out[l.type] ?? 0) + 1;
	}
	const { verses } = bookData(book);
	const xref: Record<string, unknown[][]> = JSON.parse(readFileSync(join(process.cwd(), 'public/xref', `${bookSlug(book)}.json`), 'utf8'));
	// A relationship that covers several verses is listed at each of them, under one id (r[8]).
	out['cross-reference'] = new Set(Object.entries(xref).flatMap(([verse, refs]) => (verses[verse] ? refs.map((r, i) => r[8] ?? `${verse}#${i}`) : []))).size;
	return out;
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
			list = quranIndex().map((s) => ({ title: `${s.n}. ${s.book}`, href: bookPath(s.book, s.n), totals: countBook(s.book, s.chapters, s.sections, s.n), words: countWords(s.book) }));
		else {
			const all = bibleIndex();
			const split = all.findIndex((b) => b.book === 'Matthew');
			list = all
				.slice(...(part === 'hebrew' ? [0, split] : [split]))
				.map((b) => ({ title: b.book, href: bookPath(b.book, 1), totals: countBook(b.book, b.chapters, b.sections), words: countWords(b.book) }));
		}
		cache.set(part, list);
	}
	return list;
}
export const partTotal = (part: Part) => sum(addUp(partTotals(part).map((b) => b.totals)));
