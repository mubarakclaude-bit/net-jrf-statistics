/* The list of common mix-ups. The entries, their cards and the counts come from the app (ctx.app.mixups, mixupHTML). */
const plural = (n, one, many) => n + " " + (n === 1 ? one : many);
let only = false;                       // show only those with a wrong answer; kept while the app is open
const opened = new Set();               // the entries left open: a redraw, or coming back from practice, keeps them

function line(x) {
  if (!x.questions) return "";
  if (!x.tried) return plural(x.questions, "question", "questions") + " to practise";
  return x.wrong ? x.wrong + " of " + x.tried + " tried " + (x.wrong === 1 ? "is" : "are") + " wrong" : "all " + x.tried + " tried are right";
}

function render(ctx) {
  const app = ctx.app, esc = ctx.esc, all = app.mixups(), missed = all.filter(x => x.wrong), list = only && missed.length ? missed : all;
  const mods = []; for (const x of list) { let g = mods.find(m => m.id === x.moduleId); if (!g) mods.push(g = { id: x.moduleId, name: x.moduleName, items: [] }); g.items.push(x); }
  return '<div class="hd"><h1>Common mix-ups</h1><p>Ideas that are easy to confuse, and how to tell them apart. When you pick an answer that comes from one of these, its card also appears under the question.</p>' +
    '<div class="sp"><button class="btn sm" id="mixups-back">‹ Progress</button></div></div>' +
    (!all.length ? '<div class="empty"><h3>Nothing here yet</h3><p>There are no mix-ups written for this subject.</p></div>' :
      (missed.length ? '<div class="row tight" style="margin-bottom:12px"><button class="tog" id="mixups-only" aria-pressed="' + (list === missed) + '">Only the ' + missed.length + ' you got wrong</button></div>' : "") +
      mods.map(g => '<div class="card" style="margin-bottom:12px"><h3 style="margin-bottom:6px">' + app.ui.nTag(app.ui.modNo(g.id)) + esc(g.name) + '</h3>' +
        g.items.map(x => '<details class="mxi" data-mixup="' + esc(x.id) + '"' + (opened.has(x.id) ? " open" : "") + '><summary><span>' + app.rich(x.name) + '</span><span class="note">' + esc(line(x)) + '</span></summary>' + app.mixupHTML(x.id) + '</details>').join("") + '</div>').join(""));
}

function wire(ctx, el) {
  const b = el.querySelector("#mixups-back"); if (b) b.onclick = () => ctx.app.navigate("progress");
  el.querySelectorAll(".mxi").forEach(d => { d.ontoggle = () => { if (!d.isConnected) return; if (d.open) opened.add(d.dataset.mixup); else opened.delete(d.dataset.mixup); }; });
  const o = el.querySelector("#mixups-only"); if (o) o.onclick = () => { only = !only; ctx.rerender(); };
}

return { render, wire };
