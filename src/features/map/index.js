/* The topic map. The graph, the learner's standing and the practice sets come from the app (ctx.app.map, src/56-map.js). */
const plural = (n, one, many) => n + " " + (n === 1 ? one : many || one + "s");
const STATE = { secure: ["ok", "secure"], weak: ["bad", "needs work"], started: ["mid", "started"], new: ["dim", "not tried"], none: ["dim", "no questions"] };
let at = null, trail = [], lesson = null, find = "", failed = "", loading = false;      // kept while the app is open
let allPath = false;
const openMods = new Set();

function render(ctx) {
  const app = ctx.app, map = app.map, esc = ctx.esc;
  const head = '<div class="hd"><h1>Topic map</h1><p>What each topic rests on, what it leads to, and why.</p><div class="sp"><button class="btn sm" id="map-back">‹ Progress</button></div></div>';
  if (!map.here()) return head + '<div class="empty"><h3>No map yet</h3><p>There is a topic map for Statistics only.</p></div>';
  if (!map.ready()) return head + (failed ? '<div class="empty"><h3>The map did not load</h3><p>' + esc(failed) + '</p><button class="btn p" id="map-again">Try again</button></div>' : '<div class="empty"><p>Loading the map…</p></div>');
  const ask = map.asked(); if (ask) { lesson = ask; at = null; trail = []; find = ""; }
  return head + (at ? topic(ctx, map.node(at)) : start(ctx));
}

const chip = (ctx, id) => { const s = ctx.app.map.stand(id), t = STATE[s.state]; return '<span class="chip ' + t[0] + '">' + t[1] + (s.tried ? " · " + s.right + "/" + s.tried : "") + '</span>'; };
const row = (ctx, id, note) => { const n = ctx.app.map.node(id); return '<button class="mprow" data-node="' + ctx.esc(id) + '"><span><b>' + ctx.esc(n.name) + '</b>' + (note ? '<span class="note">' + note + '</span>' : "") + '</span>' + chip(ctx, id) + '</button>'; };

/* ---- the first page: search, weak topics, foundations, every topic by module ---- */
function start(ctx) {
  const app = ctx.app, map = app.map, esc = ctx.esc, all = map.nodes();
  const card = (h, p, body) => '<div class="card" style="margin-bottom:12px"><h2 style="margin-bottom:4px">' + h + '</h2>' + (p ? '<p class="note" style="margin-bottom:8px">' + p + '</p>' : "") + body + '</div>';
  const search = '<div class="card" style="margin-bottom:12px"><label for="map-find" class="lbl" style="display:block;margin-bottom:6px">Find a topic</label><input id="map-find" type="search" autocomplete="off" placeholder="For example: chi-square, sufficiency, eigen" value="' + esc(find) + '"><div id="map-hits">' + hits(ctx) + '</div></div>';
  const here = lesson ? all.filter(n => map.node(n.id).at.some(a => a.t === lesson)) : [];
  const weak = all.filter(n => map.stand(n.id).state === "weak");
  const base = all.map(n => [map.node(n.id).above.length, n]).sort((a, b) => b[0] - a[0]).slice(0, 10);
  const mods = []; for (const n of all) { let g = mods.find(m => m.id === n.moduleId); if (!g) mods.push(g = { id: n.moduleId, items: [] }); g.items.push(n); }
  const names = {}; app.overall(2).ms.forEach(x => { names[x.m.id] = x.m.name; });
  return search +
    (here.length ? card("In this lesson", esc(map.lessonTitle(lesson)), here.map(n => row(ctx, n.id)).join("")) : "") +
    (weak.length ? card("Needs work", "Fewer than 6 in 10 of the questions you tried are right.", weak.map(n => row(ctx, n.id)).join("")) : "") +
    card("Foundations", "The ideas that most other topics rest on. A gap here shows up in many places.", base.map(([k, n]) => row(ctx, n.id, plural(k, "topic") + " rest on it")).join("")) +
    card("Every topic", "", mods.map(g => '<details class="mpmod" data-mod-id="' + esc(g.id) + '"' + (openMods.has(g.id) ? " open" : "") + '><summary><span>' + app.ui.nTag(app.ui.modNo(g.id)) + esc(names[g.id] || g.id) + '</span><span class="note">' + plural(g.items.length, "topic") + '</span></summary>' + g.items.map(n => row(ctx, n.id)).join("") + '</details>').join(""));
}
function hits(ctx) {
  const q = find.trim().toLowerCase(); if (q.length < 2) return "";
  const words = q.split(/[\s-]+/), list = ctx.app.map.nodes().filter(n => { const s = n.name.toLowerCase(); return words.every(w => s.includes(w)); });
  return list.length ? list.slice(0, 12).map(n => row(ctx, n.id)).join("") + (list.length > 12 ? '<p class="note" style="margin-top:8px">' + (list.length - 12) + ' more. Type another word to narrow it down.</p>' : "") : '<p class="note" style="margin-top:8px">No topic has that in its name. Try one word, or open a module below.</p>';
}

/* ---- one topic: a small picture of its neighbours, each link with its reason, then the path to it ---- */
function topic(ctx, n) {
  const map = ctx.app.map, esc = ctx.esc, rich = ctx.app.rich, st = map.stand(n.id), name = id => map.node(id).name;
  const box = (id, why, kind) => '<button class="mpbox ' + kind + '" data-node="' + esc(id) + '"><b>' + esc(name(id)) + '</b><span class="why">' + rich(why) + '</span>' + chip(ctx, id) + '</button>';
  const col = (cls, title, list, kind, none) => '<div class="mpcol ' + cls + '"><h3>' + title + '</h3>' + (list.length ? list.map(x => box(x[0], x[1], kind)).join("") : '<p class="note">' + none + '</p>') + '</div>';
  const near = new Set([...n.needs, ...n.after].map(x => x[0])), before = n.path.filter(id => !near.has(id)).length, later = n.above.filter(id => !near.has(id)).length;
  const todo = n.path.filter(id => map.stand(id).state !== "secure"), shown = allPath ? todo : todo.slice(0, 8), done = n.path.length - todo.length;
  const secs = n.at.map(a => '<button class="btn sm" data-topic="' + esc(a.t) + '" data-scene="' + esc(a.s) + '" title="' + esc(map.lessonTitle(a.t)) + '">' + rich(a.h) + ' ›</button>').join("");
  return '<div class="row tight" style="margin-bottom:12px">' + (trail.length ? '<button class="btn sm" id="map-prev">‹ ' + esc(name(trail[trail.length - 1])) + '</button>' : "") + '<button class="btn sm" id="map-all">All topics</button></div>' +
    '<div class="mpnet">' +
      col("pre", "Know first", n.needs, "need", "Nothing: you can start here.") +
      '<div class="mpcol mid"><div class="mpself"><span class="lbl">' + esc(n.kind) + '</span><h2>' + esc(n.name) + '</h2>' + chip(ctx, n.id) +
        '<div class="mpact">' + secs + (st.questions ? '<button class="btn sm p" data-maptry="' + esc(n.id) + '">Practise ' + plural(st.questions, "question") + ' ›</button>' : '<p class="note">' + (st.test ? "Its questions are in the lesson’s mastery test." : "The bank has no question on it yet.") + '</p>') + '</div></div></div>' +
      col("post", "Leads to", n.after, "next", "No other topic needs it.") +
      '<svg class="mpwire" aria-hidden="true"></svg>' +
    '</div>' +
    (before + later ? '<p class="note mpfar">Further away: ' + [before ? plural(before, "earlier topic") + " come before the ones to know first" : "", later ? plural(later, "later topic") + " build on the ones it leads to" : ""].filter(Boolean).join(", and ") + '.</p>' : "") +
    (n.links.length ? '<div class="card" style="margin-bottom:12px"><h2 style="margin-bottom:4px">Hidden links</h2><p class="note" style="margin-bottom:8px">Connections the lesson order does not show. They help with questions that mix topics.</p>' +
      n.links.map(x => '<div class="mplink">' + box(x[0], x[1], "hid") + '<div class="row tight">' + x[2].map(a => '<button class="btn sm gh" data-topic="' + esc(a.t) + '" data-scene="' + esc(a.s) + '">Read it in ' + esc(map.lessonTitle(a.t)) + ' ›</button>').join("") + '</div></div>').join("") + '</div>' : "") +
    (n.path.length ? '<div class="card" style="margin-bottom:12px"><h2 style="margin-bottom:4px">Your path to this topic</h2><p class="note" style="margin-bottom:8px">' +
      (todo.length ? plural(todo.length, "topic") + " to go, in study order: each comes after what it needs." : "Everything it rests on is secure.") + (done ? " " + plural(done, "topic") + (done === 1 ? " is" : " are") + " already secure and left out." : "") + ' “Secure” means at least 3 questions tried, here or in a mastery test, and 8 in 10 right. If you know a topic well already, skip it.</p>' +
      (shown.length ? '<ol class="mppath">' + shown.map(id => '<li>' + row(ctx, id) + '</li>').join("") + '</ol>' : "") +
      (todo.length > 8 ? '<button class="btn sm" id="map-more" style="margin-top:8px">' + (allPath ? "Show fewer" : "Show all " + todo.length) + '</button>' : "") + '</div>' : "") +
    '<p class="note">A program matches questions to topics by their wording, so now and then one belongs to a neighbouring topic.</p>';
}

/* the lines between the three columns; where the columns stack (a phone) CSS hides them */
function wires(el) {
  const net = el.querySelector(".mpnet"), svg = net && net.querySelector(".mpwire"), self = net && net.querySelector(".mpself"); if (!svg) return;
  const o = net.getBoundingClientRect(), c = self.getBoundingClientRect(), y0 = c.top - o.top + Math.min(c.height / 2, 60);
  svg.setAttribute("viewBox", "0 0 " + o.width + " " + o.height);
  const line = (x1, y1, x2, y2) => { const m = (x1 + x2) / 2; return '<path d="M' + [x1, y1].map(v => v.toFixed(1)) + 'C' + [m, y1, m, y2, x2, y2].map(v => v.toFixed(1)) + '"/><path class="tip" d="M' + (x2 - 6).toFixed(1) + ',' + (y2 - 4).toFixed(1) + 'L' + x2.toFixed(1) + ',' + y2.toFixed(1) + 'L' + (x2 - 6).toFixed(1) + ',' + (y2 + 4).toFixed(1) + '"/>'; };
  svg.innerHTML = [...net.querySelectorAll(".need,.next")].map(b => { const r = b.getBoundingClientRect(), y = r.top - o.top + r.height / 2; return b.classList.contains("need") ? line(r.right - o.left, y, c.left - o.left - 2, y0) : line(c.right - o.left, y0, r.left - o.left - 2, y); }).join("");
}

function wire(ctx, el) {
  const app = ctx.app, map = app.map, $ = s => el.querySelector(s), on = (s, f) => { const b = $(s); if (b) b.onclick = f; };
  on("#map-back", () => app.navigate("progress"));
  on("#map-again", () => { failed = ""; ctx.rerender(); });
  if (map.here() && !map.ready() && !failed && !loading) { loading = true; map.load().catch(e => { failed = "Check the connection. (" + ((e && e.message) || e) + ")"; }).then(() => { loading = false; ctx.rerender(); }); }
  const show = id => { at = id; allPath = false; ctx.rerender(); window.scrollTo(0, 0); const h = document.querySelector("#v-f-map h2"); if (h && id) { h.tabIndex = -1; h.focus({ preventScroll: true }); } };
  const links = box => box.querySelectorAll("[data-node]").forEach(b => { b.onclick = () => { if (at) trail.push(at); show(b.dataset.node); }; });
  links(el);
  on("#map-prev", () => show(trail.pop()));
  on("#map-all", () => { trail = []; show(null); });
  on("#map-more", () => { allPath = !allPath; ctx.rerender(); });
  const f = $("#map-find"); if (f) f.oninput = () => { find = f.value; const h = $("#map-hits"); h.innerHTML = hits(ctx); links(h); };
  el.querySelectorAll(".mpmod").forEach(d => { d.ontoggle = () => { if (!d.isConnected) return; if (d.open) openMods.add(d.dataset.modId); else openMods.delete(d.dataset.modId); }; });
  if (wire.watch) wire.watch.disconnect();
  const net = $(".mpnet"); if (net) { wires(el); wire.watch = new ResizeObserver(() => wires(el)); wire.watch.observe(net); }
}

return { render, wire };
