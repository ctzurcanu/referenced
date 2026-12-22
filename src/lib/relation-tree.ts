/** The relation types as a tree (src/data/relations.json): parents without a parent of their own come first. */
import { getCollection } from 'astro:content';

export type RelationTree = { id: string; label: string; color?: string; directional: boolean; children: RelationTree[] };

export async function relationTree(lang: string): Promise<RelationTree[]> {
	const t = (v: string | Record<string, string>) => (typeof v === 'string' ? v : (v[lang] ?? v.en));
	const relations = await getCollection('relations');
	const nodes = new Map<string, RelationTree>(
		relations.map((r) => [r.id, { id: r.id, label: t(r.data.label), color: r.data.color, directional: r.data.directional, children: [] }]),
	);
	const roots: RelationTree[] = [];
	for (const r of relations) {
		const n = nodes.get(r.id)!;
		const parent = r.data.parent && nodes.get(r.data.parent);
		if (parent) parent.children.push(n);
		else roots.push(n);
	}
	return roots;
}
