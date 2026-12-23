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

function mathFold(toks) {
  if (toks.indexOf(null) >= 0) return null;                // an inner bracket did not parse, so neither does this
  // pass 1 — ^ binds to the single atom immediately before it
  let a = [];
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t.t === "op" && t.v === "^") {
      const base = a[a.length - 1], nxt = toks[i + 1];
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
      b.push({ t: "frac", num: num, den: den });
      i++;
    } else b.push(t);
  }
  return b;
}

/* (1/n)² keeps its brackets: without them the power looks as if it belonged to the n */
const raisedNext = n => !!n && n.t === "id" && MRAISED.test(n.v[0]);
function mathRender(nodes) {
  return nodes.map((n, i) => {
    if (n.t === "id" || n.t === "op") return mesc(n.v);
    if (n.t === "grp") {
      const inner = mathRender(n.kids);
      // brackets whose only job was to delimit a fraction can go
      return (n.kids.length === 1 && n.kids[0].t === "frac" && !raisedNext(nodes[i + 1]) && !n.pow)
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
      return '<span class="frac"><span class="fnum">' + mathRender([n.num]) +
             '</span><span class="fden">' + mathRender([n.den]) + "</span></span>";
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
const mathVis = h => h.replace(/<[^>]*>/g, "").replace(/&amp;/g, "&")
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
  MATHCACHE[key] = html;
  return html;
}

/* A spaced slash — "λ̂ = n / Σxᵢ" — is division too, but the atoms around it are whole
   expressions rather than single symbols, so the rule above will not touch it. Handle it
   only where the split is unambiguous: exactly ONE slash at bracket depth zero in this
   side of the equation, in which case everything left of it is the numerator and
   everything right of it the denominator. A segment with two or more, such as
   "CPI (Rural / Urban / Combined)", is a list and is left alone. */
function segHTML(seg) {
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
      const html = '<span class="frac wide"><span class="fnum">' + mathHTML(num) +
                   '</span><span class="fden">' + mathHTML(den) + "</span></span>";
      if (mathBare(mathVis(html)) === mathBare(seg)) return html;
    }
  }
  return mathHTML(seg);
}

/* A chain of equalities is long enough to wrap awkwardly, so break it at the relation
   symbols: each step starts its own line instead of folding mid-expression. */
const FBREAK = 30;            // plain characters before a chain is worth breaking
function formulaHTML(src) {
  const parts = String(src).split(/(\s(?:=|⟺|⟹|⇒|≡|≈|≤|≥|∝)\s)/);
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
  return '<div class="fmath">' + out + "</div>";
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

function richText(src) {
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
    out += escSub(part);
  }
  return mathBare(mathVis(out)) === mathBare(s) ? out : escSub(s);
}
