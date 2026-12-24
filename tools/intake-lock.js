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
function abandoned(file) {
  try {
    const age = Date.now() - fs.statSync(file).mtimeMs, pid = parseInt(fs.readFileSync(file, "utf8"), 10);
    return age > MAX_AGE || (Number.isInteger(pid) ? !alive(pid) : age > 10000);    // empty: its owner is just writing it
  } catch (e) { return false; }                                                      // gone, or busy: try again
}
function withLock(file, fn, opts) {
  const until = Date.now() + ((opts && opts.wait) || 45 * 60 * 1000);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  for (;;) {
    try { fs.writeFileSync(file, String(process.pid), { flag: "wx" }); break; }
    catch (e) {
      // on Windows a file being deleted answers EPERM, EBUSY or EACCES for a moment
      if (!["EEXIST", "EPERM", "EBUSY", "EACCES"].includes(e.code)) throw e;
      if (abandoned(file)) { try { fs.unlinkSync(file); } catch (x) { /* another process took it over */ } continue; }
      if (Date.now() > until) throw new Error("waited too long for " + path.basename(file));
      sleep(100);
    }
  }
  try { return fn(); } finally { try { fs.unlinkSync(file); } catch (e) { /* gone */ } }
}

module.exports = { withLock, alive, sleep };
