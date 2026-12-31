#!/usr/bin/env node
/* Charts for bank questions, drawn at the question's own numbers.
 *
 *   node tools/question-charts.js apply    check every chart in teach/question-charts.json, then write them into the seeds
 *   node tools/question-charts.js check    the same check, and that the seeds hold exactly these charts (CI: tests/explain.test.js)
 *
 * One entry per question: { id, viz, is }. "is" ties the picture to the answer: an expression that must give the keyed
 * option's number (or true), as in teach/. Besides the arithmetic of tools/teach.js it may use
 *   v("label") or v(0)   a number the chart itself shows        f(k)   the height of the bar at k (chart "pmf")
 *   post(i)              the share of cause i (chart "causes")
 *   pi(i), step(k, i, j), hit(i, j)   for chart "markov", rows counted from 0: the stationary share of state i,
 *                        the chance of going from i to j in k steps, the mean number of steps from i to j
 *   cond(u)              for chart "region": the conditional density on the slice at u
 *   rel(t)               for chart "like": the likelihood at t, divided by the peak of the curve
 *   den(x), cdf(x)       for chart "area": the density and the distribution function at x
 * so a chart with a wrong parameter cannot be written. */
const fs = require("fs"), path = require("path"), { ROOT, SEED } = require("./seed-docs"), teach = require("./teach");
const FILE = path.join(ROOT, "teach", "question-charts.json"), read = f => fs.readFileSync(path.join(ROOT, "src", f), "utf8");

function library() {
  return Function(read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\n" + read("30-viz.js") + "\nreturn {VIZ, VDIST, VDENS, vizTidy, mcInfo, mcStep, mcHit, rgInfo, lkInfo};")();
}
function check(entries, find, L = library()) {
  const errs = [], seen = new Set();
  for (const e of entries) {
    const bad = m => errs.push(e.id + ": " + m), q = find(e.id), C = L.VIZ[e.viz.type];
    if (seen.has(e.id)) bad("listed twice"); seen.add(e.id);
    if (!q) { bad("no such question"); continue; }
    if (!C) { bad("no chart " + e.viz.type); continue; }
    let st, rd; try { st = C.init(e.viz); rd = C.draw(st).read; } catch (x) { bad("does not draw: " + x.message); continue; }
    if (!e.viz.cap || e.viz.cap.length < 30) bad("say what the picture shows (cap)");
    for (const l of [].concat(e.viz.show || [])) if (!rd.some(r => r[0] === l)) bad("no readout " + l + " among " + rd.map(r => r[0]).join(", "));
    const num = r => r[2] !== undefined ? r[2] : +String(r[1]).replace("−", "-");
    const v = l => { const r = typeof l === "number" ? rd[l] : rd.find(x => x[0] === l); if (!r) throw Error("no readout " + l); return num(r); };
    const f = k => L.VDIST[st.d].f(k, st.a), post = i => st.pr[i] * st.l[i] / st.pr.reduce((s, p, j) => s + p * st.l[j], 0);
    const pi = i => L.mcInfo(st.P).pi[i], step = (n, i, j) => L.mcStep(st.P, n, i, j), hit = (i, j) => L.mcHit(st.P, j)[i];
    const den = x => L.VDENS[st.d].f(x, st.a), cdf = x => L.VDENS[st.d].F(x, st.a);
    const cond = u => L.rgInfo(st).slice.c(u), rel = t => L.lkInfo(st).rel(t);
    if (e.viz.type === "region" && Math.abs(L.rgInfo(st).R.total - 1) > 1e-4) bad("the joint density does not add to 1 but to " + L.rgInfo(st).R.total);
    if ((st.d === "lines" || st.d === "poly") && Math.abs(cdf(1e9) - 1) > 1e-9) bad("the area under the density is not 1");
    if (st.P && st.P.some(r => Math.abs(r.reduce((a, b) => a + b, 0) - 1) > 1e-9)) bad("a row of the matrix does not add to 1");
    if (st.d === undefined && st.a && e.viz.type === "branch" && Math.abs(st.a.reduce((a, b) => a + b, 0) - 1) > 1e-9) bad("the offspring chances do not add to 1");
    if (st.pr && Math.abs(st.pr.reduce((a, b) => a + b, 0) - 1) > 1e-9) bad("the causes' probabilities do not add to 1");
    if (e.viz.type === "bvn" && !(st.v[0] > 0 && st.v[1] > 0 && st.c * st.c < st.v[0] * st.v[1])) bad("the variances and the covariance do not fit together");
    if (e.viz.type === "anova" && [st.df, st.ss, st.to].some(a => a && a.length !== st.src.length)) bad("give one number for each source");
    if (e.viz.type === "fit" && st.x.length !== st.y.length) bad("give one y for each x");
    const k = "ABCD".indexOf(q.answer), key = q.options && q.options.length && k >= 0 && q.answer.length === 1 ? q.options[k] : q.answer;
    try { const got = teach.calc(e.is, { v, f, post, pi, step, hit, den, cdf, cond, rel }); if (!teach.matches(got, key)) bad("the check gives " + JSON.stringify(got) + " but the keyed answer is " + key); } catch (x) { bad(e.is + ": " + x.message); }
  }
  return errs;
}
module.exports = { check, library, FILE };
if (require.main === module) {
  const cmd = process.argv[2], entries = JSON.parse(fs.readFileSync(FILE, "utf8")), at = {}, sets = {};
  for (const s of fs.readdirSync(SEED).filter(f => f.endsWith(".json"))) { const d = JSON.parse(fs.readFileSync(path.join(SEED, s), "utf8")); if (Array.isArray(d.items)) { sets[s] = d; for (const q of d.items) if (q && q.id) at[q.id] = [s, q]; } }
  const errs = check(entries, id => at[id] && at[id][1]);
  if (cmd === "check") for (const e of entries) if (at[e.id] && JSON.stringify(at[e.id][1].viz) !== JSON.stringify(e.viz)) errs.push(e.id + ": the seed holds another chart; run apply");
  if (errs.length || !["apply", "check"].includes(cmd)) { console.log(errs.length ? "FAILED (nothing written)\n  " + errs.join("\n  ") : "usage: question-charts.js apply | check"); process.exit(1); }
  if (cmd === "apply") for (const s of new Set(entries.map(e => at[e.id][0]))) {
    for (const e of entries) if (at[e.id][0] === s) at[e.id][1].viz = e.viz;
    teach.save(s.replace(/\.json$/, ""), sets[s]);
  }
  console.log((cmd === "apply" ? "applied " : "checked ") + entries.length + " charts against their questions");
}
