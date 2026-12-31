/* ---------- practice sets ----------
   What to practise now, chosen from what is already stored per question ({o: last result, n: times answered, t: when}).
   Nothing new is saved. A review falls due:
     last answer wrong                   half a day later, so a miss comes back at the next sitting
     right, but answered more than once  3 days, then 6, 9, ... up to 21
     right first time                    after 21 days
   A set is up to half reviews (misses first, longest-waiting first); the rest is new questions, shared between modules by
   the marks still to win there, previous-year questions first, never two from the same source question. */
const DAY=86400000,SET_SIZES=[10,20,40];
function reviewGap(a){return !a.o?DAY/2:a.n>1?Math.min(21,3*(a.n-1))*DAY:21*DAY}
function isDue(a,t){return !!(a&&a.n)&&(a.t||0)+reviewGap(a)<=t}
/* Variants of one past question, and reworded copies of one stem, count as the same question within a set. */
function familyOf(q){return q.srcQid?"o"+q.srcQid:q.questionId?"o"+q.questionId:q.srcQ?(q.srcPaper||"j26")+":"+q.srcQ:
  "s"+String(q.stem||"").toLowerCase().replace(/\s+/g," ").trim()}
/* mods: [{id, need}] where need is the marks still to win. att(q) gives the stored attempt. rnd is Math.random in the app. */
function pickSet(n,mods,qs,att,t,rnd){
  const due=[],fresh={},used={},out=[];
  qs.forEach(q=>{
    if(q.needsReview)return;
    const a=att(q);
    if(isDue(a,t))due.push([q,a]);
    // a write-in is marked by hand, so it comes back as a review but is never put in a set unasked
    else if(!(a&&a.n)&&(q.options||[]).length)(fresh[q.moduleId]=fresh[q.moduleId]||[]).push([q,(q.source==="pyq"?1:0)+rnd()]);
  });
  const take=q=>{const f=familyOf(q);if(used[f])return false;used[f]=1;out.push(q);return true};
  due.sort((x,y)=>(x[1].o?1:0)-(y[1].o?1:0)||(x[1].t||0)-(y[1].t||0));
  let r=0;const cap=Math.ceil(n/2);
  while(due.length&&r<cap)if(take(due.shift()[0]))r++;
  const live=mods.filter(m=>(fresh[m.id]||[]).length).map(m=>({id:m.id,need:Math.max(.5,m.need||0),got:0,l:fresh[m.id].sort((a,b)=>b[1]-a[1])}));
  while(out.length<n){
    // the module furthest behind its share goes next
    const m=live.filter(x=>x.l.length).sort((a,b)=>(a.got+1)/a.need-(b.got+1)/b.need)[0];
    if(!m)break;
    if(take(m.l.shift()[0]))m.got++;
  }
  while(out.length<n&&due.length)take(due.shift()[0]);
  for(let i=out.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1)),x=out[i];out[i]=out[j];out[j]=x}
  return out;
}
/* counted from the loaded questions, so another subject's reviews are left out */
function dueCount(){const t=now();return allQ().filter(q=>isDue(attOf(q),t)).length}
async function startPractice(n){
  const ms=mods(2);
  await ensure(ms.map(m=>m.id).filter(id=>loadedCount(id)));
  startDrill(pickSet(n,ms.map(mstat).map(x=>({id:x.m.id,need:(x.m.marks||0)-x.proj})),[].concat(...ms.map(m=>S.bank[m.id]||[])),attOf,now(),Math.random));
}
function practiceCard(){
  const d=dueCount();
  return '<div class="card" style="margin-bottom:12px"><h3 style="margin-bottom:4px">Practise now</h3>'+
    '<p class="note" style="margin-bottom:10px">'+(d?"<b>"+d+"</b> question"+(d>1?"s are":" is")+" due for review: missed ones, and ones you have not seen for a while. ":"Nothing is due for review yet. ")+
      'A set mixes '+(d?"those with ":"")+'new Paper 2 questions, more from the modules where you have most marks left to win.</p>'+
    '<div class="row tight"><span class="lbl">How many questions</span>'+SET_SIZES.map((n,i)=>'<button class="btn'+(i===1?" p":"")+'" data-practice="'+n+'" aria-label="Practise '+n+' questions">'+n+'</button>').join("")+'</div></div>';
}

/* ---------- finding questions ---------- */
/* The six levels, by how much reasoning a question needs (tools/syllabus/levels-107.txt). A question nobody has read has none. */
const QLEVELS=["Foundation","Conceptual","Standard application","NET level","Advanced NET/JRF","Independent mastery"];
function levelChip(q){return QLEVELS[q.level-1]?'<span class="chip dim" title="How much reasoning it needs: level '+q.level+' of 6">Level '+q.level+' · '+QLEVELS[q.level-1]+'</span>':""}
function levelChoices(qs){
  const n=[0,0,0,0,0,0];qs.forEach(q=>{if(q.level)n[q.level-1]++});
  return n.some(x=>x)?QLEVELS.map((t,i)=>[String(i+1),(i+1)+" · "+t+" ("+n[i]+")"]):[];
}
/* The bank's filters, in one place: the list on screen, "Drill these" and opening a row all use it. */
function bankList(){
  const f=S.filt;
  let l=f.mod?(S.bank[f.mod]||[]):allQ();
  if(f.paper)l=l.filter(q=>{const m=modById(q.moduleId);return m&&String(m.paper)===f.paper});
  if(f.fmt==="free")l=l.filter(isFree);else if(f.fmt)l=l.filter(q=>q.format===f.fmt&&!isFree(q));
  if(f.src)l=l.filter(q=>q.source===f.src);
  if(f.lv)l=l.filter(q=>String(q.level||"")===f.lv);
  if(f.exam)l=l.filter(q=>{const c=conceptOf(q);return !!c&&(c.on||[]).indexOf(f.exam)>=0});
  if(f.st){const t=now();l=l.filter(q=>f.st==="flag"?isFlagged(q):f.st==="done"?isQDone(q):f.st==="todo"?!isQDone(q):f.st==="tried"?statusOf(q)!=="unseen":f.st==="due"?isDue(attOf(q),t):statusOf(q)===f.st)}
  if(f.mod&&f.topic)l=l.filter(q=>lessonsFor(q).some(e=>e[0]===f.topic));
  // "#127" or "127" goes to that question; "#127 130" lists both
  const nos=/^\s*(#?\d+[\s,]*)+$/.test(f.q||"")?f.q.match(/\d+/g).map(Number):null;
  if(nos&&l.some(q=>nos.includes(q.no)))l=l.filter(q=>nos.includes(q.no));
  else if(f.q){const w=foldText(f.q).split(" ").filter(Boolean);l=l.filter(q=>{const s=searchText(q);return w.every(x=>s.indexOf(x)>=0)})}
  return l.slice().sort((a,b)=>(a.no||1e9)-(b.no||1e9));   // in number order, so a number is easy to find by eye
}
/* The module's topics that have questions in the bank, with how many. */
function topicChoices(mid){
  const n={};(S.bank[mid]||[]).forEach(q=>new Set(lessonsFor(q).map(e=>e[0])).forEach(id=>n[id]=(n[id]||0)+1));
  return ((modById(mid)||{}).topics||[]).filter(t=>n[t.id]).map(t=>[t.id,(topNo(t.id)?topNo(t.id)+" · ":"")+t.name+" ("+n[t.id]+")"]);
}
/* Case, accents and punctuation do not matter to a search: "rao blackwell" finds "Rao–Blackwell". */
function foldText(s){return String(s||"").normalize("NFKD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim()}
const SEARCHED=new WeakMap();
function searchText(q){let s=SEARCHED.get(q);
  if(s===undefined){s=foldText([q.stem].concat(q.statements||[],q.options||[],(q.pairs||[]).map(p=>Array.isArray(p)?p.join(" "):JSON.stringify(p)),q.items||[]).join(" "));SEARCHED.set(q,s)}
  return s}

/* ---------- the end of a set ---------- */
/* How the set went at each level, easiest first: where the marks stop is the level to practise. */
function levelSummary(D,idx){
  const by={};idx.forEach(i=>{const v=D.list[i].level;if(!v)return;const b=by[v]=by[v]||{n:0,c:0};b.n++;if(D.log[i])b.c++});
  const vs=Object.keys(by).sort();if(vs.length<2)return"";
  return '<div class="card" style="margin-bottom:12px"><h3 style="margin-bottom:8px">By level</h3>'+vs.map(v=>'<div style="margin-bottom:8px"><div class="kv"><span>'+v+' · '+QLEVELS[v-1]+'</span><b>'+by[v].c+' / '+by[v].n+'</b></div>'+
    bar(pc(by[v].c,by[v].n),by[v].c===by[v].n?"ok":by[v].c?"mid":"bad",true)+'</div>').join("")+'</div>';
}
/* D.log[i] is true or false once question i of this sitting is marked. */
function setSummary(D){
  const idx=Object.keys(D.log).map(Number).sort((a,b)=>a-b),right=idx.filter(i=>D.log[i]).length,missed=idx.filter(i=>!D.log[i]);
  const by={};idx.forEach(i=>{const id=D.list[i].moduleId,b=by[id]=by[id]||{n:0,c:0};b.n++;if(D.log[i])b.c++});
  const tid={};missed.forEach(i=>lessonsFor(D.list[i]).slice(0,1).forEach(e=>{(tid[e[0]]=tid[e[0]]||{t:e[1],n:0}).n++}));
  const learn=Object.keys(tid).sort((a,b)=>tid[b].n-tid[a].n).slice(0,3),p=pc(right,idx.length);
  return '<div class="hd"><h1>Set finished</h1><div class="sp"><button class="btn sm" data-exit="1">'+(D.back?"‹ Back to your set":"‹ Bank")+'</button></div></div>'+
  '<div class="card" style="margin-bottom:12px"><div class="big">'+right+'<small>/'+idx.length+' right</small></div>'+bar(p,p>=80?"ok":p>=60?"mid":"bad")+
    '<p class="note" style="margin-top:8px">'+(idx.length<D.list.length?(D.list.length-idx.length)+" of "+D.list.length+" left unanswered. ":"")+
      (missed.length?"The ones you missed come back as reviews after half a day.":"Nothing missed.")+'</p>'+
    '<div class="row tight" style="margin-top:10px">'+(missed.length?'<button class="btn p" data-redo="1">Redo the '+missed.length+' missed</button>':"")+
      '<button class="btn'+(missed.length?"":" p")+'" data-practice="20">Another 20</button></div></div>'+
  (learn.length?'<div class="card" style="margin-bottom:12px"><h3 style="margin-bottom:8px">Read before you retry</h3>'+learn.map(id=>
    '<div class="trow"><div class="tn"><b>'+esc(tid[id].t.title)+'</b><div class="note">'+tid[id].n+' missed here</div></div><button class="btn sm" data-topic="'+esc(id)+'">Open</button></div>').join("")+'</div>':"")+
  '<div class="card" style="margin-bottom:12px"><h3 style="margin-bottom:8px">By module</h3>'+Object.keys(by).sort((a,b)=>pc(by[a].c,by[a].n)-pc(by[b].c,by[b].n)).map(id=>{const m=modById(id),b=by[id];
    return '<div style="margin-bottom:8px"><div class="kv"><span>'+esc(m?m.name:id)+'</span><b>'+b.c+' / '+b.n+'</b></div>'+bar(pc(b.c,b.n),b.c===b.n?"ok":b.c?"mid":"bad",true)+'</div>'}).join("")+'</div>'+
  levelSummary(D,idx)+
  (missed.length?'<div class="card"><h3 style="margin-bottom:8px">Missed</h3>'+missed.map(i=>'<button class="qrow" data-back="'+i+'"><span class="chip bad" style="flex:0 0 auto">✗</span><span class="qs">'+
    escSub(String(D.list[i].stem||"").replace(/\s+/g," "))+'</span></button>').join("")+'</div>':"");
}
