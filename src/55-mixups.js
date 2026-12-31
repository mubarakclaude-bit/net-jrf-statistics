/* ---------- common mix-ups (seed/meta_misconceptions.json, written by tools/misconceptions.js) ----------
   A mix-up is linked to the wrong options a learner who has it would pick. Picking one of them brings up its card: the
   wrong idea, the right one, why people confuse them, a counterexample, the mathematics, an exercise, the lesson and more
   questions. The feature src/features/mixups lists them all. Nothing new is stored: the counts come from the attempts. */
const mixups=()=>S.mixups||[];
const mixupsFor=(q,pick)=>q&&pick&&pick!==q.answer?mixups().filter(m=>String((m.options||{})[q.id]||"").indexOf(pick)>=0).sort((a,b)=>(b.moduleId===q.moduleId)-(a.moduleId===q.moduleId)):[];   // the question's own module first
/* its questions in the bank: how many there are, how many were tried, and how many of those the last answer got wrong */
function mixupStats(m){
  const a=m.practice.map(id=>S.att[id]).filter(x=>x&&x.n);
  return{questions:m.practice.length,tried:a.length,wrong:a.filter(x=>!x.o).length};
}
function mixupHTML(m){
  const T=(S.lessonIdx&&S.lessonIdx.topics)||{},p=(k,t)=>'<p><b>'+k+'</b> '+richText(t)+'</p>',n=m.practice.length;
  return '<div class="mxb">'+p("The mix-up.",m.wrong)+'<div class="mxr">'+p("What is true.",m.right)+'</div>'+p("Why it happens.",m.why)+p("Counterexample.",m.counter)+p("The mathematics.",m.math)+
    '<details class="mxt"><summary>Try one</summary>'+'<p>'+richText(m.exercise)+'</p><details><summary>Show the answer</summary><p>'+richText(m.answer)+'</p></details></details>'+
    '<div class="row tight xlearn"><span class="lbl">Put it right</span>'+m.lessons.filter(l=>T[l.t]).map(l=>
      '<button class="btn sm" data-topic="'+esc(l.t)+'" data-scene="'+esc(l.s)+'" title="'+esc("Open the lesson "+T[l.t].title+" at this section")+'">'+esc(topNo(l.t)?topNo(l.t)+" · ":"")+escSub(l.h||T[l.t].title)+' ›</button>').join("")+
      (n?'<button class="btn sm" data-mix="'+esc(m.id)+'">'+(n>1?"Practise "+n+" questions":"Practise 1 question")+' ›</button>':"")+'</div></div>';
}
/* the card after a wrong answer; the second mix-up behind the same option stays folded */
function mixCardHTML(q,pick){
  return mixupsFor(q,pick).map((m,i)=>'<details class="mxc"'+(i?"":" open")+'><summary><span class="chip bad">'+esc(pick)+'</span> A common mix-up: '+richText(m.name)+'</summary>'+mixupHTML(m)+'</details>').join("");
}
/* Practise a mix-up: its bank questions, the ones not yet right first. A set already open waits and comes back at the end. */
async function practiseMixup(id){
  const m=mixups().find(x=>x.id===id);if(!m)return;
  const from=S.route,D=S.route==="bank"?S.drill:null,cur=D&&D.list[D.i];
  await ensure(m.mods);
  if(S.route!==from||(D&&S.drill!==D))return;          // the learner moved on while the questions were loading
  const by={};m.mods.forEach(k=>(S.bank[k]||[]).forEach(q=>{by[q.id]=q}));
  const list=m.practice.map(x=>by[x]).filter(q=>q&&(!cur||q.id!==cur.id));
  const right=q=>{const a=attOf(q);return a&&a.n&&a.o?1:0};
  if(!list.length){toast("No other question on this yet");return}
  startDrill(list.map((q,i)=>[q,i]).sort((a,b)=>right(a[0])-right(b[0])||a[1]-b[1]).map(x=>x[0]),0,D);
}
