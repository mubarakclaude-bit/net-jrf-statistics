/* ===================== formula layout =====================
   Formulas were authored on one line, with exponents as ^(...) and denominators as a
   slash: "f = θ^(−n) · I(max ≤ θ)", "x/p − (1 − x)/(1 − p)". Readable to someone fluent,
   hard work for everyone else, which is the wrong way round for this app. This renders
   them as they look on paper: exponents raised, denominators under a rule.

   Two passes. The first lexes the string into atoms — a balanced bracket group, a run of
   identifier characters, or a single other character. The second folds ^ onto the atom
   before it (tighter), then / into a fraction of the atoms either side. Anything that
   does not lex cleanly is returned in the old one-line form: showing a formula plainly
   costs little, showing a rearranged formula costs a mark.

   Two checks guard it, because one was not enough. Character preservation catches dropped
   or duplicated symbols. It does NOT catch regrouping: an early version rendered p/p² as
   (p/p)², losing no characters while changing the formula. So the atom rules below keep a
   trailing exponent attached to its base, and mathtest.js asserts the exact structure of
   a set of known formulas rather than only their characters.
*/
const MATHCACHE = {};

/* A bar, hat or tilde over a letter. Most text fonts, the app's included, cannot place one over X, β or θ: the mark lands
   beside the letter. So it is drawn (.ovr in 02-ws.css) and the typed mark stays in the text, at size zero, for copying. */
const MACCENT = /(\([^()<>]{1,20}\)(?=\u0305)|[^\s\u0300-\u036f;])([\u0302-\u0305])/gu;
const MTALL = /[A-ZΑ-Ω∑bdfhkltβδζθλξ()|]/;
const MMARK = { "\u0302": "h", "\u0303": "w", "\u0304": "b", "\u0305": "o" };
const mesc = s => esc(s).replace(MACCENT, (m, c, k) =>
  '<span class="ovr ovr-' + MMARK[k] + (MTALL.test(c) ? " ovr-t" : "") + '">' + c + '<span class="ovrm">' + k + "</span></span>");
/* SVG text cannot be drawn over, so there the letter borrows a font that places marks */
const svgEsc = s => esc(s).replace(MACCENT, '<tspan class="ovrs">$1$2</tspan>');

/* identifier characters: letters, digits, Greek, the operators that bind to a symbol
   rather than separate it, Unicode sub/superscripts, primes and accents */
const MIDENT = /[A-Za-z0-9α-ωΑ-Ω∂ℓΣ∑∏√ℝȳȲŷŶθλμσπβγδεζηικνξορτυφχψ₀-₉ᵢⱼₙₖₜ⁰-ₜᴬ-ᵪʰ-ˣ¹²³ⁿ\u0300-\u036f'′!]/;
/* any raised character. ⁿ⁺¹ is one exponent, so "Σ(−1)ⁿ⁺¹/n" is never "ⁿ⁺ and then 1 over n"; and ⁻¹/² is one exponent too */
const MRAISED = /[²³¹\u2070-\u207f\u1d2c-\u1d61\u02b0-\u02e3]/;
const MOPEN = { "(": ")", "[": "]", "{": "}" };
/* a slash that is not a division: the queue M/M/1, a speed in km/h, the year 1933/1934 or 2023/24 */
const NOFRAC = /^(?:[MGDE]\/[MGDE]\/(?:\d+|[∞cskm])|(?:km|cm|mm|m|kg|g|mg)\/(?:h|hr|s|min|ha|day|l|cm³|m³)|(?:1[89]|20)\d\d\/(?:(?:1[89]|20)\d\d|\d\d))(?![\p{L}\d])/u;

/* ---- subscripts typed with an underscore ----
   z_α, X_(1), t_{n−1,α/2}, SS_Total. Where the subscript ENDS is the hard part: z_ασ is z_α times σ, N_hS_h is N_h times
   S_h, and P_ZX is P_Z times X, yet S_XY and SS_Total are single symbols. So a subscript is a bracketed group, a number, one
   letter, or a word or pair on the list below. Anything else (seq_len, a file name, a web address, a blank to fill in) is
   left exactly as typed. */
const SUBWORD = new Set(("ij ik jk ijk ii jj kk xy yx xx yy 0j 1j st cl reg eff adj aux pop sys sr ss qB " +
  "max min old new sum full restricted fitted saturated naive true low high unit stage target design single complete corrected " +
  "circ rank bayes system effect error treatment Tr Tot Treat Total Treatment Error Block Row Column " +
  "OLS GLS 2SLS IV ML MLE MM MOM UMVU HT HH SYG SRS WR WOR ES LC AB").split(" "));
const SUBPAIR = /^[TXYZ]{2}$/;                                // S_XY, σ_YX, b_XZ; but P_ZX and M_ZX are products
const SUBBASE = /^(sup|inf|lim|max|min|log|plim|argmax|argmin|Var|Cov|Corr|Bias|bias|power|df)$/;
const SMARK = /[̀-ͯ²³¹⁻′'*]/;

/* Every subscript in s, as {at: the underscore, from: where its base starts, end, text, open}. */
function mathSubs(s) {
  const out = [];
  if (s.indexOf("_") < 0) return out;
  let floor = 0;                                              // a base never reaches back into the previous subscript
  for (let i = s.indexOf("_"); i >= 0; i = s.indexOf("_", i + 1)) {
    if (i < floor) continue;
    let b = i;
    while (b > floor && SMARK.test(s[b - 1])) b--;
    if (b <= floor || !/[\p{L}∑∏∫∬∭]/u.test(s[b - 1])) continue;
    let run = b;
    while (run > floor && /[A-Za-z]/.test(s[run - 1])) run--;
    const word = s.slice(run, b), rest = s.slice(i + 1);
    let from = b - 1, text = null, open = "", len = 0;
    if (MOPEN[rest[0]] && (rest[0] !== "[" || /[∫∬∭]/.test(s[b - 1]))) {
      let d = 0, j = 0;
      for (; j < rest.length; j++) { if (MOPEN[rest[j]]) d++; else if (/[)\]}]/.test(rest[j]) && !--d) break }
      if (j > 1 && j < rest.length && j <= 40) { text = rest.slice(1, j); open = rest[0]; len = j + 1 }
    } else {
      let m = /^\d*[A-Za-z]+/.exec(rest);
      if (m && SMARK.test(rest[m[0].length] || "") && /[̀-ͯ]/.test(rest[m[0].length])) m = [m[0].slice(0, -1)];   // N_hx̄: x̄ is the next symbol
      let w = m ? m[0] : "";
      if (w.length > 1 && rest[m[0].length] === "_" && w === m[0]) w = w.slice(0, -1);   // N_hS_h: S is the next base
      if (w.length === 1 || SUBWORD.has(w) || (SUBPAIR.test(w) && !/[PM]$/.test(word))) text = w;
      else if (SUBPAIR.test(w)) text = w[0];
      else if (!w || /^\d/.test(w)) { const g = /^(\d+|[α-ωΑ-Ωℝ₀-₉][̀-ͯ]?|·[a-z]|[∞+](?![\p{L}\d]))/u.exec(rest); if (g) text = g[0] }
      if (text) len = text.length;
    }
    if (!text) continue;
    // what the base may be: one symbol; a product of two ("pu_i"); capitals (MS_E); or a known name (sup_θ, Var_θ, df_Error)
    if (word.length > 1) {
      if (SUBBASE.test(word) || /^[A-Z]+$/.test(word)) from = run;
      else if (word.length > 2 || (text.length > 1 && !open && !/[A-Z]$/.test(word))) continue;
    }
    const tok = s.slice(0, i).split(/\s/).pop() + s.slice(i).split(/\s/)[0];
    if (/:\/\/|www\.|\.(py|js|json|pdf|csv|html?)\b/.test(tok)) continue;
    floor = i + 1 + len;
    out.push({ at: i, from: from, end: floor, text: text, open: open });
  }
  return out;
}
// X_(1) keeps its brackets, which mean "ordered"; z_(α/2) needs them only on one line
const subText = x => x.open === "[" ? "[" + x.text + "]" : x.open === "(" && !/^α\//.test(x.text) ? "(" + x.text + ")" : x.text;
const subHTML = x => "<sub>" + escSub(subText(x)) + "</sub>";
/* Plain text with its subscripts lowered and everything else untouched. */
function escSub(s) {
  s = String(s);
  let out = "", at = 0;
  for (const x of mathSubs(s)) { out += mesc(s.slice(at, x.at)) + subHTML(x); at = x.end }
  return out + mesc(s.slice(at));
}
/* The same for a label drawn inside an SVG, where <sub> does not exist: step down, then back up for whatever follows. */
function svgText(s) {
  s = String(s == null ? "" : s);
  let out = "", at = 0, low = false;
  const plain = t => { if (!t) return; out += low ? '<tspan dy="-3">' + svgEsc(t) + "</tspan>" : svgEsc(t); low = false };
  for (const x of mathSubs(s)) {
    plain(s.slice(at, x.at));
    out += '<tspan font-size="75%"' + (low ? "" : ' dy="3"') + ">" + svgEsc(subText(x)) + "</tspan>";
    low = true; at = x.end;
  }
  plain(s.slice(at));
  return out;
}
const mathNoSubs = s => { let out = "", at = 0; for (const x of mathSubs(s)) { out += s.slice(at, x.at) + "₁"; at = x.end } return out + s.slice(at) };

function mathLex(s) {
  const out = [];
  const subs = mathSubs(s);
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    while (subs.length && subs[0].from < i) subs.shift();      // those inside a bracket were read by the call for that bracket
    const x = subs.length && subs[0].from === i ? subs.shift() : null;
    if (x) {
      out.push({ t: "sub", base: s.slice(x.from, x.at), sub: x });
      i = x.end;
    } else if (MOPEN[c]) {
      let d = 0, j = i;
      for (; j < s.length; j++) {
        if (MOPEN[s[j]]) d++;
        else if (s[j] === ")" || s[j] === "]" || s[j] === "}") { d--; if (!d) break }
      }
      if (j >= s.length) return null;                       // unbalanced
      const inner = mathLex(s.slice(i + 1, j));
      if (!inner) return null;
      out.push({ t: "grp", open: c, close: s[j], kids: inner });
      i = j + 1;
    } else if (c === ")" || c === "]" || c === "}") {
      return null;                                           // stray close
    } else if (c === "|" && /^\|[^|\s]{1,14}\|\^/.test(s.slice(i))) {   // |Σ|^(−n/2): the power belongs to the whole of |Σ|
      const j = s.indexOf("|", i + 1), inner = mathLex(s.slice(i + 1, j));
      if (!inner) return null;
      out.push({ t: "grp", open: c, close: c, kids: inner });
      i = j + 1;
    } else if (/[A-Za-z\d]/.test(c) && !MIDENT.test(s[i - 1] || " ") && NOFRAC.test(s.slice(i))) {
      const v = NOFRAC.exec(s.slice(i))[0];
      out.push({ t: "id", v: v });
      i += v.length;
    } else if (MIDENT.test(c)) {
      let v = "";
      // a decimal point between two digits belongs to the number: 16/0.64 is 16 over 0.64, not (16/0).64
      while (i < s.length && !(v && subs.length && subs[0].from === i) && (MIDENT.test(s[i]) || (s[i] === "." && /\d/.test(s[i - 1]) && /\d/.test(s[i + 1] || "")) ||
             (s[i] === "/" && (/[¹²³\u2070-\u2079]{2}/.test(s[i - 1] + s[i + 1]) || /[\u2080-\u209c]{2}/.test(s[i - 1] + s[i + 1]))))) { v += s[i]; i++ }
      out.push({ t: "id", v: v });
    } else {
      let v = c;
      i++;
      if (/[∫∬∭]/.test(c)) while (i < s.length && (/[²³¹\u2070-\u209c\u1d2c-\u1d6a\u02b0-\u02e3]/.test(s[i]) || (s[i] === "/" && /[\u2080-\u2089]{2}/.test(s[i - 1] + s[i + 1])))) v += s[i++];    // its limits
      out.push({ t: "op", v: v });
    }
  }
  return out;
}

/* an integral sign with its limits applies to what follows; it is not a factor in a numerator */
const isIntegral = n => !!n && /^[∫∬∭]/.test(n.t === "op" ? n.v : n.t === "sub" ? n.base : "") || (!!n && n.t === "sup" && isIntegral(n.base));
const isAtom = n => n && !isIntegral(n) && (n.t === "grp" || n.t === "id" || n.t === "sup" || n.t === "sub" ||
                          n.t === "frac" || n.t === "app");

/* ---- Σ1/n is a sum of fractions ----
   Σ(O−E)²/E, Σ1/n and Σxⁿ/n! add up fractions whose bottom changes from term to term, so the sign has to stand in FRONT of
   the fraction: over the bar, Σ1/n would read as "the sum of 1, divided by n". Where the bottom is the same in every term,
   as in Σxᵢ/n, both readings are equal and the sum stays on top. So does a ratio of two sums, Σxy/Σx². A matrix Σ is never
   moved: nothing follows it (Σ/n), or an exponent does (Σ⁻¹/m). */
const SUMOP = /^([^Σ∑∏]*?)((?:[Σ∑∏](?:[ᵢⱼₖₙₘₜₕₗₛᵣ]₌[₀-ₜᵢ-ᵪ∞]+[⁰¹²³⁴-⁹⁺⁻ⁿᵐᵏ∞]*|[ᵢⱼₖₙₘₜₕₗₛᵣ]{1,2}(?![₀-₉₊₋])|_\{[^{}]*\}|_[a-z](?![a-z]))?\s*)+)([^]*)$/;
const IDX = "ijkhnmtrsl", RAISED = { "ⁱ": "i", "ʲ": "j", "ᵏ": "k", "ʰ": "h", "ⁿ": "n", "ᵐ": "m", "ᵗ": "t", "ʳ": "r", "ˢ": "s", "ˡ": "l" };
const LOWERED = { "ᵢ": "i", "ⱼ": "j", "ₖ": "k", "ₕ": "h", "ₙ": "n", "ₘ": "m", "ₜ": "t", "ᵣ": "r", "ₛ": "s", "ₗ": "l" };
/* Does the bottom change with the index of the sum? The index is a letter the sum names below its sign, or one the term
   carries as a subscript or an exponent. */
function sumVaries(op, term, den) {
  if (!term || /[Σ∑∏]/.test(term + den) || /^[\u0300-\u036f′'₀-₉]/.test(term) || MRAISED.test(term[0])) return false;
  if (term === "1") return /[a-zα-ω]/.test(den) || Object.keys(LOWERED).concat(Object.keys(RAISED)).some(c => den.includes(c));
  if (den === "E" && /[OE]/.test(term)) return true;          // (O − E)²/E, observed and expected written without subscripts
  const at = new Set();
  for (const c of op + term) if (LOWERED[c]) at.add(LOWERED[c]);
  for (const c of term) if (RAISED[c]) at.add(RAISED[c]);
  for (const m of (op + term).matchAll(/_[{(]?([a-z])(?![a-z]{2})([a-z]?)/g)) { at.add(m[1]); if (m[2]) at.add(m[2]) }
  for (const m of term.matchAll(/\^[({]?([a-z])(?![a-z])/g)) at.add(m[1]);
  return [...IDX].some(l => at.has(l) && ([...den].some(c => LOWERED[c] === l || RAISED[c] === l) || new RegExp("(?<![A-Za-z])" + l + "(?![A-Za-z]{2})").test(den)));
}
const mathText = n => n.t === "id" || n.t === "op" ? n.v : n.t === "sub" ? n.base + "_" + (n.sub.open ? n.sub.open + n.sub.text + MOPEN[n.sub.open] : n.sub.text) :
  n.t === "sup" ? mathText(n.base) + "^" + mathText(n.sup) : n.t === "frac" ? mathText(n.num) + "/" + mathText(n.den) :
  (n.t === "grp" ? n.open : "") + n.kids.map(mathText).join("") + (n.t === "grp" ? n.close : "");
/* The top of a fraction in two: what stands in front (a factor and the sum sign), and the term. Null when the sum stays on top. */
function sumCut(num, den) {
  const kids = num.t === "app" ? num.kids : [num], one = a => a.length === 1 ? a[0] : { t: "app", kids: a };
  const has = n => n.t !== "grp" && /[Σ∑∏]/.test(n.t === "sup" ? mathText(n.base) : mathText(n));
  const p = kids.findIndex(has);
  if (p < 0 || kids.slice(p + 1).some(has)) return null;
  const k = kids[p], base = k.t === "sup" ? k.base : k;
  let head, term;
  if (base.t === "sub") { if (!/^[Σ∑∏]$/.test(base.base)) return null; head = [k]; term = [] }              // ∑_{i=1}^n and Σ_i∈s
  else if (base.t !== "id") return null;
  else {
    const m = SUMOP.exec(base.v);
    if (!m || (k.t === "sup" && !m[3])) return null;                                                           // Σ^(−1)
    head = [{ t: "id", v: m[1] + m[2] }];
    term = !m[3] ? [] : [k.t === "sup" ? { t: "sup", base: { t: "id", v: m[3] }, sup: k.sup } : { t: "id", v: m[3] }];
  }
  term = term.concat(kids.slice(p + 1));
  if (!term.length || !sumVaries(head.map(mathText).join(""), term.map(mathText).join(""), mathText(den))) return null;
  return { head: one(kids.slice(0, p).concat(head)), num: one(term) };
}
/* The same for a spaced slash, "Σ (Oᵢ − Eᵢ)² / Eᵢ", where the top is still text. */
function sumCutText(num, den) {
  const m = SUMOP.exec(num);
  if (!m || /[([{+]|\S\s*[−-]/.test(m[1])) return null;
  let d = 0;
  for (const c of m[3]) { if (MOPEN[c]) d++; else if (/[)\]}]/.test(c)) d--; else if (!d && /[+−,]/.test(c)) return null }
  return sumVaries(m[2], m[3], den) ? { head: (m[1] + m[2]).trimEnd(), num: m[3] } : null;
}

function mathFold(toks) {
  if (toks.indexOf(null) >= 0) return null;                // an inner bracket did not parse, so neither does this
  // pass 1 — ^ binds to the single atom immediately before it
  let a = [];
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t.t === "op" && t.v === "^") {
      const base = a[a.length - 1], after = toks[i + 1];
      const nxt = isIntegral(base) && after && after.t === "op" && after.v === "∞" ? { t: "id", v: "∞" } : after;   // ∫₀^∞: ∞ is a limit here
      if (!(isAtom(base) || isIntegral(base)) || !isAtom(nxt)) return null;
      a.pop();
      a.push({ t: "sup", base: base, sup: nxt });
      i++;
    } else a.push(t);
  }
  // pass 2 — juxtaposition: atoms written side by side with nothing between them are one
  // atom, so p(1−p), C(n,t) and ∏xᵢ! each go whole into a numerator or denominator
  let j = [];
  for (let i = 0; i < a.length; i++) {
    const t = a[i];
    if (isAtom(t) && isAtom(j[j.length - 1])) {
      const prev = j.pop();
      j.push({ t: "app", kids: (prev.t === "app" ? prev.kids : [prev]).concat([t]) });
    } else j.push(t);
  }
  // pass 3 — / makes a fraction of the atoms either side
  let b = [];
  for (let i = 0; i < j.length; i++) {
    const t = j[i];
    if (t.t === "op" && t.v === "/") {
      const num = b[b.length - 1], den = j[i + 1];
      if (!isAtom(num) || !isAtom(den)) return null;
      const first = num.t === "app" ? num.kids[0] : num;
      const half = n => n.t === "id" && (n.v.split("₍").length !== n.v.split("₎").length);
      if ((num.kids || [num]).concat(den.kids && den.t === "app" ? den.kids : [den]).some(half)) { b.push(t); continue }   // X₍(n+1)/2₎
      if (first.t === "id" && MRAISED.test(first.v[0])) { b.push(t); continue }    // |x−a|ⁿ⁺¹/2: that exponent belongs to something further left
      b.pop();
      const cut = sumCut(num, den);                          // Σ1/n: the sign goes in front, the 1 over the n
      if (cut) b.push(cut.head);
      b.push({ t: "frac", num: cut ? cut.num : num, den: den });
      i++;
    } else b.push(t);
  }
  return b;
}

/* (1/n)² keeps its brackets: without them the power looks as if it belonged to the n */
/* the bar already groups what is above and below it: (n−1)/(∑ ln Xᵢ) needs no brackets once it is drawn. They stay in the
   text as .fb, and show again in an exponent, where a fraction is set on one line: e^(−(x−θ)/β). */
/* (1, −1, 1)/√3 is a vector over a number, so those brackets do stay */
const unwrap = n => n.t === "grp" && n.open === "(" && n.close === ")" && !n.kids.some(k => k.t === "op" && k.v === ",")
  ? '<span class="fb">(</span>' + mathRender(n.kids) + '<span class="fb">)</span>' : mathRender([n]);
const raisedNext = n => !!n && n.t === "id" && MRAISED.test(n.v[0]);
function mathRender(nodes) {
  return nodes.map((n, i) => {
    if (n.t === "id" || n.t === "op") return mesc(n.v);
    if (n.t === "grp") {
      const inner = mathRender(n.kids);
      // brackets whose only job was to delimit a fraction can go; after a symbol they are its argument, as in Φ(1/√α)
      const arg = nodes[i - 1] && /^(id|sub|sup)$/.test(nodes[i - 1].t);
      // (1/2)(1/3) is a product: without the brackets it reads as two loose fractions
      const times = [nodes[i - 1], nodes[i + 1]].some(m => m && m.t === "grp" && m.open === "(");
      return (!arg && !times && n.kids.length === 1 && n.kids[0].t === "frac" && !raisedNext(nodes[i + 1]) && !n.pow)
        ? inner : mesc(n.open) + inner + mesc(n.close);
    }
    if (n.t === "app") return mathRender(n.kids);
    if (n.t === "sub") return mesc(n.base) + subHTML(n.sub);
    if (n.t === "sup") {
      const e = n.sup;
      const inner = (e.t === "grp") ? mathRender(e.kids) : mathRender([e]);
      return mathRender([n.base.t === "grp" ? Object.assign({ pow: 1 }, n.base) : n.base]) + "<sup>" + inner + "</sup>";
    }
    if (n.t === "frac")
      return '<span class="frac"><span class="fnum">' + unwrap(n.num) +
             '</span><span class="fden">' + unwrap(n.den) + "</span></span>";
    return "";
  }).join("");
}

function mathWalk(nodes) {                 // fold inside groups too
  return nodes.map(n => {
    if (n.t !== "grp") return n;
    const k = mathFold(mathWalk(n.kids));
    return k ? { t: "grp", open: n.open, close: n.close, kids: k } : null;
  });
}

const mathBare = t => String(t).replace(/[()[\]{}\s^/_]/g, "");
/* ∑ᵢ₌₁ⁿ and ∑_{i=1}^n are drawn as textbooks do, with the limits above and below the sign. This runs on finished HTML; data-m
   keeps the text as typed, so mathVis still sees the source and the "nothing was lost" checks keep working. */
const LOWDIG = { "₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9", "₊": "+", "₋": "−", "₌": "=", "ᵢ": "i", "ⱼ": "j", "ₖ": "k", "ₙ": "n", "ₘ": "m", "ₜ": "t", "ₕ": "h", "ₗ": "l", "ₛ": "s", "ₓ": "x", "ₚ": "p", "ᵣ": "r",
  "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁺": "+", "⁻": "−", "ⁿ": "n", "ᵐ": "m", "ᵏ": "k", "ⁱ": "i", "ʲ": "j", "ᵖ": "p", "ʳ": "r", "ˡ": "l", "ᴺ": "N", "ᴸ": "L", "ˢ": "s", "ᵗ": "t" };
const unlow = t => [...t].map(c => LOWDIG[c] || c).join("");
const bigOne = (m, op, lo, hi) => '<span class="bigop" data-m="' + m + '"><span class="bhi">' + (hi || "&nbsp;") + '</span><span class="bop">' + op + '</span><span class="blo">' + lo + "</span></span>";
function bigOps(h) {
  if (!/[∑∏Σ∫]/.test(h)) return h;
  // ∫(−π to π) and ∫₁∞: the limits stand beside the sign
  h = h.replace(/∫\(([^()<>]{1,8}) to ([^()<>]{1,8})\)/g, (m, lo, hi) => '<span class="ilim" data-m="' + m + '">∫<sub>' + lo + "</sub><sup>" + hi + "</sup></span>")
    .replace(/(∫[₀-₉₊₋ₐₙₓₜ]+)∞/g, "$1<sup>∞</sup>");
  if (!/[∑∏Σ]/.test(h)) return h;
  // Σ(k = 1..n), Σ(k = −∞ to ∞) and Σ(j ≥ 0) are the same thing typed on one line
  h = h.replace(/([∑∏Σ])\(([a-z] ?= ?[^()<>.]{1,6}?)(?: to |\.\.+|…)\s?([^()<>]{1,6})\)/g, (m, op, lo, hi) => bigOne(m, op, lo, hi))
    .replace(/([∑∏Σ])\(([a-z] ?(?:≥|≤|≠|&lt;|&gt;) ?[^()<>]{1,4})\)/g, (m, op, lo) => bigOne(m, op, lo, ""));
  return h.replace(/([∑∏Σ])([ᵢⱼₖₙₘₜₕₗₛₓₚᵣ]₌[₀-₉₊₋ᵢⱼₖₙₘₜₕₗₛₓₚᵣ]+)([⁰¹²³⁴-⁹⁺⁻ⁿᵐᵏⁱʲᵖʳˡᴺᴸˢᵗ]+|\^∞|∞|<sup>∞<\/sup>)?/g, (m, op, lo, hi) => bigOne(m.replace(/<[^>]*>/g, ""), op, unlow(lo), /∞/.test(hi || "") ? "∞" : unlow(hi || "")))
    .replace(/([∑∏Σ])<sub>([a-z]=[^<]{1,6})<\/sub>(?:<sup>([^<]{1,5})<\/sup>)?/g, (m, op, lo, hi) => bigOne(m.replace(/<[^>]*>/g, ""), op, lo, hi));
}
const mathVis = h => h.replace(/<span class="bigop" data-m="([^"]*)">(?:<span class="b\w+">[^<]*<\/span>){3}<\/span>/g, "$1")
  .replace(/<span class="ilim" data-m="([^"]*)">∫<sub>[^<]*<\/sub><sup>[^<]*<\/sup><\/span>/g, "$1").replace(/<[^>]*>/g, "").replace(/&amp;/g, "&")
  .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");

/* The parsed tree, or null when the string does not parse. Exposed so the document
   exporters can render the SAME tree to print HTML and to LaTeX without a second parser
   that could drift away from this one. */
function mathTree(src) {
  const lex = mathLex(String(src));
  if (!lex) return null;
  const walked = mathWalk(lex);
  if (walked.indexOf(null) >= 0) return null;
  return mathFold(walked);
}

function mathHTML(src) {
  const key = String(src);
  if (MATHCACHE[key] !== undefined) return MATHCACHE[key];
  let html = '<span class="mplain">' + escSub(key) + "</span>";
  if (/[\^/]/.test(key)) {
    const tree = mathTree(key);
    if (tree) {
      const rich = mathRender(tree);
      if (mathBare(mathVis(rich)) === mathBare(key)) html = rich;
    }
  }
  html = bigOps(html);
  MATHCACHE[key] = html;
  return html;
}

/* A spaced slash — "λ̂ = n / Σxᵢ" — is division too, but the atoms around it are whole
   expressions rather than single symbols, so the rule above will not touch it. Handle it
   only where the split is unambiguous: exactly ONE slash at bracket depth zero in this
   side of the equation, in which case everything left of it is the numerator and
   everything right of it the denominator. A segment with two or more, such as
   "CPI (Rural / Urban / Combined)", is a list and is left alone. */
const mathWords = t => (mathNoSubs(t).match(/[A-Za-z]{3,}/g) || []).filter(w => !MWORD.test(w) && !/^[A-Z]{2,6}$/.test(w)).length;
function segHTML(seg) {
  if (seg.includes("[[")) return richText(seg);
  // words with a formula among them are a sentence: "the series becomes Σtⁿ / (n+1), a power series" has one small fraction in it
  if (mathWords(seg) > 1 && /[^A-Za-z\s,.;:/()'’-]/.test(seg)) return richText(seg.replace(/(\S) \/ (?=\S)/g, (m, a, i) =>
    mathWords((seg.slice(0, i + 1).match(/\S+$/) || [""])[0]) || mathWords((seg.slice(i + 4).match(/^\S+/) || [""])[0]) ? m : a + "/"));
  const cuts = [];
  let d = 0;
  for (let i = 0; i < seg.length; i++) {
    const c = seg[i];
    if (MOPEN[c]) d++;
    else if (c === ")" || c === "]" || c === "}") d--;
    else if (c === "/" && d === 0) cuts.push(i);
  }
  if (cuts.length === 1) {
    const at = cuts[0];
    const num = seg.slice(0, at).trim(), den = seg.slice(at + 1).trim();
    if (num && den && /\s/.test(seg[at - 1] || "") && /\s/.test(seg[at + 1] || "")) {
      const cut = sumCutText(num, den);
      const html = (cut ? mathHTML(cut.head) + " " : "") + '<span class="frac wide"><span class="fnum">' + mathHTML(cut ? cut.num : num) +
                   '</span><span class="fden">' + mathHTML(den) + "</span></span>";
      if (mathBare(mathVis(html)) === mathBare(seg)) return html;
    }
  }
  return mathHTML(seg);
}

/* A chain of equalities is long enough to wrap awkwardly, so break it at the relation
   symbols: each step starts its own line instead of folding mid-expression. */
const FBREAK = 30;            // plain characters before a chain is worth breaking
/* An authored line break always starts a new line; a long line also breaks before a relation. */
function formulaHTML(src) {
  return '<div class="fmath">' + String(src).split(/\n+/).filter(x => x.trim()).map(formulaRow).join("") + "</div>";
}
function formulaRow(src) {
  const parts = [], open = t => (t.match(/[([{]/g) || []).length > (t.match(/[)\]}]/g) || []).length;
  // a relation inside brackets, as in Σ(k = −∞ to ∞) or P(X ≤ 2), does not start a new step
  src.split(/(\s(?:=|⟺|⟹|⇒|≡|≈|≤|≥|∝)\s)/).forEach((p, i) => {
    if (i && parts.length % 2 && open(parts[parts.length - 1])) parts[parts.length - 1] += p;
    else parts.push(p);
  });
  let out = "", line = "", plain = "";
  const flush = () => {
    if (line.trim()) out += '<span class="fline">' + line + "</span>";
    line = ""; plain = "";
  };
  parts.forEach((p, i) => {
    if (i % 2 === 1) {
      if (plain.length >= FBREAK) flush();
      line += (line ? " " : "") + '<span class="frel">' + mesc(p.trim()) + "</span> ";
      plain += p;
    } else { line += segHTML(p); plain += p }
  });
  flush();
  return out;
}

/* ---- maths inside running prose ----
   Most formulas in this app are not standalone: they sit inside a sentence — "Bernoulli:
   f = p^Σx(1−p)^(n−Σx) = [p/(1−p)]^Σx (1−p)ⁿ · 1, so T = Σxᵢ with h = 1/∏xᵢ!". Those were
   showing the caret and the slash as typed, which is the thing that makes a line of
   mathematics unreadable.

   This finds the mathematical fragments inside the prose and sets them properly, with
   denominators under a rule and exponents raised, leaving the English untouched. A
   fragment is a run with no spaces in it that contains ^ or / and whose brackets balance;
   it is handed to the same parser the display formulas use, so prose and display can
   never disagree about what a formula means.

   An earlier version raised exponents but left fractions slashed, on the grounds that a
   stacked fraction mid-sentence disturbs the line spacing. It does, and the fix for that
   is line-height on the paragraph, not leaving the mathematics harder to read. */

/* "and/or" is not a fraction. Reject a fragment where either side of the slash is an
   ordinary English word, while allowing the function names that really do appear. */
const MFUNC = /^(log|ln|exp|max|min|var|cov|sup|inf|lim|det|sin|cos|tan|arg)$/i;
function proseMath(run) {
  if (!/[\^/]/.test(run)) return null;
  // A word of three letters or more is prose unless it is a known function, is applied to
  // brackets — Multinomial(t, 1/n), Var(T) — or is a short all-capitals symbol such as
  // CRLB. Without this "and/or" and "yes/no" would be set as fractions.
  const re = /[A-Za-z]{3,}/g, whole = run;
  run = mathNoSubs(run);                                      // SS_Total/n is mathematics although Total is a word
  if (!/[\^/]/.test(run)) return null;                        // z_(α/2): the slash belongs to the subscript
  let w;
  while ((w = re.exec(run))) {
    const word = w[0], after = run[w.index + word.length];
    if (MFUNC.test(word)) continue;
    if (/\^[({][^(){}]*$/.test(run.slice(0, w.index)) && word.length <= 4) continue;   // e^(itX): letters multiplied in an exponent
    if (after === "(" || after === "[") continue;
    if (/^[A-Z]{2,6}$/.test(word)) continue;
    return null;
  }
  // A slash between two bare words is "or", not division: at least one side must carry a
  // digit, bracket or symbol. This keeps CSO/NSSO and moment/variance as they were.
  let d = 0;
  for (let i = 0; i < run.length; i++) {
    const c = run[i];
    if (MOPEN[c]) d++;
    else if (c === ")" || c === "]" || c === "}") d--;
    else if (c === "/" && d === 0) {
      const left = (run.slice(0, i).match(/[A-Za-z]+$/) || [""])[0];
      const right = (run.slice(i + 1).match(/^[A-Za-z]+/) || [""])[0];
      if (left && right && left === run.slice(0, i) && right === run.slice(i + 1) &&
          Math.max(left.length, right.length) >= 3) return null;
    }
  }
  const tree = mathTree(whole);
  if (!tree) return null;
  const html = mathRender(tree);
  return mathBare(mathVis(html)) === mathBare(whole) ? html : null;
}

/* The last resort for a fragment the parser declines, such as ∫₀^∞, |a|^(1/n) or 10^-5: raise the exponent and leave the
   rest as written, so no caret is ever shown. */
const RAISE = /\^(\{[^{}]*\}|\([^()]*\)|\|[^|]*\||[∞⊥]|[-−]?(?:\d+(?:\.\d+)?|[½¼¾])|[-−]?[a-zα-ω](?![A-Za-z]))/gu;
function escRaise(s) {
  let out = "", at = 0;
  for (const m of s.matchAll(RAISE)) {
    if (!m.index) continue;                                   // nothing in front of it to raise it above
    const t = m[1], inner = /^[({]/.test(t) ? t.slice(1, -1) : t;
    out += escSub(s.slice(at, m.index)) + "<sup>" + escSub(inner) + "</sup>";
    at = m.index + m[0].length;
  }
  return out + escSub(s.slice(at));
}

/* [[1, 0], [0, 1]] is a matrix, so it is drawn as one. The typed brackets and commas stay in the text, hidden (.fb). */
const MATRIX = /\[\[[^[\]]*\](?:\s*[,;]\s*\[[^[\]]*\])+\]/g, MHID = t => '<span class="fb">' + mesc(t) + "</span>";
function matrixHTML(m) {
  const rows = m.slice(1, -1).match(/\[[^[\]]*\]/g).map(r => {
    const cells = []; let d = 0, cur = "";
    for (const c of r.slice(1, -1)) { if (c === "(" || c === "{") d++; else if (c === ")" || c === "}") d--; if (c === "," && !d) { cells.push(cur.trim()); cur = ""; } else cur += c; }
    cells.push(cur.trim()); return cells;
  });
  // [[1, 2 | 3], [4, 5 | 6]] is an augmented matrix: a rule stands before the last column
  const aug = rows.every(r => r[r.length - 1].split("|").length === 2 && !/^\||\|$/.test(r[r.length - 1].trim()));
  if (aug) rows.forEach(r => r.push(...r.pop().split("|").map(c => c.trim())));
  if (rows.some(r => r.length !== rows[0].length || r.some(c => !c || c.length > 26))) return null;
  return '<span class="mtx">' + rows.map((r, i) => '<span class="mr">' + r.map((c, j) => '<span class="mc' + (aug && j === r.length - 1 ? " maug" : "") + '">' + MHID((i || j ? "" : "[") + (j ? "" : "[")) + richRun(c) +
    MHID(j < r.length - 1 ? (aug && j === r.length - 2 ? " | " : ", ") : i < rows.length - 1 ? "], " : "]]") + "</span>").join("") + "</span>").join("") + "</span>";
}
/* A line of R code is shown as typed: in sum(x^2) the caret is an operator the learner has to read. */
const RCODE = /\b\w+ <- |\bsum\([a-z]+\)?\^|\bc\([\d, .−-]+\)\^|\[1\] |%\*%|\bfor \(\w+ in |^> [a-z]\^|\b[a-z]\^2 (?:squares|is typed|before)|\* x or x\^|come from x\^|\^ (?:is|works) .*(?:element|vector)|\^\d? squares each/;
function richText(src) {
  const s = String(src == null ? "" : src);
  if (RCODE.test(s)) return mesc(s);
  if (!s.includes("[[") || /\\[a-z]+[_{]/.test(s)) return bigOps(richRun(s));
  let out = "", at = 0;
  for (const m of s.matchAll(MATRIX)) { const h = matrixHTML(m[0]); if (!h) continue; out += (m.index > at ? richRun(s.slice(at, m.index)) : "") + h; at = m.index + m[0].length; }
  return bigOps(out + (at < s.length || !at ? richRun(s.slice(at)) : ""));
}
function richRun(src) {
  const s = String(src == null ? "" : src);
  if (/\\[a-z]+[_{]/.test(s)) return mesc(s);                    // LaTeX source is shown as source
  if (!/[\^/]/.test(s)) return escSub(s);
  // Split on whitespace, but only whitespace OUTSIDE brackets: "f(x | θ)/f(y | θ)" is one
  // fragment even though it contains spaces, because they are inside the brackets.
  const parts = [];
  let d = 0, cur = "";
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (MOPEN[c]) d++;
    else if (c === ")" || c === "]" || c === "}") d = Math.max(0, d - 1);
    if (/\s/.test(c) && d === 0) { parts.push(cur); parts.push(c); cur = "" }
    else cur += c;
  }
  parts.push(cur);
  let out = "";
  for (const part of parts) {
    if (!part || /^\s*$/.test(part) || !/[\^/]/.test(part)) { out += escSub(part); continue }
    const m = proseMath(part);
    if (m) { out += '<span class="imath">' + m + "</span>"; continue }
    if (MOPEN[part[0]]) {
      // The run is a whole bracketed clause — "(posterior Beta(9,6), mean 8/13, ...);" —
      // which picked up prose because its spaces sit at bracket depth 1. Peel the brackets
      // and treat the inside as prose again, which finds the fragments within it. Any
      // punctuation after the closing bracket is handled the same way.
      let d = 0, j = 0;
      for (; j < part.length; j++) {
        if (MOPEN[part[j]]) d++;
        else if (part[j] === ")" || part[j] === "]" || part[j] === "}") { d--; if (!d) break }
      }
      if (j < part.length && j > 1) {
        out += mesc(part[0]) + richText(part.slice(1, j)) + mesc(part[j]) +
               (j + 1 < part.length ? richText(part.slice(j + 1)) : "");
        continue;
      }
    }
    out += escRaise(part);
  }
  return mathBare(mathVis(out)) === mathBare(s) ? out : escSub(s);
}

/* ---- a formula on its own line ----
   A textbook sets the density or the model on its own line instead of running it into the sentence. mathRuns finds the
   stretches of a sentence that are mathematics: words split at spaces outside brackets, joined while each is a symbol, a
   relation or a named function. A stretch is set apart when it states a relation and is long enough to be worth it. The text
   itself is not changed. */
const MWORD = /^(log|ln|exp|max|min|var|cov|corr|sup|inf|lim|det|tr|sin|cos|tan|rank|Var|Cov|Corr|Exp|Bin|Beta|Gamma|Uniform|Binomial|Poisson|Bernoulli|Exponential|Normal|SSE|SSR|SST|iid)$/;
function isMathTok(t) {
  if (/^[—–]$/.test(t)) return false;                         // a dash between a formula and the words after it
  const c = mathNoSubs(t).replace(/\([^()]*[=∞π][^()]* to [^()]*\)|\([^()]* to [^()]*[∞π]\)/g, "").replace(/[,.;:?]+$/, "");
  if (!c || /^[aAI]$/.test(c)) return false;
  if (/^[,.;:]/.test(c)) return false;
  return (c.match(/[A-Za-z]{2,}/g) || []).every(w => MWORD.test(w) || /^[A-Z]{2}$/.test(w) || (w.length === 2 && !/^(is|as|of|or|if|so|to|in|at|by|we|an|be|on|no|it|do|id|vs|up|us|my|he|me)$/i.test(w[1] < "a" ? "" : w)));   // aT₁ is a times T₁, not "at"
}
function mathRuns(s) {
  const toks = [];
  let d = 0, cur = "", from = 0;
  const push = to => { if (cur) toks.push({ v: cur, from, to }); cur = ""; };
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (MOPEN[c]) d++; else if (c === ")" || c === "]" || c === "}") d = Math.max(0, d - 1);
    if (/\s/.test(c) && !d) push(i); else { if (!cur) from = i; cur += c; }
  }
  push(s.length);
  const runs = [];
  let r = null;
  for (let k = 0; k < toks.length; k++) {
    const t = toks[k], named = /^[aAI]$/.test(t.v) && /^([=~∝≤≥<>]|[+−·×]$)/.test((toks[k + 1] || {}).v || "");   // "Define A = …": A is a symbol here
    const factor = t.v === "A" && r && /^\(/.test((toks[k + 1] || {}).v || "") && isMathTok(toks[k + 1].v);   // (ψ̂ − ψ₀)' A (ψ̂ − ψ₀): a matrix between two factors
    if (named || factor || isMathTok(t.v)) { if (!r) runs.push(r = { from: t.from, to: t.to }); else r.to = t.to; if (/[.;:?]$/.test(t.v)) r = null; }
    else r = null;
  }
  return runs.map(x => trimRun(x, s)).map(x => Object.assign(x, { v: s.slice(x.from, x.to) }));
}
const statesIt = v => /[=~∝]/.test(v.replace(/\([^()]*\)/g, "")) && ((/[\^∑∏∫√⁰¹²³⁴-⁹ⁿˣ⁻]/.test(v) && v.length >= 12) || v.length >= 26);
/* "variance 1, P(Y = 2) = 1/2" and "p = 3, ∫…dx equals": what stands before the first comma or after the last one belongs to
   the sentence when it states nothing itself. A list such as j = 1, 2, 3 is kept whole. */
const RELN = /[=<>≤≥~∝≈∈≠→]/;
function trimRun(r, s) {
  for (;;) {
    const v = s.slice(r.from, r.to), c = [];
    let d = 0;
    for (let i = 0; i < v.length; i++) { if (MOPEN[v[i]]) d++; else if (/[)\]}]/.test(v[i])) d--; else if (v[i] === "," && !d && /\s/.test(v[i + 1] || "")) c.push(i); }
    if (!c.length) return r;
    const head = v.slice(0, c[0]), tail = v.slice(c[c.length - 1] + 1);
    if (!RELN.test(head)) { r.from += c[0] + 1; while (/\s/.test(s[r.from] || "")) r.from++; }
    else if (!RELN.test(tail) && !/^[\s\d.,…−-]*$|^\s*…/.test(tail) && !/^\s*\S{1,2}[.,;:]?$/.test(tail)) r.to = r.from + c[c.length - 1] + 1;
    else return r;
  }
}
const chainIt = v => v.length >= 40 && (v.match(/[=≤≥≈]/g) || []).length >= 2 && /[\^/∑∏∫√]/.test(v);
/* room around = ≤ < … in a formula that stands alone, as in print; not inside {…} or a raised (…) */
function airy(v) {
  let d = 0, out = "";
  for (let i = 0; i < v.length; i++) {
    const c = v[i];
    if (c === "{" || (c === "(" && (d || v[i - 1] === "^"))) d++;
    else if (d && (c === "}" || c === ")")) d--;
    const lone = !/[=<>≤≥~!:|−-]/.test(v[i - 1] || "") && !/[=<>≤≥~−-]/.test(v[i + 1] || "") || /[−-]/.test(v[i + 1] || "") && c !== "<";
    out += !d && /[=≤≥<>~∝≈]/.test(c) && lone ? (/\s$/.test(out) || !out ? "" : " ") + c + (/\s/.test(v[i + 1] || " ") ? "" : " ") : c;
  }
  return out;
}
function displayText(src, want) {
  if (RCODE.test(src)) return mesc(String(src));
  const s = String(src == null ? "" : src), runs = mathRuns(s).filter(r => (want || statesIt)(r.v));
  if (!runs.length || /\\[a-z]+[_{]/.test(s)) return richText(s);
  let out = "", at = 0;
  for (const r of runs) { out += (r.from > at ? richText(s.slice(at, r.from)) : "") + '<span class="dm">' + richText(airy(r.v)) + "</span>"; at = r.to; }
  return out + richText(s.slice(at));
}
