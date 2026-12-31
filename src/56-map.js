/* ---------- the topic map (meta/map, made by tools/knowledge-map.js from tools/syllabus/topics-107.txt and links-107.txt) ----------
   Every subtopic of the syllabus, what it needs first and why, and links the lesson order does not show. It is read when it is
   first opened. src/features/map draws it, through mapApi(). Nothing new is stored: how a subtopic stands comes from the
   answers given to its bank questions. */
const mapHere=()=>subj().id==="statistics";
let mapWait=null;
function loadMap(){
  if(S.map)return Promise.resolve(S.map);
  if(!mapWait)mapWait=S.db.doc("meta/map").get().then(s=>{
    if(!s.exists)throw new Error("there is no topic map in this copy");
    const d=s.data(),by={},after={},links={};
    d.nodes.forEach(n=>{by[n.id]=n;after[n.id]=[];links[n.id]=[]});
    d.nodes.forEach(n=>n.needs.forEach(x=>after[x[0]].push([n.id,x[1]])));
    d.hidden.forEach(h=>{links[h.a].push([h.b,h.why,h.at]);links[h.b].push([h.a,h.why,h.at])});
    return S.map={nodes:d.nodes,by:by,after:after,links:links};
  }).catch(e=>{mapWait=null;throw e});
  return mapWait;
}
/* How a subtopic stands, from the last answer to each of its questions, in the bank and in mastery tests. "secure": at least
   3 tried (all, if it has fewer) and 8 in 10 right. "weak": at least 2 tried and fewer than 6 in 10 right. Anything else
   tried is "started". "none": it has no question at all. */
function mapStand(n){
  const all=n.q.concat(n.test),a=all.map(id=>S.att[id]).filter(x=>x&&x.n),right=a.filter(x=>x.o).length,p=a.length?right/a.length:0;
  return{questions:n.q.length,test:n.test.length,tried:a.length,right:right,state:!all.length?"none":!a.length?"new":a.length>=Math.min(3,all.length)&&p>=.8?"secure":a.length>=2&&p<.6?"weak":"started"};
}
/* everything a subtopic rests on, in an order in which each comes after what it needs itself */
function mapPath(M,id){
  const seen={},out=[],go=x=>{if(seen[x])return;seen[x]=1;M.by[x].needs.forEach(n=>go(n[0]));if(x!==id)out.push(x)};
  go(id);return out;
}
/* everything that rests on a subtopic, nearest first */
function mapAbove(M,id){
  const seen={[id]:1},out=[];let now=[id];
  while(now.length){const next=[];now.forEach(x=>M.after[x].forEach(y=>{if(!seen[y[0]]){seen[y[0]]=1;out.push(y[0]);next.push(y[0])}}));now=next}
  return out;
}
/* Practise a subtopic: its bank questions, the ones not yet right first */
async function practiseTopic(id){
  const n=S.map&&S.map.by[id];if(!n)return;
  const from=S.route;await ensure(n.mods);if(S.route!==from)return;     // the learner moved on while the questions were loading
  const by={};n.mods.forEach(k=>(S.bank[k]||[]).forEach(q=>{by[q.id]=q}));
  const right=q=>{const a=attOf(q);return a&&a.n&&a.o?1:0};
  startDrill(n.q.map(x=>by[x]).filter(Boolean).map((q,i)=>[q,i]).sort((a,b)=>right(a[0])-right(b[0])||a[1]-b[1]).map(x=>x[0]));
}
/* what the map feature may call */
const mapApi=()=>Object.freeze({
  here:mapHere,ready:()=>!!S.map,load:()=>loadMap().then(()=>true),
  nodes:()=>S.map?S.map.nodes.map(n=>({id:n.id,name:n.name,moduleId:n.m})):[],
  node:id=>{const M=S.map,n=M&&M.by[id];return n?{id:n.id,name:n.name,kind:n.kind,moduleId:n.m,at:n.at,needs:n.needs,after:M.after[id],links:M.links[id],path:mapPath(M,id),above:mapAbove(M,id)}:null},
  stand:id=>mapStand(S.map.by[id]),
  /* the lesson a "see it on the map" button was pressed in; asked once */
  asked:()=>{const t=S.mapAt;S.mapAt=null;return t||null},
  lessonTitle:t=>{const l=S.lessonIdx&&S.lessonIdx.topics[t];return l?(topNo(t)?topNo(t)+" · ":"")+l.title:""}
});
