module.exports = async function (t) {
  const { page, expect } = t;
  await t.open();
  const V = "#v-f-map", ready = () => page.waitForFunction(() => S.map && document.querySelector("#map-find"), null, { timeout: 20000 });
  expect("the map is read only when it is opened", await page.evaluate(() => typeof loadMap === "function"));
  await ready();
  const n = await page.evaluate(() => S.map.nodes.length);
  expect("lists every topic by module (" + n + ")", n > 250 && (await page.locator(V + " .mpmod .mprow").count()) === n);
  expect("shows ten foundations, most needed first", await page.evaluate(() => { const k = [...document.querySelectorAll("#v-f-map .card")].find(c => c.querySelector("h2") && c.querySelector("h2").textContent === "Foundations"); const a = [...k.querySelectorAll(".mprow .note")].map(x => parseInt(x.textContent, 10)); return a.length === 10 && a.every((v, i) => !i || v <= a[i - 1]) && a[9] > 50; }));

  // find a topic by a word of its name and open it
  await page.fill("#map-find", "cramér"); await page.click(V + " #map-hits [data-node=crlb]");
  const g = await page.evaluate(() => { const M = S.map, id = "crlb", ids = s => [...document.querySelectorAll("#v-f-map " + s)].map(b => b.dataset.node).sort().join(); return { pre: ids(".mpcol.pre .mpbox") === M.by[id].needs.map(x => x[0]).sort().join(), post: ids(".mpcol.post .mpbox") === M.after[id].map(x => x[0]).sort().join(), hid: ids(".mpbox.hid") === M.links[id].map(x => x[0]).sort().join(), why: [...document.querySelectorAll("#v-f-map .mpbox .why")].every(w => w.textContent.trim().length > 15), wires: document.querySelectorAll("#v-f-map .mpwire path:not(.tip)").length === M.by[id].needs.length + M.after[id].length }; });
  expect("a topic shows what it needs, what needs it and its hidden links", g.pre && g.post && g.hid, JSON.stringify(g));
  expect("every link gives its reason", g.why); expect("a line is drawn for every direct link", g.wires);
  expect("the path keeps every need before what uses it", await page.evaluate(() => S.map.nodes.every(n => { const p = mapPath(S.map, n.id), at = {}; p.forEach((x, i) => { at[x] = i; }); return new Set(p).size === p.length && p.every(x => S.map.by[x].needs.every(y => at[y[0]] < at[x])) && n.needs.every(y => y[0] in at); })));

  // move along a link and come back
  await page.click(V + " .mpcol.pre [data-node=fisher]");
  expect("a neighbour opens as the topic", (await page.textContent(V + " .mpself h2")).includes("Fisher information"));
  await page.click("#map-prev"); expect("and the way back returns", (await page.textContent(V + " .mpself h2")).includes("Cramér"));

  // the standing comes from the answers, and a secure topic leaves the path
  const before = await page.evaluate(() => mapPath(S.map, "crlb").length);
  await page.evaluate(() => { const q = S.map.by["prob-exp"].q; q.slice(0, 5).forEach(id => { S.att[id] = { o: 1, n: 1, t: 1 }; }); S.map.by.fisher.q.slice(0, 3).forEach(id => { S.att[id] = { o: 0, n: 1, t: 1 }; }); render(); });
  const path = await page.evaluate(() => ({ secure: mapStand(S.map.by["prob-exp"]).state, weak: mapStand(S.map.by.fisher).state, text: document.querySelector("#v-f-map").textContent }));
  expect("three right answers make a topic secure and three wrong ones weak", path.secure === "secure" && path.weak === "weak", JSON.stringify([path.secure, path.weak]));
  expect("the path leaves out what is secure", path.text.includes((before - 1) + " topics to go") && path.text.includes("1 topic is already secure"));
  await page.click("#map-more"); expect("the whole path can be shown", (await page.locator(V + " .mppath li").count()) === before - 1);
  await page.click("#map-all"); expect("a weak topic is listed first", (await page.locator(V + " .card h2").first().textContent()) === "Needs work");

  expect("a mastery test counts, but its questions are not offered for practice", await page.evaluate(() => { const n = S.map.nodes.find(n => !n.q.length && n.test.length > 2), was = mapStand(n).state; n.test.forEach(id => { S.att[id] = { o: 1, n: 1, t: 1 }; }); return was === "new" && mapStand(n).state === "secure" && mapStand(n).questions === 0; }));

  // no formula is left as raw markup in any topic
  expect("no reason is left as raw markup", await page.evaluate(() => { const d = document.createElement("div"); return S.map.nodes.flatMap(n => n.needs.map(x => x[1])).concat(...Object.values(S.map.links).map(l => l.map(x => x[1]))).filter(w => { d.innerHTML = richText(w); d.querySelectorAll(".fb").forEach(x => x.remove()); return /undefined|\[\[|\^\(|\\frac/.test(d.textContent); }).length === 0; }));

  // practise: its own questions, none from a mastery pool, those already right last
  await page.fill("#map-find", "score and fisher"); await page.click(V + " #map-hits [data-node=fisher]"); await page.click(V + " [data-maptry]");
  await page.waitForFunction(() => S.route === "bank" && S.drill, null, { timeout: 30000 });
  const d = await page.evaluate(() => ({ n: S.drill.list.length, all: S.map.by.fisher.q.length, ok: S.drill.list.every(q => S.map.by.fisher.q.includes(q.id) && q.source !== "mastery") }));
  expect("Practise opens all its bank questions", d.n === d.all && d.ok, JSON.stringify(d));

  // from the map to a lesson section, and from a lesson to the map
  await page.evaluate(() => go("f-map")); await page.waitForSelector(V + " .mpact [data-scene]"); const want = await page.evaluate(() => S.map.by.fisher.at[0]);
  await page.click(V + " .mpact [data-scene]"); await page.waitForFunction(() => S.route === "learn" && S.learn.i >= 0, null, { timeout: 20000 });
  expect("a section button opens the lesson there", await page.evaluate(w => S.learn.topicId === w.t && S.lessons[w.t].scenes[S.learn.i].id === w.s, want));
  await page.evaluate(() => { S.learn.i = -1; render(); }); await page.evaluate(() => document.querySelector("#v-learn [data-mapof]").click()); await page.waitForFunction(() => S.route === "f-map");
  expect("a lesson opens the map at its own topics", await page.evaluate(() => { const c = [...document.querySelectorAll("#v-f-map .card")].find(c => (c.querySelector("h2") || {}).textContent === "In this lesson"); return !!c && [...c.querySelectorAll("[data-node]")].map(b => b.dataset.node).join() === S.map.nodes.filter(n => n.at.some(a => a.t === "inference-t6")).map(n => n.id).join(); }));

  // a phone: one column, nothing wider than the screen, for the topics with most links
  await page.setViewportSize({ width: 360, height: 740 });
  const wide = await page.evaluate(async () => { const bad = []; const ids = S.map.nodes.map(n => n.id).sort((a, b) => S.map.after[b].length + S.map.links[b].length - S.map.after[a].length - S.map.links[a].length).slice(0, 25); for (const id of ids) { document.querySelector("#v-f-map [data-node='" + id + "']") || document.querySelector("#map-all").click(); document.querySelector("#v-f-map [data-node='" + id + "']").click(); await new Promise(r => requestAnimationFrame(r)); if (document.documentElement.scrollWidth > innerWidth) bad.push(id); } return bad; });
  expect("fits a phone", !wide.length, wide.join(" "));

  const other = await page.evaluate(() => subjects().find(s => s.id !== "statistics").id);
  await page.evaluate(o => { S.subject = o; render(); }, other);
  expect("another subject says it has no map yet", (await page.textContent(V)).includes("for Statistics only"));
};
