/* ===================== in-app authoring =====================
   Runs the content factory without leaving the page: Claude drafts, the page validates,
   you read the preview, and only then is anything written to the store.
   A lesson is generated in stages — one plan, then scenes in small batches — because a
   single call large enough for a whole lesson comes back truncated.
*/
const VIZ_OK = ["exp-likelihood","mle-sampling","unif-likelihood","np-power",
                "beta-posterior","chisq-tail","risk-curves","sprt","ci-coverage","ar-acf","r-null","ord-beta","disc-pmf","series-conv","gamma-sum","spectral","ineq-bounds","rank-null"];
const AUDIENCE = [
  "WHO THIS IS FOR. Most candidates return to NET preparation after a break of two or three years:",
  "a job, a teaching post, a family. The statistics was learnt once, properly, and has gone quiet —",
  "they have not written a likelihood since their MSc. So pitch from the base upward:",
  "- Open every idea in plain words and a concrete case before any symbol appears.",
  "- Name the second-year tool you are about to use, the first time you use it ('the factorisation",
  "  theorem — splitting the joint density into a θ-part and a data-part').",
  "- Never write 'clearly', 'obviously', 'recall that' or 'as we know'. If a step needs recalling,",
  "  spend the line and recall it for them.",
  "- Carry every algebraic step. The gap, not the difficulty, is what makes a derivation unreadable.",
  "- Write prose a tired adult reads at five in the morning: short sentences, no filler, no cheer."
].join("\n");

/* You are running inside the page. There is no Python here, no simulation, no numerical
   integration — you cannot check a single figure you write. Every rule below follows from
   that one fact, and the validator refuses the output if they are broken. */
const NUMERIC_HONESTY = [
  "ARITHMETIC YOU CANNOT CHECK. You are running inside the app, with no way to compute or verify",
  "any number you write. So:",
  "- Prefer the EXACT form. Write 1/(1 − φ²), σ²/(1 − φ)², 1 − 6Σd²/[n(n²−1)], ln(3)/2. An exact",
  "  expression is checkable by the reader and cannot be wrong by a rounding you did not notice.",
  "- Give a decimal ONLY where it follows in one visible step from a formula on the same scene,",
  "  and show that step. '1/0.51 = 1.9608' is fine because the division is on the page;",
  "  a bare '1.9608' is not.",
  "- Keep decimals to 4 places. More digits than you can justify read as precision you do not have.",
  "- NEVER claim a figure was verified, simulated, confirmed, integrated, enumerated or checked",
  "  to any precision, and never cite a sample size for a run. You ran nothing. A sentence like",
  "  'simulated 0.4903 against the exact 0.4900' would be a fabrication in material someone",
  "  revises from at five in the morning, and the validator will reject the whole batch for it.",
  "- If a claim really needs a computed figure to land, say what the figure would show in words",
  "  and leave the number out, or build the scene around the exact expression instead."
].join("\n");


async function askJSON(prompt, tier, onTick){
  if(!S.sampleFn)throw {code:"no_sample",message:"Claude is not available in this view."};
  const opts={modelTier:tier||"complex"};
  if(onTick)opts.onText=({text})=>onTick(text.length);
  // one call only: the text form is the one that reports truncation, which the parse cannot
  const r=await S.sampleFn(prompt,opts);
  if(r&&r.truncated)throw {code:"truncated",
    message:"The answer was cut off before it finished. Ask for fewer scenes or questions at a time."};
  let t=String((r&&r.text)||"").trim();
  const fence=t.match(/```(?:json)?\s*([\s\S]*?)```/);
  if(fence)t=fence[1].trim();
  const a=t.indexOf("{"),b=t.lastIndexOf("}");
  if(a>=0&&b>a)t=t.slice(a,b+1);
  if(!t)throw {code:"empty",message:"Claude returned nothing."};
  try{return JSON.parse(t)}
  catch(e){throw {code:"bad_json",message:"Claude's answer was not valid JSON — it may have been cut short."}}
}

/* ---- validators: the same checks used by hand, run before anything is stored ---- */

/* In-app authoring has no Python, no simulation and no quadrature: it cannot check a single
   number. So a claim of empirical verification written from here would be false in content
   the learner studies from — the one failure mode this route can produce that a hand-authored
   lesson cannot. These phrases are therefore refused outright rather than warned about.
   Hand-authored lessons may legitimately say "simulated 0.4903" because the figure was
   actually computed; nothing generated in the page may. */
const FAKE_EVIDENCE = [
  [/\bverified\b/i,                          'claims a figure was "verified"'],
  [/\bsimulat(?:ed|ion|ions|ing)\b/i,        'claims a simulation was run'],
  [/\bconfirmed by (?:a |an )?(?:simulation|computation|quadrature)/i, 'claims a computational confirmation'],
  [/\bby quadrature\b/i,                     'claims a numerical integration was performed'],
  [/\bover [\d,]+\s*(?:observations|draws|replications|permutations|trials)\b/i,
                                             'cites a sample size for a run that did not happen'],
  [/\bagree(?:s|d|ing)? to \w+ (?:decimal|dp|significant)/i, 'claims agreement to a stated precision'],
  [/\bto (?:six|five|four|three|\d+)\s*(?:dp|decimal places)\b/i, 'claims a checked precision'],
  [/\b(?:I|we) (?:ran|computed|checked|enumerated|measured)\b/i, 'claims the author performed a computation'],
  [/\bcomputed directly over\b/i,             'claims a direct computation'],
  [/\bmatch(?:es|ed|ing) the (?:simulated|computed)\b/i, 'compares against a run that did not happen']
];
/* IN-APP PATH ONLY. The shared validators below (vLessonPlan, vScene, vQset) are also used
   by vcheck.js on hand-authored lessons, where figures really were computed and the
   provenance SHOULD record it. Calling this from them would reject every honest lesson. */
function vEvidence(o,at,e){
  const seen=[];
  (function walk(v){
    if(typeof v==="string"){seen.push(v);return}
    if(Array.isArray(v)){v.forEach(walk);return}
    if(v&&typeof v==="object"){Object.keys(v).forEach(k=>walk(v[k]))}
  })(o);
  const txt=seen.join("\n");
  FAKE_EVIDENCE.forEach(([re,why])=>{
    const hit=txt.match(re);
    if(hit)e.push(at+" "+why+' ("'+hit[0]+'") — nothing authored in the page can verify a number, '+
                  'so state exact values symbolically instead and drop the claim');
  });
  return e;
}

function vLessonPlan(p){
  const e=[];
  if(!p||typeof p!=="object")return["The plan was not an object."];
  ["title","objectives","prereq","refs","revision","traps","scenePlan"].forEach(k=>{
    if(!p[k])e.push("plan is missing "+k)});
  if(p.objectives&&p.objectives.length<4)e.push("fewer than 4 objectives");
  if((p.prereq||[]).length<3)e.push("fewer than 3 prerequisites — the foundation drill is built from these");
  const sp=p.scenePlan||[];
  if(sp.length<11||sp.length>16)e.push("scene plan has "+sp.length+" scenes, wanted 11-16");
  const kinds=sp.map(s=>s.kind);
  if(kinds[0]!=="foundation")e.push("the first scene must be the foundation drill");
  ["foundation","intuition","theory","worked","guided","trapcheck","summary","quiz"].forEach(k=>{
    if(kinds.indexOf(k)<0)e.push("no "+k+" scene in the plan")});
  if(kinds.filter(k=>k==="guided").length<2)e.push("needs at least two guided scenes, the last one a transfer case");
  if(!sp.filter(s=>s.flow).length)e.push("no scene carries a flow diagram — at least one must");
  if(sp.filter(s=>s.scenario).length<2)e.push("fewer than 2 scenes carry a real-world scenario");
  sp.forEach((s,i)=>{if(!s.kind||!s.title)e.push("scene "+(i+1)+" has no kind or title");
    if(s.kind==="explore"&&s.viz&&VIZ_OK.indexOf(s.viz.type||s.viz)<0)
      e.push("scene "+(i+1)+" asks for a visual this app does not have: "+(s.viz.type||s.viz))});
  if(p.revision){
    if((p.revision.sheet||[]).length<8)e.push("revision sheet has fewer than 8 lines");
    if((p.revision.cards||[]).length<6)e.push("fewer than 6 flashcards");
    if((p.revision.tricks||[]).length<3)e.push("fewer than 3 mnemonics for the memory-aids rail");
    if((p.revision.shortcuts||[]).length<3)e.push("fewer than 3 shortcuts for the memory-aids rail");
    if((p.revision.remember||[]).length<2)e.push("fewer than 2 'if you remember nothing else' lines");
    (p.revision.cards||[]).forEach((c,i)=>{if(!Array.isArray(c)||c.length!==2)
      e.push("flashcard "+(i+1)+" is not a [front, back] pair")});
  }
  return e;
}
const VIS_KINDS = ["chart","steps","tree","anatomy","compare","flow","states","grid"];
/* The visuals a scene carries (src/33-visuals.js). Every field the renderer reads is
   checked here, and every number must be finite: a NaN reaches the learner as a blank chart. */
function vVisuals(s,at){
  const e=[],vs=s.visuals;
  if(vs===undefined)return e;
  if(!Array.isArray(vs))return [at+" visuals is not a list"];
  const fin=a=>Array.isArray(a)&&a.length>0&&a.every(x=>typeof x==="number"&&isFinite(x));
  // where the renderer places them: a theory scene shows its blocks (not its body); the others show their body
  const units=s.kind==="theory"?s.blocks:(s.body||s.blocks),span=Array.isArray(units)?units.length:0,seen={};
  vs.forEach((v,k)=>{
    const w=at+" visual "+(k+1)+(v&&v.id?" ("+v.id+")":"");
    if(!v||typeof v!=="object"){e.push(w+" is not an object");return}
    if(VIS_KINDS.indexOf(v.kind)<0){e.push(w+" has an unknown kind: "+v.kind+" (one of "+VIS_KINDS.join(", ")+")");return}
    if(!v.id)e.push(w+" has no id");else if(seen[v.id])e.push(w+" repeats the id "+v.id);else seen[v.id]=1;
    if(!v.title)e.push(w+" has no title");
    if(!v.alt||String(v.alt).length<20)e.push(w+" needs an alt text of 20+ characters, for a screen reader");
    if(v.at!==undefined&&!(Number.isInteger(v.at)&&v.at>=0&&v.at<span))
      e.push(w+" is placed at "+v.at+", but the scene has "+span+" paragraphs or blocks");
    if(v.kind==="chart"){
      if(["line","bar","area","scatter"].indexOf(v.type)<0)e.push(w+" chart type must be line, bar, area or scatter");
      const ser=v.series||[],own=ser.length>0&&ser.every(sr=>sr&&sr.x!==undefined);
      // a curve or region gives each series its own x; then the chart-level x may be left out
      if(!(own&&v.x===undefined)&&!fin(v.x))e.push(w+" x is not a list of finite numbers");
      const n=(v.x||[]).length,nOf=sr=>sr&&sr.x!==undefined?sr.x.length:n;
      ser.forEach((sr,j)=>{if(sr&&sr.x!==undefined){
        if(v.type!=="line"&&v.type!=="scatter")e.push(w+" series "+(j+1)+" has its own x, which only a line or scatter chart can use");
        if(!fin(sr.x))e.push(w+" series "+(j+1)+" x is not a list of finite numbers")}
        if(sr&&sr.fill!==undefined&&!(sr.fill===true&&v.type==="line"))e.push(w+" series "+(j+1)+" fill must be true, on a line chart");
        if(sr&&sr.dots!==undefined&&!(sr.dots===true&&v.type==="line"&&!sr.fill))e.push(w+" series "+(j+1)+" dots must be true, on a line chart, without fill")});
      ["xmin","xmax"].forEach(k2=>{if(v[k2]!==undefined&&!(typeof v[k2]==="number"&&isFinite(v[k2])))e.push(w+" "+k2+" is not a number")});
      if(v.equal!==undefined&&!(v.equal===true&&v.type!=="bar"))e.push(w+" equal must be true, on a line or scatter chart");
      if(v.xlabels!==undefined&&!(v.type==="bar"&&Array.isArray(v.xlabels)&&v.xlabels.length===n&&v.xlabels.every(t=>typeof t==="string")))
        e.push(w+" xlabels must be one string per x, on a bar chart");
      if(!ser.length||ser.length>3)e.push(w+" needs 1 to 3 series");
      ser.forEach((sr,j)=>{if(!fin(sr.y)||sr.y.length!==nOf(sr))e.push(w+" series "+(j+1)+" y must be "+nOf(sr)+" finite numbers, one per x");
        if(sr.style&&["main","alt","aux"].indexOf(sr.style)<0)e.push(w+" series "+(j+1)+" style must be main, alt or aux")});
      if(ser.length>1&&ser.some(sr=>!sr.label))e.push(w+" has several series, so each needs a label for the legend");
      (v.frames||[]).forEach((f,j)=>{
        if(!f.label)e.push(w+" frame "+(j+1)+" has no label");
        if(!Array.isArray(f.series)||f.series.length!==ser.length)e.push(w+" frame "+(j+1)+" must give one series per chart series");
        else f.series.forEach((sr,m)=>{const nx=sr.x!==undefined?sr.x.length:nOf(ser[m]);
          if(sr.x!==undefined&&!fin(sr.x))e.push(w+" frame "+(j+1)+" series "+(m+1)+" x is not a list of finite numbers");
          if(!fin(sr.y)||sr.y.length!==nx)e.push(w+" frame "+(j+1)+" series "+(m+1)+" y must be "+nx+" finite numbers")});
        (f.marks||[]).forEach(m=>{if(!(typeof m.x==="number"&&isFinite(m.x)))e.push(w+" frame "+(j+1)+" has a mark without a numeric x")})});
      if(v.frames&&v.frames.length<2)e.push(w+" an animation needs at least 2 frames");
      (v.marks||[]).forEach(m=>{if(!(typeof m.x==="number"&&isFinite(m.x)))e.push(w+" has a mark without a numeric x")});
      (v.hline||[]).forEach(h=>{if(!(typeof h.y==="number"&&isFinite(h.y)))e.push(w+" has an hline without a numeric y")});
      if(v.shade&&!(isFinite(v.shade.from)&&isFinite(v.shade.to)&&v.shade.from<v.shade.to))e.push(w+" shade needs numeric from < to");
      // labels inside the SVG are plain text: the formula renderer does not reach them
      [v.xlab,v.ylab].concat((v.marks||[]).map(m=>m.label),(v.hline||[]).map(h=>h.label),v.shade?[v.shade.label]:[],
        [].concat(...(v.frames||[]).map(f=>(f.marks||[]).map(m=>m.label))))
        .forEach(t=>{if(t&&/\^/.test(t))e.push(w+" has an axis or marker label with ^ notation, which the chart prints raw: '"+t+"'; write it in words or Unicode (e⁻ˣ, x²)")});
      ["ymin","ymax"].forEach(k2=>{if(v[k2]!==undefined&&!(typeof v[k2]==="number"&&isFinite(v[k2])))e.push(w+" "+k2+" is not a number")});
    }
    if(v.kind==="steps"){
      const it=v.items||[];
      if(it.length<2||it.length>10)e.push(w+" has "+it.length+" steps, wanted 2-10");
      it.forEach((x,j)=>{if(!x.h&&!x.body)e.push(w+" step "+(j+1)+" has neither a heading nor a body")});
    }
    if(v.kind==="tree"){
      const walk=(ns,d)=>{
        if(!Array.isArray(ns)||!ns.length){e.push(w+" has a branch with no children");return}
        if(d>4){e.push(w+" is deeper than 4 levels, too wide to read");return}
        const ps=ns.map(n=>n.p);
        ns.forEach(n=>{if(!n.label)e.push(w+" has a node with no label");
          if(n.p!==undefined&&!(typeof n.p==="number"&&n.p>=0&&n.p<=1))e.push(w+" node "+(n.label||"?")+" has p outside [0,1]");
          if(n.children)walk(n.children,d+1)});
        if(ps.every(p=>typeof p==="number")&&Math.abs(ps.reduce((a,b)=>a+b,0)-1)>1e-6)
          e.push(w+" branches "+ns.map(n=>n.label).join("/")+" have probabilities summing to "+ps.reduce((a,b)=>a+b,0)+", not 1");
      };
      walk(v.branches,1);
      if(v.leaf!==undefined&&v.leaf!=="product")e.push(w+" leaf must be \"product\" or absent");
    }
    if(v.kind==="anatomy"){
      const ps=v.parts||[];
      if(ps.length<2)e.push(w+" needs at least 2 parts");
      if(!ps.some(p=>p.label))e.push(w+" labels none of its parts");
      ps.forEach((p,j)=>{if(!p.text)e.push(w+" part "+(j+1)+" has no text")});
    }
    if(v.kind==="compare"){
      const cs=v.cols||[];
      if(cs.length<2||cs.length>3)e.push(w+" needs 2 or 3 columns");
      cs.forEach((c,j)=>{if(!c.h||!(c.items||[]).length)e.push(w+" column "+(j+1)+" needs a heading and items")});
    }
    if(v.kind==="flow"){
      const ids={};(v.nodes||[]).forEach(n=>{ids[n.id]=1;if(!(isFinite(n.r)&&isFinite(n.c)&&n.label))e.push(w+" node "+n.id+" needs r, c and label")});
      if(!(v.nodes||[]).length)e.push(w+" has no nodes");
      const rowOf={};(v.nodes||[]).forEach(n=>{rowOf[n.id]=n.r});
      (v.edges||[]).forEach(x=>{if(!ids[x.from]||!ids[x.to])e.push(w+" has an edge to a node that does not exist: "+x.from+"→"+x.to);
        // the layout routes every edge downward; an edge back up or sideways is drawn through the boxes
        else if(!(rowOf[x.to]>rowOf[x.from]))e.push(w+" has an edge "+x.from+"→"+x.to+" that does not go down a row; write a loop as a note node instead")});
    }
    if(v.kind==="grid"){
      const rs=v.rows,TONES=["ac","ok","och","bad","dim"],txt=c=>String(typeof c==="object"&&c?(c.t===undefined||c.t===null?"":c.t):c);
      if(!Array.isArray(rs)||!rs.length||rs.length>12||rs.some(r=>!Array.isArray(r)||!r.length||r.length>12))e.push(w+" rows must be 1-12 lists of 1-12 cells");
      else{
        rs.forEach((r,i)=>r.forEach((c,j)=>{if(txt(c).length>12)e.push(w+" cell "+(i+1)+","+(j+1)+" is longer than 12 characters");
          if(typeof c==="object"&&c&&c.tone!==undefined&&TONES.indexOf(c.tone)<0)e.push(w+" cell "+(i+1)+","+(j+1)+" has an unknown tone")}));
        if(v.rowh!==undefined&&!(Array.isArray(v.rowh)&&v.rowh.length===rs.length))e.push(w+" rowh must give one heading per row");
        if(v.colh!==undefined&&!(Array.isArray(v.colh)&&rs.every(r=>r.length===v.colh.length)))e.push(w+" colh must give one heading per column, and every row that many cells");
        Object.keys(v.tones||{}).forEach(k=>{if(TONES.indexOf(v.tones[k])<0)e.push(w+" tones."+k+" must be one of "+TONES.join(", "))});
        (v.key||[]).forEach(k=>{if(!k.label||TONES.indexOf(k.tone)<0)e.push(w+" key entries need a label and a tone")});
        const T=rs.map(r=>r.map(txt));
        if(v.check==="latin"){ // n x n, n symbols, each once in every row and every column
          const n=T.length,sym=new Set([].concat(...T));
          if(T.some(r=>r.length!==n))e.push(w+" is checked as a Latin square but is not square");
          else if(sym.size!==n)e.push(w+" is checked as a Latin square of order "+n+" but uses "+sym.size+" symbols");
          else{T.forEach((r,i)=>{if(new Set(r).size!==n)e.push(w+" row "+(i+1)+" repeats a symbol, so it is not a Latin square")});
            for(let j=0;j<n;j++)if(new Set(T.map(r=>r[j])).size!==n)e.push(w+" column "+(j+1)+" repeats a symbol, so it is not a Latin square")}
        }else if(v.check==="bibd"){ // rows are blocks; v, b, r, k, lambda as stated must all hold
          const P=v.bibd||{},blocks=T.map(r=>r.filter(x=>x!=="")),tr=[...new Set([].concat(...blocks))].sort(),cnt={},pair={};
          blocks.forEach(B=>{B.forEach(x=>cnt[x]=(cnt[x]||0)+1);for(let a=0;a<B.length;a++)for(let b=a+1;b<B.length;b++){const k=[B[a],B[b]].sort().join("|");pair[k]=(pair[k]||0)+1}});
          const bad=(what,got,want)=>e.push(w+" is checked as a BIBD with "+what+" = "+want+", but the layout gives "+got);
          if(!["v","b","r","k","lambda"].every(k=>Number.isInteger(P[k])))e.push(w+" check bibd needs bibd {v, b, r, k, lambda} as whole numbers");
          else{
            if(tr.length!==P.v)bad("v",tr.length,P.v);
            if(blocks.length!==P.b)bad("b",blocks.length,P.b);
            blocks.forEach((B,i)=>{if(B.length!==P.k)bad("k (block "+(i+1)+")",B.length,P.k);if(new Set(B).size!==B.length)e.push(w+" block "+(i+1)+" repeats a treatment")});
            tr.forEach(x=>{if(cnt[x]!==P.r)bad("r (treatment "+x+")",cnt[x],P.r)});
            for(let a=0;a<tr.length;a++)for(let b=a+1;b<tr.length;b++){const got=pair[tr[a]+"|"+tr[b]]||0;if(got!==P.lambda)bad("lambda (pair "+tr[a]+","+tr[b]+")",got,P.lambda)}
          }
        }else if(v.check!==undefined)e.push(w+" check must be latin or bibd");
      }
    }
    if(v.kind==="states"){
      const ns=v.nodes||[],es=v.edges||[],ids={},TONES=["ac","ok","och","bad","dim"];
      if(ns.length<2||ns.length>8)e.push(w+" has "+ns.length+" states, wanted 2-8");
      ns.forEach(n=>{if(!n||!n.id)e.push(w+" has a state with no id");else if(ids[n.id])e.push(w+" repeats the state "+n.id);else ids[n.id]=1;
        if(n&&String(n.label||n.id).length>8)e.push(w+" state "+n.id+" has a label longer than 8 characters; it must fit in the circle");
        if(n&&n.tone!==undefined&&TONES.indexOf(n.tone)<0)e.push(w+" state "+n.id+" tone must be one of "+TONES.join(", "))});
      if(v.layout!==undefined&&["circle","row"].indexOf(v.layout)<0)e.push(w+" layout must be circle or row");
      if(!es.length)e.push(w+" has no transitions");
      const seenE={};
      es.forEach(x=>{if(!ids[x.from]||!ids[x.to])e.push(w+" has a transition to a state that does not exist: "+x.from+"→"+x.to);
        const k=x.from+"→"+x.to;if(seenE[k])e.push(w+" repeats the transition "+k);seenE[k]=1;
        if(v.undirected===true&&x.from!==x.to&&seenE[x.to+"→"+x.from])e.push(w+" is undirected but gives the link "+x.from+"–"+x.to+" twice; give each pair once")});
      if(v.undirected!==undefined&&v.undirected!==true)e.push(w+" undirected must be true or absent");
      if(v.undirected===true&&v.stochastic===true)e.push(w+" cannot be both undirected and stochastic: transition probabilities have a direction");
      (v.key||[]).forEach(k=>{if(!k.label||TONES.indexOf(k.tone)<0)e.push(w+" key entries need a label and a tone")});
      // a transition diagram of a Markov chain: each state's outgoing probabilities must add to 1
      if(v.stochastic===true){
        const num=t=>{const m=String(t).trim().match(/^(\d+(?:\.\d+)?)(?:\/(\d+(?:\.\d+)?))?$/);return m?(m[2]?+m[1]/+m[2]:+m[1]):NaN};
        ns.forEach(n=>{const out=es.filter(x=>x.from===n.id);if(!out.length){e.push(w+" state "+n.id+" has no outgoing transition; give an absorbing state a self-loop labelled 1");return}
          const ps=out.map(x=>num(x.label));
          if(ps.some(p=>!(p>0&&p<=1)))e.push(w+" state "+n.id+" has a transition label that is not a probability in (0, 1] (write 0.3 or 1/3)");
          else{const t=ps.reduce((a,b)=>a+b,0);if(Math.abs(t-1)>1e-6)e.push(w+" state "+n.id+"'s outgoing probabilities add to "+(+t.toFixed(6))+", not 1")}});
      }else if(v.stochastic!==undefined)e.push(w+" stochastic must be true or absent");
    }
  });
  return e;
}
function vScene(s,i){
  const e=[],at="scene "+(i+1)+" ("+(s&&s.kind||"?")+")";
  if(!s||!s.kind)return [at+" has no kind"];
  if(!s.title)e.push(at+" has no title");
  const need={foundation:["body","items"],intuition:["body"],explore:["body"].concat(s.visuals&&s.visuals.length?[]:["viz"]),theory:["blocks"],
    worked:["problem","steps"],recall:["intro","items"],completion:["problem","steps"],
    guided:["problem","hints","solution","answer"],trapcheck:["intro","items"],summary:["body"],quiz:["setId"]}[s.kind];
  if(!need)return [at+" is not a kind this app renders"];
  need.forEach(f=>{if(!s[f])e.push(at+" is missing "+f)});
  if(s.kind==="explore"&&s.viz&&VIZ_OK.indexOf(s.viz.type)<0)
    e.push(at+" uses an unknown visual: "+s.viz.type);
  vVisuals(s,at).forEach(x=>e.push(x));
  if(s.kind==="foundation"){
    const it=s.items||[];
    if(it.length<3||it.length>5)e.push(at+" has "+it.length+" prerequisite checks, wanted 3-5");
    it.forEach((x,k)=>{
      if(!x.ask)e.push(at+" check "+(k+1)+" has no question");
      if(!x.recall)e.push(at+" check "+(k+1)+" has no one-line answer");
      if(!x.refresh)e.push(at+" check "+(k+1)+" has no rebuild for a learner who marks it shaky");
      if(x.refresh&&(Array.isArray(x.refresh)?x.refresh:[x.refresh]).join(" ").length<200)
        e.push(at+" check "+(k+1)+" has a rebuild too thin to teach from")});
  }
  if(s.kind==="guided"&&(s.hints||[]).length!==3)
    e.push(at+" has "+(s.hints||[]).length+" hints, the ladder is exactly 3");
  if(s.kind==="worked"&&(s.steps||[]).some(x=>!x.say||!x.math||!x.why))
    e.push(at+" has a step missing say, math or why");
  if(s.kind==="completion"){
    const bl=(s.steps||[]).filter(x=>x.blank);
    if(!bl.length)e.push(at+" has no blanks to fill");
    bl.forEach(x=>{if(!x.blank.answer||!x.blank.prompt)e.push(at+" has a blank with no prompt or answer");
      if(!x.blank.hint)e.push(at+" has a blank with no hint")});
  }
  if(s.kind==="trapcheck"&&(s.items||[]).some(x=>typeof x.tf!=="boolean"||!x.why))
    e.push(at+" has an item with no true/false verdict or no reason");
  if(s.kind==="recall"&&(s.items||[]).some(x=>!x.q||!x.a))e.push(at+" has an incomplete recall item");
  if(s.flow){
    const n=(s.flow.nodes||[]),ed=(s.flow.edges||[]),ids={};
    if(n.length<3)e.push(at+" has a flow diagram with fewer than 3 nodes");
    n.forEach((x,k)=>{if(!x.id||x.r==null||x.c==null)e.push(at+" flow node "+(k+1)+" needs id, r and c");
      if(ids[x.id])e.push(at+" flow has two nodes called "+x.id);ids[x.id]=1;
      if(!x.label)e.push(at+" flow node "+x.id+" has no label")});
    if(!ed.length)e.push(at+" has a flow diagram with no edges");
    ed.forEach(x=>{if(!ids[x.from]||!ids[x.to])e.push(at+" flow edge "+x.from+"->"+x.to+" names a node that does not exist")});
  }
  if(s.scenario){
    const sn=s.scenario;
    if(!sn.teaser)e.push(at+" scenario has no teaser for the closed state");
    if(!sn.title)e.push(at+" scenario has no title");
    if((sn.body||[]).join(" ").length<400)e.push(at+" scenario is too thin to be worth opening");
    if(sn.heads&&sn.heads.length!==(sn.body||[]).length)e.push(at+" scenario needs one heading for each paragraph");
  }
  return e;
}
function vQset(q,want){
  const e=[];
  if(!q||!Array.isArray(q.items))return["No items array came back."];
  if(q.items.length<Math.min(8,want))e.push("only "+q.items.length+" questions, asked for "+want);
  const ids={},keys={},diffs={};
  q.items.forEach((it,i)=>{
    const at="q"+(i+1);
    if(!it.id)e.push(at+" has no id"); else if(ids[it.id])e.push("duplicate id "+it.id); else ids[it.id]=1;
    if(!it.stem)e.push(at+" has no stem");
    if(!it.explanation||String(it.explanation).length<40)e.push(at+" has no real explanation");
    if(["easy","moderate","hard"].indexOf(it.diff)<0)
      e.push(at+' has diff '+JSON.stringify(it.diff)+', needs "easy", "moderate" or "hard"');
    else diffs[it.diff]=(diffs[it.diff]||0)+1;
    const free=!((it.options||[]).length);
    if(q.source==="mastery"&&free)e.push(at+" is write-in; a mastery test has to be machine-scored");
    if(!free){
      if(it.options.length!==4)e.push(at+" has "+it.options.length+" options, needs 4");
      if("ABCD".indexOf(it.answer)<0)e.push(at+" answer is "+JSON.stringify(it.answer)+", needs A-D");
      else keys[it.answer]=(keys[it.answer]||0)+1;
      // Flag self-lettered options only when every option carries its own sequential
      // letter. A single option may legitimately start with an initial — "D. R. Gadgil".
      if((it.options||[]).length===4&&
         (it.options||[]).every((o,k)=>new RegExp("^"+"ABCD"[k]+"[).]\\s").test(String(o))))
        e.push(at+" options carry their own letters");
    }
    if(it.format==="multi"){
      if((it.statements||[]).length!==4)e.push(at+" needs 4 statements");
      const v=it.verdicts||{};
      if(["A","B","C","D"].some(L=>!v[L]||typeof v[L].tf!=="boolean"||!v[L].why))
        e.push(at+" needs a true/false verdict and a reason for all four statements");
    }
    if(it.format==="numeric"&&!it.check)e.push(at+" is numerical with no terminal-check line");
    if(it.format==="match"&&(it.pairs||[]).length!==4)e.push(at+" needs 4 List I/List II pairs");
    if(it.format==="order"&&(it.items||[]).length!==4)e.push(at+" needs 4 steps to order");
  });
  const fm={};q.items.forEach(i=>fm[i.format]=(fm[i.format]||0)+1);
  // a pool whose keys pile onto one letter rewards a guesser, so check the spread
  const n=q.items.length,cap=Math.ceil(n*0.4);
  Object.keys(keys).forEach(L=>{if(keys[L]>cap)
    e.push(keys[L]+" of "+n+" answers are "+L+" — spread the keys across A to D")});
  if(q.source==="mastery"){
    if(n<20)e.push("a mastery pool is 20 items so that each retake can draw a fresh ten; got "+n);
    if((fm.numeric||0)<4)e.push("only "+(fm.numeric||0)+" numerical items; the 70% floor needs at least 4");
    if((fm.multi||0)<2)e.push("only "+(fm.multi||0)+" multi-statement items; the floor needs at least 2");
    // every draw holds 3 easy / 5 moderate / 2 hard, so the pool needs double of each
    [["easy",6],["moderate",10],["hard",4]].forEach(([d,k])=>{
      if((diffs[d]||0)<k)e.push("only "+(diffs[d]||0)+" "+d+" items; a 3/5/2 draw from 20 needs at least "+k)});
  }
  return e;
}
/* ---- prompts ---- */
function genCtx(m,t){
  return ["Module: "+m.id+" — "+m.name+" ("+m.marks+" of "+(m.paper===2?200:100)+" marks, Paper "+m.paper+")",
   "The candidate scored "+m.baseline+" on this module in June 2026. Their marks are lost on verification,",
   "not on method: right working reported as the wrong quantity, dropped terms, wrong degrees of freedom.",
   t?("Topic: "+t.id+" — "+t.name):"",
   t?("Required depth: "+t.extent+" — "+EXT[t.extent].d+"."):"",
   t&&t.imp?("Exam weight: "+IMP[t.imp].s+" "+IMP[t.imp].n+" — "+IMP[t.imp].d+
             (t.qs?(". About "+t.qs+" question"+(t.qs>1?"s":"")+" a paper, "+(t.marks||t.qs*2)+" marks."):"")):"",
   "","Weight decides depth, not tone: a two-star topic still gets a full lesson, but the heavy ones",
   "earn more worked examples and more transfer practice.","",AUDIENCE,"",NUMERIC_HONESTY].filter(Boolean).join("\n");
}
function pPlan(m,t){
  return ["You are authoring a lesson for a "+examName()+" JRF learning app. Return JSON ONLY — no prose, no code fence.",
  "",genCtx(m,t),"",
  "Produce the PLAN for the lesson, not its content. JSON shape:",
  '{"title","breadcrumb","estMin",',
  ' "objectives":[4-6 strings, each something the learner can DO],',
  ' "prereq":[{"id","name","why"} x3-4 — these become the opening foundation drill],',
  ' "refs":[{"title","where","site","url","type","free":true,"why"}],',
  ' "revision":{"sheet":[8-12 one-line facts],"cards":[[front,back] x8],',
  '   "tricks":[{"hook","why"} x3-4],"shortcuts":[3-4 strings],"remember":[2-3 strings],"traps":[3-5 strings]},',
  ' "traps":[5-8 strings],',
  ' "scenePlan":[{"id":"s1","kind","title","objective","mins",',
  '    "viz":{"type",...} only on explore, "flow":true where a diagram is planned, "scenario":true where one is]}',
  "",
  "scenePlan must be 11-16 scenes and must OPEN with the foundation drill:",
  "  foundation → intuition → explore → theory → worked → recall → completion → theory → explore",
  "  → guided → trapcheck → guided (TRANSFER: a case the lesson has not shown) → summary → quiz",
  "The foundation scene is the returning candidate's way in: it checks the 3-4 prereq items above,",
  "and nothing later in the lesson may assume anything that is not either checked there or taught here.",
  "",
  "Mark \"flow\":true on at least one scene — a decision procedure, a derivation route or a",
  "classification worth drawing rather than describing. Mark \"scenario\":true on at least two:",
  "a real use of the idea, from industry, government statistics, medicine or research practice.",
  "",
  "Use an explore scene only where one of these four visuals genuinely fits the maths:",
  '  "exp-likelihood" (likelihood of an exponential sample; shows the data entering only through n and Σx)',
  '  "mle-sampling"   (exact sampling distribution of n/ΣX; shows bias dying as n grows)',
  '  "unif-likelihood"(likelihood for U(0,θ); a cliff at the sample maximum, derivative never zero)',
  '  "np-power"       (a one-sided normal test: critical value from α, and the power that follows)',
  "If none of the four fits this topic, use fewer explore scenes rather than forcing one.",
  "The quiz scene carries \"setId\":\""+m.id+"_"+(t?t.id.split("-").pop():"tN")+"_mastery\".",
  "",
  "REFERENCES: only cite pages you are confident exist at a stable URL, naming the exact lesson,",
  "chapter or lecture number. Two or three. If you are unsure a URL resolves, leave it out —",
  "they will be shown to the learner marked as unverified, because this page cannot check them."].join("\n");
}
function pScenes(m,t,plan,batch){
  return ["You are writing scenes for a "+examName()+" JRF lesson. Return JSON ONLY — no prose, no code fence.",
  "",genCtx(m,t),"",
  "Lesson title: "+plan.title,
  "Objectives: "+(plan.objectives||[]).join(" | "),
  "Prerequisites the foundation drill checks: "+(plan.prereq||[]).map(p=>p.name).join(" | "),
  "Full scene plan, for consistency of notation and so you do not repeat yourself:",
  (plan.scenePlan||[]).map((s,i)=>"  "+(i+1)+". ["+s.kind+"] "+s.title+" — "+(s.objective||"")).join("\n"),
  "",
  "WRITE ONLY these scenes, in full: "+batch.map(b=>b.i+1).join(", "),
  "Return {\"scenes\":[ ... ]} with one object per scene, in that order, each carrying its \"id\".",
  "",
  "Shapes:",
  ' foundation {"id","kind","title","mins","objective","body":[2-3 paragraphs saying why this check exists],',
  '             "items":[{"ask","recall","refresh":[2-3 paragraphs]} x3-5]}',
  ' intuition  {"id","kind","title","mins","objective","body":[paragraphs],"aside":{"h","body"},"ask":{"q","nudge"}}',
  ' explore    {"id","kind","title","mins","objective","body":[paragraphs],"viz":{...from the plan},"ask":{"q","nudge"}}',
  ' theory     {"id","kind","title","mins","objective","blocks":[{"t":"def"|"formula"|"step"|"assume"|"note"|"trap","h","body"}]}',
  ' worked     {"id","kind","title","mins","objective","problem","steps":[{"say","math","why"}],"after"}',
  ' recall     {"id","kind","title","mins","objective","intro","items":[{"q","a"}]}',
  ' completion {"id","kind","title","mins","objective","problem","steps":[{"say","math","why"} or',
  '             {"say","blank":{"prompt","answer","accept":[3-5 spellings a learner might type],"hint"},"why"}],"after"}',
  ' guided     {"id","kind","title","mins","objective","problem","hints":[direction,method,next-step],',
  '             "solution":[{"say","math"}],"answer","check"}',
  ' trapcheck  {"id","kind","title","mins","objective","intro","items":[{"claim","tf":true|false,"why"}]}',
  ' summary    {"id","kind","title","mins","objective","body":[strings]}',
  ' quiz       {"id","kind","title","mins","objective","setId"}',
  "",
  "Any scene the plan marked \"flow\":true also carries a diagram, laid out on an explicit grid:",
  '  "flow":{"caption","nodes":[{"id","r":row from 0,"c":column from 0,"w":columns wide (optional),',
  '          "label","kind":"start"|"step"|"decision"|"end"|"note"}],',
  '          "edges":[{"from","to","label" (optional, short),"side":"l"|"r" (optional)}]}',
  "  Keep it to 4-8 nodes, at most 4 columns, every edge between nodes that exist. No library is used:",
  "  the grid you give is the layout, so place nodes so that edges run down or across, not diagonally.",
  "",
  "Any scene the plan marked \"scenario\":true also carries a real-world case, collapsed until opened:",
  '  "scenario":{"teaser":"one line naming the situation","title","body":[3-5 short paragraphs, under 200 words in all],',
  '              "uses":"the idea at work, a short phrase","heads":[one short heading per paragraph, the first is "The situation"],',
  '              "q":"a question the learner can answer from the case","answer":"stays closed until asked for",',
  '              "flow":{...} (optional),"close":"what the idea bought them, in one sentence"}',
  "  Use a real setting with real quantities — reliability testing, crop trials, clinical monitoring,",
  "  insurance claims, official surveys. No invented statistics presented as historical fact: if you",
  "  do not know the real figures, describe the situation qualitatively instead.",
  "",
  "Rules that matter:",
  "- A foundation item is a prerequisite CHECK, not a lesson: ask names the tool, recall is the",
  "  one-line answer, refresh rebuilds it from the base with one small worked instance.",
  "- Every worked step needs all three of say, math and why. The why is the teaching.",
  "- A hint ladder is exactly three rungs and never gives the answer away.",
  "- A completion blank needs a hint and several accepted spellings, because the learner types it.",
  "- A trapcheck item needs a boolean tf and a reason.",
  "- Plain text for maths (Σxᵢ, θ̂, ∂ℓ/∂θ). No LaTeX, no markdown, no backslashes.",
  "- Check every number you write. A wrong critical value or a dropped factor of 2 teaches the error."].join("\n");
}
function pQuestions(m,t,kind,n,avoid){
  const mastery=kind==="mastery";
  return ["You are writing questions for a "+examName()+" JRF app. Return JSON ONLY — no prose, no code fence.",
  "",genCtx(m,t),"",
  "Write "+n+" questions. Return {\"items\":[ ... ]}.",
  mastery?("These are a HELD-OUT MASTERY POOL of "+n+": unseen, decisive, machine-scored. Every item MUST be "+
    "multiple choice with exactly 4 options — no write-in. They must TRANSFER: change the distribution, "+
    "parameterisation or framing so that memorising worked examples does not pass. At least 4 numerical "+
    "and at least 2 multi-statement.")
         :("These are PRACTICE, browsable in the question bank. Match the real paper's mix: "+FORDER.map(k=>FMT[k].mix+"% "+FMT[k].n.toLowerCase()).join(", ")+". Include 2 write-in numericals with \"options\":[] so there is nothing to back-solve from."),
  "",
  'DIFFICULTY. Every item carries "diff":"easy"|"moderate"|"hard", on the real paper\'s own scale:',
  "  easy     — one definition or one step, answerable from recall in under a minute.",
  "  moderate — two or three steps, or one step plus a verification.",
  "  hard     — a transfer case, a boundary condition, or an answer that needs a trap avoided.",
  mastery?("The app draws each test as 3 easy, 5 moderate, 2 hard, and a retake draws again from this pool, "+
           "so write "+Math.round(n*0.3)+" easy, "+Math.round(n*0.5)+" moderate and "+Math.round(n*0.2)+" hard.")
         :"Aim for roughly 3 easy to 5 moderate to 2 hard.",
  "Spread the correct answers evenly across A, B, C and D. A pool keyed mostly to one letter",
  "hands marks to a candidate who guesses that letter throughout.",
  "",
  "Item shapes — \"format\" decides which:",
  ' single  {"id","format":"single","topic","diff","stem","options":[4],"answer":"A".."D","explanation"}',
  ' numeric {"id","format":"numeric","topic","diff","stem","options":[4],"answer","explanation","check"}',
  ' multi   {"id","format":"multi","topic","diff","stem","statements":[4],"options":[4],"answer",',
  '          "verdicts":{"A":{"tf":true,"why"},"B":{...},"C":{...},"D":{...}},"explanation"}',
  ' match   {"id","format":"match","topic","diff","stem","pairs":[[ListI,ListII] x4],"options":[4],"answer","explanation"}',
  ' order   {"id","format":"order","topic","diff","stem","items":[4 steps],"options":[4],"answer","explanation"}',
  "",
  'ids: "'+m.id+"-"+(t?t.id.split("-").pop():"tN")+"-"+(mastery?"m":"p")+'-01", -02, …',
  'topic: "'+(t?t.id:"")+'"',
  "- options are four plain strings with NO \"A)\" prefix; the app adds the letters.",
  "- every numerical item needs \"check\": the quantity actually asked, and the one verification that catches the usual slip.",
  "- every multi item needs a verdict AND a reason for all four statements, and the keyed option must agree with them.",
  "- an explanation that merely restates the answer is a failed question. Say why the distractors are wrong.",
  "- an explanation is written for someone returning after years away: name the result it rests on.",
  "- work every number out before you key it. An item with a wrong key is worse than no item.",
  avoid?("- Do NOT reuse these stems: "+avoid):""].filter(Boolean).join("\n");
}
/* ---- the job runner ---- */
function genLog(msg,state){
  S.gen.log.push({msg:msg,state:state||"ok",t:Date.now()});
  if(S.route==="admin")render();
}
async function runGen(stage,m,t){
  S.gen={running:true,stage:stage,mod:m.id,topic:t?t.id:"",log:[],out:null,errs:[],phase:"",pct:0};
  render();
  try{
    if(stage==="lesson")await genLesson(m,t);
    else await genQuestions(m,t,stage);
  }catch(e){
    genLog(e&&e.message||("Generation failed ("+((e&&e.code)||"error")+")"),"bad");
    S.gen.running=false;render();return;
  }
  S.gen.running=false;render();
}
async function genLesson(m,t){
  S.gen.phase="Planning the lesson";S.gen.pct=8;genLog("Asking Claude for the plan — objectives, scenes, references.");
  let plan=await askJSON(pPlan(m,t),"complex");
  let pe=vLessonPlan(plan);vEvidence(plan,'the plan',pe);
  if(pe.length){
    genLog("Plan came back with "+pe.length+" problem"+(pe.length>1?"s":"")+". Asking for a repair.","warn");
    plan=await askJSON(pPlan(m,t)+"\n\nA previous attempt was rejected for these reasons. Fix every one:\n"+
      pe.map(x=>"- "+x).join("\n"),"complex");
    pe=vLessonPlan(plan);vEvidence(plan,'the plan',pe);
    if(pe.length)throw {message:"The plan still fails validation: "+pe.slice(0,3).join("; ")};
  }
  genLog("Plan accepted: "+plan.scenePlan.length+" scenes, "+plan.objectives.length+" objectives, "+
         (plan.refs||[]).length+" references.");
  // scenes in small batches — one call for a whole lesson comes back truncated
  const sp=plan.scenePlan.map((s,i)=>Object.assign({},s,{i:i}));
  const scenes=[];const B=3;
  for(let k=0;k<sp.length;k+=B){
    const batch=sp.slice(k,k+B);
    S.gen.phase="Writing scenes "+(k+1)+"–"+Math.min(k+B,sp.length)+" of "+sp.length;
    S.gen.pct=12+Math.round(78*k/sp.length);render();
    let got=null,tries=0;
    while(tries<2&&!got){
      tries++;
      try{
        const r=await askJSON(pScenes(m,t,plan,batch),"complex");
        const arr=(r&&r.scenes)||[];
        const errs=[];arr.forEach((s,j)=>{const i=batch[j]?batch[j].i:j;errs.push.apply(errs,vScene(s,i));vEvidence(s,'scene '+(i+1),errs)});
        if(arr.length!==batch.length)errs.push("expected "+batch.length+" scenes, got "+arr.length);
        if(errs.length&&tries<2){genLog("Batch "+(k/B+1)+": "+errs[0]+" — retrying.","warn");continue}
        if(errs.length)throw {message:errs.slice(0,2).join("; ")};
        got=arr;
      }catch(e){if(tries>=2)throw e;genLog("Batch "+(k/B+1)+" failed ("+((e&&e.code)||"error")+") — retrying.","warn")}
    }
    got.forEach((s,j)=>{s.id=s.id||("s"+(batch[j].i+1));
      if(batch[j].kind==="explore"&&batch[j].viz&&!s.viz)s.viz=batch[j].viz;});
    scenes.push.apply(scenes,got);
    genLog("Scenes "+(k+1)+"–"+Math.min(k+B,sp.length)+" written.");
  }
  const qid=(t?t.id.split("-").pop():"tN");
  const les={
    id:(m.id+t.id.split("-").pop()).replace(/[^a-z0-9]/gi,"").toLowerCase(),
    moduleId:m.id,topicId:t.id,title:plan.title,breadcrumb:plan.breadcrumb||plan.title,
    engine:"B",engineName:"Estimation and inference",estMin:plan.estMin||35,
    version:"1.0",status:"draft",
    provenance:"Drafted by Claude from inside the app on "+dayStr(now())+", validated against the app's schema. References are NOT link-checked — open each before relying on it.",
    objectives:plan.objectives,prereq:plan.prereq,
    mastery:{minQ:10,pass:80,draw:10,fmtMin:{numeric:70,multi:70},
      diffMix:{easy:3,moderate:5,hard:2},noHints:true,retestDays:7,
      note:"Platform settings, not an NTA rule. Ten drawn from the pool at 3 easy / 5 moderate / 2 hard; "+
           "a retake draws again, holding the mix and pulling back items previously got wrong."},
    refs:(plan.refs||[]).map(r=>Object.assign({},r,{checked:"not verified from the app",unverified:true})),
    revision:plan.revision,traps:plan.traps,scenes:scenes};
  const q=scenes.filter(s=>s.kind==="quiz")[0];
  if(q)q.setId=m.id+"_"+qid+"_mastery";
  const allErrs=[];scenes.forEach((s,i)=>{allErrs.push.apply(allErrs,vScene(s,i));vEvidence(s,'scene '+(i+1),allErrs)});
  S.gen.out={kind:"lesson",path:"lessons/"+les.id,body:les,
    summary:scenes.length+" scenes · "+JSON.stringify(les).length+" bytes · quiz set "+(q?q.setId:"none")};
  S.gen.errs=allErrs;S.gen.pct=100;S.gen.phase="Ready to review";
  genLog(allErrs.length?("Draft complete with "+allErrs.length+" warning"+(allErrs.length>1?"s":"")+" — read them before saving."):"Draft complete and clean.",
         allErrs.length?"warn":"ok");
}
async function genQuestions(m,t,stage){
  const n=stage==="mastery"?20:15;
  S.gen.phase="Writing "+n+" "+(stage==="mastery"?"unseen mastery":"practice")+" questions";S.gen.pct=20;
  genLog("Asking Claude for "+n+" questions.");
  let avoid="";
  const existing=(S.bank[m.id]||[]).filter(x=>x.topic===(t&&t.id)).slice(0,8).map(x=>String(x.stem).slice(0,60));
  if(existing.length)avoid=existing.join(" | ");
  let out=null,tries=0,errs=[];
  while(tries<2&&!out){
    tries++;S.gen.pct=20+tries*30;render();
    const r=await askJSON(pQuestions(m,t,stage,n,avoid)+(errs.length?
      "\n\nA previous attempt was rejected for these reasons. Fix every one:\n"+errs.map(x=>"- "+x).join("\n"):""),"complex");
    const body={moduleId:m.id,source:stage==="mastery"?"mastery":"variant",topicId:t?t.id:"",
      label:(t?t.name:m.name)+" — "+(stage==="mastery"?"mastery test (unseen)":"practice"),
      count:(r.items||[]).length,items:r.items||[]};
    errs=vQset(body,n);(body.items||[]).forEach((it,i)=>vEvidence(it,'q'+(i+1),errs));
    if(errs.length&&tries<2){genLog(errs.length+" problem"+(errs.length>1?"s":"")+" — asking for a repair.","warn");continue}
    out=body;
  }
  const qid=(t?t.id.split("-").pop():"tN");
  S.gen.out={kind:stage,path:"qsets/"+m.id+"_"+qid+"_"+(stage==="mastery"?"mastery":"practice"),body:out,
    summary:out.items.length+" questions · "+Object.keys(out.items.reduce((a,i)=>(a[i.format]=1,a),{})).join(", ")};
  S.gen.errs=errs;S.gen.pct=100;S.gen.phase="Ready to review";
  genLog(errs.length?("Draft complete with "+errs.length+" warning"+(errs.length>1?"s":"")+" — read them before saving."):"Draft complete and clean.",
         errs.length?"warn":"ok");
}
async function commitGen(){
  const g=S.gen;if(!g||!g.out||!S.db)return;
  const p=g.out.path.split("/");
  g.saving=true;render();
  try{
    await S.db.collection(p[0]).doc(p[1]).set(g.out.body);
    genLog("Written to "+g.out.path+".");
    await rescan(true);
    genLog("Index rebuilt — it will appear in the learning tree.");
    g.saved=true;
  }catch(e){genLog("Could not write ("+((e&&e.code)||"error")+").","bad")}
  g.saving=false;render();
}
