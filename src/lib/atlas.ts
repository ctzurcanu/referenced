/** Human Atlas (github.com/ctzurcanu/human-atlas), the 3D model of the body in Anatomy columns: the addresses of its views. */
export const ATLAS = 'https://ctzurcanu.github.io/human-atlas/';

export type AtlasPart = { id: string; label: string; latin?: string; select: string[]; view: string; around: string[] };
export type AtlasColumn = { model: string; controls: string[]; items: AtlasPart[] };

/** The model turned to a part, or the whole body. */
export function atlasUrl({ model, controls }: AtlasColumn, part?: AtlasPart, focus = true) {
	const q = new URLSearchParams({ model, embed: '1', ui: controls.join(',') });
	if (part) {
		for (const id of part.select) q.append('select', id);
		q.set('view', part.view);
		q.set('layers', part.around.join(','));
		q.set('context', '0.18');
		q.set('skin', '0');
		if (focus) q.set('focus', '1');
	}
	return `${ATLAS}?${q}`;
}
