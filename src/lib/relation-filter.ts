/** Which relation types are hidden, shared between the sidebar tree and study surfaces. */
export const HIDDEN_KEY = 'rfr:hidden-relations';
export const HIDDEN_EVENT = 'rfr:relations-changed';

export function readHidden(): Set<string> {
	try {
		return new Set(JSON.parse(localStorage.getItem(HIDDEN_KEY) ?? '[]'));
	} catch {
		return new Set();
	}
}

export function writeHidden(hidden: Set<string>) {
	localStorage.setItem(HIDDEN_KEY, JSON.stringify([...hidden]));
	window.dispatchEvent(new Event(HIDDEN_EVENT));
}

/** How many entries of each relation type belong to the text now shown: published by the study surfaces, read by the sidebar tree. */
export const COUNTS_EVENT = 'rfr:relation-counts';
const countsBySurface = new Map<Element, Map<string, number>>();

export function publishCounts(surface: Element, counts: Map<string, number>) {
	const old = countsBySurface.get(surface);
	if (old && old.size === counts.size && [...counts].every(([type, n]) => old.get(type) === n)) return;
	countsBySurface.set(surface, counts);
	window.dispatchEvent(new Event(COUNTS_EVENT));
}

export function readCount(type: string): number {
	let n = 0;
	for (const counts of countsBySurface.values()) n += counts.get(type) ?? 0;
	return n;
}
