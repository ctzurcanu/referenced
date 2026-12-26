/**
 * Diagrams: a ```mermaid block is drawn as SVG when the site is built, once in light and once in dark colours;
 * the page shows the one of its theme (src/styles/custom.css). No script and no outside server is involved.
 * A mistake in a diagram is shown in its place, above the text as it was written.
 */
import { createHash } from 'node:crypto';
import mermaid from 'mermaid';
import { visit } from 'unist-util-visit';

const THEMES = { light: 'default', dark: 'dark' };
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

async function draw(source, file, base) {
	const id = `mermaid-${createHash('sha256').update(source).digest('hex').slice(0, 10)}`;
	try {
		let html = '';
		for (const [name, theme] of Object.entries(THEMES)) {
			// The theme is a default: a diagram that names its own keeps it.
			mermaid.initialize({ theme });
			const { svg, width } = await mermaid.render(`${id}-${name}`, source);
			// Links to pages of this site begin with "/"; the published site is in a folder of its own.
			const linked = svg.replace(/ href="\/(?!\/)/g, ` href="${base}`);
			html += `<div class="diagram-${name}" style="--diagram-width:${Math.ceil(width)}px">${linked}</div>`;
		}
		return `<div class="diagram not-content">${html}</div>`;
	} catch (error) {
		console.warn(`[mermaid] ${file.path ?? ''}: ${error.message}`);
		return `<pre class="diagram-error not-content"><strong>${esc(error.message)}</strong>\n\n${esc(source)}</pre>`;
	}
}

// One diagram at a time: the theme is a setting of the whole library, and pages are drawn side by side.
let queue = Promise.resolve();

/** `base`: the folder the site is published in, such as `/referenced`. */
export default function remarkMermaid({ base = '/' } = {}) {
	const folder = base.replace(/\/?$/, '/');
	return async (tree, file) => {
		const blocks = [];
		visit(tree, 'code', (node) => {
			if (node.lang === 'mermaid') blocks.push(node);
		});
		for (const node of blocks) {
			const drawn = (queue = queue.then(() => draw(node.value, file, folder)));
			node.type = 'html';
			node.value = await drawn;
		}
	};
}
