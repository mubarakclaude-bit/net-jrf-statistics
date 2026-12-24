#!/usr/bin/env node
/* Renders pages of a PDF as images, several at a time, for `intake.js add`.
 *   node tools/intake-pages.js <job.json>      { file, dir, pages: [1, 2, ...] }  ->  dir/p001.png, dir/p002.png, ...
 * One pdftoppm per page spent most of its time starting and opening the file again (4.5 s a page against 1.9 s in one
 * process, 25 Dec 2026), so neighbouring pages share a process and a few processes run side by side. */
const fs = require("fs"), os = require("os"), path = require("path"), { spawn } = require("child_process");

const pad3 = n => String(n).padStart(3, "0");
/* Neighbouring pages in ranges of at most `size`: [1,2,3,7] -> [[1,3],[7,7]] */
function ranges(pages, size) {
  const out = [];
  for (const p of pages.slice().sort((a, b) => a - b)) {
    const r = out[out.length - 1];
    if (r && p === r[1] + 1 && p - r[0] < size) r[1] = p; else out.push([p, p]);
  }
  return out;
}
/* Half the processors, at most four, and fewer when memory is short. */
function workers(cpus, freeBytes) { return Math.max(1, Math.min(4, Math.floor(cpus / 2), Math.floor(freeBytes / (250 * 1024 * 1024)))); }

function renderRange(file, dir, [a, b]) {
  return new Promise((resolve, reject) => {
    const prefix = "tmp" + pad3(a), c = spawn("pdftoppm", ["-f", String(a), "-l", String(b), "-r", "110", "-png", file, path.join(dir, prefix)], { stdio: ["ignore", "ignore", "pipe"], windowsHide: true });
    let err = ""; c.stderr.on("data", d => { err += d; });
    c.on("error", e => reject(new Error("pdftoppm is not available (" + e.code + "). Install poppler, or run from Git Bash, which ships it.")));
    c.on("close", code => {
      if (code !== 0) return reject(new Error("pdftoppm failed: " + err.trim().slice(0, 300)));
      const got = fs.readdirSync(dir).map(f => ({ f, m: f.match(new RegExp("^" + prefix + "-(\\d+)\\.png$")) })).filter(x => x.m);
      if (got.length !== b - a + 1) return reject(new Error("pdftoppm wrote " + got.length + " of the " + (b - a + 1) + " pages " + a + "-" + b));
      got.forEach(x => fs.renameSync(path.join(dir, x.f), path.join(dir, "p" + pad3(+x.m[1]) + ".png")));
      resolve();
    });
  });
}
async function render({ file, dir, pages }) {
  const n = workers(os.cpus().length, os.freemem()), queue = ranges(pages, Math.max(4, Math.ceil(pages.length / n)));
  await Promise.all(Array.from({ length: n }, async () => { while (queue.length) await renderRange(file, dir, queue.shift()); }));
}

if (require.main === module) render(JSON.parse(fs.readFileSync(process.argv[2], "utf8"))).catch(e => { console.error(e.message); process.exit(1); });
module.exports = { ranges, workers, render };
