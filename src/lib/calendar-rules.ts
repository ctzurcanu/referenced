/**
 * Calendars written as rules (src/data/calendars/*.json) and the small language of those rules.
 * A rule gives a day of year `y` of its calendar, or a number:
 *
 *   25 December            a date of this calendar (a month alone is its first day)
 *   easter + 49            a name from the calendar's `define`, and days added to it
 *   start(y + 1) - start   a name for another year
 *   nth(-4, Sunday, 25 December)        the 4th Sunday before it; nth(1, …) is the first on or after it
 *   next("julian", "25 December", 1 January)   the first such day of another calendar, on or after a day
 *   moon(0, day, 8)        the first new moon on or after a day (0.5: full moon), at UTC+8
 *   sun(0, day, 3.5)       the first day the sun reaches a longitude (0: March equinox, 90: June solstice …)
 *   weekday(day) = Saturday ? day + 1 : day     + - * / mod, = != < <= > >=, and or not, floor min max
 *
 * Days are whole numbers: day 1 is 1 January of the year 1 in the Gregorian calendar.
 */
/** What sort of day it is; each has its colour. */
export const KINDS = {
	feast: { label: 'Holy day', color: '#f2a900' },
	fast: { label: 'Fast', color: '#9c36b5' },
	remembrance: { label: 'Remembrance', color: '#12a383' },
} as const;
export type DayKind = keyof typeof KINDS;
export type CalendarDay = {
	id: string;
	name: string;
	/** Default: feast. */
	kind?: DayKind;
	/** The rule of its day. */
	on: string;
	/** How many days it lasts (default 1). */
	days?: number;
	/** The day it is kept, when that is not always `on`, which is `day` in this rule. */
	observed?: string;
	/** The same day by another reckoning. */
	also?: { name: string; on: string }[];
	note?: string;
	/** [verse, words in it that tell of the day] */
	passages?: [string, string][];
};
export type CalendarDef = {
	id: string;
	/** Its name, as the list at the top of the column shows it. */
	title: string;
	note?: string;
	/** Its days can be one off: their dates are given with "about". */
	approximate?: boolean;
	/** A day begins at sunset the evening before. */
	evening?: boolean;
	/** The first day of year `y`. */
	start: string;
	/** In the order of the year; `days` and `when` (is the month in this year at all?) are rules. */
	months: { name: string; short?: string; days: number | string; when?: string }[];
	define?: Record<string, string>;
	days?: CalendarDay[];
};

type Scope = { cal: Calendar; y: number; day?: number };
type Node = (s: Scope) => number | string;
type Token = { kind: 'num' | 'str' | 'name' | 'month' | 'op' | 'end'; text: string };

const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const mod = (a: number, b: number) => a - b * Math.floor(a / b);
export const weekday = (day: number) => mod(day, 7);

// ---- Sun and moon (after J. Meeus, Astronomical Algorithms, shortened: right to within some minutes) ----
const rad = (d: number) => (d * Math.PI) / 180;
/** Day number of the Julian date 0, and of J2000. */
const JD0 = -1721424.5;
/** Terrestrial minus universal time, in days: about a minute in our time. */
const DELTA_T = 70 / 86400;
function sunLongitude(t: number) {
	const T = (t - JD0 - 2451545) / 36525;
	const M = rad(357.52911 + 35999.05029 * T);
	const C = (1.914602 - 0.004817 * T) * Math.sin(M) + 0.019993 * Math.sin(2 * M) + 0.000289 * Math.sin(3 * M);
	return mod(280.46646 + 36000.76983 * T + C - 0.00569 - 0.00478 * Math.sin(rad(125.04 - 1934.136 * T)), 360);
}
/** The moment of the k-th new moon since January 2000 (k + 0.5: the full moon after it). */
function moonTime(k: number) {
	const T = k / 1236.85;
	const M = rad(2.5534 + 29.1053567 * k);
	const N = rad(201.5643 + 385.81693528 * k + 0.0107582 * T * T);
	const F = rad(160.7108 + 390.67050284 * k - 0.0016118 * T * T);
	const O = rad(124.7746 - 1.56375588 * k);
	const E = 1 - 0.002516 * T;
	const full = mod(k, 1) > 0.25;
	return (
		JD0 + 2451550.09766 + 29.530588861 * k + 0.00015437 * T * T
		+ (full ? -0.40614 : -0.4072) * Math.sin(N) + (full ? 0.17302 : 0.17241) * E * Math.sin(M) + (full ? 0.01614 : 0.01608) * Math.sin(2 * N) + 0.0104 * Math.sin(2 * F)
		+ 0.00739 * E * Math.sin(N - M) - 0.00515 * E * Math.sin(N + M) + 0.00208 * E * E * Math.sin(2 * M) - 0.00111 * Math.sin(N - 2 * F) - 0.00057 * Math.sin(N + 2 * F)
		+ 0.00056 * E * Math.sin(2 * N + M) - 0.00042 * Math.sin(3 * N) + 0.00042 * E * Math.sin(M + 2 * F) + 0.00038 * E * Math.sin(M - 2 * F) - 0.00024 * E * Math.sin(2 * N - M) - 0.00017 * Math.sin(O)
		- DELTA_T
	);
}
function moon(phase: number, from: number, hours: number) {
	if (phase !== 0 && phase !== 0.5) throw new Error('moon(phase, …): the phase is 0 (new) or 0.5 (full)');
	for (let k = Math.floor((from - JD0 - 2451550) / 29.530588861) - 2 + phase; ; k++) {
		const day = Math.floor(moonTime(k) + hours / 24);
		if (day >= from) return day;
	}
}
function sun(longitude: number, from: number, hours: number) {
	const begin = from - hours / 24;
	let t = begin + (mod(longitude - sunLongitude(begin), 360) / 360) * 365.2422;
	for (let i = 0; i < 6; i++) t += ((mod(longitude - sunLongitude(t) + 180, 360) - 180) / 360) * 365.2422;
	return Math.floor(t + hours / 24);
}

// ---- The rules ----
function tokenize(rule: string, months: string[]): Token[] {
	const out: Token[] = [];
	const names = [...months].sort((a, b) => b.length - a.length);
	for (let i = 0; i < rule.length; ) {
		const rest = rule.slice(i);
		const space = rest.match(/^\s+/);
		if (space) {
			i += space[0].length;
			continue;
		}
		const month = names.find((m) => rest.startsWith(m) && !/^[\p{L}\d_]/u.test(rest.slice(m.length)));
		const m = month ? [month] : rest.match(/^(?:\d+(?:\.\d+)?|"[^"]*"|\p{L}[\p{L}\d_]*|!=|<=|>=|[-+*/()=<>?:,])/u);
		if (!m) throw new Error(`cannot read "${rest}"`);
		const text = m[0];
		i += text.length;
		const kind = month ? 'month' : /^\d/.test(text) ? 'num' : text[0] === '"' ? 'str' : /^\p{L}/u.test(text) ? 'name' : 'op';
		out.push({ kind, text: kind === 'str' ? text.slice(1, -1) : text });
	}
	return [...out, { kind: 'end', text: '' }];
}

const LEVELS: Record<string, (a: number, b: number) => number>[] = [
	{ or: (a, b) => (a || b ? 1 : 0) },
	{ and: (a, b) => (a && b ? 1 : 0) },
	{ '=': (a, b) => +(a === b), '!=': (a, b) => +(a !== b), '<': (a, b) => +(a < b), '<=': (a, b) => +(a <= b), '>': (a, b) => +(a > b), '>=': (a, b) => +(a >= b) },
	{ '+': (a, b) => a + b, '-': (a, b) => a - b },
	{ '*': (a, b) => a * b, '/': (a, b) => a / b, mod },
];

/** name → [fewest arguments, most, what it does] */
const FUNCTIONS: Record<string, [number, number, (s: Scope, args: (number | string)[]) => number]> = {
	floor: [1, 1, (_, [a]) => Math.floor(num(a))],
	min: [1, 9, (_, a) => Math.min(...a.map(num))],
	max: [1, 9, (_, a) => Math.max(...a.map(num))],
	weekday: [1, 1, (_, [d]) => weekday(num(d))],
	nth: [3, 3, (_, args) => {
		const [n, wd, d] = args.map(num);
		if (!n || !Number.isInteger(n)) throw new Error('nth(n, …): n is 1, 2 … or -1, -2 …');
		return n > 0 ? d + mod(wd - d, 7) + 7 * (n - 1) : d - 1 - mod(d - 1 - wd, 7) + 7 * (n + 1);
	}],
	next: [3, 3, (s, [cal, rule, from]) => s.cal.other(String(cal)).next(String(rule), num(from))],
	moon: [2, 3, (_, [phase, from, hours = 0]) => moon(num(phase), num(from), num(hours))],
	sun: [2, 3, (_, [longitude, from, hours = 0]) => sun(num(longitude), num(from), num(hours))],
};
const num = (v: number | string) => {
	if (typeof v !== 'number') throw new Error(`"${v}" stands where a number or a day is needed`);
	return v;
};

function parse(rule: string, cal: Calendar): Node {
	const tokens = tokenize(rule, cal.def.months.map((m) => m.name));
	let at = 0;
	const is = (text: string) => (tokens[at].kind === 'op' || tokens[at].kind === 'name') && tokens[at].text === text;
	const take = (text: string) => is(text) && !!++at;
	const need = (text: string) => {
		if (!take(text)) throw new Error(`"${text}" expected before "${tokens[at].text || 'the end'}"`);
	};
	const choice = (): Node => {
		const test = level(0);
		if (!take('?')) return test;
		const yes = choice();
		need(':');
		const no = choice();
		return (s) => (test(s) ? yes(s) : no(s));
	};
	const level = (n: number): Node => {
		if (n === LEVELS.length) return unary();
		let left = level(n + 1);
		for (;;) {
			const op = Object.keys(LEVELS[n]).find(take);
			if (!op) return left;
			const [a, b, f] = [left, level(n + 1), LEVELS[n][op]];
			left = (s) => f(num(a(s)), num(b(s)));
		}
	};
	const unary = (): Node => {
		if (take('-')) {
			const a = unary();
			return (s) => -num(a(s));
		}
		if (take('not')) {
			const a = unary();
			return (s) => (a(s) ? 0 : 1);
		}
		return atom();
	};
	const atom = (): Node => {
		const tk = tokens[at++];
		if (tk.kind === 'month') return (s) => s.cal.date(s.y, tk.text, 1);
		if (tk.kind === 'str') return () => tk.text;
		if (tk.kind === 'num') {
			const n = Number(tk.text);
			if (tokens[at].kind !== 'month') return () => n;
			const month = tokens[at++].text;
			return (s) => s.cal.date(s.y, month, n);
		}
		if (tk.kind === 'op' && tk.text === '(') {
			const a = choice();
			need(')');
			return a;
		}
		if (tk.kind !== 'name') throw new Error(`"${tk.text || 'the end'}" is not expected here`);
		const args: Node[] = [];
		const called = take('(');
		if (called && !take(')')) {
			do args.push(choice());
			while (take(','));
			need(')');
		}
		const name = tk.text;
		const f = called && Object.hasOwn(FUNCTIONS, name) ? FUNCTIONS[name] : undefined;
		if (f) {
			if (args.length < f[0] || args.length > f[1]) throw new Error(`${name}() has ${args.length} values in its brackets`);
			return (s) => f[2](s, args.map((a) => a(s)));
		}
		// Everything a calendar defines is a function of the year: `easter` is `easter(y)`.
		if (name === 'start' || Object.hasOwn(cal.def.define ?? {}, name)) {
			if (args.length > 1) throw new Error(`${name}() takes only a year`);
			return (s) => s.cal.value(name, args.length ? num(args[0](s)) : s.y);
		}
		if (!called && name === 'y') return (s) => s.y;
		if (!called && name === 'day')
			return (s) => {
				if (s.day === undefined) throw new Error('`day` has a meaning only in `observed`');
				return s.day;
			};
		if (!called && WEEKDAYS.includes(name)) return () => WEEKDAYS.indexOf(name);
		throw new Error(`"${name}" is not defined`);
	};
	const root = choice();
	if (tokens[at].kind !== 'end') throw new Error(`"${tokens[at].text}" is not expected here`);
	return root;
}

export type MonthOfYear = { index: number; name: string; start: number; days: number };
export class Calendar {
	private rules = new Map<string, Node>();
	private values = new Map<string, number>();
	private years = new Map<number, MonthOfYear[]>();
	private running = new Set<string>();
	readonly def: CalendarDef;
	/** Another calendar, by id. */
	readonly other: (id: string) => Calendar;
	constructor(def: CalendarDef, other: (id: string) => Calendar) {
		this.def = def;
		this.other = other;
	}

	/** The number or day a rule gives in year y. */
	run(rule: string, y: number, day?: number): number {
		try {
			let node = this.rules.get(rule);
			if (!node) this.rules.set(rule, (node = parse(rule, this)));
			const v = num(node({ cal: this, y, day }));
			if (!Number.isFinite(v)) throw new Error('gives no number');
			return v;
		} catch (e) {
			const message = (e as Error).message;
			throw message.startsWith('Calendar ') ? e : new Error(`Calendar "${this.def.id}", rule "${rule}": ${message}`);
		}
	}
	/** A name the calendar defines, for year y. */
	value(name: string, y: number): number {
		const key = `${name}|${y}`;
		let v = this.values.get(key);
		if (v === undefined) {
			if (this.running.has(key)) throw new Error(`"${name}" is defined by itself`);
			this.running.add(key);
			try {
				v = this.run(name === 'start' ? this.def.start : this.def.define![name], y);
			} finally {
				this.running.delete(key);
			}
			this.values.set(key, v);
		}
		return v;
	}
	start = (y: number) => this.value('start', y);
	months(y: number): MonthOfYear[] {
		let list = this.years.get(y);
		if (!list) {
			let start = this.start(y);
			list = [];
			this.def.months.forEach((m, index) => {
				if (m.when && !this.run(m.when, y)) return;
				const days = typeof m.days === 'number' ? m.days : this.run(m.days, y);
				list!.push({ index, name: m.name, start, days });
				start += days;
			});
			if (start !== this.start(y + 1)) throw new Error(`Calendar "${this.def.id}": the months of year ${y} have ${start - this.start(y)} days, the year has ${this.start(y + 1) - this.start(y)}`);
			this.years.set(y, list);
		}
		return list;
	}
	date(y: number, month: string, d: number): number {
		const m = this.months(y).find((x) => x.name === month);
		if (!m) throw new Error(`year ${y} has no month ${month}`);
		return m.start + d - 1;
	}
	/** The year, month and day of the month a day falls on. */
	read(day: number): { y: number; month: MonthOfYear; d: number } {
		const average = (this.start(401) - this.start(1)) / 400;
		let y = Math.floor((day - this.start(1)) / average) + 1;
		while (this.start(y) > day) y--;
		while (this.start(y + 1) <= day) y++;
		const month = this.months(y).findLast((m) => m.start <= day)!;
		return { y, month, d: day - month.start + 1 };
	}
	/** Every occurrence of a rule from one day to another; one of several days counts when any of them is within. */
	between(on: string, from: number, to: number, observed?: string, days = 1): number[] {
		const out: number[] = [];
		for (let k = this.read(from).y - 1, last = this.read(to).y + 1; k <= last; k++) {
			const day = this.run(on, k);
			const kept = observed ? this.run(observed, k, day) : day;
			if (kept <= to && kept + days > from) out.push(kept);
		}
		return out;
	}
	/** The first occurrence of a rule on or after a day. */
	next(on: string, from: number, observed?: string): number {
		const { y } = this.read(from);
		for (let k = y - 1; k <= y + 2; k++) {
			const day = this.run(on, k);
			const kept = observed ? this.run(observed, k, day) : day;
			if (kept >= from) return kept;
		}
		throw new Error(`Calendar "${this.def.id}": no day found for "${on}"`);
	}
}

export function registry(defs: CalendarDef[]): (id: string) => Calendar {
	const made = new Map<string, Calendar>();
	const get = (id: string): Calendar => {
		let c = made.get(id);
		if (!c) {
			const def = defs.find((d) => d.id === id);
			if (!def) throw new Error(`Calendar "${id}" is not in src/data/calendars/`);
			made.set(id, (c = new Calendar(def, get)));
		}
		return c;
	};
	return get;
}

/** The background of a date: the colour of its day, or the colours of all its days side by side. */
export const dateBackground = (kinds: DayKind[]) => {
	const shades = [...new Set(kinds)].map((k) => `color-mix(in srgb, ${KINDS[k].color} 50%, var(--sl-color-bg))`);
	return shades.length === 1 ? shades[0] : `linear-gradient(135deg, ${shades.map((s, i) => `${s} ${(i / shades.length) * 100}% ${((i + 1) / shades.length) * 100}%`).join(', ')})`;
};
/** Day numbers and JavaScript dates (UTC). */
export const toDay = (year: number, month: number, day: number) => Math.round(Date.UTC(year, month - 1, day) / 864e5) + 719163;
export const toDate = (day: number) => new Date((day - 719163) * 864e5);
