/** The calendars of src/data/calendars/. */
import { registry, type CalendarDay, type CalendarDef } from './calendar-rules';

const files = import.meta.glob<CalendarDef>('../data/calendars/*.json', { eager: true, import: 'default' });
export const calendarDefs = Object.values(files);
export const calendar = registry(calendarDefs);

export const dayId = (cal: string, day: string) => `${cal}.${day}`;

/** The days of a calendar, with their full ids. */
export const calendarDays = (id: string): CalendarDay[] => (calendar(id).def.days ?? []).map((d) => ({ ...d, id: dayId(id, d.id) }));

const checked = new Set<string>();
/** Runs a day's rules for a century, so that a mistake in them stops the build. */
export function checkDay(id: string, day: CalendarDay) {
	const key = `${id}|${day.id}`;
	if (checked.has(key)) return;
	checked.add(key);
	const cal = calendar(id);
	const { y } = cal.read(693961); // 1 January 1901
	for (let k = y; k < y + 100; k++) {
		const n = cal.run(day.on, k);
		for (const v of [n, ...(day.observed ? [cal.run(day.observed, k, n)] : []), ...(day.also ?? []).map((a) => cal.run(a.on, k))])
			if (!Number.isInteger(v)) throw new Error(`Calendar "${id}", day "${day.id}": a rule does not give a whole day`);
	}
}
