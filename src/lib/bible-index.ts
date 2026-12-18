/** Book list, chapter sizes and section headings (headings from the public-domain Berean Standard Bible). */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export type BookIndex = { book: string; chapters: number[]; sections: { c: number; v: number; title: string }[] };

export const bookSlug = (book: string) => book.toLowerCase().replace(/\s+/g, '-');

let cache: BookIndex[] | undefined;
export function bibleIndex(): BookIndex[] {
	cache ??= JSON.parse(readFileSync(join(process.cwd(), 'public/bible-index.json'), 'utf8'));
	return cache!;
}
