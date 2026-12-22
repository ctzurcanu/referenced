/** Links to a verse on other sites, from src/data/verse-sources.json. */
import data from '../data/verse-sources.json';
import numberings from '../data/verse-numbering.json';
import { SIGN, signOf } from './scripture';

type Source = {
	name: string;
	languages: string[];
	/** hebrew, new, quran, or names of single books */
	texts: string[];
	url: string;
	books?: string;
	space?: string;
	lowercase?: boolean;
	numbering?: string;
};
const sources: Source[] = data.sources;
const languageNames = data.languageNames as Record<string, Record<string, string>>;
const bookNames = data.bookNames as Record<string, Record<string, string>>;

/** The number of an English verse in another numbering; rules read "32:1-32=32:2". */
function renumber(numbering: string, book: string, chapter: number, verse: number): [number, number] {
	const rules = (numberings as unknown as Record<string, Record<string, string[]>>)[numbering]?.[book] ?? [];
	for (const rule of rules) {
		const [c, from, to, c2, v2] = rule.match(/^(\d+):(\d+)(?:-(\d+))?=(\d+):(\d+)$/)!.slice(1).map(Number);
		if (c === chapter && verse >= from && verse <= (to || from)) return [c2, v2 + verse - from];
	}
	return [chapter, verse];
}

export function verseLinks(book: string, chapter: number, verse: number, lang = 'en') {
	const sign = signOf(book);
	const names = new Intl.DisplayNames([lang], { type: 'language' });
	const languageName = (code: string) => languageNames[code]?.[lang] ?? languageNames[code]?.en ?? names.of(code) ?? code;
	return sources
		.filter((s) => s.texts.some((t) => t === book || SIGN[t as keyof typeof SIGN] === sign))
		.map((s) => {
			const [c, v] = s.numbering ? renumber(s.numbering, book, chapter, verse) : [chapter, verse];
			let name = (s.books && bookNames[s.books]?.[book]) || book;
			if (s.lowercase) name = name.toLowerCase();
			if (s.space !== undefined) name = name.replaceAll(' ', s.space);
			const values: Record<string, string> = { book: encodeURIComponent(name), chapter: String(c), verse: String(v) };
			return { name: s.name, languages: s.languages.map(languageName).join(', '), href: s.url.replace(/\{(book|chapter|verse)\}/g, (_, k) => values[k]) };
		});
}
