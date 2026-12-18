/**
 * Dates with optional precision: "45", "45-04", "45-04-01", "45-04-01T10", "45-04-01T10:30", "45-04-01T10:30:15".
 * Negative years are BC (there is no year 0). Plain numbers are years and may have fractions.
 */
export type Unit = 'year' | 'month' | 'day' | 'hour' | 'minute' | 'second';
export type When = { ms: number; unit: Unit; parts: number[] };

const RE = /^(-?\d+)(?:-(\d{1,2})(?:-(\d{1,2})(?:T(\d{1,2})(?::(\d{1,2})(?::(\d{1,2}))?)?)?)?)?$/;
const UNITS: Unit[] = ['year', 'month', 'day', 'hour', 'minute', 'second'];

/** Historical year (-1 = 1 BC) to astronomical year (0 = 1 BC). */
const astro = (y: number) => (y < 0 ? y + 1 : y);

function toMs(y: number, mo = 1, d = 1, h = 0, mi = 0, s = 0) {
	const date = new Date(0);
	date.setUTCFullYear(astro(y), mo - 1, d);
	date.setUTCHours(h, mi, s, 0);
	return date.getTime();
}

export function parseWhen(v: string | number): When {
	if (typeof v === 'number') {
		const y = Math.floor(v);
		const start = toMs(y);
		return { ms: start + (toMs(y + 1) - start) * (v - y), unit: 'year', parts: [y] };
	}
	const m = v.trim().match(RE);
	if (!m) throw new Error(`Bad date "${v}". Use YYYY[-MM[-DD[Thh[:mm[:ss]]]]], negative years for BC.`);
	const parts = m.slice(1).filter((x) => x !== undefined).map(Number);
	const [y, mo, d, h, mi, s] = parts;
	return { ms: toMs(y, mo, d, h, mi, s), unit: UNITS[parts.length - 1], parts };
}

/** End of the period a date names, e.g. "45-04" ends at the start of May 45. */
export function endOf(w: When): number {
	const p = [...w.parts];
	const i = p.length - 1;
	p[i] += 1;
	if (i === 0 && p[0] === 0) p[0] = 1; // 1 BC -> AD 1
	const [y, mo, d, h, mi, s] = p;
	return toMs(y, mo, d, h, mi, s);
}

function yearLabel(y: number, lang: string) {
	if (lang === 'ro') return y < 0 ? `${-y} î.Hr.` : `${y} d.Hr.`;
	return y < 0 ? `${-y} BC` : `AD ${y}`;
}

const monthName = (m: number, lang: string) =>
	new Intl.DateTimeFormat(lang, { month: 'short', timeZone: 'UTC' }).format(new Date(Date.UTC(2000, m - 1, 1)));
const pad = (n: number) => String(n).padStart(2, '0');

/** Format date parts at their own precision. */
export function formatParts(parts: number[], lang: string): string {
	const [y, mo, d, h, mi, s] = parts;
	let out = yearLabel(y, lang);
	if (mo !== undefined) out = `${monthName(mo, lang)} ${out}`;
	if (d !== undefined) out = `${d} ${out}`;
	if (h !== undefined) out += ` ${pad(h)}:${pad(mi ?? 0)}${s !== undefined ? `:${pad(s)}` : ''}`;
	return out;
}

/** Calendar parts of an instant (historical years). */
function partsOf(ms: number): number[] {
	const d = new Date(ms);
	const ay = d.getUTCFullYear();
	return [ay <= 0 ? ay - 1 : ay, d.getUTCMonth() + 1, d.getUTCDate(), d.getUTCHours(), d.getUTCMinutes(), d.getUTCSeconds()];
}

const STEPS: [Unit, number[]][] = [
	['second', [1, 5, 15, 30]],
	['minute', [1, 5, 15, 30]],
	['hour', [1, 3, 6, 12]],
	['day', [1, 2, 7, 14]],
	['month', [1, 2, 3, 6]],
	['year', [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000]],
];
const APPROX: Record<Unit, number> = {
	second: 1e3, minute: 6e4, hour: 3.6e6, day: 8.64e7, month: 2.63e9, year: 3.156e10,
};

/** Evenly spaced, calendar-aligned ticks between lo and hi (ms), at most ~maxTicks. */
export function ticks(lo: number, hi: number, lang: string, maxTicks = 10) {
	const span = hi - lo;
	let unit: Unit = 'year';
	let step = 5000;
	outer: for (const [u, steps] of STEPS)
		for (const s of steps)
			if (span / (APPROX[u] * s) <= maxTicks) {
				unit = u;
				step = s;
				break outer;
			}
	const idx = UNITS.indexOf(unit);
	let p = partsOf(lo).slice(0, idx + 1);
	// align down to the step
	p[idx] = idx === 0 ? Math.floor(p[idx] / step) * step || (lo < 0 ? -step : 1) : Math.floor((p[idx] - (idx <= 2 ? 1 : 0)) / step) * step + (idx <= 2 ? 1 : 0);
	const out: { ms: number; label: string }[] = [];
	for (let guard = 0; guard < 500; guard++) {
		const [y, mo, d, h, mi, s] = p;
		const ms = toMs(y === 0 ? 1 : y, mo, d, h, mi, s);
		if (ms > hi) break;
		if (ms >= lo) out.push({ ms, label: tickLabel(p, unit, lang) });
		p[idx] += step;
		if (idx === 0 && p[0] === 0) p[0] = 1;
		// carry overflow (e.g. month 13 -> January of the next year)
		if (idx > 0) p = partsOf(toMs(p[0], p[1], p[2], p[3], p[4], p[5])).slice(0, idx + 1);
	}
	return out;
}

function tickLabel(p: number[], unit: Unit, lang: string) {
	const [y, mo, d, h, mi, s] = p;
	switch (unit) {
		case 'year': return yearLabel(y, lang);
		case 'month': return `${monthName(mo, lang)} ${yearLabel(y, lang)}`;
		case 'day': return `${d} ${monthName(mo, lang)}`;
		case 'hour': return `${d} ${monthName(mo, lang)} ${pad(h)}:00`;
		case 'minute': return `${pad(h)}:${pad(mi)}`;
		case 'second': return `${pad(h)}:${pad(mi)}:${pad(s)}`;
	}
}

/** Compact range, e.g. "Apr – Jun AD 45" or "1 Apr AD 45 – Jun AD 46". */
export function formatRange(a: number[], b: number[], lang: string): string {
	if (a[0] === b[0] && a.length >= 2 && b.length >= 2 && a.length === b.length && a.length <= 3) {
		const head = formatParts(a, lang).replace(` ${yearLabel(a[0], lang)}`, '');
		return `${head} – ${formatParts(b, lang)}`;
	}
	return `${formatParts(a, lang)} – ${formatParts(b, lang)}`;
}

/** Ticks for plain numbered time (Day 3, Year 130), at most ~maxTicks, on round steps (1, 2, 5 × 10^n). */
export function relativeTicks(lo: number, hi: number, unit: string, maxTicks: number, lang: string) {
	const raw = Math.max((hi - lo) / Math.max(1, maxTicks), 0.001);
	const mag = 10 ** Math.floor(Math.log10(raw));
	const step = [1, 2, 5, 10].map((k) => k * mag).find((x) => x >= raw) ?? 10 * mag;
	const digits = Math.max(0, -Math.floor(Math.log10(step)));
	const fmt = new Intl.NumberFormat(lang === 'ro' ? 'ro' : 'en', { maximumFractionDigits: digits });
	const out: { ms: number; label: string }[] = [];
	for (let x = Math.ceil(lo / step) * step; x <= hi && out.length < 500; x += step) out.push({ ms: x, label: `${unit} ${fmt.format(x)}` });
	return out;
}
