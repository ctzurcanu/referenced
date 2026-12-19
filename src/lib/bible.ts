/**
 * Bible text by reference, e.g. "Acts 13:13-14, 33-35; 14:1".
 * English: Berean Standard Bible (public domain), word-aligned to the Greek (SBLGNT, CC BY 4.0)
 * and Hebrew (WLC) by Clear-Bible/Alignments (CC BY 4.0). Built by scripts/build-aligned.py.
 * The surahs of The Quran are books too, e.g. "Al-Baqarah 2:255" (built by scripts/build-quran.py).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

/** English token: [text, space after (1/0), alignment group (-1 = none), 1 if the alignment is a computed guess] */
export type EnToken = [string, number, number, number?];
/** Source token: [text, alignment group, space after] */
export type SrcToken = [string, number, number];
export type Verse = { chapter: number; verse: number; text: string; en: EnToken[]; src: SrcToken[] };
type BookFile = { lang: 'grc' | 'hbo' | 'ar'; verses: Record<string, { en: EnToken[]; src: SrcToken[] }> };

export const bookSlug = (book: string) => book.toLowerCase().replace(/\s+/g, '-');
const cache = new Map<string, BookFile>();

export function bookData(book: string): BookFile {
	const slug = bookSlug(book);
	let d = cache.get(slug);
	if (!d) {
		try {
			d = JSON.parse(readFileSync(join(process.cwd(), 'src/data/aligned', `${slug}.json`), 'utf8')) as BookFile;
		} catch {
			throw new Error(`Unknown book "${book}" (no src/data/aligned/${slug}.json)`);
		}
		cache.set(slug, d);
	}
	return d;
}

export const joinEn = (t: EnToken[]) => t.map(([w, s]) => w + (s ? ' ' : '')).join('').trimEnd();

/** Parse "Book C:V-V, V-V; C:V" into verse lists. Returns null if the ref is malformed. */
export function parseRef(ref: string) {
	const m = ref.trim().match(/^(.+?)\s+(\d+:.*)$/);
	if (!m) return null;
	const book = m[1] === 'Psalm' ? 'Psalms' : m[1];
	const ranges: { chapter: number; from: number; to: number }[] = [];
	let chapter = 0;
	for (const part of m[2].split(/[;,]/).map((s) => s.trim()).filter(Boolean)) {
		const p = part.match(/^(?:(\d+):)?(\d+)(?:-(\d+))?$/);
		if (!p) return null;
		if (p[1]) chapter = Number(p[1]);
		if (!chapter) return null;
		const from = Number(p[2]);
		ranges.push({ chapter, from, to: p[3] ? Number(p[3]) : from });
	}
	return { book, ranges };
}

/** Verses for a reference, in groups; each group is a contiguous run. */
export function lookup(ref: string, opts: { skipMissing?: boolean } = {}): Verse[][] {
	const parsed = parseRef(ref);
	if (!parsed) throw new Error(`Malformed Bible reference "${ref}"`);
	const d = bookData(parsed.book);
	return parsed.ranges.map(({ chapter, from, to }) => {
		const out: Verse[] = [];
		for (let v = from; v <= to; v++) {
			const row = d.verses[`${chapter}:${v}`];
			if (!row && opts.skipMissing) continue;
			if (!row) throw new Error(`Verse not found: ${parsed.book} ${chapter}:${v} (in "${ref}")`);
			out.push({ chapter, verse: v, text: joinEn(row.en), en: row.en, src: row.src });
		}
		return out;
	});
}
