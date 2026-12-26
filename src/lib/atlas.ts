/** Human Atlas (github.com/ctzurcanu/human-atlas), the 3D model of the body in Anatomy columns: the addresses of its views. */
export const ATLAS = 'https://ctzurcanu.github.io/human-atlas/';

export type AtlasPart = { id: string; label: string; latin?: string; select: string[]; view: string; around: string[]; skin: boolean; cut?: { plane: string; at: number; flip: boolean } };
export type AtlasColumn = { model: string; isolate: boolean; controls: string[]; items: AtlasPart[] };

/** The model turned to a part, or the whole body. A column that isolates shows the part alone, or all its parts together. */
export function atlasUrl({ model, controls, isolate, items }: AtlasColumn, part?: AtlasPart, focus = true) {
	// A cut opens the Sections panel over the model when its button is offered.
	const ui = items.some((i) => i.cut) ? controls.filter((c) => c !== 'sections') : controls;
	const q = new URLSearchParams({ model, embed: '1', ui: ui.join(',') });
	const select = part?.select ?? (isolate ? [...new Set(items.flatMap((i) => i.select))] : []);
	if (select.length) {
		for (const id of select) q.append('select', id);
		q.set('view', part?.view ?? 'three-quarter');
		q.set('layers', isolate ? '' : part!.around.join(','));
		if (isolate) q.set('isolate', '1');
		q.set('context', '0.18');
		q.set('skin', (part ? part.skin : items.some((i) => i.skin)) ? '1' : '0');
		if (part?.cut) {
			q.set('cut', part.cut.plane);
			q.set('slice', String(part.cut.at));
			if (part.cut.flip) q.set('flip', '1');
		}
		if (focus) q.set('focus', '1');
	}
	return `${ATLAS}?${q}`;
}
