/** Book list, chapter sizes and section headings (headings from the public-domain Berean Standard Bible). */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export type BookIndex = { book: string; chapters: number[]; sections: { c: number; v: number; title: string }[] };

export const bookSlug = (book: string) => book.toLowerCase().replace(/\s+/g, '-');

/** The Quran: one entry per surah; `n` is its number, used as the chapter in references ("Al-Baqarah 2:255"). */
export type SurahIndex = BookIndex & { n: number; english: string };
let quran: SurahIndex[] | undefined;
export function quranIndex(): SurahIndex[] {
	quran ??= JSON.parse(readFileSync(join(process.cwd(), 'public/quran-index.json'), 'utf8'));
	return quran!;
}

let cache: BookIndex[] | undefined;
export function bibleIndex(): BookIndex[] {
	cache ??= JSON.parse(readFileSync(join(process.cwd(), 'public/bible-index.json'), 'utf8'));
	return cache!;
}
