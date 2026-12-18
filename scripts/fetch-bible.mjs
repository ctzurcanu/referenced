// Downloads the Anselm Project Bible (CC BY 4.0) into src/data/bible/ if it is missing.
// Source: https://huggingface.co/datasets/misterprmiller/anselm-project-bible
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';

const URL = 'https://huggingface.co/datasets/misterprmiller/anselm-project-bible/resolve/main/apb_v4.jsonl';
const OUT = new globalThis.URL('../src/data/bible/apb.jsonl', import.meta.url);

if (existsSync(OUT) && !process.argv.includes('--force')) process.exit(0);
console.log(`Downloading Anselm Project Bible from ${URL} ...`);
const res = await fetch(URL);
if (!res.ok) throw new Error(`Download failed: ${res.status} ${res.statusText}`);
mkdirSync(new globalThis.URL('.', OUT), { recursive: true });
writeFileSync(OUT, Buffer.from(await res.arrayBuffer()));
console.log('Saved src/data/bible/apb.jsonl');
