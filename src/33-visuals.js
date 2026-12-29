/* ===================== scene visuals =====================
   A declarative visual any scene may carry, placed next to the paragraph it explains.
   The explore scene's sliders (30-viz.js) need code per visualisation; these need only
   data, so a lesson can gain a chart, an animation or a diagram without a core change.

     sc.visuals: [{ id, kind, title, alt, caption?, at? , ...kind fields }]

   kind     what it is for                                   its fields
   chart    a curve, bars or points from computed numbers   type line|bar|area|scatter, x[], xlabels[] (bars), series[{label,y[],style}],
                                                             xlab, ylab, shade{from,to,series}, marks[{x,label,style}],
                                                             hline[{y,label}], ymin, ymax,
                                                             frames[{label, series[{y[]}], marks, note}] = an animation
   steps    a procedure built up one move at a time         items[{h, body, math}]
   tree     a probability tree, read left to right          root, branches[{label, p, children[...]}], leaf: "product"
   anatomy  a formula taken apart, each piece named          parts[{text, label, tone}], note
   compare  two or three ideas side by side                  cols[{h, tone, items[]}]
   flow     the flow diagram of 31-flow.js, anywhere         nodes, edges, note

   at: for a scene with body paragraphs, the visual goes after body[at]; for a theory
   scene, after blocks[at]. Without it the visual follows the scene's own content.
   Every number shown is authored data, computed by the lesson's verification script —
   nothing here invents a value except the leaf products of a tree, which it multiplies.
   vVisuals in 62-gen.js is the validator; it rejects any field this renderer cannot draw.
*/
const VIS_W=620,VIS_H=220,VIS_P={l:48,r:16,t:16,b:34};
const VIS_TONES=["ac","ok","och","bad","dim"];

function visFmt(v){
  if(!isFinite(v))return"";
  const a=Math.abs(v);
  if(a!==0&&(a<0.0001||a>=1e6))return v.toExponential(2);
  return String(+v.toFixed(a<1?4:a<100?3:1));
}
function visTicks(a,b,k){
  // round ticks: 1, 2 or 5 times a power of ten, so the axis reads like a textbook's
  const span=(b-a)||1,raw=span/k,mag=Math.pow(10,Math.floor(Math.log10(raw)));
  const step=[1,2,2.5,5,10].map(m=>m*mag).find(s=>s>=raw)||raw;
  const out=[];for(let t=Math.ceil(a/step)*step;t<=b+step*1e-9;t+=step)out.push(+t.toFixed(10));
  return out;
}
function visRange(v,all){
  let lo=v.ymin,hi=v.ymax;
  if(lo===undefined)lo=Math.min(0,...all);
  if(hi===undefined)hi=Math.max(...all);
  if(!(hi>lo))hi=lo+1;
  if(v.ymax===undefined)hi=lo+(hi-lo)*1.08;
  return[lo,hi];
}
// On a phone a chart is drawn on a narrower canvas, so all of it fits the screen with its text still readable; a wide drawing
// would have to scroll sideways and hide its right-hand side. Bars whose names need more room keep the wide drawing.
const VIS_NARROW=380,visTextW=t=>String(t==null?"":t).length*5.6;
// the names under bars: numbers stay on one line (some are skipped when they would touch), words wrap onto several lines
const visNumeric=v=>v.xlabels.every(t=>/^[-−+]?[\d.,/]+$/.test(String(t)));
function visWrap(t,room){
  const out=[];let line="";
  String(t).split(/\s+/).forEach(w=>(visTextW(w)>room?w.split(/(?<=[-–/,])/):[w]).forEach((x,i)=>{
    const j=line+(i||!line?"":" ")+x;if(line&&visTextW(j)>room){out.push(line);line=x}else line=j}));
  if(line)out.push(line);return out;
}
function visBase(v){
  if(!tightRoom())return VIS_W;
  if(v.type==="bar"&&v.xlabels){const slot=(VIS_NARROW-VIS_P.l-VIS_P.r)/(v.xlabels.length||1);
    if(!visNumeric(v)&&v.xlabels.some(t=>visWrap(t,slot-2).some(q=>visTextW(q)>slot+4)))return VIS_W}
  return VIS_NARROW;
}
function visChartSVG(v,frame){
  const x=v.x||[],f=frame>=0&&v.frames?v.frames[frame]:null;
  const series=(v.series||[]).map((s,i)=>f&&f.series&&f.series[i]?Object.assign({},s,f.series[i]):s);
  const marks=(f&&f.marks)||v.marks||[];
  // a series may carry its own x (a curve, a closed region); otherwise it uses the chart's x
  const sx=sr=>sr.x||x;
  // one range for every frame, so an animation moves the curve and not the axis
  const allY=[],allX=x.slice();
  const take=sr=>{(sr.y||[]).forEach(t=>allY.push(t));if(sr.x)sr.x.forEach(t=>allX.push(t))};
  (v.frames||[]).forEach(fr=>(fr.series||[]).forEach(take));
  series.forEach(take);
  let [y0,y1]=visRange(v,allY.filter(isFinite));
  const fx=allX.filter(isFinite);
  let x0=v.type==="bar"?x[0]-0.5*(x[1]-x[0]||1):(v.xmin!==undefined?v.xmin:Math.min(...fx)),
      x1=v.type==="bar"?x[x.length-1]+0.5*(x[1]-x[0]||1):(v.xmax!==undefined?v.xmax:Math.max(...fx));
  const VB=visBase(v),narrow=VB<VIS_W;
  let W=VB-VIS_P.l-VIS_P.r,VW=VB,H=VIS_H-VIS_P.t-VIS_P.b;
  const names=v.type==="bar"&&v.xlabels&&!visNumeric(v)?v.xlabels.map(t=>narrow?visWrap(t,W/v.xlabels.length-2):[String(t)]):null;
  const PB=VIS_P.b+(names?(Math.max(...names.map(t=>t.length))-1)*11:0);   // room under the axis for wrapped names
  if(v.equal&&v.type!=="bar"){
    // one unit is the same length on both axes, so a circle is drawn round. The plot may grow to
    // 300 tall; taller data narrows it, flatter data stretches the y-range.
    const r=(y1-y0)/((x1-x0)||1),HMAX=300;
    if(W*r<=HMAX){H=Math.max(W*r,H);if(H>W*r){const c=(y0+y1)/2,h=H/W*(x1-x0)/2;y0=c-h;y1=c+h}}
    else{H=HMAX;W=Math.max(H/r,60);VW=VIS_P.l+VIS_P.r+W}
  }
  const VH=VIS_P.t+PB+H;
  const X=t=>VIS_P.l+W*(t-x0)/((x1-x0)||1),Y=t=>VIS_P.t+H*(1-(t-y0)/(y1-y0));
  const base=VH-PB;
  let s='<line x1="'+VIS_P.l+'" y1="'+base+'" x2="'+(VW-VIS_P.r)+'" y2="'+base+'" stroke="var(--line2)"/>'+
        '<line x1="'+VIS_P.l+'" y1="'+VIS_P.t+'" x2="'+VIS_P.l+'" y2="'+base+'" stroke="var(--line2)"/>';
  let xt=v.type==="bar"?(x.length<=16?x:visTicks(Math.min(...x),Math.max(...x),6)):visTicks(x0,x1,narrow?4:6);
  // numbers under neighbouring bars never touch: when they would, every second (third, ...) one is printed
  if(v.type==="bar"&&x.length<=16&&!v.xlabels){const k=Math.ceil((Math.max(...x.map(t=>visTextW(visFmt(t))))+3)/(W/x.length));if(k>1)xt=x.filter((t,i)=>i%k===0)}
  if(narrow&&v.type==="bar"&&v.xlabels&&visNumeric(v)){const k=Math.max(1,Math.ceil((Math.max(...v.xlabels.map(visTextW))+3)/(W/x.length)));xt=x.filter((t,i)=>i%k===0)}
  xt.forEach(t=>{const px=X(t).toFixed(1),nm=names&&names[x.indexOf(t)];
    s+='<line x1="'+px+'" y1="'+base+'" x2="'+px+'" y2="'+(base+4)+'" stroke="var(--line2)"/>'+
       (nm&&nm.length>1?nm.map((q,i)=>'<text x="'+px+'" y="'+(base+15+i*11)+'" text-anchor="middle" class="vt">'+svgText(q)+'</text>').join(""):
       '<text x="'+px+'" y="'+(base+16)+'" text-anchor="middle" class="vt">'+(v.xlabels&&x.indexOf(t)>=0?svgText(v.xlabels[x.indexOf(t)]):visFmt(t))+'</text>')});
  visTicks(y0,y1,4).forEach(t=>{const py=Y(t).toFixed(1);
    s+='<line x1="'+(VIS_P.l-4)+'" y1="'+py+'" x2="'+VIS_P.l+'" y2="'+py+'" stroke="var(--line2)"/>'+
       '<text x="'+(VIS_P.l-7)+'" y="'+py+'" text-anchor="end" dominant-baseline="middle" class="vt">'+visFmt(t)+'</text>'});
  if(v.xlab)s+='<text x="'+((VIS_P.l+VW-VIS_P.r)/2)+'" y="'+(VH-3)+'" text-anchor="middle" class="vt">'+svgText(v.xlab)+'</text>';
  if(v.ylab)s+='<text x="11" y="'+((VIS_P.t+base)/2)+'" text-anchor="middle" class="vt" transform="rotate(-90 11 '+((VIS_P.t+base)/2)+')">'+svgText(v.ylab)+'</text>';
  // labels are placed last, on top of every line: kept inside the drawing, and moved down a line when they would touch another
  const put=[];let labels="";
  const label=(cls,text,px,py,anchor,dy)=>{
    const w=visTextW(text),left=anchor==="end"?px-w:px-w/2,l=Math.max(anchor==="end"?2:VIS_P.l+2,Math.min(VW-2-w,left));let y=py;
    for(let k=0;k<4&&put.some(q=>l<q.r+3&&l+w>q.l-3&&Math.abs(y-q.y)<11);k++)y+=dy;
    put.push({l:l,r:l+w,y:y});
    labels+='<text class="'+cls+'" x="'+(anchor==="end"?l+w:l+w/2).toFixed(1)+'" y="'+y.toFixed(1)+'" text-anchor="'+anchor+'">'+svgText(text)+'</text>'};
  if(v.shade){
    const sh=v.shade,sy=(series[sh.series||0]||{}).y||[];
    const pts=x.map((t,i)=>[t,sy[i]]).filter(p=>p[0]>=sh.from-1e-12&&p[0]<=sh.to+1e-12&&isFinite(p[1]));
    if(pts.length>1){s+='<path class="visshade" d="M'+X(pts[0][0]).toFixed(1)+' '+base+' '+
      pts.map(p=>'L'+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join(' ')+' L'+X(pts[pts.length-1][0]).toFixed(1)+' '+base+' Z"/>';
      if(sh.label)label("vt visl",sh.label,X((pts[0][0]+pts[pts.length-1][0])/2),v.type==="bar"?Math.max(VIS_P.t+10,Math.min(...pts.map(p=>Y(p[1])))-6):base-8,"middle",-12)}
  }
  (v.hline||[]).forEach(h=>{const py=Y(h.y).toFixed(1);
    s+='<line class="vhline" x1="'+VIS_P.l+'" y1="'+py+'" x2="'+(VW-VIS_P.r)+'" y2="'+py+'"/>'});
  // bars grow from zero, up or down; when zero is outside the range they start at the axis, as before
  const zero=y0<0?Y(Math.min(0,y1)):base;
  if(v.type==="bar"&&zero<base-0.5)s+='<line class="viszero" x1="'+VIS_P.l+'" y1="'+zero.toFixed(1)+'" x2="'+(VW-VIS_P.r)+'" y2="'+zero.toFixed(1)+'" stroke="var(--line2)"/>';
  const nb=series.length,bw=v.type==="bar"?Math.max(2,(W/(x.length||1))*0.72/nb):0;
  series.forEach((sr,si)=>{
    const cls=sr.style==="alt"?" alt":sr.style==="aux"?" aux":"",y=sr.y||[];
    if(v.type==="bar"){
      x.forEach((t,i)=>{if(!isFinite(y[i]))return;const px=X(t)-bw*nb/2+bw*si,py=Y(Math.max(y[i],y0));
        s+='<rect class="visbar'+cls+'" x="'+px.toFixed(1)+'" y="'+Math.min(py,zero).toFixed(1)+'" width="'+(bw-1).toFixed(1)+'" height="'+Math.abs(zero-py).toFixed(1)+'"/>'});
    }else if(v.type==="scatter"){
      sx(sr).forEach((t,i)=>{if(isFinite(y[i]))s+='<circle class="visdot'+cls+'" cx="'+X(t).toFixed(1)+'" cy="'+Y(y[i]).toFixed(1)+'" r="3.2"/>'});
    }else{
      if(sr.dots){sx(sr).forEach((t,i)=>{if(isFinite(y[i]))s+='<circle class="visdot'+cls+'" cx="'+X(t).toFixed(1)+'" cy="'+Y(y[i]).toFixed(1)+'" r="3.2"/>'});return}
      let d="",open=false;const xs=sx(sr);
      xs.forEach((t,i)=>{if(!isFinite(y[i])){open=false;return}d+=(open?"L":"M")+X(t).toFixed(1)+" "+Y(y[i]).toFixed(1)+" ";open=true});
      if(sr.fill&&d){s+='<path class="vcurve visregion'+cls+'" d="'+d+'Z"/>';return}
      if(v.type==="area"&&d)s+='<path class="visarea'+cls+'" d="'+d+'L'+X(x[x.length-1]).toFixed(1)+' '+base+' L'+X(x[0]).toFixed(1)+' '+base+' Z"/>';
      s+='<path class="vcurve viscurve'+cls+'" d="'+d.trim()+'"/>';
    }
  });
  marks.forEach(m=>{const px=X(m.x);if(px<VIS_P.l-1||px>VW-VIS_P.r+1)return;
    s+='<line class="vmark'+(m.style==="alt"?" alt":m.style==="aux"?" aux":"")+'" x1="'+px.toFixed(1)+'" y1="'+VIS_P.t+'" x2="'+px.toFixed(1)+'" y2="'+base+'"/>';
    if(m.label)label("vt vl",m.label,px,VIS_P.t+10,"middle",12)});
  (v.hline||[]).forEach(h=>{if(h.label)label("vt visl",h.label,VW-VIS_P.r-4,Y(h.y)-5,"end",-12)});
  const legend=series.length>1?series.map((sr,i)=>'<span class="vislg'+(sr.style?" "+sr.style:"")+(sr.dots||v.type==="scatter"?" dots":"")+'"><i></i>'+richText(sr.label||"")+'</span>').join(""):"";
  const sz=narrow?' style="width:'+(100*VW/VB).toFixed(1)+'%;min-width:0;margin:0 auto"':
    VW<VIS_W?' style="width:'+(100*VW/VIS_W).toFixed(1)+'%;min-width:'+Math.round(480*VW/VIS_W)+'px;margin:0 auto"':"";
  return{svg:'<svg viewBox="0 0 '+VW+' '+VH+'"'+sz+' role="img" aria-label="'+esc(v.alt||v.title||"chart")+'">'+s+labels+'</svg>',legend:legend};
}
function visChart(v,key){
  const fr=v.frames&&v.frames.length?0:-1,out=visChartSVG(v,fr);
  return'<div class="vissvg" data-vischart="'+key+'">'+out.svg+'</div>'+
    (out.legend?'<div class="vislegend'+(v.type==="bar"?" bars":"")+'">'+out.legend+'</div>':"")+
    (fr>=0?'<div class="visplay">'+
      '<button class="btn sm" data-visplay="'+key+'" aria-label="Play the animation">▶ Play</button>'+
      '<input type="range" data-visframe="'+key+'" min="0" max="'+(v.frames.length-1)+'" step="1" value="0" aria-label="Frame">'+
      '<b class="num" data-vislabel="'+key+'">'+richText(v.frames[0].label||"")+'</b></div>'+
      '<p class="vnote" data-visnote="'+key+'">'+richText(v.frames[0].note||"")+'</p>':"");
}
function visSteps(v,key){
  const it=v.items||[];
  return'<ol class="vissteps" data-vissteps="'+key+'">'+it.map((s,i)=>
    '<li class="visstep'+(i===0?" on":"")+'"'+(i>0?' hidden':'')+'><span class="visn">'+(i+1)+'</span><div>'+
      (s.h?'<b>'+richText(s.h)+'</b>':"")+(s.body?'<div>'+richText(s.body)+'</div>':"")+(s.math?formulaHTML(s.math):"")+
    '</div></li>').join("")+'</ol>'+
    '<div class="visplay"><button class="btn sm" data-visprev="'+key+'">‹ Back</button>'+
      '<button class="btn sm p" data-visnext="'+key+'">Next step ›</button>'+
      '<button class="btn sm" data-visall="'+key+'">Show all</button>'+
      '<span class="note" data-viscount="'+key+'">1 of '+it.length+'</span></div>';
}
function visTreeLeaves(nodes,acc,path){
  (nodes||[]).forEach(n=>{
    const p=typeof n.p==="number"?acc*n.p:NaN,pp=path.concat([n.label]);
    if(n.children&&n.children.length)visTreeLeaves(n.children,p,pp);
    else n._leaf={p:p,path:pp};
  });
}
function visTree(v){
  // left-to-right layout: depth is the column, each leaf its own row
  const cols=[],rows=[];let leafN=0,depth=0;
  const place=(nodes,d,parent)=>{(nodes||[]).forEach(n=>{
    depth=Math.max(depth,d);
    if(n.children&&n.children.length){place(n.children,d+1,n);
      n._y=(n.children[0]._y+n.children[n.children.length-1]._y)/2}
    else n._y=leafN++;
    n._d=d;cols.push(n);if(parent)rows.push([parent,n]);
  })};
  const root={label:v.root||"",children:JSON.parse(JSON.stringify(v.branches||[])),_root:1};
  visTreeLeaves(root.children,1,[]);
  place([root],0,null);
  // boxes are as wide as the longest name; on a phone names wrap and the columns close up, so the tree fits the screen
  const phone=tightRoom();
  cols.forEach(n=>{n._t=n._root?[]:phone?visWrap(n.label,62):[String(n.label)]});
  const nw=Math.max(phone?52:70,...cols.map(n=>Math.max(0,...n._t.map(t=>t.length*6.7+12))));
  const leafW=v.leaf==="product"?(phone?58:110):0,colW=phone?nw+(depth>2?34:44):nw+80,rowH=40;
  const W=24+depth*colW+nw+(phone?6:20)+leafW,H=Math.max(1,leafN)*rowH+20;
  const PX=n=>20+n._d*colW,PY=n=>16+n._y*rowH+rowH/2;
  let s="";
  rows.forEach(([a,b])=>{
    const x1=PX(a)+(a._root?14:nw),y1=PY(a),x2=PX(b),y2=PY(b);
    s+='<path class="fe" d="M'+x1+' '+y1+' C'+(x1+(phone?16:40))+' '+y1+' '+(x2-(phone?16:40))+' '+y2+' '+x2+' '+y2+'"/>';
    if(b.p!==undefined)s+='<text class="vt vistp" x="'+((x1+x2)/2)+'" y="'+((y1+y2)/2-5)+'" text-anchor="middle">'+svgText(b.pl||visFmt(b.p))+'</text>';
  });
  cols.forEach(n=>{
    if(n._root){s+='<circle class="visroot" cx="'+(PX(n)+7)+'" cy="'+PY(n)+'" r="6"/>'+
      (n.label?'<text class="vt" x="'+PX(n)+'" y="'+(PY(n)-12)+'">'+svgText(n.label)+'</text>':"");return}
    s+='<rect class="fn f-'+(n.children&&n.children.length?"step":"end")+(n.tone?" vist-"+n.tone:"")+'" x="'+PX(n)+'" y="'+(PY(n)-(n._t.length>1?17:13))+'" width="'+nw+'" height="'+(n._t.length>1?34:26)+'" rx="7"/>'+
       n._t.map((t,i)=>'<text class="fnt" x="'+(PX(n)+nw/2)+'" y="'+(PY(n)+(i-(n._t.length-1)/2)*13)+'" text-anchor="middle" dominant-baseline="middle">'+svgText(t)+'</text>').join("");
    if(n._leaf&&v.leaf==="product"&&isFinite(n._leaf.p))
      s+='<text class="vt visleaf" x="'+(PX(n)+nw+(phone?6:10))+'" y="'+PY(n)+'" dominant-baseline="middle">= '+visFmt(n._leaf.p)+'</text>';
  });
  return'<div class="flowscroll"><svg class="flow" viewBox="0 0 '+W+' '+H+'" style="min-width:'+(phone?0:flowMin(W))+'px" role="img" aria-label="'+esc(v.alt||v.title||"probability tree")+'">'+s+'</svg></div>';
}
function visAnatomy(v){
  return'<div class="visanat">'+(v.parts||[]).map(p=>
    '<span class="visap'+(p.tone&&VIS_TONES.indexOf(p.tone)>=0?" t-"+p.tone:"")+(p.label?" lab":"")+'" tabindex="'+(p.label?0:-1)+'">'+
      '<span class="visax">'+richText(p.text)+'</span>'+(p.label?'<span class="visal">'+richText(p.label)+'</span>':"")+
    '</span>').join("")+'</div>';
}
function visCompare(v){
  return'<div class="viscmp" style="--n:'+(v.cols||[]).length+'">'+(v.cols||[]).map(c=>
    '<div class="viscol'+(c.tone?" t-"+c.tone:"")+'"><h5>'+richText(c.h)+'</h5><ul>'+
      (c.items||[]).map(x=>'<li>'+richText(x)+'</li>').join("")+'</ul></div>').join("")+'</div>';
}
/* A state diagram: states as circles, transitions as arrows, self-loops, arrows both ways curved apart.
   layout "circle" (default) puts the states round a circle; "row" puts them in a line, the natural picture
   of a birth-death chain or a random walk, with rightward arcs above the row and leftward arcs below. */
function visStates(v,key){
  const N=v.nodes||[],E=v.edges||[],row=v.layout==="row"||N.length<3,idx={};
  // on a phone the canvas is only as wide as the diagram needs, so it fits the screen with its text still readable
  const phone=tightRoom(),W=!phone?620:row?Math.max(360,64*N.length+26):380;
  N.forEach((n,i)=>idx[n.id]=i);
  const rad=n=>Math.max(19,7+String(n.label||n.id).length*3.7);
  const und=v.undirected===true,has=(a,b)=>!und&&E.some(e=>e.from===a&&e.to===b);   // undirected: one plain line per pair
  const steps=e=>idx[e.to]-idx[e.from];
  // arc height for a row edge: neighbours one way only are straight; anything else bends
  const hRow=e=>{const d=Math.abs(steps(e));return d===1&&!has(e.to,e.from)?0:16+22*(d-1)};
  let H,P;
  if(row){
    const up=Math.max(0,...E.filter(e=>e.from!==e.to&&steps(e)>0).map(hRow)),dn=Math.max(0,...E.filter(e=>e.from!==e.to&&steps(e)<0).map(hRow));
    const loop=E.some(e=>e.from===e.to)?46:0,top=24+Math.max(up/2+14,loop),bot=24+dn/2+14;
    H=Math.round(top+bot);const gap=Math.min(130,(W-90)/Math.max(1,N.length-1)),x0=(W-gap*(N.length-1))/2;
    P=N.map((n,i)=>[x0+gap*i,top]);
  }else{
    const R=Math.min(112,40+N.length*14);H=2*R+140;P=N.map((n,i)=>{const a=-Math.PI/2+2*Math.PI*i/N.length;return[W/2+R*Math.cos(a),H/2+R*Math.sin(a)]});
  }
  const C=[W/2,H/2],f=t=>t.toFixed(1),id="vsa-"+String(key).replace(/[^\w-]/g,"");
  const mk=und?"":' marker-end="url(#'+id+')"';
  let s=und?"":'<defs><marker id="'+id+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'+
        '<path d="M0 0L10 5L0 10z" class="vsarrow"/></marker></defs>';
  const lab=(x,y,t)=>t===undefined||t===""?"":'<text class="vt vslab" x="'+f(x)+'" y="'+f(y)+'" text-anchor="middle" dominant-baseline="middle">'+svgText(String(t))+'</text>';
  let labels="";
  E.forEach(e=>{
    const a=idx[e.from],b=idx[e.to],A=P[a],B=P[b],ra=rad(N[a]),rb=rad(N[b]);
    if(a===b){ // self-loop, pointing away from the centre (up in a row)
      const ang=row?-Math.PI/2:Math.atan2(A[1]-C[1],A[0]-C[0]),sp=0.5,L=ra+40;
      const p1=[A[0]+ra*Math.cos(ang-sp),A[1]+ra*Math.sin(ang-sp)],p2=[A[0]+(ra+3)*Math.cos(ang+sp),A[1]+(ra+3)*Math.sin(ang+sp)];
      const c1=[A[0]+L*Math.cos(ang-sp*1.3),A[1]+L*Math.sin(ang-sp*1.3)],c2=[A[0]+L*Math.cos(ang+sp*1.3),A[1]+L*Math.sin(ang+sp*1.3)];
      s+='<path class="vsedge" d="M'+f(p1[0])+' '+f(p1[1])+'C'+f(c1[0])+' '+f(c1[1])+' '+f(c2[0])+' '+f(c2[1])+' '+f(p2[0])+' '+f(p2[1])+'"'+mk+'/>';
      const tip=0.22*ra+0.6*L+12;   // the loop's far point is about 0.22r + 0.6L out; the label sits just beyond it
      labels+=lab(A[0]+tip*Math.cos(ang),A[1]+tip*Math.sin(ang),e.label);return;
    }
    const dx=B[0]-A[0],dy=B[1]-A[1],len=Math.hypot(dx,dy),nx=dy/len,ny=-dx/len;   // left-hand normal
    const h=row?hRow(e):(has(e.to,e.from)?26:0),M=[(A[0]+B[0])/2+nx*h,(A[1]+B[1])/2+ny*h];
    const u=(Q,T)=>{const l=Math.hypot(T[0]-Q[0],T[1]-Q[1])||1;return[(T[0]-Q[0])/l,(T[1]-Q[1])/l]};
    const ua=u(A,M),ub=u(B,M),p1=[A[0]+ra*ua[0],A[1]+ra*ua[1]],p2=[B[0]+(und?rb:rb+2)*ub[0],B[1]+(und?rb:rb+2)*ub[1]];
    s+='<path class="vsedge" d="M'+f(p1[0])+' '+f(p1[1])+'Q'+f(M[0])+' '+f(M[1])+' '+f(p2[0])+' '+f(p2[1])+'"'+mk+'/>';
    const q=[0.25*p1[0]+0.5*M[0]+0.25*p2[0],0.25*p1[1]+0.5*M[1]+0.25*p2[1]],off=h?9:10;
    labels+=lab(q[0]+nx*off,q[1]+ny*off,e.label);
  });
  N.forEach((n,i)=>{s+='<circle class="vsnode'+(n.tone?" t-"+n.tone:"")+'" cx="'+f(P[i][0])+'" cy="'+f(P[i][1])+'" r="'+rad(n)+'"/>'+
    '<text class="vt vsname" x="'+f(P[i][0])+'" y="'+f(P[i][1])+'" text-anchor="middle" dominant-baseline="central">'+svgText(String(n.label||n.id))+'</text>'});
  const legend=(v.key||[]).map(k=>'<span class="vislg vskey'+(k.tone?" t-"+k.tone:"")+'"><i></i>'+richText(k.label||"")+'</span>').join("");
  return'<div class="vissvg"><svg viewBox="0 0 '+W+' '+H+'"'+(phone?' style="min-width:'+(W>420?Math.round(W*0.8):0)+'px"':"")+' role="img" aria-label="'+esc(v.alt||v.title||"state diagram")+'">'+s+labels+'</svg></div>'+
    (legend?'<div class="vislegend">'+legend+'</div>':"");
}
/* A grid of plots or cells: a Latin square, an RBD or BIBD layout, an incidence table, confounded blocks.
   A cell is a string or {t, tone}; `tones` colours every cell holding a given symbol. Drawn as a real table. */
function visGrid(v){
  const rows=v.rows||[],tones=v.tones||{},cell=c=>typeof c==="object"&&c?c:{t:c};
  const head=v.colh?'<tr>'+(v.rowh?'<th></th>':"")+v.colh.map(h=>'<th scope="col">'+richText(String(h))+'</th>').join("")+'</tr>':"";
  const body=rows.map((r,i)=>'<tr>'+(v.rowh?'<th scope="row">'+richText(String(v.rowh[i]))+'</th>':"")+r.map(c0=>{const c=cell(c0),t=c.t===undefined||c.t===null?"":String(c.t),tone=c.tone||tones[t];
    return'<td'+(tone?' class="t-'+tone+'"':"")+'>'+richText(t)+'</td>'}).join("")+'</tr>').join("");
  const legend=(v.key||[]).map(k=>'<span class="vislg vskey'+(k.tone?" t-"+k.tone:"")+'"><i></i>'+richText(k.label||"")+'</span>').join("");
  return'<div class="visgridwrap"><table class="visgrid">'+(head?'<thead>'+head+'</thead>':"")+'<tbody>'+body+'</tbody></table></div>'+
    (legend?'<div class="vislegend">'+legend+'</div>':"");
}
function visualHTML(v,key){
  const body={chart:visChart,steps:visSteps,tree:visTree,anatomy:visAnatomy,compare:visCompare,
              flow:x=>'<div class="flowscroll">'+flowSVG(x)+'</div>',states:visStates,grid:visGrid}[v.kind];
  if(!body)return"";
  let inner="";
  try{inner=body(v,key)}catch(e){inner='<p class="note">This visual could not be drawn.</p>'}
  return'<figure class="visbox vis-'+v.kind+'" id="vis-'+esc(key)+'">'+
    (v.title?'<figcaption>'+richText(v.title)+'</figcaption>':"")+inner+
    (v.caption?'<p class="vnote">'+richText(v.caption)+'</p>':v.note?'<p class="vnote">'+richText(v.note)+'</p>':"")+
  '</figure>';
}
/* The visuals that belong after position `at` (a paragraph or block index), or with
   at === null, the ones that have no position and so follow the scene's content. */
function visualsAt(sc,at){
  return(sc.visuals||[]).map((v,i)=>[v,i]).filter(([v])=>at===null?v.at===undefined:v.at===at)
    .map(([v,i])=>visualHTML(v,sc.id+"-"+(v.id||i))).join("");
}
function parasV(sc,a){
  return(a||[]).map((x,i)=>teachHTML(x)+(sc.visuals?'</div>'+visualsAt(sc,i)+'<div class="prose">':"")).join("");
}

/* Behaviour. The chart redraws in place (its path d attribute is transitioned in CSS),
   and the stepper only toggles hidden, so neither costs a full render or the scroll. */
const VIS_TIMERS={};
function visFind(key){
  const les=S.lessons&&S.lessons[S.learn.topicId],sc=les&&les.scenes[S.learn.i];
  return sc&&(sc.visuals||[]).find((v,i)=>sc.id+"-"+(v.id||i)===key);
}
function visSetFrame(V,key,k){
  const v=visFind(key);if(!v||!v.frames)return;
  k=Math.max(0,Math.min(v.frames.length-1,k));
  const box=V.querySelector('[data-vischart="'+key+'"]'),out=visChartSVG(v,k);
  if(!box)return;
  // swap path data only, so the transition can morph the old curve into the new one
  const tmp=document.createElement("div");tmp.innerHTML=out.svg;
  const oldP=box.querySelectorAll("path,rect,circle,line,text"),newP=tmp.querySelectorAll("path,rect,circle,line,text");
  if(oldP.length===newP.length){newP.forEach((n,i)=>{for(const a of n.attributes)oldP[i].setAttribute(a.name,a.value);oldP[i].textContent=n.textContent})}
  else box.innerHTML=out.svg;
  const r=V.querySelector('[data-visframe="'+key+'"]');if(r)r.value=k;
  const l=V.querySelector('[data-vislabel="'+key+'"]');if(l)l.innerHTML=richText(v.frames[k].label||"");
  const n=V.querySelector('[data-visnote="'+key+'"]');if(n)n.innerHTML=richText(v.frames[k].note||"");
}
function visSetStep(V,key,k,all){
  const ol=V.querySelector('[data-vissteps="'+key+'"]');if(!ol)return;
  const li=ol.querySelectorAll(".visstep"),n=li.length;
  k=Math.max(0,Math.min(n-1,k));ol.dataset.k=k;
  li.forEach((e,i)=>{e.hidden=!all&&i>k;e.classList.toggle("on",!all&&i===k)});
  const c=V.querySelector('[data-viscount="'+key+'"]');if(c)c.textContent=all?"all "+n+" steps":(k+1)+" of "+n;
}
function wireVisuals(V){
  Object.keys(VIS_TIMERS).forEach(k=>{clearInterval(VIS_TIMERS[k]);delete VIS_TIMERS[k]});
  V.querySelectorAll("[data-visframe]").forEach(r=>{r.oninput=()=>visSetFrame(V,r.dataset.visframe,+r.value)});
  V.querySelectorAll("[data-visplay]").forEach(b=>{b.onclick=()=>{
    const key=b.dataset.visplay,v=visFind(key);if(!v)return;
    if(VIS_TIMERS[key]){clearInterval(VIS_TIMERS[key]);delete VIS_TIMERS[key];b.textContent="▶ Play";return}
    const r=V.querySelector('[data-visframe="'+key+'"]');let k=r?+r.value:0;
    if(k>=v.frames.length-1){k=0;visSetFrame(V,key,0)}
    b.textContent="❚❚ Pause";
    VIS_TIMERS[key]=setInterval(()=>{k++;visSetFrame(V,key,k);
      if(k>=v.frames.length-1){clearInterval(VIS_TIMERS[key]);delete VIS_TIMERS[key];b.textContent="↻ Replay"}},
      v.ms||1100)}});
  const kOf=key=>{const ol=V.querySelector('[data-vissteps="'+key+'"]');return ol?+(ol.dataset.k||0):0};
  V.querySelectorAll("[data-visnext]").forEach(b=>{b.onclick=()=>visSetStep(V,b.dataset.visnext,kOf(b.dataset.visnext)+1)});
  V.querySelectorAll("[data-visprev]").forEach(b=>{b.onclick=()=>visSetStep(V,b.dataset.visprev,kOf(b.dataset.visprev)-1)});
  V.querySelectorAll("[data-visall]").forEach(b=>{b.onclick=()=>visSetStep(V,b.dataset.visall,kOf(b.dataset.visall),true)});
}
