/* Static-hosting stand-in for the Claude artifact runtime.
 * The app asks `claude.use("db")`, "user", "sample", "downloads", "permissions".
 * Here: db = the bundled course (read-only content, sent in pieces) plus this browser's own writes in
 * localStorage; user = a stable anonymous learner id; AI ("sample") goes through api/ask.js when the site
 * has a key, and downloads are off, so the app disables them exactly as it does in a view without them. */
(function () {
  var LS = "njdb:";
  var bundle = null;
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function lsDel(k) { try { localStorage.removeItem(k); } catch (e) {} }
  function lsKeys() { var out = []; try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k && k.indexOf(LS) === 0) out.push(k.slice(LS.length)); } } catch (e) {} return out; }
  // Storage-path contract (contracts/storage-paths.json). window.__NJ_PATHS is the SAME checker the validator and
  // the test stub run; build_site.js injects it. In production a bad path only warns once (a learner must never be
  // locked out by a path slip); with window.__NJ_STRICT_PATHS set, as the tests do, it throws invalid_argument
  // exactly like the Claude artifact store would.
  var warned = {};
  function guard(p, isColl) {
    var P = window.__NJ_PATHS; if (!P) return;
    var r = isColl ? P.checkCollectionPath(p) : P.checkDocPath(p);
    if (r.ok) return;
    if (window.__NJ_STRICT_PATHS) { var e = new Error("invalid_argument: " + r.reason); e.code = "invalid_argument"; throw e; }
    if (!warned[p]) { warned[p] = 1; try { console.warn("[storage contract] " + p + ": " + r.reason); } catch (x) {} }
  }
  var mem = {};                                  // writes that are not persisted
  // Only per-learner paths persist in the browser. Content documents (meta/, lessons/, qsets/)
  // belong to the deployed bundle: the app writes some of them back during its rescan, and a
  // persisted copy would shadow every later deploy, so returning visitors would never see new
  // lessons. Those writes stay in memory for the page's lifetime only.
  function persists(p) { return p.indexOf("data/") === 0 || p.indexOf("feedback/") === 0; }
  lsKeys().forEach(function (p) { if (!persists(p)) lsDel(LS + p); });   // drop stale copies saved by older builds
  // Returns false when a per-learner write could not be persisted. The page still sees it (held in memory), but the caller
  // is told, as the artifact store would tell it, so progress that only lives until the tab closes is never reported saved.
  function store(p, j) {
    if (!persists(p)) { mem[p] = JSON.parse(j); return true; }
    if (lsSet(LS + p, j)) { delete mem[p]; return true; }
    return false;          // not saved: leave whatever was readable before, so no later read reports it as stored
  }
  function unsaved(p) { var e = new Error("unavailable: could not save " + p + " in this browser"); e.code = "unavailable"; return e; }
  function read(p) {
    if (Object.prototype.hasOwnProperty.call(mem, p)) return mem[p];
    if (persists(p)) { var s = lsGet(LS + p); if (s !== null) { try { return JSON.parse(s); } catch (e) {} } }
    return bundle[p];
  }
  function snap(p) {
    var d = read(p);
    return { id: p.split("/").pop(), exists: d !== undefined, data: function () { return d; },
             metadata: { fromCache: false, hasPendingWrites: false } };
  }
  function mkDoc(p) {
    guard(p, false);
    return {
      id: p.split("/").pop(), path: p,
      get: async function () { return snap(p); },
      set: async function (b) { if (!store(p, JSON.stringify(b))) throw unsaved(p); },
      update: async function (b) {
        var cur = read(p) || {}; if (!store(p, JSON.stringify(Object.assign({}, cur, b)))) throw unsaved(p);
      },
      delete: async function () { lsDel(LS + p); delete mem[p]; },
      onSnapshot: function (next) { Promise.resolve().then(function () { next(snap(p)); }); return function () {}; },
      collection: function (sub) { return mkColl(p + "/" + sub); }
    };
  }
  function mkColl(cp, filters) {
    guard(cp, true);
    filters = filters || [];
    var q = {
      path: cp,
      doc: function (id) { return mkDoc(cp + "/" + (id || ("auto" + Math.random().toString(36).slice(2, 9)))); },
      add: async function (d) { var r = q.doc(); await r.set(d); return r; },
      where: function (f, op, v) { return mkColl(cp, filters.concat([[f, op, v]])); },
      orderBy: function () { return q; }, limit: function () { return q; },
      get: async function () {
        var seen = {}, paths = Object.keys(bundle).concat(lsKeys(), Object.keys(mem)), out = [];
        paths.forEach(function (p) {
          if (seen[p]) return; seen[p] = 1;
          var parts = p.split("/");
          if (parts.slice(0, -1).join("/") !== cp) return;
          var d = read(p); if (d === undefined) return;
          if (!filters.every(function (x) { return x[1] === "==" ? d[x[0]] === x[2] : true; })) return;
          out.push({ id: parts[parts.length - 1], exists: true, data: function () { return d; },
                     metadata: { fromCache: false, hasPendingWrites: false } });
        });
        out.sort(function (a, b) { return a.id < b.id ? -1 : 1; });
        return { docs: out, size: out.length, empty: !out.length, docChanges: function () { return []; },
                 metadata: { fromCache: false, hasPendingWrites: false } };
      },
      onSnapshot: function (next) { q.get().then(next); return function () {}; }
    };
    return q;
  }
  function learnerId() {
    var id = lsGet("njuid");
    if (!id) { id = "l" + Math.random().toString(36).slice(2, 12) + Date.now().toString(36); lsSet("njuid", id); }
    return id;
  }
  // The course is several megabytes, and on some networks a connection to the host freezes after a random few hundred
  // kilobytes and never resumes. So build_site.js cuts it into small pieces (window.__NJ_DATA). Each piece is asked for
  // again until it arrives and finished pieces are kept, so every connection moves the download forward. Piece names carry
  // a content hash and are cached by the browser for good: a later visit downloads only what changed.
  var PIECES = window.__NJ_DATA || ["data.json"], got = {};
  var STALL_MS = window.__NJ_STALL_MS || 5000;       // one request: abandoned when nothing arrives for this long
  var GIVE_UP_MS = window.__NJ_GIVE_UP_MS || 60000;  // the whole load: fails when no piece has finished for this long
  async function piece(name, tries) {
    var ctl = new AbortController(), timer = null;
    function alive() { clearTimeout(timer); timer = setTimeout(function () { ctl.abort(); }, STALL_MS); }
    alive();
    try {
      // Browsers keep separate connections for requests with and without credentials. Alternating moves a retry off the
      // frozen connection at once, instead of queueing behind it until the browser notices that it is dead.
      var r = await fetch(name, { cache: name === "data.json" ? "no-cache" : "default", signal: ctl.signal,
                                  credentials: tries % 2 ? "omit" : "same-origin" });
      if (!r.ok) throw new Error("HTTP " + r.status);
      if (!r.body || !r.body.getReader) return await r.json();
      var reader = r.body.getReader(), chunks = [];
      for (;;) { alive(); var c = await reader.read(); if (c.done) break; chunks.push(c.value); }
      return await new Response(new Blob(chunks)).json();
    } finally { clearTimeout(timer); }
  }
  async function load() {
    var todo = PIECES.filter(function (n) { return !got[n]; }), last = Date.now(), retrying = false;
    function tell() { try { if (window.claude.onProgress) window.claude.onProgress(Object.keys(got).length, PIECES.length, retrying); } catch (x) {} }
    async function worker() {
      while (todo.length) {
        var name = todo.shift();
        for (var tries = 0; !got[name]; tries++) {
          try { got[name] = await piece(name, tries); last = Date.now(); retrying = false; tell(); }
          catch (e) {
            if (Date.now() - last > GIVE_UP_MS) {
              try { console.warn("course download stopped at " + name + ": " + (e && e.message || e)); } catch (x) {}
              throw e;
            }
            retrying = true; tell();
            await new Promise(function (ok) { setTimeout(ok, Math.min(300 * (tries + 1), 2000)); });
          }
        }
      }
    }
    tell();
    var done = await Promise.allSettled([1, 2, 3, 4, 5, 6].map(worker));
    if (done.some(function (d) { return d.status === "rejected"; })) return null;   // finished pieces stay for the next try
    var all = {}; PIECES.forEach(function (n) { Object.assign(all, got[n]); });
    bundle = all; got = {};
    return { doc: mkDoc, collection: function (p) { return mkColl(p); } };
  }
  var dbPromise = null;
  function db() {
    // a failed load is forgotten, so asking again really does try again
    if (!dbPromise) dbPromise = load().then(function (d) { if (!d) dbPromise = null; return d; });
    return dbPromise;
  }
  window.claude = {
    hosted: true,      // the app words its loading and failure messages for a website, and waits for the retries above
    onProgress: null,  // set by the app: called with (pieces here, pieces in all, whether a request is being retried)
    use: async function (n) {
      if (n === "db") return db();
      if (n === "user") return {
        id: async function () { return learnerId(); },
        me: async function () { return { id: learnerId(), name: "" }; },
        isOwner: function () { return false; }, canEdit: function () { return false; }, can: function () { return false; }
      };
      if (n === "sample") return askEndpoint();
      return null;     // downloads, permissions: off in the hosted copy
    }
  };

  /* Ask Claude: api/ask.js holds the key on the server. The app gets a sample function only when that function
   * reports it is switched on (ANTHROPIC_API_KEY set in Vercel); otherwise, and for a file:// or plain static copy,
   * `sample` stays null and the app says Claude is not available, as before. */
  function askEndpoint() {
    // build_site.js sets this only for a Vercel build, where api/ask.js exists. Elsewhere (tests, a local static
    // copy) there is no endpoint, and asking for one would only log a 404 into the console.
    if (!window.__NJ_ASK) return Promise.resolve(null);
    return fetch("/api/ask", { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { return j && j.enabled ? sample : null; })
      .catch(function () { return null; });
  }
  async function sample(prompt, opts) {
    opts = opts || {};
    var r = await fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt: String(prompt || ""), tier: opts.modelTier || "default" }) });
    if (!r.ok) {
      var j = {}; try { j = await r.json(); } catch (x) {}
      var err = new Error(j.message || ("HTTP " + r.status)); err.code = j.code || ("http_" + r.status); throw err;
    }
    var text = "";
    if (r.body && r.body.getReader) {
      var reader = r.body.getReader(), dec = new TextDecoder();
      for (;;) {
        var c = await reader.read(); if (c.done) break;
        text += dec.decode(c.value, { stream: true });
        if (opts.onText) { try { opts.onText({ text: text }); } catch (x) {} }
      }
      text += dec.decode();
    } else { text = await r.text(); }
    return { text: text };
  }
})();
