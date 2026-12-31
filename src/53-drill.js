/* ---------- drill ---------- */
/* back: the set to return to when this one is left (practising a mix-up in the middle of a set) */
function startDrill(list,i,back){
  if(!list.length){toast("No questions in that set yet");return}
  S.drill={list:list,i:i||0,pick:null,verd:{},wrote:false,checked:false,matched:false,mp:{},sel:null,shown:false,self:null,free:"",err:null,log:{},seen:{},sum:false,back:back||null};
  S.route="bank";location.hash="bank";render();window.scrollTo(0,0);
}
function drillHTML(){
  const D=S.drill,q=D.list[D.i];
  if(D.sum)return setSummary(D);
  if(!q)return '<div class="empty"><h3>Set finished</h3><button class="btn p" data-exit="1">Back to the bank</button></div>';
  // a question that carries List I / List II is shown and labelled as match the following, whatever its stored format
  const ML=matchLists(q),mine=D.mp||{};
  const m=modById(q.moduleId),F=FMT[ML&&FMT.match?"match":q.format]||FMT.single;
  const a=attOf(q)||{};
  const free=isFree(q);
  const total=D.list.length;
  const done=Object.keys(D.log||{}).length;   // marked in this sitting: answers from earlier sittings belong to the bank, not to this set
  let gated=false,gateMsg="";
  if(q.format==="multi"){const n=Object.keys(D.verd).length;gated=n<(q.statements||[]).length;gateMsg="Give every statement a verdict first — "+n+" of "+(q.statements||[]).length+" done."}
  if(q.format==="numeric"){gated=!(D.wrote&&D.checked);gateMsg="Work it on paper, then confirm both boxes."}
  if(q.format==="match"||q.format==="order"){gated=!D.matched;gateMsg="Do the matching yourself before the options."}
  const opts=free?"":(q.options||[]).map((o,k)=>{
    const L=String.fromCharCode(65+k);
    let cls="";
    if(D.shown){if(L===q.answer)cls=" right";else if(L===D.pick)cls=" wrong"}
    else if(ML&&mtClash(mtMap(o),mine))cls=" out";   // an option that contradicts a row already paired is ruled out
    return '<button class="opt'+cls+'" data-opt="'+L+'" aria-pressed="'+(D.pick===L)+'"'+(D.shown?" disabled":"")+'><span class="ol">'+L+'</span><span>'+richText(o)+'</span></button>'}).join("");
  const stmts=(q.statements||[]).map((s,k)=>{
    const L=String.fromCharCode(65+k),v=D.verd[L];
    return '<div class="stmt'+(v==="T"?" v-t":v==="F"?" v-f":"")+'"><span class="sl">'+stmtLabel(q,k)+'</span><span class="sb">'+richText(s)+'</span>'+
      '<span class="sv"><button class="vb t" data-v="'+L+'|T" aria-pressed="'+(v==="T")+'"'+(D.shown?" disabled":"")+'>T</button>'+
      '<button class="vb f" data-v="'+L+'|F" aria-pressed="'+(v==="F")+'"'+(D.shown?" disabled":"")+'>F</button></span></div>'}).join("");
  // match the following: two columns; tap a List I row then its partner to pair them. Colours follow the key once
  // revealed, else the candidate's own pairs, else the option they picked (so an option reads as connections).
  const mapNow=!ML?{}:D.shown?mtMap((q.options||[])[String(q.answer||"").charCodeAt(0)-65]):Object.keys(mine).length?mine:D.pick?mtMap((q.options||[])[D.pick.charCodeAt(0)-65]):{};
  const pairs=ML?matchHTML(q,{map:mapNow,live:!D.shown&&!free,sel:D.shown?null:D.sel})+
    (!D.shown&&!free?matchStatus(q,mine,D.sel):"")+(ML.tail?'<p class="mx-tail">'+richText(ML.tail)+'</p>':""):"";
  const seq=seqHTML(q);
  const verd=D.shown?verdictsHTML(q,D.verd):"";
  const ok=D.shown&&(free?D.self===true:D.pick===q.answer);
  const wrong=D.shown&&(free?D.self===false:D.pick!==q.answer);
  const writeIn=free?'<label class="fl">Your answer — write it down before you look at the solution</label>'+
    '<textarea id="freeAns" placeholder="θ̂ = … , and the quantity asked is …" style="min-height:76px"'+(D.shown?" readonly":"")+'>'+esc(D.free||"")+'</textarea>':"";
  return '<div class="hd"><button class="btn sm" data-exit="1">'+(D.back?"‹ Back to your set":"‹ Bank")+'</button>'+
    '<p><b class="qno num">'+esc(refOf(q))+'</b> · '+esc(m?m.name:q.moduleId)+' · '+esc(F.n)+(q.source==="pyq"?" · previous year"+(q.year?" "+esc(String(q.year)):""):"")+(q.pno?" · Q"+esc(String(q.pno)):"")+'</p>'+
    '<div class="sp row tight"><span class="chip dim num">'+(D.i+1)+' / '+total+'</span>'+
      '<button class="btn sm" data-flag="'+esc(progressKeyOf(q))+'">'+(a.f?"★ flagged":"☆ flag")+'</button></div></div>'+
  '<div class="card flat" style="margin-bottom:10px"><div class="kv"><span class="lbl">this set</span><b>'+done+' / '+total+' answered</b></div>'+bar(pc(done,total),"ac",true)+'</div>'+
  '<div class="card">'+
    '<p class="note" style="margin-bottom:8px">'+levelChip(q)+(q.level?" ":"")+esc(F.hint)+'</p>'+
    '<div class="stem">'+stemHTML(ML?ML.lead:q.stem)+'</div>'+
    (q.needsReview?'<div class="expl bad"><h4>Options need repair</h4>'+richText(q.reviewNote||'')+'</div>':"")+
    pairs+seq+
    (stmts?'<div style="margin-bottom:12px">'+stmts+'</div>':"")+
    (q.format==="numeric"?'<div class="row tight" style="margin:0 0 12px">'+
      '<button class="tog" data-w="1" aria-pressed="'+D.wrote+'"'+(D.shown?" disabled":"")+'>I wrote the working out</button>'+
      '<button class="tog" data-c="1" aria-pressed="'+D.checked+'"'+(D.shown?" disabled":"")+'>I checked which quantity was asked</button></div>':"")+
    ((q.format==="match"||q.format==="order")?'<div class="row tight" style="margin:0 0 12px">'+
      '<button class="tog" data-mt="1" aria-pressed="'+D.matched+'"'+(D.shown?" disabled":"")+'>I worked out '+(q.format==="order"?"the order":"every row")+' myself</button></div>':"")+
    (D.shown?"":remindHTML(q))+
    '<div'+(gated&&!D.shown?' class="locked"':"")+'>'+(free?writeIn:opts)+'</div>'+
    (gated&&!D.shown?'<p class="note" style="color:var(--ochre)">'+esc(gateMsg)+'</p>':"")+
    '<div class="row" style="margin-top:12px">'+
      '<button class="btn sm gh" data-askopen="1" title="Ask Claude about a term in this question">✦ Ask Claude</button>'+
      (D.shown?'':'<button class="btn p" id="reveal"'+((gated||(!free&&!D.pick))?" disabled":"")+'>'+(free?"Reveal the answer":"Check answer")+'</button>')+
      (D.shown&&!free?'<span class="chip '+(ok?"ok":"bad")+'">'+(ok?"correct":"wrong — answer "+esc(q.answer))+'</span>':"")+
      (D.shown&&free&&D.self==null?'<span class="chip och">mark yourself</span><button class="btn g sm" data-self="1">I had this</button><button class="btn sm" data-self="0">I missed it</button>':"")+
      (D.shown&&free&&D.self!=null?'<span class="chip '+(ok?"ok":"bad")+'">'+(ok?"you marked it right":"you marked it wrong")+'</span>':"")+
      '<span class="sp"></span>'+doneBtn(q,true)+
      (D.i>0?'<button class="btn sm" data-nav="-1">‹ prev</button>':"")+
      (D.i<total-1?'<button class="btn sm" data-nav="1">next ›</button>':(Object.keys(D.log||{}).length?'<button class="btn sm" data-sum="1">finish</button>':'<button class="btn sm" data-exit="1">finish</button>'))+
    '</div>'+
    (D.shown?
      (q.check?'<div class="expl och"><h4>Check your arithmetic</h4>'+richText(q.check)+'</div>':"")+
      '<div class="expl'+(ok?" ok":"")+'"><h4>'+(free?"Answer":"Why "+esc(q.answer))+'</h4>'+
        (free?'<b>'+richText(q.answer)+'</b><br>':"")+(q.explanation?explainQ(q):"No explanation loaded for this question yet.")+'</div>'+(ML?matchKeyHTML(q,free?null:D.pick):"")+verd+(free?"":mixCardHTML(q,D.pick))+learnRow(q)+
      (wrong?'<div style="margin-top:10px"><div class="lbl" style="margin-bottom:5px">Log what went wrong — this builds your error profile</div><div class="row tight">'+
        ERRT.map(e=>'<button class="tog" data-err="'+e[0]+'" aria-pressed="'+(D.err===e[0])+'" title="'+esc(e[1])+'">'+esc(e[1])+'</button>').join("")+'</div></div>':"")+
      askBox("ask-q","Explain it another way",
        "A "+examName()+" (JRF) candidate got this question "+(ok?"right but wants it firmer":"wrong")+". Question: "+String(q.stem)+
        ((q.statements||[]).length?"\nStatements: "+q.statements.map((s,k)=>String.fromCharCode(65+k)+") "+s).join(" "):"")+
        (free?"":"\nOptions: "+(q.options||[]).map((o,k)=>String.fromCharCode(65+k)+") "+o).join(" "))+
        "\nCorrect answer: "+q.answer+(!free&&D.pick?"\nThey chose: "+D.pick:"")+(free&&D.free?"\nThey wrote: "+D.free:"")+
        "\n\nExplain it a second way, different from a textbook proof: give the intuition in two sentences, then the one line of algebra or the one counterexample that settles it, then the single thing to remember so this never costs a mark again. Under 150 words, plain text.","default")+
      askBox("ask-q2","Give me three more like this",
        "Write three fresh questions at "+examName()+" (JRF) level on exactly the concept this question tests, in the same format ("+(free?"numerical, write-in answer, no options":(FMT[q.format]||FMT.single).n)+"). Source question: "+String(q.stem)+" (answer "+q.answer+"). For each new question give the stem, "+(free?"the answer, and the one verification that catches the usual slip":"four options labelled A-D, the correct letter, and one line of why")+". Vary the distribution or the parameter so they are not restatements. Plain text.","complex")
      :"")+
  '</div>';
}
/* Each statement's true or false with its reason; said is what the learner answered, when they were asked. */
function verdictsHTML(q,said){
  if(!q.verdicts)return "";
  return '<div class="vlist">'+Object.keys(q.verdicts).sort().map(L=>{const v=q.verdicts[L];
    const got=(said||{})[L],tf=(v.tf===true||v.tf==="T")?"T":"F";
    return '<div class="vitem"><b>'+stmtLabel(q,"ABCD".indexOf(L))+'</b><span class="tf '+tf+'">'+tf+'</span><span>'+richText(v.why||"")+
      (got&&got!==tf?' <b style="color:var(--bad)">— you said '+got+'</b>':got===tf?' <b style="color:var(--ok)">✓</b>':"")+'</span></div>'}).join("")+'</div>';
}
