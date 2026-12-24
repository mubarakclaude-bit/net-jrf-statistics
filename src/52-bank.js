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
  const tot=S.index?Object.keys(S.index.modules||{}).reduce((s,k)=>s+S.index.modules[k].total,0):0;
  const counts={unseen:0,correct:0,wrong:0,flag:0,due:0},t0=now();
  allQ().forEach(q=>{counts[statusOf(q)]++;if(isFlagged(q))counts.flag++;if(isDue(attOf(q),t0))counts.due++});
  const sel=(id,cur,opts)=>'<select id="'+id+'">'+opts.map(o=>'<option value="'+esc(o[0])+'"'+(cur===o[0]?" selected":"")+'>'+esc(o[1])+'</option>').join("")+'</select>';
  return '<div class="hd"><h1>Question bank</h1><p>'+tot+' loaded · previous-year questions and their variants, side by side.</p>'+
    '<div class="sp row tight">'+(list.length?'<button class="btn p sm" id="drillAll">Drill these '+list.length+'</button>':'')+'</div></div>'+
  practiceCard()+
  '<div class="card flat" style="margin-bottom:12px"><label class="fl" for="fQ">Search</label>'+
    '<input type="search" id="fQ" style="width:100%;margin-bottom:12px" placeholder="Words from the question, e.g. rao blackwell" value="'+esc(f.q||"")+'">'+
  '<div class="grid g4">'+
    '<div><label class="fl">Module</label><select id="fMod">'+
      '<option value=""'+(f.mod?"":" selected")+'>All modules</option>'+
      [2,1].map(p=>{const l=ms.filter(m=>m.paper===p);if(!l.length)return"";
        return '<optgroup label="Paper '+p+(p===2?" · Statistics":" · General paper")+'">'+
          l.map(m=>'<option value="'+m.id+'"'+(f.mod===m.id?" selected":"")+'>'+
            modNo(m.id)+" · "+esc(m.name)+" ("+loadedCount(m.id)+")"+'</option>').join("")+'</optgroup>'}).join("")+
      '</select></div>'+
    (f.mod?'<div><label class="fl">Topic</label>'+sel("fTopic",f.topic||"",[["","All topics"]].concat(topicChoices(f.mod)))+'</div>':"")+
    '<div><label class="fl">Format</label>'+sel("fFmt",f.fmt,[["","All formats"]].concat(FORDER.map(k=>[k,FMT[k].n+" · "+FMT[k].mix+"% of paper"])).concat([["free","Write-in · nothing to guess from"]]))+'</div>'+
    '<div><label class="fl">Source</label>'+sel("fSrc",f.src,[["","Everything"],["pyq","Previous year only"],["variant","Variants only"]])+'</div>'+
    '<div><label class="fl">My result</label>'+sel("fSt",f.st,[["","Any"],["unseen","Unseen ("+counts.unseen+")"],["due","Due for review ("+counts.due+")"],["wrong","Wrong ("+counts.wrong+")"],["correct","Correct ("+counts.correct+")"],["flag","Flagged ("+counts.flag+")"]])+'</div>'+
  '</div></div>'+
  (list.length?list.slice(0,220).map(qrow).join("")+(list.length>220?'<p class="note" style="text-align:center">Showing the first 220. Narrow the filters, or hit “Drill these” to walk the whole set.</p>':"")
    :'<div class="empty"><h3>Nothing matches</h3><p>'+(tot?"Loosen a filter.":"No questions in the store yet — the Content tab has the prompt that loads a module.")+'</p></div>');
}
function qrow(q){
  const st=statusOf(q),a=attOf(q)||{};
  const c={correct:"ok",wrong:"bad",unseen:"dim"}[st];
  const m=modById(q.moduleId);
  return '<button class="qrow" data-q="'+esc(progressKeyOf(q))+'">'+
    '<span class="chip '+c+'" style="flex:0 0 auto">'+(st==="correct"?"✓":st==="wrong"?"✗":"·")+'</span>'+
    '<span class="qs">'+escSub(String(q.stem||"").replace(/\s+/g," "))+'</span>'+
    '<span class="qm"><span class="chip dim">'+esc(isFree(q)?"Write-in":(FMT[q.format]||{s:q.format}).s)+'</span>'+
      (q.source==="pyq"?'<span class="chip och">PYQ'+(q.year?" "+esc(String(q.year)):"")+'</span>':'<span class="chip ac">variant</span>')+
      (a.f?'<span class="chip mid">flag</span>':'')+
      (q.needsReview?'<span class="chip bad" title="The options did not survive extraction from the PDF \u2014 check them against the paper">options need repair</span>':'')+
      '<span class="note">'+esc(m?shortName(m):q.moduleId)+'</span></span>'+
  '</button>';
}


/* ---------- explanations ----------
   One renderer for every place an answer is explained (drill, mock review, lesson quiz review).
   The text stays the single source: formulas are laid out by richText, and any sentence that opens
   with "Shortcut:", "Trap:" or "Check:" is lifted into its own callout, so the exam habit stands out
   from the working. Nothing is reworded; a sentence that does not open with a tag stays in place. */
const XTAGS={Shortcut:"och",Trap:"bad",Check:"ok"};
function explSplit(text){
  const s=String(text==null?"":text).trim();
  // a sentence ends at . ! or ? followed by space and a capital, a bracket or a digit-free start
  const sents=s?s.split(/(?<=[.!?])\s+(?=[A-Z(“"'])/):[];
  const body=[],tags=[];
  for(const t of sents){const m=/^(Shortcut|Trap|Check):\s*([^]*)$/.exec(t);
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
function workHTML(q){
  if(!q||!Array.isArray(q.work)||!q.work.length)return "";
  return '<ol class="xwork">'+q.work.map(s=>{const m=/^([A-Z][^:]{0,28}):\s+([^]*)$/.exec(String(s));
    return '<li>'+(m&&stepLabel(m[1],m[2])?'<b>'+richText(m[1])+'</b> '+richText(m[2]):richText(String(s)))+'</li>'}).join("")+'</ol>';
}
function vizShow(v){return (Array.isArray(v.show)?v.show:String(v.show||"").split("|")).map(x=>String(x).trim()).filter(Boolean)}
function vizHTML(q){
  const v=q&&q.viz,C=v&&typeof VIZ!=="undefined"&&VIZ[v.type];
  if(!C)return "";
  let out;try{out=C.draw(C.init(v))}catch(e){return ""}
  if(!out||!out.svg)return "";
  const want=vizShow(v);
  const rows=(out.read||[]).filter(r=>want.indexOf(String(r[0]))>=0);
  return '<div class="vizbox xviz"><div class="vizsvg">'+out.svg+'</div>'+
    (rows.length?'<div class="vizread">'+rows.map(r=>'<div class="vr"><span>'+richText(String(r[0]))+'</span><b class="num">'+richText(String(r[1]))+'</b></div>').join("")+'</div>':"")+
    (v.cap?'<p class="vnote">'+richText(v.cap)+'</p>':"")+'</div>';
}
function explainQ(q){
  if(!q||!q.explanation)return "";
  const x=explSplit(q.explanation);
  return richText(x.body)+workHTML(q)+vizHTML(q)+x.tags.map(t=>'<div class="xtag '+XTAGS[t[0]]+'"><b>'+t[0]+'</b>'+richText(t[1])+'</div>').join("");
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
function topicLessons(t,T){return String(t||"").split(/\s+·\s+/).filter(x=>/^[a-z]+-t\d+$/.test(x)&&T[x])}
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
