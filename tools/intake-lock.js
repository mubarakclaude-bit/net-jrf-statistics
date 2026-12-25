/* A lock file shared by every process of the intake watcher. Several runs work at once, each in its own process, but some
 * steps must happen one at a time: changing the clone's worktrees and refs, re-checking a run's work (it uses most of the
 * machine), and updating docs.json. A lock whose owner has died is taken over. Not re-entrant. Standard library only. */
const fs = require("fs"), path = require("path");

const sleep = ms => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
function alive(pid) {
  if (!Number.isInteger(pid) || pid <= 0) return false;
  try { process.kill(pid, 0); return true; } catch (e) { return e.code === "EPERM"; }
}
const MAX_AGE = 2 * 3600 * 1000;
// on Windows a file being deleted answers EPERM, EBUSY or EACCES for a moment
const BUSY = ["EPERM", "EBUSY", "EACCES"];
function abandoned(file) {
  try {
    // Contents first, age second. The file may be replaced between the two; this way round a new lock can only look younger.
    const pid = parseInt(fs.readFileSync(file, "utf8"), 10), age = Date.now() - fs.statSync(file).mtimeMs;
    return age > MAX_AGE || (Number.isInteger(pid) ? !alive(pid) : age > 10000);    // empty: its owner is just writing it
  } catch (e) { return false; }                                                      // gone, or busy: try again
}
/* One attempt to take the lock. Several waiters can see the same dead lock, and a slow one must not remove the lock that a
 * faster one has just taken in its place. So a dead lock is removed only while holding <file>.takeover, and only if it is still
 * dead then. That second lock is taken by the same rule, so a process dying in the middle of a takeover blocks nobody. */
function tryTake(file) {
  try { fs.writeFileSync(file, String(process.pid), { flag: "wx" }); return true; }
  catch (e) { if (e.code !== "EEXIST" && !BUSY.includes(e.code)) throw e; }
  if (abandoned(file) && tryTake(file + ".takeover")) {
    try { if (abandoned(file)) fs.unlinkSync(file); } catch (e) { /* busy: the next attempt sees to it */ }
    finally { release(file + ".takeover"); }
  }
  return false;
}
// Removes the lock only if it is still this process's own: after MAX_AGE another process may have taken it over.
function release(file) {
  for (let k = 0; k < 50; k++) {
    try { if (fs.readFileSync(file, "utf8") === String(process.pid)) fs.unlinkSync(file); return; }
    catch (e) { if (!BUSY.includes(e.code)) return; sleep(20); }
  }
}
function withLock(file, fn, opts) {
  const until = Date.now() + ((opts && opts.wait) || 45 * 60 * 1000);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  while (!tryTake(file)) {
    if (Date.now() > until) throw new Error("waited too long for " + path.basename(file));
    sleep(20 + Math.floor(Math.random() * 60));
  }
  try { return fn(); } finally { release(file); }
}

module.exports = { withLock, alive, sleep };
