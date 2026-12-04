// Dev size meter: the grader's own count, run here.
//
//   node tools/size.mjs [path ...]
//
// It weighs the files git tracks (or the paths given) with the harness's size model,
// sim/size-model.ts compressedSizeMilli over each file's path and bytes, which is what
// 'compressed-all-files' scores an entry by. Prints the thousandths of a byte, the plain
// byte count beside it, and each file's own weight when weighed alone.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { compressedSizeMilli } from '../../dev/sim/size-model.ts';

const paths =
  process.argv.length > 2
    ? process.argv.slice(2)
    : execFileSync('git', ['ls-files'], { encoding: 'utf8' }).split('\n').filter((p) => p !== '');
paths.sort();
const files = paths.map((path) => ({ path, bytes: readFileSync(path) }));
const plain = files.reduce((n, f) => n + Buffer.byteLength(f.path, 'utf8') + f.bytes.length, 0);
const milli = compressedSizeMilli(files);
for (const f of files) {
  const own = compressedSizeMilli([f]);
  console.log(`  ${f.path.padEnd(22)} ${String(f.bytes.length).padStart(6)} bytes  ${(own / 1000).toFixed(3)} alone`);
}
console.log(`${files.length} files, ${plain} counted bytes, compressed ${(milli / 1000).toFixed(3)}`);
