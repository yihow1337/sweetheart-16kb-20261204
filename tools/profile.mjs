// Dev profiler: what each line of main.py costs the size count.
//
//   node tools/profile.mjs [file]
//
// main.py sorts last among the entry's paths, so bytes at its end only ever add cost (the
// size model says so): weighing the repo with main.py cut off after each line and taking
// the difference gives that line's own price in thousandths of a byte.
import { readFileSync } from 'node:fs';
import { compressedSizeMilli } from '../../dev/sim/size-model.ts';

const target = process.argv[2] ?? 'main.py';
const others = ['.gitignore', '.makefun/owner.json', 'LICENSE', 'README.md'].map((path) => ({ path, bytes: readFileSync(path) }));
const lines = readFileSync(target, 'utf8').split('\n');
let before = compressedSizeMilli(others);
const base = before;
for (let i = 0; i < lines.length; i++) {
  const head = lines.slice(0, i + 1).join('\n');
  const now = compressedSizeMilli([...others, { path: target, bytes: Buffer.from(head, 'utf8') }]);
  console.log(`${String((now - before) / 1000).padStart(8)}  ${lines[i]}`);
  before = now;
}
console.log(`total ${((before - base) / 1000).toFixed(3)} for ${target}, ${(base / 1000).toFixed(3)} for the rest`);
