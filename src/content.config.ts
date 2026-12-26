import { defineCollection } from 'astro:content';
import { file, glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';

/** A string, or one string per language: { "en": "...", "ro": "..." } */
const localized = z.union([z.string(), z.record(z.string(), z.string())]);
const latLng = z.tuple([z.number(), z.number()]);

const textColumn = z.object({
	kind: z.literal('text'),
	id: z.string(),
	title: localized,
	// Each item is either a Bible reference ("Acts 13:13-14, 33-35") or a Markdown
	// passage file name (without language folder or extension).
	items: z.array(
		z.union([
			z.object({ id: z.string(), ref: z.string(), title: localized.optional() }),
			z.object({ id: z.string(), passage: z.string() }),
			// The body of this surface's own Markdown file (surfaces written as .md).
			z.object({ id: z.string(), body: z.literal(true), title: localized.optional() }),
		]),
	),
});

const mapColumn = z.object({
	kind: z.literal('map'),
	id: z.string(),
	title: localized,
	// Optional: the map fits its items when these are left out.
	center: latLng.optional(),
	zoom: z.number().optional(),
	// "mythic": a stylised map with no real tiles, for texts before datable history.
	style: z.enum(['real', 'mythic']).default('real'),
	// Chapters drawn on the mythical map (book surfaces); items then list the chapters they belong to.
	mythicChapters: z.array(z.number()).default([]),
	// One point = marker, several points = polyline.
	items: z.array(
		z.object({
			id: z.string(),
			label: localized,
			path: z.array(latLng).min(1),
			chapters: z.array(z.number()).optional(),
			mythic: z.boolean().optional(),
		}),
	),
});

const timeItem = z.object({
	id: z.string(),
	label: localized,
	// "45", "45-04", "45-04-01", "45-04-01T10:30:15"; each part after the year is optional.
	// Negative years are BC. Without `end`, the item lasts the period `start` names.
	start: z.union([z.string(), z.number()]),
	end: z.union([z.string(), z.number()]).optional(),
	// Human-readable date shown on hover, e.g. "spring AD 45".
	when: localized.optional(),
});

const timeColumn = z.object({
	kind: z.literal('time'),
	id: z.string(),
	title: localized,
	// "relative": start/end are plain numbers counted in `unit` (e.g. Day 1, Year 130 from creation).
	scale: z.enum(['calendar', 'relative']).default('calendar'),
	unit: localized.optional(),
	items: z.array(timeItem),
	// Optional: separate timelines stacked one after another (e.g. one per chapter), each with its own scale.
	groups: z
		.array(
			z.object({
				id: z.string(),
				title: localized,
				chapter: z.number().optional(),
				// Id of the text item this timeline starts level with (default: the first item of its chapter).
				at: z.string().optional(),
				scale: z.enum(['calendar', 'relative']).default('calendar'),
				unit: localized.optional(),
				items: z.array(timeItem),
			}),
		)
		.optional(),
});

/** The original-language text (Greek NT / Hebrew OT) of the items in a text column, word-aligned to it. */
const originalColumn = z.object({
	kind: z.literal('original'),
	id: z.string(),
	title: localized,
	source: z.string(), // id of the text column it mirrors
	items: z.array(z.never()).default([]),
});

/**
 * Images (e.g. photos of manuscript fragments) with boxed regions that links can join to words.
 * src: a path under public/ (e.g. "texts/p52/recto.jpg") or a full address (https://…); box: [left, top, width, height] as fractions of the image;
 * point: [left, top], where links to the region end (without it, at the edge of the box).
 */
const imageColumn = z.object({
	kind: z.literal('image'),
	id: z.string(),
	title: localized,
	// 2: as wide as two text columns.
	span: z.number().int().min(1).max(2).default(1),
	// false: the boxes of the regions are not drawn.
	boxes: z.boolean().default(true),
	items: z.array(
		z.object({
			id: z.string(),
			src: z.string(),
			caption: localized.optional(),
			credit: z.string().optional(),
			// Width and height in pixels: keeps the picture's room before it loads. Needed for long rows of pictures.
			size: z.tuple([z.number().positive(), z.number().positive()]).optional(),
			// Id of a Markdown mark: the picture stays level with it, without a line. Its text begins there.
			at: z.string().optional(),
			regions: z
				.array(z.object({ id: z.string(), box: z.tuple([z.number(), z.number(), z.number(), z.number()]), label: localized.optional(), point: z.tuple([z.number(), z.number()]).optional() }))
				.default([]),
		}),
	),
});

/** Cross-references: those of the verses in a text column (`source`), loaded on the page from public/xref/, or passages chosen for this surface (`items`). */
const xrefColumn = z.object({
	kind: z.literal('xref'),
	id: z.string(),
	title: localized,
	source: z.string().optional(), // id of the text column whose verses it lists references for
	// "Exodus 25:31-40", and a few words on what it says.
	items: z.array(z.object({ id: z.string(), ref: z.string(), note: localized.optional() })).default([]),
});

/** Years without a number: the days that come back, by the rules in src/data/calendars/ (see src/lib/calendar-rules.ts). */
const calendarColumn = z.object({
	kind: z.literal('calendar'),
	id: z.string(),
	title: localized,
	// Shown with all their days, whose ids are "<calendar>.<day>", e.g. "christian.easter".
	calendars: z.array(z.string()).default([]),
	// Days of this surface's own.
	items: z
		.array(
			z.object({
				id: z.string(),
				name: z.string(),
				kind: z.enum(['feast', 'fast', 'remembrance']).optional(),
				calendar: z.string(),
				on: z.string(),
				days: z.number().int().positive().optional(),
				observed: z.string().optional(),
				also: z.array(z.object({ name: z.string(), on: z.string() })).optional(),
				note: z.string().optional(),
			}),
		)
		.default([]),
});

/** The 3D model of the body from Human Atlas (src/lib/atlas.ts), two text columns wide, and the parts that links can join to words. */
const anatomyColumn = z.object({
	kind: z.literal('anatomy'),
	id: z.string(),
	title: localized,
	model: z.string().default('male-ta98'),
	// true: only the parts in `items`, without the rest of the body; all of them until one is chosen.
	isolate: z.boolean().default(false),
	// What the model's own toolbar offers: model, search, sections, systems, details, open, study, camera, explode, download.
	controls: z.array(z.string()).default(['model', 'search', 'sections', 'systems', 'open']),
	items: z.array(
		z.object({
			id: z.string(),
			label: localized,
			latin: z.string().optional(),
			// Ids of Human Atlas: `select` in the address of its page when the part is chosen there.
			select: z.array(z.string()).min(1),
			view: z.enum(['three-quarter', 'front', 'back', 'side', 'right', 'superior', 'inferior']).default('three-quarter'),
			// Systems drawn faintly around the part.
			around: z.array(z.string()).default(['skeletal']),
			// Needed for parts of the skin, which are hidden otherwise.
			skin: z.boolean().default(false),
			// Hides what lies below a level of the part (above it with `flip`), from 0 at its bottom to 1 at its top.
			cut: z.object({ plane: z.enum(['axial', 'sagittal', 'coronal']), at: z.number().min(0).max(1), flip: z.boolean().default(false) }).optional(),
		}),
	),
});

export const collections = {
	docs: defineCollection({ loader: docsLoader(), schema: docsSchema() }),

	/** Short Markdown texts shown as rectangles in text columns, one folder per language. */
	passages: defineCollection({
		loader: glob({ pattern: '**/*.md', base: './src/content/passages' }),
		schema: z.object({ title: z.string() }),
	}),

	/** Semantic relationship types used to group links. */
	relations: defineCollection({
		loader: file('./src/data/relations.json'),
		// Relation types form a tree: entries with `parent` are leaves used by links,
		// entries without `color` are groups.
		schema: z.object({
			label: localized,
			parent: z.string().optional(),
			/** What the link is called when seen from the end it points to: "quoted in". */
			inverse: localized.optional(),
			color: z.string().optional(),
			directional: z.boolean().default(true),
		}),
	}),

	/** A study surface: columns of content plus typed links between their items. */
	surfaces: defineCollection({
		// .json, or .md: front matter = the surface, body = the text of a `{ body: true }` item, with `[words]{#id}` marks
		loader: glob({ pattern: '**/*.{json,md}', base: './src/content/surfaces' }),
		schema: z.object({
			title: localized,
			columns: z.array(z.discriminatedUnion('kind', [textColumn, originalColumn, xrefColumn, imageColumn, mapColumn, timeColumn, calendarColumn, anatomyColumn])).min(1),
			// Word-level anchors: a run of one or more words inside a verse, e.g.
			// { "id": "m-psalm", "ref": "Acts 13:33", "text": "the second psalm" }.
			marks: z
				.array(
					z.object({
						id: z.string(),
						ref: z.string(),
						text: z.string(),
						occurrence: z.number().int().positive().default(1),
					}),
				)
				.default([]),
			links: z.array(
				z.object({ from: z.string(), to: z.string(), type: z.string(), note: localized.optional() }),
			),
		}),
	}),
};
