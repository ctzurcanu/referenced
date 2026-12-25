// Checks the calendar rules against dates known from elsewhere: `node scripts/test-calendars.ts` (Node 22.18 or later).
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { registry, toDate, toDay, type CalendarDef } from '../src/lib/calendar-rules.ts';

const dir = new URL('../src/data/calendars/', import.meta.url);
const defs: CalendarDef[] = readdirSync(dir).map((f) => JSON.parse(readFileSync(new URL(f, dir), 'utf8')));
/** Calendars that only show what the rules can do. The Persian one is the example in the Guide. */
const guide = readFileSync(new URL('../src/content/docs/docs/referenced-guide.md', import.meta.url), 'utf8');
const persian = guide.match(/```json\n(\{ "id": "persian"[\s\S]*?)```/);
if (persian) defs.push(JSON.parse(persian[1]));
defs.push({
	id: 'coptic',
	title: 'Coptic',
	start: '365 * (y - 1) + floor(y / 4) + 103605',
	months: [...['Thout', 'Paopi', 'Hathor', 'Koiak', 'Tobi', 'Meshir', 'Paremhat', 'Parmouti', 'Pashons', 'Paoni', 'Epip', 'Mesori'].map((name) => ({ name, days: 30 })), { name: 'Epagomenal', days: 'y mod 4 = 3 ? 6 : 5' }],
});
const get = registry(defs);
const iso = (day: number) => toDate(day).toISOString().slice(0, 10);

// Every day from 1900 to 2100 against the browser's own calendars.
const parts = (calendar: string) => {
	const f = new Intl.DateTimeFormat(`en-u-ca-${calendar}`, { day: 'numeric', month: 'numeric', year: 'numeric', timeZone: 'UTC' });
	return (day: number) => Object.fromEntries(f.formatToParts(toDate(day)).map((p) => [p.type, p.value]));
};
for (const [id, intl] of [['christian', 'gregory'], ['hebrew', 'hebrew'], ['islamic', 'islamic-civil'], ['coptic', 'coptic'], ['persian', 'persian']]) {
	if (!defs.some((d) => d.id === id)) continue;
	const read = parts(intl);
	for (let day = toDay(1900, 1, 1); day < toDay(2100, 1, 1); day++) {
		const a = get(id).read(day);
		const b = read(day);
		assert.equal(`${a.y} ${a.d}`, `${parseInt(b.year)} ${b.day}`, `${id} ${iso(day)}`);
	}
	console.log(`${id}: every day of 1900–2099 agrees`);
}

const on = (cal: string, rule: string, y: number, expected: string) => assert.equal(iso(get(cal).run(rule, y)), expected, `${cal}: ${rule} in ${y}`);
for (const [y, west, east] of [[1943, '04-25', '04-25'], [2008, '03-23', '04-27'], [2024, '03-31', '05-05'], [2025, '04-20', '04-20'], [2026, '04-05', '04-12'], [2027, '03-28', '05-02'], [2038, '04-25', '04-25'], [2285, '03-22', '']] as const) {
	on('christian', 'easter', y, `${y}-${west}`);
	if (east) on('christian', 'orthodoxEaster', y, `${y}-${east}`);
}
on('christian', 'nth(-4, Sunday, 25 December)', 2026, '2026-11-29');
on('christian', 'nth(-4, Sunday, 25 December)', 2022, '2022-11-27');
on('christian', 'nth(4, Thursday, November)', 2026, '2026-11-26');
on('christian', 'nth(-1, Monday, June)', 2026, '2026-05-25');
on('christian', 'next("julian", "25 December", 1 January)', 2027, '2027-01-07');
on('hebrew', '14 Adar', 5784, '2024-03-24');
on('hebrew', '16 Nisan + 49', 5786, '2026-05-22');
// Sun and moon: the equinox and solstice, a full moon, and the Chinese new year (the second new moon after the winter solstice, by the usual rule).
on('christian', 'sun(0, 1 March)', 2025, '2025-03-20');
on('christian', 'sun(270, 1 December)', 2025, '2025-12-21');
on('christian', 'moon(0.5, 1 March)', 2026, '2026-03-03');
for (const [y, date] of [[2023, '01-22'], [2024, '02-10'], [2025, '01-29'], [2026, '02-17']] as const)
	on('christian', 'moon(0, moon(0, sun(270, 1 January - 31, 8) + 1, 8) + 1, 8)', y, `${y}-${date}`);
// A fast that would fall on a Sabbath is kept on another day.
assert.equal(iso(get('hebrew').next('9 Av', toDay(2022, 1, 1), 'weekday(day) = Saturday ? day + 1 : day')), '2022-08-07');
for (const bad of ['easter +', '25 Decembre', 'nope', 'nth(0, Sunday, 1 May)', '"x" + 1'])
	assert.throws(() => get('christian').run(bad, 2026), /^Error: Calendar "christian", rule/, bad);
console.log('Easter, weekdays, other calendars, sun, moon and mistakes: as expected');
