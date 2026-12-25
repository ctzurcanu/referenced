/** On the page: the days of a calendar column on the sheet of a year, in any of its calendars. */
import { dateBackground, KINDS, registry, toDate, toDay, weekday, type DayKind } from './calendar-rules';
import { calendarDefs } from './calendars';

const get = registry(calendarDefs);
const gregorianFormat = new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
const gregorianDate = (day: number) => gregorianFormat.format(toDate(day)).replace(',', '');
const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
/** The calendar whose dates everyone knows. */
const COMMON = 'christian';

const element = (tag: string, className: string, text = '') => {
	const el = document.createElement(tag);
	el.className = className;
	el.textContent = text;
	return el;
};

/** A day of the column, and the card with its details. */
type Card = { el: HTMLElement; id: string; calendar: string; name: string; kind: DayKind };

export function calendarSheet(column: HTMLElement) {
	const now = new Date();
	const today = toDay(now.getFullYear(), now.getMonth() + 1, now.getDate());
	const sheet = column.querySelector<HTMLElement>('.cal-year')!;
	const cards: Card[] = [...column.querySelectorAll<HTMLElement>('[data-on]')].map((el) => ({
		el,
		id: el.dataset.node!,
		calendar: el.dataset.calendar!,
		name: el.querySelector('.cal-name')!.textContent!,
		kind: el.dataset.dayKind as DayKind,
	}));
	/** Day → what its card says in the year shown. */
	let inYear = new Map<string, { date: string; says: string }>();

	/** One year as one sheet: the months' names on the left, the seven days of the week beside them. */
	function show(id: string, year: number) {
		const shown = get(id);
		const from = shown.start(year);
		const to = shown.start(year + 1) - 1;
		const dateIn = (cal: typeof shown, day: number, withYear = false) => {
			const { y, month, d } = cal.read(day);
			return `${d} ${month.name}${withYear ? ` ${y}` : ''}`;
		};
		inYear = new Map();
		const absent: Card[] = [];
		const onDay = new Map<number, { card: Card; begins: boolean; days: number }[]>();
		for (const card of cards) {
			const { on, observed, length, also } = card.el.dataset;
			const cal = get(card.calendar);
			const days = Number(length ?? 1);
			const found = cal.between(on!, from, to, observed, days);
			for (const day of found)
				for (let d = Math.max(day, from); d <= Math.min(day + days - 1, to); d++) (onDay.get(d) ?? onDay.set(d, []).get(d)!).push({ card, begins: d === day, days });
			const range = (day: number) => {
				if (days < 2) return dateIn(shown, day);
				const [a, b] = [shown.read(day), shown.read(day + days - 1)];
				return a.month.index === b.month.index ? `${a.d}–${b.d} ${a.month.name}` : `${dateIn(shown, day)} – ${dateIn(shown, day + days - 1)}`;
			};
			// A day of one calendar can come twice in a year of another, or not at all.
			const at = found.find((day) => day >= from) ?? found[0];
			const others = found.filter((day) => day !== at);
			const about = cal.def.approximate && card.calendar !== id ? 'about ' : '';
			const says: string[] = [];
			if (at !== undefined) {
				const common = id === COMMON ? WEEKDAYS[weekday(at)] : `${cal.def.approximate ? 'about ' : ''}${gregorianDate(at)}`;
				says.push(`${common}${cal.def.evening ? ', from the evening before' : ''}`);
				if (card.calendar !== id && card.calendar !== COMMON) says.push(dateIn(cal, at, true));
			}
			if (others.length) says.push(`also ${others.map((day) => (day < from ? `from ${dateIn(shown, day, true)}` : range(day))).join(', ')}`);
			for (const a of JSON.parse(also ?? '[]') as { name: string; on: string }[])
				for (const day of cal.between(a.on, from, to)) says.push(`${a.name} ${id === COMMON ? `${WEEKDAYS[weekday(day)]} ` : ''}${dateIn(shown, day)}`);
			inYear.set(card.id, { date: at === undefined ? `Not in ${year}` : about + range(at), says: says.join(' · ') });
			if (at === undefined) absent.push(card);
		}
		const mark = (cell: HTMLElement, here: Card[], main: Card) => {
			cell.dataset.days = here.map((c) => c.id).join(' ');
			cell.dataset.day = main.id;
			cell.tabIndex = 0;
			cell.style.background = dateBackground(here.map((c) => c.kind));
		};
		const grid = element('div', 'cal-sheet');
		grid.append(element('i', 'corner'), ...['M', 'T', 'W', 'T', 'F', 'S', 'S'].map((name) => element('i', '', name)));
		let row = 1;
		for (const month of shown.months(year)) {
			for (let n = 1; n <= month.days; n++) {
				const day = month.start + n - 1;
				const place = (weekday(day) + 6) % 7;
				if (n === 1 || !place) row++;
				if (n === 1) {
					const name = element('b', '', shown.def.months[month.index].short ?? month.name);
					name.style.gridRow = String(row);
					grid.append(name);
				}
				const cell = element('span', '', String(n));
				cell.style.gridArea = `${row} / ${place + 2}`;
				if (n === 1 || !place) cell.dataset.crumb = `${year} › ${month.name} › ${n}`;
				const here = onDay.get(day);
				if (here) {
					mark(cell, here.map((x) => x.card), (here.find((x) => x.begins) ?? [...here].sort((a, b) => a.days - b.days)[0]).card);
					cell.setAttribute('aria-label', `${n} ${month.name}: ${here.map((x) => x.card.name).join(', ')}`);
				} else if (id !== COMMON) cell.title = gregorianDate(day);
				if (day === today) cell.classList.add('today');
				grid.append(cell);
			}
		}
		sheet.replaceChildren(grid);
		if (absent.length) {
			const list = element('div', 'cal-absent', `Not in ${year}: `);
			for (const card of absent) {
				const name = element('span', '', card.name);
				mark(name, [card], card);
				list.append(name);
			}
			sheet.append(list);
		}
	}

	// ---- The details of a date: shown while it is pointed at; a click keeps them open, so that their links can be followed ----
	const tip = element('div', 'cal-tip column-calendar');
	tip.hidden = true;
	document.body.append(tip);
	let kept: HTMLElement | null = null;
	const close = () => ((kept = null), (tip.hidden = true), tip.classList.remove('kept'));
	const cellAt = (e: Event) => (e.target as HTMLElement).closest<HTMLElement>('[data-days]');
	function open(cell: HTMLElement) {
		tip.replaceChildren(
			...cell.dataset.days!.split(' ').map((id) => {
				const card = cards.find((c) => c.id === id)!;
				const copy = card.el.cloneNode(true) as HTMLElement;
				for (const name of ['data-node', 'data-crumb', 'title', 'tabindex']) copy.removeAttribute(name);
				copy.classList.remove('node', 'active');
				copy.style.borderInlineStart = `0.35rem solid ${KINDS[card.kind].color}`;
				copy.querySelector('b')!.textContent = inYear.get(id)!.date;
				copy.querySelector('.cal-next')!.textContent = inYear.get(id)!.says;
				copy.querySelector('.cal-next')!.prepend(element('div', '', KINDS[card.kind].label));
				return copy;
			}),
		);
		tip.hidden = false;
		const r = cell.getBoundingClientRect();
		const left = Math.min(Math.max(4, r.left + r.width / 2 - tip.offsetWidth / 2), innerWidth - tip.offsetWidth - 4);
		const top = r.bottom + 6 + tip.offsetHeight > innerHeight ? r.top - tip.offsetHeight - 6 : r.bottom + 6;
		tip.style.left = `${left}px`;
		tip.style.top = `${Math.max(4, top)}px`;
	}
	for (const type of ['mouseover', 'focusin'])
		sheet.addEventListener(type, (e) => {
			if (kept) return;
			const cell = cellAt(e);
			if (cell) open(cell);
			else tip.hidden = true;
		});
	for (const type of ['mouseleave', 'focusout']) sheet.addEventListener(type, () => kept || close());
	const keep = (cell: HTMLElement) => {
		open(cell);
		tip.classList.add('kept');
		kept = cell;
	};
	sheet.addEventListener('click', (e) => {
		const cell = cellAt(e);
		if (cell) keep(cell);
	});
	sheet.addEventListener('keydown', (e) => {
		const cell = cellAt(e);
		if (!cell || (e.key !== 'Enter' && e.key !== ' ')) return;
		e.preventDefault();
		keep(cell);
		tip.querySelector('a')?.focus();
	});
	document.addEventListener('pointerdown', (e) => {
		if (!tip.contains(e.target as Node)) close();
	});
	document.addEventListener('keydown', (e) => {
		if (e.key !== 'Escape' || tip.hidden) return;
		kept?.focus();
		close();
	});
	tip.addEventListener('click', (e) => (e.target as HTMLElement).closest('a') && close());
	column.addEventListener('scroll', close, { capture: true, passive: true });
	const yearOf = (id: string, day: number) => get(id).read(day).y;
	return {
		show,
		/** This year in a calendar, and the first and last that can be chosen. */
		thisYear: (id: string) => yearOf(id, today),
		limits: (id: string): [number, number] => [yearOf(id, toDay(1600, 12, 31)), yearOf(id, toDay(2999, 1, 1))],
	};
}
