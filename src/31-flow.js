/* ===================== flow diagrams =====================
   Declarative, theme-aware, no library. The author gives nodes on a grid and the
   edges between them; layout is explicit so a diagram cannot come out tangled.
     nodes: [{id, r, c, w?, label, kind?: step|decision|start|end|note}]
     edges: [{from, to, label?, side?: "l"|"r"}]
*/
const FW={cell:168,gapx:26,rowh:66,gapy:34,pad:14,font:12.5,line:16};
// on a phone a diagram three or more columns wide is laid out again in narrower, taller boxes, so all of it fits the screen
const flowPhone=cols=>({cell:cols===3?112:Math.max(64,(364-(cols-1)*6)/cols),gapx:cols===3?10:6,rowh:52,gapy:38,pad:4,font:cols===3?12:11,line:14,phone:true});
// a diagram shrinks to fit a phone while its text stays readable (about 8px); only a wider one scrolls
const flowMin=W=>Math.min(430,Math.round(W*0.65));
function flowSVG(d){
  const left=Math.min(...(d.nodes||[]).map(n=>n.c)),nodes=(d.nodes||[]).map(n=>left?Object.assign({},n,{c:n.c-left}):n),edges=d.edges||[];   // an empty first column is not drawn
  if(!nodes.length)return"";
  let maxR=0,maxC=0;
  nodes.forEach(n=>{maxR=Math.max(maxR,n.r);maxC=Math.max(maxC,n.c+(n.w||1)-1)});
  // an arrow back up, or across to a box in the same row, runs in the gap beside the boxes and enters from the side
  const at=id=>nodes.find(n=>n.id===id),isBack=e=>{const a=at(e.from),b=at(e.to);return!!a&&!!b&&b.r<=a.r};
  const backs=edges.filter(isBack);
  const L=maxC>=2&&tightRoom()?flowPhone(maxC+1):FW,ph=!!L.phone;
  if(ph&&backs.length){L.cell-=(24-L.gapx)*maxC/(maxC+1);L.gapx=24}
  const outside=backs.some(e=>at(e.from).c===at(e.to).c&&at(e.to).c===maxC)?26:0;
  const W=L.pad*2+(maxC+1)*L.cell+maxC*L.gapx+outside,wide=n=>(n.w||1)*L.cell+((n.w||1)-1)*L.gapx;
  // lines of at most `per` letters; on a phone a long word may also break after a hyphen, dash or slash
  const wrap=(t,per)=>{
    const words=String(t).split(/\s+/),out=[];let line="";
    words.forEach(w=>{
      (ph&&w.length>per?w.split(/(?<=[-–/])/):[w]).forEach((x,i)=>{const j=line+(i?"":" ")+x;
        if(j.trim().length>per){out.push(line.trim());line=x}else line=j})});
    if(line.trim())out.push(line.trim());return out.filter(Boolean);
  };
  const text={};
  nodes.forEach(n=>{const dec=n.kind==="decision";
    text[n.id]=ph?wrap(n.label,Math.floor((wide(n)-(dec?22:10))/(L.font*0.53))):wrap(n.label,dec?22:24).slice(0,3)});
  // on a phone a label stands above the box it leads to, or below the one it leaves when several labels lead to the same box
  const into=id=>edges.filter(e=>e.to===id&&e.label&&!isBack(e)).length;
  const elab=e=>ph&&e.label?wrap(e.label,Math.floor(L.cell/5.6)):[];
  const rowH=[],gap=[],rowY=[];
  for(let r=0;r<=maxR;r++){
    rowH[r]=Math.max(L.rowh,...nodes.filter(n=>n.r===r).map(n=>ph?text[n.id].length*L.line+(n.kind==="decision"?26:16):0));
    gap[r]=L.gapy;
  }
  if(ph)edges.forEach(e=>{const a=nodes.find(n=>n.id===e.from),b=nodes.find(n=>n.id===e.to);if(!a||!b||!e.label)return;
    const r=isBack(e)?a.r-1:into(e.to)>1?a.r:b.r-1;if(r<0)return;gap[r]=Math.max(gap[r],24+elab(e).length*13+6)});
  for(let r=0,y=L.pad;r<=maxR;r++){rowY[r]=y;y+=rowH[r]+gap[r]}
  const H=rowY[maxR]+rowH[maxR]+L.pad;
  const box=n=>{const w=wide(n),x=L.pad+n.c*(L.cell+L.gapx),y=rowY[n.r],h=rowH[n.r];return{x:x,y:y,w:w,h:h,cx:x+w/2,cy:y+h/2}};
  const byId={};nodes.forEach(n=>{byId[n.id]=box(n)});
  // on a phone the line turns just below the box it leaves, which keeps the space above the next box for the label
  const turn=(e,a,b)=>!ph?(a.y+a.h+b.y)/2:into(e.to)>1?b.y-14:a.y+a.h+10;
  const path=(e,a,b)=>{
    // down, or across then down — always orthogonal so nothing crosses a label
    if(Math.abs(a.cx-b.cx)<2)return"M"+a.cx+" "+(a.y+a.h)+" L"+b.cx+" "+(b.y-7);
    const my=turn(e,a,b);
    return"M"+a.cx+" "+(a.y+a.h)+" L"+a.cx+" "+my+" L"+b.cx+" "+my+" L"+b.cx+" "+(b.y-7);
  };
  let labels="";
  const ed=edges.map(e=>{
    const a=byId[e.from],b=byId[e.to];if(!a||!b)return"";
    if(isBack(e)){
      const left=b.x+b.w<=a.x,x=left?a.x-L.gapx/2:a.x+a.w+(at(e.from).c===maxC&&outside?14:L.gapx/2);   // the gap the arrow climbs in
      const x1=left?a.x:a.x+a.w,x2=left||Math.abs(a.cx-b.cx)<2?b.x+b.w+2:b.x-2;
      if(e.label){const t=ph?elab(e):[e.label],hw=Math.max(...t.map(q=>q.length))*3,flat=Math.abs(a.cy-b.cy)<2,tx=Math.min(W-hw-2,Math.max(hw+2,flat?(x1+x2)/2:x)),ty=flat?a.cy-6:a.y-9;
        labels+=t.map((q,i)=>'<text class="fel ph" x="'+tx+'" y="'+(ty-(t.length-1-i)*13)+'" text-anchor="middle">'+richText(q)+'</text>').join("")}
      return'<path d="M'+x1+' '+a.cy+' L'+x+' '+a.cy+' L'+x+' '+b.cy+' L'+x2+' '+b.cy+'" class="fe" marker-end="url(#fa)"/>';
    }
    if(ph&&e.label){
      const t=elab(e),many=into(e.to)>1,x=many?a.cx:b.cx,y=many?a.y+a.h+14:b.y-14-(t.length-1)*13;
      labels+=t.map((q,i)=>'<text class="fel ph" x="'+x+'" y="'+(y+i*13)+'" text-anchor="middle">'+richText(q)+'</text>').join("");
      return'<path d="'+path(e,a,b)+'" class="fe" marker-end="url(#fa)"/>';
    }
    // beside an upward arrow a label stands over the box it leads to, away from that arrow
    const mid=backs.length&&Math.abs(a.cx-b.cx)>=2?{x:(a.cx+3*b.cx)/4,y:(a.y+a.h+b.y)/2-6}:Math.abs(a.cx-b.cx)<2?{x:a.cx+9,y:(a.y+a.h+b.y)/2}:{x:(a.cx+b.cx)/2,y:(a.y+a.h+b.y)/2-6};
    return'<path d="'+path(e,a,b)+'" class="fe" marker-end="url(#fa)"/>'+
      // a long label stands on two lines, one above the arrow and one below it
      (e.label?(e.label.length>28?wrap(e.label,Math.ceil(e.label.length/2)+3):[e.label]).map((q,i)=>'<text class="fel" x="'+mid.x+'" y="'+(mid.y+i*18)+'" text-anchor="middle">'+richText(q)+'</text>').join(""):"");
  }).join("");
  const nd=nodes.map(n=>{
    const b=byId[n.id],k=n.kind||"step",lines=text[n.id];
    const y0=b.cy-(lines.length-1)*L.line/2;
    // a phone's narrow decision box is a hexagon: a diamond would leave no room for its words
    const shape=k==="decision"
      ?(ph?'<path class="fn fd" d="M'+(b.x+9)+' '+b.y+' L'+(b.x+b.w-9)+' '+b.y+' L'+(b.x+b.w)+' '+b.cy+' L'+(b.x+b.w-9)+' '+(b.y+b.h)+' L'+(b.x+9)+' '+(b.y+b.h)+' L'+b.x+' '+b.cy+' Z"/>'
          :'<path class="fn fd" d="M'+b.cx+' '+b.y+' L'+(b.x+b.w)+' '+b.cy+' L'+b.cx+' '+(b.y+b.h)+' L'+b.x+' '+b.cy+' Z"/>')
      :'<rect class="fn f-'+k+'" x="'+b.x+'" y="'+b.y+'" width="'+b.w+'" height="'+b.h+'" rx="'+(k==="start"||k==="end"?(ph?16:L.rowh/2):9)+'"/>';
    const fit=t=>{const w=t.length*L.font*0.56,room=b.w-8;return ph?' style="font-size:'+(w>room?Math.max(8,L.font*room/w):L.font).toFixed(1)+'px"':""};
    return shape+lines.map((t,i)=>
      '<text class="fnt"'+fit(t)+' x="'+b.cx+'" y="'+(y0+i*L.line)+'" text-anchor="middle" dominant-baseline="middle">'+svgText(t)+'</text>').join("");
  }).join("");
  return'<svg class="flow" viewBox="0 0 '+W+' '+H+'" style="min-width:'+(ph?0:flowMin(W))+'px;max-width:'+Math.round(W*(maxC?1.35:1.1))+'px;margin:0 auto" role="img" aria-label="'+esc(d.alt||d.title||"flow diagram")+'">'+
    '<defs><marker id="fa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'+
      '<path d="M0 0 L10 5 L0 10 z" class="fam"/></marker></defs>'+ed+labels+nd+'</svg>';
}
function flowBlock(d){
  if(!d||!(d.nodes||[]).length)return"";
  return'<figure class="flowbox">'+(d.title?'<figcaption>'+richText(d.title)+'</figcaption>':"")+
    '<div class="flowscroll">'+flowSVG(d)+'</div>'+
    (d.note?'<p class="vnote">'+richText(d.note)+'</p>':"")+'</figure>';
}
