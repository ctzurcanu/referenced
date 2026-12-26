/**
 * Markdown marks for study surfaces: `[some words]{#id}` becomes a mark (a tinted, linkable run of words)
 * with that id, which a surface's links can join to other items (map places, image regions, time, text).
 * The words may hold formulas: `[energy $E = mc^2$]{#id}`.
 */
import { visit, SKIP } from 'unist-util-visit';

export const MARK = /\[([^\]\n]+)\]\{#([A-Za-z][\w:.-]*)\}/g;
/** Only the end of a mark, with its id: enough to list the ids in a file, whatever brackets a formula has. */
export const MARK_ID = /\]\{#([A-Za-z][\w:.-]*)\}/g;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** Marks around formulas: a formula is a node of its own, so such a mark opens in one text and closes in a later one. */
function markFormulas(parent) {
	const kids = parent.children;
	for (let i = 0; i < kids.length; i++) {
		const open = kids[i].type === 'text' && kids[i].value.match(/\[([^[\]\n]*)$/);
		if (!open) continue;
		let j = i + 1;
		while (j < kids.length && (kids[j].type === 'inlineMath' || (kids[j].type === 'text' && !/[[\]\n]/.test(kids[j].value)))) j++;
		const close = j > i + 1 && kids[j]?.type === 'text' && kids[j].value.match(/^([^[\]\n]*)\]\{#([A-Za-z][\w:.-]*)\}/);
		if (!close) continue;
		const text = (value) => (value ? [{ type: 'text', value }] : []);
		const mark = {
			type: 'mark',
			data: { hName: 'span', hProperties: { className: ['node', 'mark'], 'data-node': close[2], tabindex: '0' } },
			children: [...text(open[1]), ...kids.slice(i + 1, j), ...text(close[1])],
		};
		const before = text(kids[i].value.slice(0, open.index));
		kids.splice(i, j - i + 1, ...before, mark, ...text(kids[j].value.slice(close[0].length)));
		i += before.length; // now at the mark; what follows it may open another
	}
}

export default function remarkMarks() {
	return (tree) => {
		visit(tree, (node) => {
			if (node.children?.some((c) => c.type === 'inlineMath')) markFormulas(node);
		});
		visit(tree, 'text', (node, index, parent) => {
			if (!parent || index === undefined || !node.value.includes(']{#')) return;
			const out = [];
			let last = 0;
			for (const m of node.value.matchAll(MARK)) {
				if (m.index > last) out.push({ type: 'text', value: node.value.slice(last, m.index) });
				out.push({ type: 'html', value: `<span class="node mark" data-node="${esc(m[2])}" tabindex="0">${esc(m[1])}</span>` });
				last = m.index + m[0].length;
			}
			if (!out.length) return;
			if (last < node.value.length) out.push({ type: 'text', value: node.value.slice(last) });
			parent.children.splice(index, 1, ...out);
			return [SKIP, index + out.length];
		});
	};
}
