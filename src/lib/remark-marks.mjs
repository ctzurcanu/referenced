/**
 * Markdown marks for study surfaces: `[some words]{#id}` becomes a mark (a tinted, linkable run of words)
 * with that id, which a surface's links can join to other items (map places, image regions, time, text).
 */
import { visit, SKIP } from 'unist-util-visit';

export const MARK = /\[([^\]\n]+)\]\{#([A-Za-z][\w:.-]*)\}/g;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export default function remarkMarks() {
	return (tree) => {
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
