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
