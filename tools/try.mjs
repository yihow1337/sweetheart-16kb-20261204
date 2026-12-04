// Dev A/B meter: what a candidate edit would cost.
//
//   node tools/try.mjs <find> <replace> [<find> <replace> ...]
//
// It weighs the repo as it stands, then weighs it again with each find replaced in
// main.py (in memory, nothing written), and prints the difference. A negative number is a
// saving. The winner is then applied to main.py with a real edit.
import { readFileSync } from 'node:fs';
import { compressedSizeMilli } from '../../dev/sim/size-model.ts';

// --file <path> prices edits to another counted file (main.py by default).
let argv = process.argv.slice(2);
let target = 'main.py';
if (argv[0] === '--file') {
  target = argv[1];
  argv = argv.slice(2);
}
const paths = ['.gitignore', '.makefun/owner.json', 'LICENSE', 'README.md', 'main.py'];
const others = paths.filter((p) => p !== target).map((path) => ({ path, bytes: readFileSync(path) }));
const weigh = (text) =>
  compressedSizeMilli([...others, { path: target, bytes: Buffer.from(text, 'utf8') }].sort((a, b) => (a.path < b.path ? -1 : 1)));

const source = readFileSync(target, 'utf8');
const base = weigh(source);
console.log(`base ${(base / 1000).toFixed(3)}`);
// --all applies every pair at once (one combined candidate); otherwise each pair alone.
const together = argv[0] === '--all';
const args = together ? argv.slice(1) : argv;
let combined = source;
for (let i = 0; i + 1 < args.length; i += 2) {
  const [find, replace] = [args[i], args[i + 1]];
  if (!combined.includes(find)) {
    console.log(`  MISSING: ${find}`);
    continue;
  }
  if (together) {
    combined = combined.replace(find, replace);
    continue;
  }
  const now = weigh(source.replace(find, replace));
  console.log(`  ${((now - base) / 1000).toFixed(3).padStart(8)}  ${replace.slice(0, 90)}`);
}
if (together) {
  console.log(`  ${((weigh(combined) - base) / 1000).toFixed(3).padStart(8)}  all pairs together`);
  console.log(combined);
}
