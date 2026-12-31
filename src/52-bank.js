/* ---------- bank ---------- */
function vBank(){
  const g=gate();if(g)return g;
  if(S.drill)return drillHTML();
  const f=S.filt;
  const ms=mods();
  const needed=f.mod?[f.mod]:ms.map(m=>m.id);
  const missing=needed.filter(id=>!S.bank[id]&&loadedCount(id)>0);
  if(missing.length){
    setTimeout(()=>{ensure(missing).then(()=>{if(S.route==="bank")render()})},0);
    return '<div class="hd"><h1>Question bank</h1></div>'+
    '<div class="card"><div class="kv"><span>Loading '+missing.length+' module'+(missing.length>1?"s":"")+' from the store…</span><span class="note">'+esc(missing.map(id=>shortName(modById(id)||{id:id})).join(", "))+'</span></div>'+bar(25,"ac")+
    '<p class="note" style="margin-top:8px">Questions are fetched one module at a time, so the page opens fast however big the bank gets.</p></div>';
  }
  const list=bankList();
  const ix=(S.index&&S.index.modules)||{};   // counts are for the modules of the current subject
  const tot=S.index?ms.reduce((s,m)=>s+((ix[m.id]||{}).total||0),0):0;
  const inLessons=S.index?ms.reduce((s,m)=>s+((ix[m.id]||{}).mastery||0),0):0;
  const counts={unseen:0,correct:0,wrong:0,flag:0,due:0,done:0},t0=now();
  const shown=allQ().length;
  allQ().forEach(q=>{counts[statusOf(q)]++;if(isFlagged(q))counts.flag++;if(isQDone(q))counts.done++;if(isDue(attOf(q),t0))counts.due++});
  const sel=(id,cur,opts)=>'<select id="'+id+'">'+opts.map(o=>'<option value="'+esc(o[0])+'"'+(cur===o[0]?" selected":"")+'>'+esc(o[1])+'</option>').join("")+'</select>';
  return '<div class="hd"><h1>Question bank</h1><p>'+tot.toLocaleString("en-IN")+' questions: previous years and their variants.'+
      (inLessons?' Another '+inLessons.toLocaleString("en-IN")+' are in the lesson tests, which makes '+(tot+inLessons).toLocaleString("en-IN")+' in all.':'')+'</p>'+
    '<div class="sp row tight">'+(list.length?'<button class="btn p sm" id="drillAll">Drill these '+list.length+'</button>':'')+'</div></div>'+
  practiceCard()+
  '<div class="card flat" style="margin-bottom:12px"><label class="fl" for="fQ">Search</label>'+
    '<input type="search" id="fQ" style="width:100%;margin-bottom:12px" placeholder="Question number (#127) or words'+(subj().id==="statistics"?', e.g. rao blackwell':'')+'" value="'+esc(f.q||"")+'">'+
  '<div class="grid g4">'+
    '<div><label class="fl">Module</label><select id="fMod">'+
      '<option value=""'+(f.mod?"":" selected")+'>All modules</option>'+
      [2,1].map(p=>{const l=ms.filter(m=>m.paper===p);if(!l.length)return"";
        return '<optgroup label="Paper '+p+(p===2?" · "+esc(subj().name):" · General paper")+'">'+
          l.map(m=>'<option value="'+m.id+'"'+(f.mod===m.id?" selected":"")+'>'+
            modNo(m.id)+" · "+esc(m.name)+" ("+loadedCount(m.id)+")"+'</option>').join("")+'</optgroup>'}).join("")+
      '</select></div>'+
    (f.mod?'<div><label class="fl">Topic</label>'+sel("fTopic",f.topic||"",[["","All topics"]].concat(topicChoices(f.mod)))+'</div>':"")+
    '<div><label class="fl">Format</label>'+sel("fFmt",f.fmt,[["","All formats"]].concat(FORDER.map(k=>[k,FMT[k].n+" · "+fmtMix(k)+"% of paper"])).concat([["free","Write-in · nothing to guess from"]]))+'</div>'+
    '<div><label class="fl">Source</label>'+sel("fSrc",f.src,[["","Everything"],["pyq","Previous year only"],["variant","Variants only"]])+'</div>'+
    examFilter(f.exam||"")+
    '<div><label class="fl">My progress</label>'+sel("fSt",f.st,[["","Any"],["todo","Not done yet ("+(shown-counts.done)+")"],["done","Marked done ("+counts.done+")"],["unseen","Not tried ("+counts.unseen+")"],["tried","Tried ("+(counts.correct+counts.wrong)+")"],["due","Due for review ("+counts.due+")"],["wrong","Wrong ("+counts.wrong+")"],["correct","Correct ("+counts.correct+")"],["flag","Flagged ("+counts.flag+")"]])+'</div>'+
  '</div></div>'+(f.exam?examNote(f.exam,list.length):"")+
  (list.length?'<p class="note" style="margin:0 0 8px">Tap ✓ beside a question to mark it done. Tap it again to undo.</p>'+list.slice(0,220).map(qrow).join("")+(list.length>220?'<p class="note" style="text-align:center">Showing the first 220. Narrow the filters, or hit “Drill these” to walk the whole set.</p>':"")
    :'<div class="empty"><h3>Nothing matches</h3><p>'+(tot?"Loosen a filter.":"No questions in the store yet — the Content tab has the prompt that loads a module.")+'</p></div>');
}
function qrow(q){
  const st=statusOf(q),a=attOf(q)||{};
  const c={correct:"ok",wrong:"bad",unseen:"dim"}[st];
  const m=modById(q.moduleId);
  const no=refOf(q),done=isQDone(q);
  return '<div class="qline'+(done?" done":"")+'">'+doneBtn(q)+'<button class="qrow" data-q="'+esc(progressKeyOf(q))+'">'+
    '<span class="chip '+c+'" style="flex:0 0 auto">'+(st==="correct"?"✓":st==="wrong"?"✗":"·")+'</span>'+
    '<span class="qs"><span class="qno num">'+esc(no)+'</span> '+escSub(String(q.stem||"").replace(/\s+/g," "))+'</span>'+
    '<span class="qm"><span class="chip dim">'+esc(isFree(q)?"Write-in":(FMT[q.format]||{s:q.format}).s)+'</span>'+
      (q.source==="pyq"?'<span class="chip och">PYQ'+(q.year?" "+esc(String(q.year)):"")+'</span>':'<span class="chip ac">variant</span>')+
      (a.f?'<span class="chip mid">flag</span>':'')+
      (q.needsReview?'<span class="chip bad" title="The options did not survive extraction from the PDF \u2014 check them against the paper">options need repair</span>':'')+
      '<span class="note">'+esc(m?shortName(m):q.moduleId)+'</span></span>'+
  '</button></div>';
}
/* The learner's own tick, in the list and in the drill. */
function doneBtn(q,wide){const d=isQDone(q),t=d?"Done. Tap to undo":"Mark as done";
  return '<button class="'+(wide?"btn sm"+(d?" g":""):"qdone")+'" data-qdone="'+esc(progressKeyOf(q))+'" aria-pressed="'+d+'" title="'+t+'"'+(wide?"":' aria-label="'+(d?"Undo done":"Mark as done")+', question '+esc(refOf(q))+'"')+'>'+(wide?(d?"✓ Done":"Mark as done"):"✓")+'</button>'}


/* ---------- explanations ----------
   One renderer for every place an answer is explained (drill, mock review, lesson quiz review).
   The text stays the single source: formulas are laid out by richText, and any sentence that opens
   with "Shortcut:", "Trap:" or "Check:" is lifted into its own callout, so the exam habit stands out
   from the working. Nothing is reworded; a sentence that does not open with a tag stays in place. */
const XTAGS={Shortcut:"och",Trap:"bad",Check:"ok",Idea:"ac"};
/* "Idea:" is the answer in one plain sentence. It opens the explanation; the other notes close it. */
function explSplit(text){
  const s=String(text==null?"":text).trim();
  // a sentence ends at . ! or ? followed by space and a capital, a bracket or a digit-free start
  const sents=s?s.split(/(?<=[.!?])\s+(?=[A-Z(“"'])/):[];
  const body=[],tags=[];
  for(const t of sents){const m=/^(Shortcut|Trap|Check|Idea):\s*([^]*)$/.exec(t);
    if(m&&m[2])tags.push([m[1],m[2]]);else body.push(t)}
  return {body:body.join(" "),tags:tags};
}
function explHTML(text){
  const x=explSplit(text);
  return richText(x.body)+x.tags.map(t=>'<div class="xtag '+XTAGS[t[0]]+'"><b>'+t[0]+'</b>'+richText(t[1])+'</div>').join("");
}
/* The lesson that teaches a question. A past-paper item is "<paper>-qNN"; a variant names its source by
   srcQ (and srcPaper, j26 when absent). Lessons list the questions they are built on in "anchors"
   (contracts/lesson.schema.json), which tools/seed-docs.js copies into meta/lessons as "paper:q" keys. */
/* A worked explanation: the summary, then numbered steps (q.work), then a chart drawn by the lesson library at the
   question's own numbers (q.viz = {type, cap, show?, ...that chart's parameters}; show lists readout labels, as an array or a "|"-separated string), then the Shortcut/Trap/Check notes.
   Each part is optional; a question with only an explanation renders exactly as explHTML does. */
// A step may open with a short label ("Rule: …"), shown bold. A sentence with a colon in it is not a label: one with a verb, a
// relation or an open bracket before the colon, or with only the answer letter after it ("Equal: B."), stays as written.
const stepLabel=(l,rest)=>!/[=<>≤≥≠⇒→]|\([^)]*$|\b(is|are|has|have|gives|need|needs|must|be|on|so)\b/i.test(l)&&!/^(option )?[A-D](?=[.,;]|$)/.test(rest);
// the text sits under its label, on a line of its own, so an ordinary first word takes a capital; x, λ and log do not
function capFirst(s){return /^(?!(?:log|ln|exp|max|min|var|sup|inf|lim|df|iid|det|cov)\b)[a-z]{2,}[ ,’'-]/.test(s)||/^a /.test(s)?s[0].toUpperCase()+s.slice(1):s}
function workHTML(q){
  const w=workParts(q);if(!w.steps.length)return "";
  return '<ol class="xwork">'+w.steps.map(s=>{const m=/^([A-Z][^:]{0,28}):\s+([^]*)$/.exec(s);
    return '<li>'+(m&&stepLabel(m[1],m[2])?'<b>'+richText(m[1])+'</b> '+displayText(capFirst(m[2]),chainIt):displayText(s,chainIt))+'</li>'}).join("")+'</ol>';
}
/* A note written inside a step ("... Trap: B estimates θ.") is a note, not a step: it joins the callouts. */
function workParts(q){
  const steps=[],tags=[];
  if(q&&Array.isArray(q.work))q.work.forEach(s=>{if(BARE_SO.test(String(s).trim()))return;const x=explSplit(s);if(x.body)steps.push(x.body);tags.push(...x.tags)});
  return {steps:steps,tags:tags};
}
function vizShow(v){return (Array.isArray(v.show)?v.show:String(v.show||"").split("|")).map(x=>String(x).trim()).filter(Boolean)}
/* A chart starts at the question's own numbers. If its library chart has controls, the learner can move them or play the
   first one through its range; QVIZ holds the numbers of the charts on screen, by the key in data-qviz. */
const QVIZ={};
function vizHTML(q){
  const v=q&&q.viz,C=v&&typeof VIZ!=="undefined"&&VIZ[v.type];
  if(!C)return "";
  let st,parts;try{st=C.init(v);parts=vizParts(C,st,v)}catch(e){return ""}
  if(!parts.svg)return "";
  const key=String(q.id||v.type),ctl=C.controls?C.controls(st):[];
  QVIZ[key]={v:v,st:st};
  return '<div class="vizbox xviz" data-qviz="'+esc(key)+'"><div class="vizsvg">'+parts.svg+'</div>'+
    '<div class="vizread">'+parts.read+'</div>'+
    (v.cap?'<p class="vnote">'+richText(v.cap)+(C.legend?' '+richText(C.legend):"")+'</p>':"")+
    (ctl.length?'<details class="xtry"'+(ctl.length===1?" open":"")+'><summary>Try other values</summary>'+ctl.map((c,i)=>'<label class="xsl"><span>'+esc(c.label)+' <b class="num">'+esc(String(c.fmt(c.val)))+'</b></span>'+
      '<input type="range" data-qv="'+esc(c.k)+'" min="'+c.min+'" max="'+c.max+'" step="'+c.step+'" value="'+c.val+'">'+
      '</label>').join("")+'<div class="row tight"><button class="btn sm" data-qplay="1">▶ Play</button><button class="btn sm" data-qreset="1">Back to this question</button></div></details>':"")+
    '</div>';
}
function vizParts(C,st,v){
  const out=vizDraw(C,st)||{},want=v.show?vizShow(v):C.shows?C.shows(out.read||[]):vizShow(v);
  return {svg:out.svg||"",read:(out.read||[]).filter(r=>want.indexOf(String(r[0]))>=0)
    .map(r=>'<div class="vr"><span>'+richText(r[0])+'</span><b class="num">'+richText(r[1])+'</b></div>').join("")};
}
function wireQViz(root){
  root.querySelectorAll("[data-qviz]").forEach(box=>{
    const key=box.dataset.qviz,h=QVIZ[key];if(!h||!box.querySelector("[data-qv]"))return;
    const C=VIZ[h.v.type],ins=[...box.querySelectorAll("[data-qv]")],play=box.querySelector("[data-qplay]");let tick=null;
    const draw=()=>{const p=vizParts(C,h.st,h.v);box.querySelector(".vizsvg").innerHTML=p.svg;box.querySelector(".vizread").innerHTML=p.read;
      C.controls(h.st).forEach(c=>{const el=ins.find(x=>x.dataset.qv===c.k);if(el){el.value=c.val;el.previousElementSibling.querySelector("b").textContent=c.fmt(c.val)}})};
    const stop=()=>{if(tick)clearInterval(tick);tick=null;play.textContent="▶ Play"};
    ins.forEach(el=>el.oninput=()=>{stop();h.st[el.dataset.qv]=+el.value;draw()});
    play.onclick=()=>{if(tick){stop();return}
      const el=ins[0],lo=+el.min,hi=+el.max,step=+el.step,N=Math.max(1,Math.round((hi-lo)/step)),jump=Math.max(1,Math.ceil(N/40));let i=0;
      play.textContent="❚❚ Pause";
      tick=setInterval(()=>{if(!box.isConnected||i>N){stop();return}
        h.st[el.dataset.qv]=+(lo+i*step).toFixed(6);draw();i+=jump},90)};
    box.querySelector("[data-qreset]").onclick=()=>{stop();h.st=C.init(h.v);draw()};
  });
}
/* ---- statements ---- options that say "Statements 1 and 3" need statements numbered 1 to 4, not lettered */
function stmtNumbered(q){return (q.options||[]).some(o=>/\b(statements?|sequences?)\s+\d/i.test(o))}
function stmtLabel(q,k){return stmtNumbered(q)?String(k+1):String.fromCharCode(65+k)}
/* Which statements an option claims, as letters; null when the option does not read as a list of statements. */
function optionSet(q,o){
  const s=String(o);
  if(/\ball (four|the|of|statements)\b|^all\b/i.test(s))return "ABCD";
  if(/\bnone\b/i.test(s))return "";
  const num=stmtNumbered(q),rest=s.replace(/\b(statements?|sequences?|only|and|are|is|true|correct)\b|[\s,.&()]/gi," ").trim().split(/\s+/).filter(Boolean);
  if(!rest.length||!rest.every(x=>num?/^[1-4]$/.test(x):/^[A-D]$/.test(x)))return null;
  return [...new Set(rest.map(x=>num?"ABCD"[x-1]:x))].sort().join("");
}
/* The elimination, as a grid: options down, statements across, each statement marked true or false. An option goes as soon as
   it claims a false statement or leaves out a true one. */
function elimHTML(q){
  const V=q&&q.verdicts;if(!V||q.format!=="multi"||(q.options||[]).length!==4)return "";
  const L=["A","B","C","D"].filter(l=>V[l]),tf={};L.forEach(l=>tf[l]=V[l].tf===true||V[l].tf==="T");
  const sets=q.options.map(o=>optionSet(q,o)),truth=L.filter(l=>tf[l]).join("");
  if(L.length!==4||sets.some(s=>s===null)||sets.filter(s=>s===truth).length!==1||sets.indexOf(truth)!=="ABCD".indexOf(q.answer))return "";
  const lab=l=>stmtLabel(q,"ABCD".indexOf(l));
  // "Which are NOT true?": the marks then say which statements the question is asking for
  const neg=/\b(NOT|INCORRECT|FALSE)\b/.test(q.stem||""),yes=neg?"fits":"true",no=neg?"does not fit":"false";
  return '<div class="scroll"><table class="elim"><caption>Which option survives</caption><thead><tr><th>Option</th>'+
    L.map(l=>'<th class="'+(tf[l]?"t":"f")+'">'+lab(l)+' <span>'+(tf[l]?yes:no)+'</span></th>').join("")+'<th></th></tr></thead><tbody>'+
    sets.map((s,i)=>{const bad=L.find(l=>s.indexOf(l)>=0&&!tf[l]),miss=L.find(l=>s.indexOf(l)<0&&tf[l]),win=s===truth;
      return '<tr class="'+(win?"win":"out")+'"><th>'+"ABCD"[i]+'</th>'+L.map(l=>{const on=s.indexOf(l)>=0;
        return '<td class="'+(on!==tf[l]?"clash":"")+'">'+(on?"●":"–")+'</td>'}).join("")+
        '<td class="why">'+(win?"matches every verdict":bad?"claims "+lab(bad)+", which "+(neg?"does not fit":"is false"):"leaves out "+lab(miss)+", which "+(neg?"fits":"is true"))+'</td></tr>'}).join("")+
    '</tbody></table></div>';
}
/* A stem that carries its own list ("A. … B. … C. … Choose the correct answer …") is shown as a list. Nothing is reworded. */
function stemHTML(src){
  const s=String(src||""),at=[];
  let from=0;
  for(const L of "ABCDE"){const m=new RegExp("(^|\\s)"+L+"\\.\\s+(?=\\S)").exec(s.slice(from));if(!m)break;at.push([from+m.index+m[1].length,from+m.index+m[0].length]);from+=m.index+m[0].length}
  if(at.length<3||/LIST[- ]?I/i.test(s))return displayText(s);
  const end=/\s(Choose the (correct|most)|Which (of|one|combination|option)|Select the)\b/.exec(s.slice(from)),stop=end?from+end.index:s.length;
  return displayText(s.slice(0,at[0][0]))+'<span class="slist">'+at.map((a,i)=>'<span class="sli"><b>'+"ABCDE"[i]+'.</b><span>'+
    richText(s.slice(a[1],i+1<at.length?at[i+1][0]:stop).trim())+'</span></span>').join("")+'</span>'+(stop<s.length?richText(s.slice(stop).trim()):"");
}
/* ---- the teaching layer ----
   A question may name a concept (seed/meta_concepts.json: remember, idea, spot, shortcut, mistakes), shared by every question
   on that idea, and carry its own "asked" and "optNotes". Every part is optional: a question with none of them renders as before. */
function conceptOf(q){return (q&&q.concept&&S.concepts&&S.concepts[q.concept])||null}
/* The fact to remember, offered before the options. It is folded shut when it would hand over the answer: when it contains
   the keyed option, or the question asks for the very fact. */
function remindHTML(q){
  const c=conceptOf(q);if(!c)return "";
  return '<details class="xremind"'+(remindLeaks(q,c)?"":" open")+'><summary>'+(remindLeaks(q,c)?"Stuck? Open a reminder":"Remember")+'</summary><p>'+displayText(c.remember)+'</p></details>';
}
function remindLeaks(q,c){
  const n=s=>String(s||"").toLowerCase().replace(/[−–]/g,"-").replace(/[\s.,;:()[\]{}^_]/g,"");
  const key=n((q.options||[])["ABCD".indexOf(q.answer)]),R=n(c.remember);
  if(!key||q.format==="multi")return false;
  if(/^-?[\d/]+%?$/.test(key))return key.length>1&&R.indexOf("="+key)>=0;
  const W=s=>new Set((String(s||"").toLowerCase().match(/[a-zα-ω]{4,}/g)||[])),k=[...W(q.options["ABCD".indexOf(q.answer)])],r=W(c.remember);
  return R.indexOf(key)>=0||(k.length>1&&k.filter(w=>r.has(w)).length/k.length>=.6);
}
/* "So B." closes many worked solutions; the answer line says it better. */
const BARE_SO=/^(So |Hence |Therefore )?\(?[A-D]\)?\.?$/;
function answerLine(q){
  const o=(q.options||[])["ABCD".indexOf(q.answer)];if(!o)return "";
  return '<div class="xans"><b>Answer '+esc(q.answer)+'</b><span>'+richText(o)+'</span></div>';
}
/* An answer that could not be confirmed says so, beside the answer. */
function doubtHTML(q){
  const d=q.checked;return d&&d.status==="manual"?'<div class="xtag bad xdoubt"><b>This answer is in doubt</b>'+richText(d.how)+'</div>':"";
}
function optNotesHTML(q){
  const N=q.optNotes||{},L=Object.keys(N).filter(l=>l!==q.answer).sort();if(!L.length)return "";
  return '<div class="xwhy"><h5>Why the others are wrong</h5>'+L.map(l=>'<div class="xwn"><b>'+l+'</b><div><span class="xo">'+richText((q.options||[])["ABCD".indexOf(l)]||"")+'</span><p>'+richText(N[l])+'</p></div></div>').join("")+'</div>';
}
/* a question that joins two topics: what each of them brings to the solution (q.parts, written with the question) */
function partsHTML(q){
  const P=(q&&q.parts)||[];if(!P.length)return "";
  const T=(S.lessonIdx&&S.lessonIdx.topics)||{};
  return '<div class="xparts"><h5>How the topics work together</h5>'+P.map(p=>'<div><b>'+(topNo(p.topic)?esc(topNo(p.topic))+" · ":"")+esc((T[p.topic]&&T[p.topic].title||p.topic).replace(/^\d+\.\d+ — /,""))+'</b><p>'+richText(p.gives)+'</p></div>').join("")+'</div>';
}
function examLine(q,c){
  const T=((S.lessonIdx&&S.lessonIdx.topics)||{})[c.topic],e=(T&&T.exams)||{},k=Object.keys(e);
  const line=(h,t)=>t?'<p class="xexam"><b>'+h+':</b> '+t+'</p>':"";
  // where this question came from, which exams have really asked the topic, and whose syllabus names it are three different claims
  return line("This question",q.source==="mastery"?"written for this lesson, not from a past paper.":q.parts?"new practice that joins two topics, not from a past paper.":q.setLabel?esc(q.setLabel)+".":"")+
    line("Asked before",k.length?k.map(x=>esc(x)+" ("+e[x]+")").join(", ")+". Real past questions on this topic in this bank.":"")+
    line("On the syllabus of",(c.on||[]).filter(n=>!setExam(n)).map(esc).join(", ").replace(/.$/,"$&."))+line("State SET",setLine(c.on||[]));
}
/* State SET papers: S.exams holds each paper's source, the exam whose syllabus it uses, and the topics no lesson teaches */
function setExam(n){return (S.exams||[]).find(e=>e.name===n&&e.set)}
function setLine(on){
  const by={};on.map(setExam).filter(Boolean).forEach(e=>{(by[e.paper]=by[e.paper]||[]).push(e.set)});
  return Object.keys(by).map(p=>esc(p)+" paper of "+by[p].map(esc).join(", ")).join("; ").replace(/.$/,"$&.");
}
function examFilter(cur){
  const E=(S.exams||[]).filter(e=>!/Physical Education/.test(e.name));if(subj().id!=="statistics"||!E.length)return"";
  const opt=e=>'<option value="'+esc(e.name)+'"'+(cur===e.name?" selected":"")+'>'+esc(e.name)+'</option>';
  return '<div><label class="fl" for="fExam">On the syllabus of</label><select id="fExam"><option value="">Any exam</option><optgroup label="National">'+E.filter(e=>!e.set).map(opt).join("")+
    '</optgroup><optgroup label="State SET">'+E.filter(e=>e.set).sort((a,b)=>a.name.localeCompare(b.name)).map(opt).join("")+'</optgroup></select></div>';
}
function examNote(name,n){
  const e=(S.exams||[]).find(x=>x.name===name);if(!e)return"";
  const f=(e.same&&(S.exams||[]).find(x=>x.name===e.same))||e,miss=f.missing||[];   // a paper that follows another exam has that exam's gaps
  return '<div class="card flat exnote"><p><b>'+esc(e.name)+'.</b> '+n.toLocaleString("en-IN")+' questions here are on topics its syllabus names.'+(e.set?' They come from other exams or were written for this course, not from past State SET papers.':'')+'</p>'+
    (e.same?'<p>This paper uses the '+esc(e.same)+' syllabus.</p>':"")+(f.part?'<p>'+esc(f.part)+'</p>':"")+
    (miss.length?'<details><summary>'+miss.length+' topics on this syllabus have no lesson here</summary><ul>'+miss.map(m=>'<li>'+esc(m)+'</li>').join("")+'</ul></details>':"")+
    '<p class="note">Source: '+esc(e.source)+(e.url?'. <a href="'+esc(e.url)+'" target="_blank" rel="noopener">Open it</a>':"")+'</p></div>';
}
function examHTML(q){
  const c=conceptOf(q);if(!c)return "";
  return '<div class="xexamcard"><h5>In the exam</h5>'+
    '<p><b>Spot it.</b> '+richText(c.spot)+'</p>'+(c.shortcut?'<p><b>Shortcut.</b> '+richText(c.shortcut)+'</p>':"")+
    '<p><b>Common mistakes.</b></p><ul>'+(c.mistakes||[]).map(m=>'<li>'+richText(m)+'</li>').join("")+'</ul>'+examLine(q,c)+'</div>';
}
/* a long question text taken apart: the facts it gives, what to find, and what it states but nobody needs */
function readHTML(q){
  if(!(q.given&&q.find))return "";
  return '<dl class="xread"><dt>Given</dt><dd><ul>'+q.given.map(t=>'<li>'+richText(t)+'</li>').join("")+'</ul></dd><dt>Find</dt><dd>'+richText(q.find)+'</dd>'+
    (q.skip?'<dt>Not needed</dt><dd>'+richText(q.skip)+'</dd>':"")+'</dl>';
}
function introHTML(q){
  const c=conceptOf(q);
  return readHTML(q)+(q.asked?'<p class="xasked"><b>'+(q.given?"How to start.":"What is asked.")+'</b> '+richText(q.asked)+'</p>':"")+
    (c?'<div class="xconcept"><b>'+richText(c.name)+'</b><p>'+richText(c.idea)+'</p></div>':"");
}
const LONGBODY=320;
function explainQ(q){
  if(!q||!q.explanation)return "";
  const one=/^Idea:\s*([^]*)$/.exec(q.explanation),x=one?{body:"",tags:[["Idea",one[1]]]}:explSplit(q.explanation),w=workParts(q),idea=x.tags.filter(t=>t[0]==="Idea").map(t=>[t[0],t[1].replace(/^(?:a|[a-z]{2,})(?=[ ,])/,w=>w[0].toUpperCase()+w.slice(1))]),notes=x.tags.filter(t=>t[0]!=="Idea").concat(w.tags);
  // when there are steps, a long derivation is there for whoever wants it, not in the way of whoever does not
  const fold=w.steps.length&&x.body.length>LONGBODY;
  const paras=()=>explParas(q.explanation).map(p=>'<p>'+displayText(p)+'</p>').join("");
  return introHTML(q)+idea.map(t=>'<p class="xidea">'+richText(t[1])+'</p>').join("")+(fold?"":richText(x.body))+workHTML(q)+answerLine(q)+partsHTML(q)+doubtHTML(q)+elimHTML(q)+vizHTML(q)+optNotesHTML(q)+
    notes.map(t=>'<div class="xtag '+XTAGS[t[0]]+'"><b>'+t[0]+'</b>'+richText(t[1])+'</div>').join("")+
    (fold?'<details class="xfull"><summary>Read the full derivation</summary>'+paras()+'</details>':"")+
    examHTML(q)+
    (q.keyNote?'<details class="xfull"><summary>About the printed answer key</summary><p>'+richText(q.keyNote)+'</p></details>':"");
}
/* the long text as paragraphs: where the author broke it, else three sentences at a time */
function explParas(text){
  const out=[];String(text).split(/\n+/).forEach(p=>{const b=explSplit(p).body;if(!b)return;
    const s=b.split(/(?<=[.!?])\s+(?=[A-Z(“"'])/);for(let i=0;i<s.length;i+=3)out.push(s.slice(i,i+3).join(" "))});
  return out;
}
function srcKeyOf(q){
  if(!q)return "";
  const m=/^([a-z0-9]+)-q0*(\d+)$/.exec(String(q.id||""));
  if(m&&q.source==="pyq")return m[1]+":"+(+m[2]);
  if(q.srcQ)return (q.srcPaper||"j26")+":"+(+q.srcQ);
  return "";
}
/* The lessons that teach a question, most specific first: a lesson anchored to this past-paper question; else the lesson
   ids its topic names ("inference-t2 · inference-t3 · ..."); else, for a variant of a past question known only by its
   official ID (srcQid), the lessons of that source question. */
function topicLessons(t,T){return String(t||"").split(/\s+·\s+/).filter(x=>/^[a-z0-9]+-t\d+$/.test(x)&&T[x])}
function lessonsFor(q){
  const T=(S.lessonIdx&&S.lessonIdx.topics)||{};
  if(!q)return [];
  const k=srcKeyOf(q);
  let ids=k?Object.keys(T).filter(tid=>(T[tid].anchors||[]).indexOf(k)>=0):[];
  if(!ids.length)ids=topicLessons(q.topic,T);
  if(!ids.length&&q.srcQid){
    for(const items of Object.values(S.bank||{})){const src=(items||[]).find(x=>x&&x.questionId===q.srcQid);if(src){ids=topicLessons(src.topic,T);break}}
  }
  return ids.map(tid=>[tid,T[tid]]);
}
function learnRow(q){
  const L=lessonsFor(q);if(!L.length)return "";
  return '<div class="row tight xlearn"><span class="lbl">Learn this</span>'+
    L.slice(0,2).map(e=>'<button class="btn sm" data-topic="'+esc(e[0])+'" title="Open the lesson this question is built on">'+
      esc((topNo(e[0])?topNo(e[0])+" · ":"")+e[1].title)+' ›</button>').join("")+'</div>';
}
