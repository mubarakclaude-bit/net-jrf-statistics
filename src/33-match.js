/* ---------- match the following: two columns that match each other ----------
 * matchLists(q) reads List I and List II from q.pairs, or from a stem that carries them inline in either of the two forms
 * the banks use:
 *   sequential   "… LIST-I (tests): A. …; B. …; C. …; D. …. LIST-II (purpose): I. …; II. …; III. …; IV. …. Choose …"
 *   interleaved  "… LIST-I (Properties) LIST-II (Distribution)  A. … I. …  B. … II. …  C. … III. …  D. … IV. …  Choose …"
 * It returns {lead, tail, hA, hB, a:[{k,t}], b:[{k,t}]}, or null when the stem does not parse cleanly: then the stem is
 * shown as written, never half-split. matchHTML draws the two columns; every pair in the mapping it is given (the
 * candidate's own matching, the option they picked, or the key once revealed) shares one colour across both columns. */
const MT_ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"];
const MT_TAIL = /\s*(Choose the correct answer[\s\S]*)$/i;
function mtLabel(t, side, k) {
  const m = String(t == null ? "" : t).match(/^\s*([A-H]|[IVX]+|\d+)[.)]\s+([\s\S]*)$/);
  return m ? { k: m[1], t: m[2].trim() } : { k: side === "a" ? String.fromCharCode(65 + k) : MT_ROMAN[k], t: String(t == null ? "" : t).trim() };
}
function mtList(body, side) {
  const parts = String(body).split(/;\s+/);
  if (parts.length < 2 || parts.length > 8) return null;
  const out = parts.map((p, k) => {
    const want = side === "a" ? String.fromCharCode(65 + k) : MT_ROMAN[k];
    const m = p.match(/^\s*([A-H]|[IVX]+)\.\s+([\s\S]+)$/);
    return m && m[1] === want ? { k: want, t: m[2].trim() } : null;
  });
  return out.every(Boolean) ? out : null;
}
const mtLead = s => { s = String(s || "").trim(); return s && !/[.:?]$/.test(s) ? s + "." : s; };
const mtHead = (n, sub) => "List " + n + (sub ? " · " + sub.trim() : "");
function matchLists(q) {
  if (!q) return null;
  if ((q.pairs || []).length) {
    const a = q.pairs.map((p, k) => mtLabel(p[0] != null ? p[0] : p.i, "a", k));
    const b = q.pairs.map((p, k) => mtLabel(p[1] != null ? p[1] : p.ii, "b", k));
    return { lead: String(q.stem || ""), tail: "", hA: "List I", hB: "List II", a, b };
  }
  const s = String(q.stem || "");
  if (!/LIST[- ]?I\b/i.test(s)) return null;
  const cut = body => { const t = MT_TAIL.exec(body); return t ? [body.slice(0, t.index), t[1].replace(/\s+\d+\s*$/, "").trim()] : [body, ""]; };
  // sequential: "LIST-I (sub):" … "LIST-II (sub):"
  let m = /LIST[- ]?I\s*(?:\(([^)]*)\))?\s*:\s*/i.exec(s);
  if (m) {
    const rest = s.slice(m.index + m[0].length), m2 = /\s*LIST[- ]?II\s*(?:\(([^)]*)\))?\s*:\s*/i.exec(rest);
    if (m2) {
      const [b2, tail] = cut(rest.slice(m2.index + m2[0].length));
      const a = mtList(rest.slice(0, m2.index).trim().replace(/\.$/, ""), "a"), b = mtList(b2.trim().replace(/\.$/, ""), "b");
      if (a && b) return { lead: mtLead(s.slice(0, m.index)), tail, hA: mtHead("I", m[1]), hB: mtHead("II", m2[1]), a, b };
    }
  }
  // interleaved: "LIST-I (sub) LIST-II (sub)  A. … I. …  B. … II. …"
  m = /LIST[- ]?I\s*(?:\(([^)]*)\))?\s+LIST[- ]?II\s*(?:\(([^)]*)\))?\s+(?=A\.\s)/i.exec(s);
  if (m) {
    const [body, tail] = cut(s.slice(m.index + m[0].length));
    for (let n = 4; n >= 2; n--) {
      const re = new RegExp("^" + Array.from({ length: n }, (_, k) =>
        String.fromCharCode(65 + k) + "\\.\\s+([\\s\\S]*?)\\s+" + MT_ROMAN[k] + "\\.\\s+([\\s\\S]*?)").join("\\s+") + "\\s*$");
      const r = re.exec(body.trim());
      if (r) {
        const a = [], b = [];
        for (let k = 0; k < n; k++) { a.push({ k: String.fromCharCode(65 + k), t: r[2 * k + 1].trim() }); b.push({ k: MT_ROMAN[k], t: r[2 * k + 2].trim() }); }
        return { lead: mtLead(s.slice(0, m.index)), tail, hA: mtHead("I", m[1]), hB: mtHead("II", m[2]), a, b };
      }
    }
  }
  return null;
}
// "A-III, B-IV, C-II, D-I" → {A:"III", B:"IV", C:"II", D:"I"}; trailing page numbers and other noise are ignored
function mtMap(o) {
  const r = {};
  String(o == null ? "" : o).replace(/\b([A-H])\s*[-–—→:]\s*([IVX]+|\d+)\b/g, (_, a, b) => { r[a] = b; return ""; });
  return r;
}
// true when an option's mapping disagrees with a row the candidate has already paired
const mtClash = (opt, mine) => Object.keys(mine).some(a => opt[a] && opt[a] !== mine[a]);
const mtSame = (x, y) => { const k = Object.keys(x); return k.length > 0 && k.length === Object.keys(y).length && k.every(a => x[a] === y[a]); };
// the option letters whose mapping is exactly `mine`
const mtOptionsFor = (q, mine) => (q.options || []).map((o, k) => mtSame(mtMap(o), mine) ? String.fromCharCode(65 + k) : null).filter(Boolean);
/* o: {map, live, sel, mine, key, pickMap}
 *   map    the pairs to colour (letter → numeral)
 *   live   draw buttons (data-mta / data-mtb) so the candidate can pair rows by tapping
 *   sel    the List I letter waiting for its partner */
function matchHTML(q, o) {
  const L = matchLists(q);
  if (!L) return "";
  o = o || {};
  const map = o.map || {}, live = !!o.live, tag = live ? "button" : "div";
  const ai = {}; L.a.forEach((x, k) => { ai[x.k] = k; });
  const back = {}; Object.keys(map).forEach(a => { back[map[a]] = a; });
  const cell = (side, x) => {
    const partner = side === "a" ? map[x.k] : back[x.k], tint = side === "a" ? (partner ? ai[x.k] : null) : (partner ? ai[partner] : null);
    const cls = "mx-i" + (tint != null ? " p" + (tint % 6) : "") + (side === "a" && o.sel === x.k ? " sel" : "");
    const attr = live ? ' type="button" data-mt' + side + '="' + esc(x.k) + '"' + (side === "a" ? ' aria-pressed="' + (o.sel === x.k) + '"' : "") : "";
    return "<" + tag + ' class="' + cls + '"' + attr + '><span class="mx-k">' + esc(x.k) + '</span><span class="mx-t">' + richText(x.t) + "</span>" +
      (partner ? '<span class="mx-to">' + (side === "a" ? "→ " : "← ") + esc(partner) + "</span>" : "") + "</" + tag + ">";
  };
  return '<div class="mx' + (live ? " live" : "") + '" role="group" aria-label="Match List I with List II">' +
    '<div class="mx-col"><div class="mx-h">' + esc(L.hA) + "</div>" + L.a.map(x => cell("a", x)).join("") + "</div>" +
    '<div class="mx-col"><div class="mx-h">' + esc(L.hB) + "</div>" + L.b.map(x => cell("b", x)).join("") + "</div></div>";
}
// the drill's pairing line: what the candidate has matched so far and which option that is
function matchStatus(q, mine, sel) {
  const L = matchLists(q);
  if (!L) return "";
  const n = Object.keys(mine).length, full = n === L.a.length;
  const hits = full ? mtOptionsFor(q, mine) : [];
  const read = L.a.map(x => x.k + "-" + (mine[x.k] || "?")).join(", ");
  const alive = (q.options || []).map((o, k) => mtClash(mtMap(o), mine) ? null : String.fromCharCode(65 + k)).filter(Boolean);
  const msg = !n ? "Tap a row in List I, then its partner in List II. Or match on paper." :
    !full ? (alive.length === 1 ? "Only option " + alive[0] + " fits so far. " : alive.length ? "Still possible: " + alive.join(", ") + ". " : "No option fits these pairs: recheck one. ") +
      "Now " + (sel ? "pick the partner for " + sel : "tap the next row in List I") + "." :
    hits.length === 1 ? "That is option " + hits[0] + ", selected below." :
    hits.length ? "That matches options " + hits.join(", ") + "." : "No option has this matching: recheck a pair.";
  return '<div class="mx-st' + (full ? (hits.length ? " ok" : " bad") : "") + '"><span class="mx-read num">' + esc(read) + "</span><span>" + esc(msg) + "</span>" +
    (n ? '<button class="btn sm gh" type="button" data-mtclr="1">clear</button>' : "") + "</div>";
}
// after the answer: the key read across, row by row, with where the picked option disagreed
function matchKeyHTML(q, pick) {
  const L = matchLists(q);
  if (!L || !q.answer || !/^[A-H]$/.test(q.answer)) return "";
  const key = mtMap((q.options || [])[q.answer.charCodeAt(0) - 65]);
  if (Object.keys(key).length !== L.a.length) return "";
  const said = pick ? mtMap((q.options || [])[pick.charCodeAt(0) - 65]) : {};
  const bt = {}; L.b.forEach(x => { bt[x.k] = x.t; });
  return '<div class="mxkey"><h4>The key, row by row</h4>' + L.a.map((x, k) => {
    const r = key[x.k], wrong = pick && said[x.k] && said[x.k] !== r;
    return '<div class="mxk-r p' + (k % 6) + (wrong ? " bad" : "") + '"><span class="mx-k">' + esc(x.k) + '</span><span class="mx-t">' + richText(x.t) + "</span>" +
      '<span class="mxk-ar">→</span><span class="mx-k">' + esc(r) + '</span><span class="mx-t">' + richText(bt[r] || "") + "</span>" +
      (pick ? (wrong ? '<span class="mxk-v">✗ yours: ' + esc(said[x.k]) + "</span>" : '<span class="mxk-v ok">✓</span>') : "") + "</div>";
  }).join("") + "</div>";
}

/* The steps of an ordering question, one per line. Some sets already letter the steps in the text; the letter is shown once. */
function seqHTML(q){
  if(!(q.items||[]).length)return "";
  return '<div class="seq">'+q.items.map((it,k)=>'<div><b>'+String.fromCharCode(65+k)+'</b><span>'+richText(String(it).replace(new RegExp("^"+String.fromCharCode(65+k)+"[.)]\\s+"),""))+'</span></div>').join("")+'</div>';
}
