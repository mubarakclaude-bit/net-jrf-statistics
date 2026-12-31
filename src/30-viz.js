/* ===================== visualisations =====================
   Deterministic maths, drawn from the real formulas — no simulation, no decoration.
   Each component: init(cfg) -> state, controls(st) -> sliders, draw(st) -> {svg, read, note}
*/
function lgamma(z){
  if(z<0.5)return Math.log(Math.PI/Math.sin(Math.PI*z))-lgamma(1-z);
  const g=[676.5203681218851,-1259.1392167224028,771.32342877765313,-176.61502916214059,
           12.507343278686905,-0.13857109526572012,9.9843695780195716e-6,1.5056327351493116e-7];
  z-=1;let x=0.99999999999980993;
  for(let i=0;i<8;i++)x+=g[i]/(z+i+1);
  const t=z+7.5;
  return 0.5*Math.log(2*Math.PI)+(z+0.5)*Math.log(t)-t+Math.log(x);
}
const VW=620,VH=226,VP={l:46,r:14,t:14,b:46};   // on a phone the letters are drawn larger: the axis title needs its own line
function plot(fn,x0,x1,opts){
  opts=opts||{};
  const N=240,pts=[];let ymax=opts.ymax!==undefined?opts.ymax:-Infinity,ymin=opts.ymin!==undefined?opts.ymin:Infinity;
  for(let i=0;i<=N;i++){const x=x0+(x1-x0)*i/N;let y=fn(x);
    if(!isFinite(y))y=null;pts.push([x,y]);
    if(y!==null&&opts.ymax===undefined&&y>ymax)ymax=y;
    if(y!==null&&opts.ymin===undefined&&y<ymin)ymin=y;}
  if(!isFinite(ymax))ymax=1;if(!isFinite(ymin))ymin=0;
  if(opts.pad)ymax=ymin+(ymax-ymin)*opts.pad;
  if(ymax===ymin)ymax=ymin+1;
  const W=VW-VP.l-VP.r,H=VH-VP.t-VP.b;
  const X=x=>VP.l+W*(x-x0)/(x1-x0), Y=y=>VP.t+H*(1-(y-ymin)/(ymax-ymin));
  let d="",open=false;
  pts.forEach(([x,y])=>{if(y===null){open=false;return}
    d+=(open?"L":"M")+X(x).toFixed(1)+" "+Y(y).toFixed(1)+" ";open=true});
  return {d:d.trim(),X:X,Y:Y,ymin:ymin,ymax:ymax,x0:x0,x1:x1};
}
function axes(p,xlab,ylab,xticks){
  const W=VW-VP.r,H=VH-VP.b;
  let s='<line x1="'+VP.l+'" y1="'+H+'" x2="'+W+'" y2="'+H+'" stroke="var(--line2)" stroke-width="1"/>'+
        '<line x1="'+VP.l+'" y1="'+VP.t+'" x2="'+VP.l+'" y2="'+H+'" stroke="var(--line2)" stroke-width="1"/>';
  (xticks||[]).forEach(t=>{const x=p.X(t);if(x<VP.l-1||x>W+1)return;
    s+='<line x1="'+x.toFixed(1)+'" y1="'+H+'" x2="'+x.toFixed(1)+'" y2="'+(H+4)+'" stroke="var(--line2)"/>'+
       '<text x="'+x.toFixed(1)+'" y="'+(H+16)+'" text-anchor="middle" class="vt">'+(Math.abs(t)>=100?Math.round(t):+t.toFixed(2))+'</text>'});
  s+='<text x="'+((VP.l+W)/2)+'" y="'+(VH-2)+'" text-anchor="middle" class="vt">'+svgText(xlab)+'</text>';
  if(ylab)s+='<text x="12" y="'+((VP.t+H)/2)+'" text-anchor="middle" class="vt" transform="rotate(-90 12 '+((VP.t+H)/2)+')">'+svgText(ylab)+'</text>';
  return s;
}
function vline(p,x,cls,label,dy){
  const px=p.X(x);if(px<VP.l-1||px>VW-VP.r+1)return"";
  return '<line x1="'+px.toFixed(1)+'" y1="'+VP.t+'" x2="'+px.toFixed(1)+'" y2="'+(VH-VP.b)+'" class="'+cls+'"/>'+
    (label?'<text x="'+px.toFixed(1)+'" y="'+(VP.t+10+(dy||0))+'" text-anchor="middle" class="vt vl">'+svgText(label)+'</text>':"");
}
function ticks(a,b,k){const o=[];for(let i=0;i<=k;i++)o.push(a+(b-a)*i/k);return o}

/* Every drawing passes through here before it is shown. On a phone the letters are more than twice as large beside the same
   lines, so labels are kept inside the drawing, moved down a row when they would touch, and a long title beside the axis is
   set on two lines. */
function vizDraw(C,st){
  const out=C.draw(st);
  if(out&&typeof out.svg==="string")out.svg=vizTidy(out.svg,typeof window!=="undefined"&&window.innerWidth<=620?23:10);   // the letter sizes in 02-ws.css
  return out;
}
function vizTidy(svg,fs){
  const vb=/^\s*<svg[^>]*? viewBox="([-\d.]+) [-\d.]+ ([\d.]+) [\d.]+"/.exec(svg);if(!vb)return svg;   // the drawing's own box, not an arrowhead's
  const X0=+vb[1],W=X0+ +vb[2],cw=fs*0.54,len=h=>h.replace(/<[^>]*>/g,"").replace(/&[a-z#\d]+;/g,"x").replace(/[\u0300-\u036f]/g,"").length;
  return svg.split(/(?=<g[ >])/).map(part=>{
    const put=[],shown=[];
    return part.replace(/<text ([^>]*)>([\s\S]*?)<\/text>/g,(m,at,h)=>{
      const x=+(/(?:^|\s)x="([-\d.]+)"/.exec(at)||[])[1],y=+(/\sy="([-\d.]+)"/.exec(at)||[])[1];
      if(!isFinite(x)||!isFinite(y))return m;
      const turned=/rotate\(-90/.test(at);
      if(turned){
        const room=Math.min(2*y-8,190),n=len(h);
        if(n*cw<=room||/<tspan/.test(h)){                                                   // the tops of the letters stay in the drawing
          const f=Math.min(fs,room/(n*0.54)),px=Math.max(x,f*0.8).toFixed(1);return m.replace(/^<text /,f<fs?'<text style="font-size:'+f.toFixed(1)+'px" ':"<text ").replace(/(\sx="|^<text x=")[-\d.]+/,"$1"+px).replace(/rotate\(-90 [-\d.]+/,"rotate(-90 "+px)}
        const words=h.split(" "),lines=["",""];
        words.forEach(w=>{const j=lines[1]||(len(lines[0])&&len(lines[0]+" "+w)>Math.ceil(n/2)+1)?1:0;lines[j]+=(lines[j]?" ":"")+w});
        const L=fs>12?lines.filter(Boolean):[h],f=Math.min(fs,room/(Math.max(...L.map(len))*0.54));
        return L.map((q,i)=>{const px=Math.max(L.length>1?0:x,f*0.8+i*f*1.02);
          return'<text x="'+px.toFixed(1)+'" y="'+y+'" text-anchor="middle" class="vt" style="font-size:'+f.toFixed(1)+'px" transform="rotate(-90 '+px.toFixed(1)+" "+y+')">'+q+"</text>"}).join("");
      }
      if(!/text-anchor="middle"/.test(at))return m;
      const w=len(h)*cw*(/\bvl\b/.test(at)?1.1:1),half=w/2,nx=Math.max(X0+half+2,Math.min(W-half-2,x));let ny=y;
      if(/\bvl\b/.test(at)){
        for(let k=0;k<4&&put.some(q=>Math.abs(q.x-nx)<q.h+half+6&&Math.abs(q.y-ny)<fs);k++)ny+=fs+2;
        put.push({x:nx,y:ny,h:half});
      }else if(/^[-−]?[\d.]+$/.test(h)){
        if(shown.some(q=>Math.abs(q.y-y)<2&&Math.abs(q.x-nx)<q.h+half+4))return"";      // two numbers under the axis never touch
        shown.push({x:nx,y:y,h:half});if(fs>12&&y===VH-VP.b+16)ny+=5;                     // and stand clear of the axis
      }
      return"<text "+at.replace(/((?:^|\s)x=")[-\d.]+/,"$1"+nx.toFixed(1)).replace(/(\sy=")[-\d.]+/,"$1"+ny.toFixed(1))+">"+h+"</text>";
    });
  }).join("");
}

const VIZ={};

VIZ["exp-likelihood"]={
 title:"Likelihood of an exponential sample",
 init:c=>({n:c.n||2,S:c.sumx||12,lam:0.1}),
 controls:st=>[
   {k:"n",label:"sample size n",min:1,max:20,step:1,val:st.n,fmt:v=>v},
   {k:"S",label:"Σxᵢ (total of the observations)",min:2,max:60,step:0.5,val:st.S,fmt:v=>v.toFixed(1)},
   {k:"lam",label:"candidate rate λ",min:0.02,max:1.5,step:0.005,val:st.lam,fmt:v=>v.toFixed(3)}],
 draw(st){
   const n=st.n,S=st.S,hat=n/S;
   const lmax=n*Math.log(hat)-n;
   const rel=l=>l<=0?0:Math.exp(n*Math.log(l)-l*S-lmax);
   const ll=l=>l<=0?NaN:n*Math.log(l)-l*S;
   const x1=Math.min(1.5,Math.max(hat*3.2,0.12));
   const p=plot(rel,0.001,x1,{ymin:0,ymax:1.24});
   const tk=ticks(0,x1,5);
   const cur=cl(st.lam,0.001,x1);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Normalised likelihood against the rate parameter">'+
     axes(p,"candidate rate λ","likelihood ÷ its peak",tk)+
     '<path d="'+p.d+'" class="vcurve"/>'+
     vline(p,hat,"vmark","λ̂ = "+hat.toFixed(3))+
     '<circle cx="'+p.X(cur).toFixed(1)+'" cy="'+p.Y(rel(cur)).toFixed(1)+'" r="4.5" class="vdot"/>'+
     '<line x1="'+p.X(cur).toFixed(1)+'" y1="'+p.Y(rel(cur)).toFixed(1)+'" x2="'+p.X(cur).toFixed(1)+'" y2="'+(VH-VP.b)+'" class="vdrop"/>'+
     '</svg>';
   return {svg:svg,
     read:[["λ̂ = n/Σxᵢ",hat.toFixed(4)],
           ["your λ",cur.toFixed(3)],
           ["likelihood vs peak",(100*rel(cur)).toFixed(1)+"%"],
           ["ℓ(λ) = n·log λ − λΣx",ll(cur).toFixed(3)],
           ["ℓ at the peak",lmax.toFixed(3)]],
     note:cur>hat*1.02?"You are to the right of the peak: this λ says failures should have come sooner than they did."
         :cur<hat*0.98?"You are to the left of the peak: this λ says the bulbs should have lasted longer than they did."
         :"You are at the maximum. No other rate makes this sample more plausible."}
 }};

VIZ["mle-sampling"]={
 title:"Exact sampling distribution of λ̂ = n/ΣX",
 init:c=>({n:c.n||3,lam:c.lam||0.5}),
 controls:st=>[
   {k:"n",label:"sample size n",min:2,max:60,step:1,val:st.n,fmt:v=>v},
   {k:"lam",label:"true rate λ",min:0.2,max:2,step:0.05,val:st.lam,fmt:v=>v.toFixed(2)}],
 draw(st){
   const n=st.n,lam=st.lam;
   // ΣX ~ Gamma(n, rate λ); λ̂ = n/ΣX has density λⁿnⁿ t^(−n−1) e^(−λn/t) / Γ(n)
   const dens=t=>{if(t<=0)return 0;
     const lf=n*Math.log(lam)+n*Math.log(n)-(n+1)*Math.log(t)-lam*n/t-lgamma(n);
     return Math.exp(lf)};
   const mean=n>=2?n*lam/(n-1):NaN;
   const sd=n>=3?n*lam/((n-1)*Math.sqrt(n-2)):NaN;
   const x1=Math.max(lam*3.2,(isFinite(mean)?mean:lam)*2.2);
   const p=plot(dens,0.0001,x1,{ymin:0,pad:1.22});
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Density of the maximum likelihood estimator">'+
     axes(p,"value of λ̂","density",ticks(0,x1,5))+
     '<path d="'+p.d+'" class="vcurve"/>'+
     vline(p,lam,"vmark2","true λ")+
     (isFinite(mean)?vline(p,mean,"vmark3","E[λ̂]",22):"")+
     '</svg>';
   const bias=isFinite(mean)?mean-lam:NaN;
   const crsd=lam/Math.sqrt(n);          // √CRLB for an unbiased estimator of λ: CRLB = λ²/n
   const ratio=isFinite(sd)?sd/crsd:NaN;
   return {svg:svg,
     read:[["true λ",lam.toFixed(2)],
           ["E[λ̂] = nλ/(n−1)",isFinite(mean)?mean.toFixed(4):"—"],
           ["bias",isFinite(bias)?"+"+bias.toFixed(4):"—"],
           ["bias as % of λ",isFinite(bias)?(100*bias/lam).toFixed(1)+"%":"—"],
           ["SD of λ̂",isFinite(sd)?sd.toFixed(4):"undefined for n<3"],
           ["√CRLB = λ/√n",crsd.toFixed(4)],
           ["SD ÷ √CRLB",isFinite(ratio)?ratio.toFixed(3):"—"]],
     note:n<=3?"At this sample size the estimator expects to return far more than the truth, and the distribution has a long right tail. Nothing is broken — this is what 'biased' looks like."
         :n<12?"The two lines are closing but still apart, and the shape is clearly skewed. The normal approximation would mislead you here. SD is "+(isFinite(ratio)?ratio.toFixed(2)+"×":"—")+" the Cramér–Rao floor."
         :"Bias under "+(100*bias/lam).toFixed(1)+"% and the shape is nearly symmetric. SD is now "+(isFinite(ratio)?ratio.toFixed(2)+"×":"—")+" the floor and still above it — the MLE approaches the bound without reaching it."}
 }};

VIZ["unif-likelihood"]={
 title:"Likelihood for U(0, θ) — the boundary case",
 init:c=>({n:c.n||5,m:c.xmax||4.2,th:6.0}),
 controls:st=>[
   {k:"n",label:"sample size n",min:1,max:20,step:1,val:st.n,fmt:v=>v},
   {k:"m",label:"largest observation x₍ₙ₎",min:1,max:8,step:0.1,val:st.m,fmt:v=>v.toFixed(1)},
   {k:"th",label:"candidate θ",min:0.5,max:12,step:0.05,val:st.th,fmt:v=>v.toFixed(2)}],
 draw(st){
   const n=st.n,m=st.m;
   const rel=t=>t<m?0:Math.pow(m/t,n);          // normalised so the peak is 1
   const x1=Math.max(12,m*2.2);
   const p=plot(rel,0.01,x1,{ymin:0,ymax:1.24});
   const cur=cl(st.th,0.01,x1);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Likelihood for the uniform model, a cliff then a decreasing curve">'+
     axes(p,"candidate θ","likelihood ÷ its peak",ticks(0,x1,6))+
     '<path d="'+p.d+'" class="vcurve"/>'+
     vline(p,m,"vmark","θ̂ = x₍ₙ₎ = "+m.toFixed(1))+
     '<circle cx="'+p.X(cur).toFixed(1)+'" cy="'+p.Y(rel(cur)).toFixed(1)+'" r="4.5" class="vdot"/>'+
     '<line x1="'+p.X(cur).toFixed(1)+'" y1="'+p.Y(rel(cur)).toFixed(1)+'" x2="'+p.X(cur).toFixed(1)+'" y2="'+(VH-VP.b)+'" class="vdrop"/>'+
     '</svg>';
   const slope=cur<m?0:-n*Math.pow(m,n)/Math.pow(cur,n+1);
   return {svg:svg,
     read:[["θ̂ = x₍ₙ₎",m.toFixed(2)],
           ["your θ",cur.toFixed(2)],
           ["likelihood vs peak",(100*rel(cur)).toFixed(1)+"%"],
           ["dL/dθ here",cur<m?"0 (L is flat at zero)":slope.toFixed(4)],
           ["E[θ̂] = nθ/(n+1)",(n/(n+1)).toFixed(3)+" × θ"]],
     note:cur<m?"Exactly zero. A θ below your largest observation would have made that observation impossible, so the data rule it out outright."
         :Math.abs(cur-m)<0.06?"You are on the cliff edge. This is the maximum, and the derivative here does not exist — which is why calculus cannot find it."
         :"Still decreasing. The derivative is negative everywhere to the right of the cliff, so setting it to zero can never locate this maximum."}
 }};

/* Two simple hypotheses about a normal mean, with the critical value, α and β drawn.
   The whole Neyman–Pearson trade-off in one picture. */
function nphi(z){ // standard normal cdf, Zelen & Severo 26.2.17 — error < 7.5e-8
  const s=z<0?-1:1,x=Math.abs(z)/Math.SQRT2;
  const t=1/(1+0.3275911*x);
  const y=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-0.284496736)*t+0.254829592)*t*Math.exp(-x*x);
  return 0.5*(1+s*y);
}
function nqnt(p){ // inverse cdf by bisection — exact enough for a drawing, and dependency-free
  let lo=-9,hi=9;
  for(let i=0;i<80;i++){const m=(lo+hi)/2;if(nphi(m)<p)lo=m;else hi=m}
  return (lo+hi)/2;
}
VIZ["np-power"]={
 title:"Two hypotheses, one cut-off: α against power",
 init:c=>({n:c.n||16,d:c.d||1.0,alpha:c.alpha||0.05,sd:c.sd||4}),
 controls:st=>[
   {k:"n",label:"sample size n",min:4,max:120,step:1,val:st.n,fmt:v=>v},
   {k:"d",label:"true gap μ₁ − μ₀",min:0,max:6,step:0.1,val:st.d,fmt:v=>v.toFixed(1)},
   {k:"alpha",label:"size α",min:0.01,max:0.2,step:0.005,val:st.alpha,fmt:v=>v.toFixed(3)}],
 draw(st){
   const se=st.sd/Math.sqrt(st.n);            // standard error of the sample mean
   const c=nqnt(1-st.alpha)*se;               // reject when x̄ − μ₀ > c
   const pow=1-nphi((c-st.d)/se);             // power at the stated gap
   const beta=1-pow;
   const f0=x=>Math.exp(-0.5*(x/se)*(x/se))/(se*Math.sqrt(2*Math.PI));
   const f1=x=>Math.exp(-0.5*((x-st.d)/se)*((x-st.d)/se))/(se*Math.sqrt(2*Math.PI));
   const lo=Math.min(-4*se,st.d-4*se),hi=Math.max(4*se,st.d+4*se);
   const p0=plot(f0,lo,hi,{ymin:0,pad:1.18});
   const p1=plot(f1,lo,hi,{ymin:0,ymax:p0.ymax});
   const area=(f,a,b)=>{ // filled region under a curve, as a closed path
     const N=90,pts=[];
     for(let i=0;i<=N;i++){const x=a+(b-a)*i/N;pts.push(p0.X(x).toFixed(1)+" "+p0.Y(f(x)).toFixed(1))}
     return "M"+p0.X(a).toFixed(1)+" "+p0.Y(0).toFixed(1)+" L"+pts.join(" L")+
            " L"+p0.X(b).toFixed(1)+" "+p0.Y(0).toFixed(1)+" Z";
   };
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Null and alternative distributions of the sample mean with the rejection region shaded">'+
     axes(p0,"x̄ − μ₀","density",ticks(lo,hi,5))+
     '<path d="'+area(f0,c,hi)+'" class="aErr"/>'+
     '<path d="'+area(f1,lo,c)+'" class="bErr"/>'+
     '<path d="'+p0.d+'" class="vcurve"/>'+
     '<path d="'+p1.d+'" class="vcurve alt"/>'+
     vline(p0,c,"vmark","c")+
     '</svg>';
   return {svg:svg,
     read:[["cut-off c",c.toFixed(3)],
           ["α — reject a true H₀",st.alpha.toFixed(3)],
           ["β — miss a true H₁",beta.toFixed(3)],
           ["power 1 − β",pow.toFixed(3)],
           ["standard error σ/√n",se.toFixed(3)]],
     note:st.d===0?"With no gap at all the two curves coincide, power equals α, and the test cannot tell the hypotheses apart. That is the floor: a test is never worse than its own size."
       :pow<0.5?"Power under 50%: this test is more likely to miss the effect than to find it. Raise n, or accept a larger α — the red and amber areas trade against each other and cannot both shrink at fixed n."
       :pow<0.8?"Power climbing but under the 80% convention. Notice α is unchanged — only n and the gap move power."
       :"Power above 80%. The curves have separated far enough that one cut-off serves both errors well."}
 }};

/* ---- further helpers: the chi-square family, and log binomial coefficients ---- */
function gammap(s,x){ // regularised lower incomplete gamma P(s,x); series below s+1, continued fraction above
  if(x<=0)return 0;
  if(x<s+1){                                   // Abramowitz & Stegun 6.5.29 series
    let sum=1/s,term=sum;
    for(let k=1;k<300;k++){term*=x/(s+k);sum+=term;if(term<sum*1e-15)break}
    return sum*Math.exp(-x+s*Math.log(x)-lgamma(s));
  }
  let b=x+1-s,c=1e300,d=1/b,h=d;               // Lentz's continued fraction for Q(s,x)
  for(let i=1;i<300;i++){
    const an=-i*(i-s);b+=2;
    d=an*d+b;if(Math.abs(d)<1e-300)d=1e-300;
    c=b+an/c;if(Math.abs(c)<1e-300)c=1e-300;
    d=1/d;const del=d*c;h*=del;
    if(Math.abs(del-1)<1e-15)break;
  }
  return 1-Math.exp(-x+s*Math.log(x)-lgamma(s))*h;
}
function chi2cdf(x,k){return x<=0?0:gammap(k/2,x/2)}
function chi2pdf(x,k){return x<=0?0:Math.exp((k/2-1)*Math.log(x)-x/2-lgamma(k/2)-(k/2)*Math.LN2)}
function chi2qnt(p,k){ // bisection; the range is generous enough for the df this app uses
  let lo=0,hi=Math.max(40,4*k+40);
  for(let i=0;i<120;i++){const m=(lo+hi)/2;if(chi2cdf(m,k)<p)lo=m;else hi=m}
  return (lo+hi)/2;
}
function lchoose(n,k){return lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)}
function binpmf(k,n,p){
  if(p<=0)return k===0?1:0;
  if(p>=1)return k===n?1:0;
  return Math.exp(lchoose(n,k)+k*Math.log(p)+(n-k)*Math.log(1-p));
}

/* A conjugate pair, drawn: a Beta prior meets a binomial sample and the posterior
   sits between the prior mean and the MLE. The whole of 4.7 in one picture. */
VIZ["beta-posterior"]={
 title:"Beta prior × binomial likelihood = Beta posterior",
 init:c=>({a:c.a||2,b:c.b||2,n:c.n||10,x:c.x===undefined?7:c.x}),
 controls:st=>[
   {k:"a",label:"prior α (prior successes + 1)",min:0.5,max:20,step:0.5,val:st.a,fmt:v=>v.toFixed(1)},
   {k:"b",label:"prior β (prior failures + 1)",min:0.5,max:20,step:0.5,val:st.b,fmt:v=>v.toFixed(1)},
   {k:"n",label:"sample size n",min:1,max:60,step:1,val:st.n,fmt:v=>v},
   {k:"x",label:"successes observed x",min:0,max:60,step:1,val:st.x,fmt:v=>v}],
 draw(st){
   const n=st.n,x=Math.min(st.x,n),a=st.a,b=st.b;
   const A=a+x,B=b+n-x;                        // the conjugate update, in one line
   const bden=(p,u,v)=>p<=0||p>=1?0:Math.exp((u-1)*Math.log(p)+(v-1)*Math.log(1-p)+lgamma(u+v)-lgamma(u)-lgamma(v));
   const prior=p=>bden(p,a,b), post=p=>bden(p,A,B);
   const mle=n?x/n:0.5, pm=a/(a+b), postm=A/(A+B);
   // the likelihood, rescaled to the plot so its shape can be compared with the two densities
   const lik=p=>binpmf(x,n,p);
   let lmax=0;for(let i=1;i<200;i++){const v=lik(i/200);if(v>lmax)lmax=v}
   const pp=plot(post,0,1,{ymin:0,pad:1.12});
   const pr=plot(prior,0,1,{ymin:0,ymax:pp.ymax});
   const pl=plot(p=>lmax?lik(p)/lmax*pp.ymax*0.92:0,0,1,{ymin:0,ymax:pp.ymax});
   const w=(a+b)/(a+b+n);                      // weight the posterior mean puts on the prior mean
   // the three means often sit close together: a label that would overlap its left neighbour drops a row
   // (widths are sized for the phone font, 23 units, the larger of the two)
   const ends=[],marks=[[pm,"vmark alt","prior mean"],[mle,"vmark aux","MLE"],[postm,"vmark","posterior mean"]].sort((u,v)=>u[0]-v[0])
     .map(([x,c,l])=>{const px=pp.X(x),hw=l.length*6.5;let r=0;while(ends[r]!==undefined&&ends[r]>px-hw)r++;ends[r]=px+hw;return vline(pp,x,c,l,r*26)}).join("");
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Beta prior, rescaled binomial likelihood and Beta posterior densities on the unit interval">'+
     axes(pp,"θ","density",ticks(0,1,5))+
     '<path d="'+pr.d+'" class="vcurve alt"/>'+
     '<path d="'+pl.d+'" class="vcurve aux"/>'+
     '<path d="'+pp.d+'" class="vcurve"/>'+
     marks+
     '</svg>';
   return {svg:svg,
     read:[["posterior","Beta("+A.toFixed(1)+", "+B.toFixed(1)+")"],
           ["prior mean a/(a+b)",pm.toFixed(4)],
           ["MLE x/n",mle.toFixed(4)],
           ["posterior mean A/(A+B)",postm.toFixed(4)],
           ["weight on the prior mean",w.toFixed(4)],
           ["posterior mode (A,B>1)",(A>1&&B>1)?((A-1)/(A+B-2)).toFixed(4):"—"]],
     note:Math.abs(a-1)<1e-9&&Math.abs(b-1)<1e-9
       ?"With α = β = 1 the prior is uniform and contributes nothing but a count of one success and one failure: the posterior mode equals the MLE exactly, which is the sense in which a flat prior recovers maximum likelihood."
       :w>0.5?"The prior still outweighs the data: a + b exceeds n, so the posterior mean sits nearer the prior mean than the MLE. Raise n and watch the weight fall."
       :w<0.1?"The data have taken over. The posterior mean is within a whisker of the MLE, which is what consistency of the Bayes estimator means in practice — the prior washes out."
       :"The posterior mean is a weighted average of the prior mean and the MLE, with weight (a+b)/(a+b+n) on the prior. Every conjugate pair in the syllabus has a formula of exactly this shape."}
 }};

/* The chi-square tail: one density, one critical value, one observed statistic.
   Serves the likelihood ratio test, goodness of fit and contingency tables alike. */
VIZ["chisq-tail"]={
 title:"Chi-square: degrees of freedom, critical value and p-value",
 init:c=>({k:c.k||3,alpha:c.alpha||0.05,obs:c.obs===undefined?7.8:c.obs}),
 controls:st=>[
   {k:"k",label:"degrees of freedom",min:1,max:30,step:1,val:st.k,fmt:v=>v},
   {k:"alpha",label:"size α",min:0.005,max:0.2,step:0.005,val:st.alpha,fmt:v=>v.toFixed(3)},
   {k:"obs",label:"observed statistic",min:0,max:60,step:0.1,val:st.obs,fmt:v=>v.toFixed(1)}],
 draw(st){
   const k=st.k,crit=chi2qnt(1-st.alpha,k),pval=1-chi2cdf(st.obs,k);
   const hi=Math.max(crit*1.6,st.obs*1.25,chi2qnt(0.999,k));
   const f=x=>chi2pdf(x,k);
   const p=plot(f,0,hi,{ymin:0,pad:1.15});
   const area=(a,b)=>{const N=110,pts=[];
     for(let i=0;i<=N;i++){const x=a+(b-a)*i/N;pts.push(p.X(x).toFixed(1)+" "+p.Y(f(x)).toFixed(1))}
     return "M"+p.X(a).toFixed(1)+" "+p.Y(0).toFixed(1)+" L"+pts.join(" L")+" L"+p.X(b).toFixed(1)+" "+p.Y(0).toFixed(1)+" Z"};
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Chi-square density with the rejection region and the observed statistic marked">'+
     axes(p,"statistic","density",ticks(0,hi,5))+
     '<path d="'+area(crit,hi)+'" class="aErr"/>'+
     '<path d="'+p.d+'" class="vcurve"/>'+
     vline(p,crit,"vmark","χ²"+String.fromCharCode(0x2090)+" crit")+
     vline(p,st.obs,"vmark aux","observed",22)+
     '</svg>';
   return {svg:svg,
     read:[["degrees of freedom",k],
           ["critical value at α",crit.toFixed(3)],
           ["observed statistic",st.obs.toFixed(3)],
           ["p-value",pval<1e-4?"< 0.0001":pval.toFixed(4)],
           ["mean of the null distribution",k],
           ["standard deviation √(2k)",Math.sqrt(2*k).toFixed(3)],
           ["decision at α",st.obs>crit?"reject H₀":"do not reject H₀"]],
     note:st.obs>crit
       ?"The observed value is in the shaded tail, so H₀ is rejected at this α. Raise the degrees of freedom and the critical value rises with them — the same statistic can be significant on few df and unremarkable on many."
       :st.obs<k*0.3
       ?"Far into the left of the distribution: the fit is closer than chance would normally produce. A chi-square that is suspiciously small is worth a second look at the model, not a celebration — it can mean the expected frequencies were fitted to the data."
       :"The observed value lies outside the rejection region. Note that the null distribution has mean k and standard deviation √(2k), so a statistic near its degrees of freedom is exactly what H₀ predicts."}
 }};

/* Risk as a function of the parameter, for three estimators of a normal mean.
   Admissibility and the minimax criterion both become visible in one frame. */
VIZ["risk-curves"]={
 title:"Risk functions: what admissible and minimax actually look like",
 init:c=>({n:c.n||9,sd:c.sd||3,m:c.m===undefined?0:c.m,w:c.w===undefined?0.5:c.w}),
 controls:st=>[
   {k:"n",label:"sample size n",min:1,max:60,step:1,val:st.n,fmt:v=>v},
   {k:"m",label:"the constant guess, and the shrinkage target",min:-4,max:4,step:0.1,val:st.m,fmt:v=>v.toFixed(1)},
   {k:"w",label:"shrinkage weight on the sample mean",min:0,max:1,step:0.02,val:st.w,fmt:v=>v.toFixed(2)}],
 draw(st){
   const v=st.sd*st.sd/st.n;                   // variance of the sample mean
   // squared-error risk = variance + bias²
   const rMean=()=>v;                                           // x̄: unbiased, constant risk
   const rConst=th=>(th-st.m)*(th-st.m);                        // ignore the data entirely
   const rShrink=th=>st.w*st.w*v+(1-st.w)*(1-st.w)*(th-st.m)*(th-st.m);
   const lo=st.m-4*Math.sqrt(v)-1,hi=st.m+4*Math.sqrt(v)+1;
   let ymax=v*1.1;for(let i=0;i<=120;i++){const th=lo+(hi-lo)*i/120;ymax=Math.max(ymax,rShrink(th))}
   ymax=Math.min(ymax,v*4);
   const pM=plot(rMean,lo,hi,{ymin:0,ymax:ymax});
   const pC=plot(rConst,lo,hi,{ymin:0,ymax:ymax});
   const pS=plot(rShrink,lo,hi,{ymin:0,ymax:ymax});
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Risk functions of the sample mean, a constant estimator and a shrinkage estimator against the parameter">'+
     axes(pM,"θ","risk  E(θ̂ − θ)²",ticks(lo,hi,5))+
     '<path d="'+pC.d+'" class="vcurve alt"/>'+
     '<path d="'+pS.d+'" class="vcurve aux"/>'+
     '<path d="'+pM.d+'" class="vcurve"/>'+
     vline(pM,st.m,"vmark alt","target m")+
     '</svg>';
   const sup=Math.max(rShrink(lo),rShrink(hi));
   return {svg:svg,
     read:[["risk of x̄, at every θ",v.toFixed(4)],
           ["risk of the constant m, at θ = m","0.0000"],
           ["risk of the shrinkage rule at θ = m",(st.w*st.w*v).toFixed(4)],
           ["its risk at the edge of the frame",sup.toFixed(4)],
           ["worst-case risk of x̄ (minimax value)",v.toFixed(4)]],
     note:st.w>=0.999
       ?"At weight 1 the shrinkage rule IS the sample mean: flat risk, equal to σ²/n everywhere. That flat line is what makes x̄ minimax — no other rule has a smaller worst case over the whole line."
       :st.w<=0.001
       ?"At weight 0 the rule ignores the data and always answers m. Its risk is zero when θ happens to equal m and unbounded as θ moves away. Unbeatable at one point, catastrophic elsewhere — which is why no estimator dominates another everywhere."
       :"The shrinkage rule beats x̄ near the target and loses to it far away, so neither dominates: both are admissible. But its worst case over the whole line is larger, so x̄ is the minimax choice. Admissible and minimax are different questions, and this picture is the difference."}
 }};

/* The SPRT's two boundaries, with the log-likelihood-ratio path that a given
   observed success rate would trace. Shows why the stopping time is random. */
VIZ["sprt"]={
 title:"The SPRT: two boundaries and a random walk between them",
 init:c=>({p0:c.p0||0.3,p1:c.p1||0.6,alpha:c.alpha||0.05,beta:c.beta||0.1,phat:c.phat===undefined?0.45:c.phat}),
 controls:st=>[
   {k:"p0",label:"p₀ under H₀",min:0.05,max:0.9,step:0.01,val:st.p0,fmt:v=>v.toFixed(2)},
   {k:"p1",label:"p₁ under H₁",min:0.1,max:0.95,step:0.01,val:st.p1,fmt:v=>v.toFixed(2)},
   {k:"alpha",label:"α",min:0.01,max:0.2,step:0.005,val:st.alpha,fmt:v=>v.toFixed(3)},
   {k:"beta",label:"β",min:0.01,max:0.3,step:0.005,val:st.beta,fmt:v=>v.toFixed(3)},
   {k:"phat",label:"observed success rate in the data",min:0,max:1,step:0.01,val:st.phat,fmt:v=>v.toFixed(2)}],
 draw(st){
   const p0=st.p0,p1=Math.max(st.p1,st.p0+0.01),al=st.alpha,be=st.beta;
   const A=Math.log((1-be)/al), B=Math.log(be/(1-al));          // accept H₁ above A, accept H₀ below B
   // each observation adds log(p1/p0) for a success and log((1-p1)/(1-p0)) for a failure
   const gs=Math.log(p1/p0), gf=Math.log((1-p1)/(1-p0));
   const drift=st.phat*gs+(1-st.phat)*gf;                       // expected step at the observed rate
   const nmax=Math.max(10,Math.ceil(Math.max(Math.abs(A),Math.abs(B))/Math.max(1e-6,Math.abs(drift)))*1.6);
   const path=n=>n*drift;
   const p=plot(path,0,nmax,{ymin:Math.min(B,0)*1.35-0.2,ymax:Math.max(A,0)*1.35+0.2});
   const hline=(y,cls,lab)=>{const py=p.Y(y);
     return '<line x1="'+VP.l+'" y1="'+py.toFixed(1)+'" x2="'+(VW-VP.r)+'" y2="'+py.toFixed(1)+'" class="'+cls+'"/>'+
            '<text x="'+(VW-VP.r-4)+'" y="'+(py-4).toFixed(1)+'" text-anchor="end" class="vt vl">'+svgText(lab)+'</text>'};
   const hit=Math.abs(drift)<1e-9?null:(drift>0?A/drift:B/drift);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Cumulative log likelihood ratio against sample size, with the SPRT acceptance and rejection boundaries">'+
     axes(p,"observations n","cumulative log likelihood ratio",ticks(0,nmax,5))+
     hline(A,"vhline","accept H₁  (A)")+
     hline(B,"vhline alt","accept H₀  (B)")+
     '<path d="'+p.d+'" class="vcurve"/>'+
     (hit!==null&&hit>0&&hit<nmax?vline(p,hit,"vmark","stop"):"")+
     '</svg>';
   return {svg:svg,
     read:[["upper boundary A = log((1−β)/α)",A.toFixed(4)],
           ["lower boundary B = log(β/(1−α))",B.toFixed(4)],
           ["step on a success",gs.toFixed(4)],
           ["step on a failure",gf.toFixed(4)],
           ["expected step at the observed rate",drift.toFixed(4)],
           ["n at which the path would stop",hit===null||hit<=0?"never":Math.ceil(hit)],
           ["decision it would reach",Math.abs(drift)<1e-9?"neither":(drift>0?"H₁":"H₀")]],
     note:Math.abs(drift)<0.004
       ?"The expected step is almost zero, so the path drifts nowhere and the test can run a very long time. This is the SPRT's real weakness: the sample size is random and, at a rate between p₀ and p₁, its expectation can be large."
       :drift>0
       ?"The path rises towards A, so this success rate accumulates evidence for H₁ and the test stops as soon as the boundary is crossed — typically on a smaller sample than a fixed-n test of the same α and β, which is the whole point of sequential testing."
       :"The path falls towards B, accumulating evidence for H₀. Note that both boundaries depend only on α and β, not on the data: Wald's approximation is what makes the SPRT usable with no distribution theory at the boundary."}
 }};

/* Nominal against actual coverage for a binomial proportion. The honest picture of
   what a stated confidence level does and does not guarantee. */
VIZ["ci-coverage"]={
 title:"Stated confidence against actual coverage",
 init:c=>({n:c.n||30,conf:c.conf||0.95,p:c.p===undefined?0.2:c.p}),
 controls:st=>[
   {k:"n",label:"sample size n",min:5,max:120,step:1,val:st.n,fmt:v=>v},
   {k:"conf",label:"stated confidence level",min:0.8,max:0.995,step:0.005,val:st.conf,fmt:v=>(v*100).toFixed(1)+"%"},
   {k:"p",label:"the true p to read off",min:0.01,max:0.99,step:0.01,val:st.p,fmt:v=>v.toFixed(2)}],
 draw(st){
   const n=st.n,z=nqnt(1-(1-st.conf)/2);
   // exact coverage of the Wald interval: sum the binomial probabilities of every x whose interval covers p
   const cover=p=>{let s=0;
     for(let x=0;x<=n;x++){const ph=x/n,se=Math.sqrt(ph*(1-ph)/n);
       if(p>=ph-z*se&&p<=ph+z*se)s+=binpmf(x,n,p)}
     return s};
   const p=plot(cover,0.01,0.99,{ymin:0,ymax:1.04});
   const at=cover(st.p);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Actual coverage probability of the Wald interval for a binomial proportion against the true proportion, with the stated level marked">'+
     axes(p,"true p","actual coverage",ticks(0,1,5))+
     '<line x1="'+VP.l+'" y1="'+p.Y(st.conf).toFixed(1)+'" x2="'+(VW-VP.r)+'" y2="'+p.Y(st.conf).toFixed(1)+'" class="vhline alt"/>'+
     '<path d="'+p.d+'" class="vcurve"/>'+
     vline(p,st.p,"vmark aux","p")+
     '</svg>';
   let worst=1;for(let i=1;i<99;i++){const c=cover(i/100);if(c<worst)worst=c}
   return {svg:svg,
     read:[["stated level",(st.conf*100).toFixed(1)+"%"],
           ["z for that level",z.toFixed(4)],
           ["actual coverage at this p",(at*100).toFixed(1)+"%"],
           ["worst coverage over p",(worst*100).toFixed(1)+"%"],
           ["shortfall at this p",((st.conf-at)*100).toFixed(1)+" points"]],
     note:at<st.conf-0.02
       ?"Actual coverage is materially below the stated level at this p. A confidence level is a property of the PROCEDURE under repeated sampling, and for a discrete distribution it is only approximate — here the approximation is failing."
       :worst<st.conf-0.05
       ?"Coverage is close to the stated level at the p you have selected, but drag p towards 0 or 1 and it collapses. The guarantee is not uniform in p, which is why the Wald interval is not recommended near the boundaries."
       :"Coverage tracks the stated level reasonably across p at this sample size. The sawtooth is inherent: a discrete statistic cannot deliver an exactly 95% interval for every p, so the level is attained only approximately."}
 }};

/* The ACF and PACF of an AR(1) or AR(2), drawn from the recursions rather than simulated.
   Serves the whole time-series module: geometric decay, the sign alternation a negative
   coefficient produces, the PACF cut-off that identifies the order, and the boundary of the
   stationarity triangle, where the ACF ceases to exist at all. */
VIZ["ar-acf"]={
 title:"The ACF of an AR process: decay, alternation and the stationarity boundary",
 init:c=>({p1:c.p1===undefined?0.8:c.p1,p2:c.p2===undefined?0:c.p2,K:c.K||14}),
 controls:st=>[
   {k:"p1",label:"φ₁",min:-1.9,max:1.9,step:0.05,val:st.p1,fmt:v=>v.toFixed(2)},
   {k:"p2",label:"φ₂  (set to 0 for an AR(1))",min:-0.95,max:0.95,step:0.05,val:st.p2,fmt:v=>v.toFixed(2)}],
 draw(st){
   const p1=st.p1,p2=st.p2,K=st.K;
   // the three AR(2) stationarity conditions; an AR(1) is the p2 = 0 slice of the same triangle
   const c1=p1+p2<1, c2=p2-p1<1, c3=Math.abs(p2)<1, stat=c1&&c2&&c3;
   const sum=p1+p2;
   const W=VW-VP.l-VP.r, H=VH-VP.t-VP.b;
   const x0=0,x1=K,ymin=-1.08,ymax=1.08;
   const X=x=>VP.l+W*(x-x0)/(x1-x0), Y=y=>VP.t+H*(1-(y-ymin)/(ymax-ymin));
   const p={X:X,Y:Y,ymin:ymin,ymax:ymax,x0:x0,x1:x1,d:""};
   const zero='<line x1="'+VP.l+'" y1="'+Y(0).toFixed(1)+'" x2="'+(VW-VP.r)+'" y2="'+Y(0).toFixed(1)+
              '" stroke="var(--line2)" stroke-width="1"/>';
   const frame=axes(p,"lag k","ρ(k)",ticks(0,K,7));
   if(!stat){
     // No ACF exists: say so on the chart rather than drawing a sequence that does not converge.
     const fail=!c1?"φ₁ + φ₂ = "+sum.toFixed(2)+(Math.abs(sum-1)<1e-9?" — a unit root":" ≥ 1")
                :!c2?"φ₂ − φ₁ = "+(p2-p1).toFixed(2)+" ≥ 1":"|φ₂| = "+Math.abs(p2).toFixed(2)+" ≥ 1";
     const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="No autocorrelation function: the process is not stationary">'+
       frame+zero+
       '<text x="'+(VP.l+W/2)+'" y="'+(VP.t+H/2-6)+'" text-anchor="middle" class="vt vl" style="font-size:13px">'+
         'not stationary — no ACF exists</text>'+
       '<text x="'+(VP.l+W/2)+'" y="'+(VP.t+H/2+12)+'" text-anchor="middle" class="vt">'+svgText(fail)+'</text>'+
       '</svg>';
     return {svg:svg,
       read:[["φ₁",p1.toFixed(2)],["φ₂",p2.toFixed(2)],["φ₁ + φ₂",sum.toFixed(2)],
             ["φ₁ + φ₂ < 1",c1?"yes":"NO"],["φ₂ − φ₁ < 1",c2?"yes":"NO"],["|φ₂| < 1",c3?"yes":"NO"],
             ["stationary",'no']],
       note:Math.abs(sum-1)<1e-9
         ?"The coefficients sum to exactly 1, so z = 1 is a root of the AR polynomial — a unit root. The variance grows without limit and there is no autocorrelation function to draw. Factor out (1 − B) and the DIFFERENCED series has an ACF; that is the whole content of the unit-roots topic."
         :"At least one stationarity condition fails, so no autocorrelation function exists. Note that it is not enough to keep |φ₁| below 1: the three conditions act together, and φ₁ may legitimately reach 2 provided φ₂ compensates."}
   }
   const r=[1,p1/(1-p2)];
   for(let k=2;k<=K;k++)r.push(p1*r[k-1]+p2*r[k-2]);
   // Durbin-Levinson: the last coefficient at each order IS the partial autocorrelation
   const pac=[];let prev=[];
   for(let k=1;k<=4;k++){
     let pkk;
     if(k===1)pkk=r[1];
     else{let num=r[k],den=1;
       for(let j=1;j<k;j++){num-=prev[j-1]*r[k-j];den-=prev[j-1]*r[j]}
       pkk=Math.abs(den)>1e-12?num/den:0}
     const cur=new Array(k).fill(0);cur[k-1]=pkk;
     for(let j=1;j<k;j++)cur[j-1]=prev[j-1]-pkk*prev[k-j-1];
     prev=cur;pac.push(pkk)}
   let stems="",dots="";
   for(let k=0;k<=K;k++){
     const x=X(k).toFixed(1);
     stems+="M"+x+" "+Y(0).toFixed(1)+"L"+x+" "+Y(r[k]).toFixed(1)+" ";
     dots+='<circle cx="'+x+'" cy="'+Y(r[k]).toFixed(1)+'" r="3" class="vdot"/>'}
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Autocorrelation function of an autoregressive process, drawn as stems at each lag">'+
     frame+zero+
     '<path d="'+stems.trim()+'" class="vcurve"/>'+dots+
     '</svg>';
   const alt=r[1]<0||(r[1]>0&&r[2]<0);
   const half=(()=>{for(let k=1;k<=K;k++)if(Math.abs(r[k])<0.05)return k;return null})();
   return {svg:svg,
     read:[["φ₁",p1.toFixed(2)],["φ₂",p2.toFixed(2)],
           ["ρ₁",r[1].toFixed(4)],["ρ₂",r[2].toFixed(4)],["ρ₃",r[3].toFixed(4)],
           ["PACF at lag 1",pac[0].toFixed(4)],
           ["PACF at lag 2",pac[1].toFixed(4)],
           ["PACF at lag 3",Math.abs(pac[2])<5e-5?"0.0000":pac[2].toFixed(4)],
           ["Var(yₜ)/σ²ε  (AR(1) only)",Math.abs(p2)<1e-9?(1/(1-p1*p1)).toFixed(4):"—"],
           ["first lag with |ρ| < 0.05",half===null?"beyond "+K:half]],
     note:Math.abs(p2)<1e-9&&p1<0
       ?"An AR(1) with a negative coefficient: the ACF alternates in sign while its magnitudes decay as |φ₁|ᵏ. The even lags are positive — ρ₂ = φ₁² — which is why a negative coefficient does not mean negative correlation at every lag. This is the pattern June 2026 Q18 turned on."
       :Math.abs(p2)<1e-9
       ?"An AR(1): one coefficient determines the whole ACF, ρₖ = φ₁ᵏ, decaying geometrically. Read the PACF below — it is non-zero at lag 1 and zero beyond, which is the signature that identifies the order as 1."
       :sum>0.93
       ?"Close to the stationarity boundary. The ACF decays so slowly that a sample of moderate length would be hard to distinguish from a unit-root series — which is exactly why the Dickey–Fuller test has little power against a φ near 1. Push the sum to 1 and the ACF disappears."
       :alt
       ?"A mixed-sign ACF. With φ₂ negative the recursion ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂ can drive the sequence below zero and back, so the ACF need not be monotone. The PACF still cuts off after lag 2, which is how the order is identified whatever the ACF looks like."
       :"An AR(2): the ACF follows the recursion ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂ from ρ₀ = 1 and ρ₁ = φ₁/(1 − φ₂). Note the PACF below — it returns φ₁ and φ₂ at lags 1 and 2 and is zero at lag 3, which is both the identification rule and a check on the Yule–Walker solution."}
 }};

VIZ["r-null"]={
 title:"The sampling distribution of r: U-shaped at n = 3, flat at n = 4, skewed when ρ is large",
 init:c=>({n:c.n||4,rho:c.rho===undefined?0:c.rho}),
 controls:st=>[
   {k:"n",label:"sample size n (pairs)",min:3,max:60,step:1,val:st.n,fmt:v=>v},
   {k:"rho",label:"true ρ  (0 = the null density, exact)",min:-0.95,max:0.95,step:0.05,val:st.rho,fmt:v=>v.toFixed(2)}],
 draw(st){
   const n=Math.round(st.n), rho=st.rho, e=(n-4)/2;
   // exact null density of r: c(n)(1-r^2)^((n-4)/2); (1+r)/2 ~ Beta((n-2)/2,(n-2)/2)
   const lc=lgamma((n-1)/2)-0.5*Math.log(Math.PI)-lgamma((n-2)/2), C=Math.exp(lc);
   const f0=r=>{const u=1-r*r; if(u<=0) return e<0?0:(e===0?C:0); return C*Math.exp(e*Math.log(u));};
   // 5% two-sided critical |r|, by bisecting the exact null cdf (Simpson, 2000 panels)
   // Integrate under r = sin(theta): f(r)dr = C cos^(n-3)(theta) dtheta, smooth for every n >= 3
   // (at n = 3 the exponent is 0, i.e. theta is uniform — which IS the arcsine law for r).
   const cdf=x=>{const a=-Math.PI/2,b=Math.asin(Math.max(-1,Math.min(1,x))); if(b<=a) return 0;
     const g=th=>C*Math.pow(Math.cos(th),n-3), m=2000,h=(b-a)/m; let s=g(a)+g(b);
     for(let i=1;i<m;i++) s+=g(a+i*h)*(i%2?4:2); return s*h/3;};
   let lo=0,hi=1-1e-9; for(let i=0;i<60;i++){const mid=(lo+hi)/2; if(cdf(mid)<0.975) lo=mid; else hi=mid;}
   const rc=(lo+hi)/2;
   const shape = n===3?"U-shaped (arcsine)" : n===4?"flat — Uniform(−1, 1)" : n===5?"semicircle" : "unimodal, bell-like";
   const L=0.995;
   const p0=plot(f0,-L,L,{ymin:0,pad:1.15});
   let parts='<path d="'+p0.d+'" class="vcurve"/>', read=[
     ["shape of the null density", shape],
     ["Var(r) when ρ = 0", "1/(n−1) = "+(1/(n-1)).toFixed(4)],
     ["5% two-sided critical |r|", rc.toFixed(4)]];
   let note="At ρ = 0 the density is exactly c(n)(1 − r²)^((n−4)/2), so the exponent (n−4)/2 decides the shape: negative at n = 3 gives the U-shaped arcsine, zero at n = 4 gives a flat Uniform(−1, 1), positive from n = 5 on gives a single peak at 0. Substituting u = (1 + r)/2 turns all three into one fact: u is Beta((n−2)/2, (n−2)/2).";
   if(n>=5 && Math.abs(rho)>1e-9){
     // Fisher's z is near-normal, so r = tanh(Z) with Z ~ N(atanh rho, 1/(n-3)):
     // a symmetric density in z, pushed into a skewed one in r because tanh compresses near +/-1
     const s=1/Math.sqrt(n-3), ze=0.5*Math.log((1+rho)/(1-rho));
     const fz=r=>{const u=1-r*r; if(u<=1e-12) return 0; const z=0.5*Math.log((1+r)/(1-r));
       return Math.exp(-(z-ze)*(z-ze)/(2*s*s))/(Math.sqrt(2*Math.PI)*s*u);};
     const pz=plot(fz,-L,L,{ymin:0,ymax:Math.max(p0.ymax,0)});
     parts+='<path d="'+pz.d+'" class="vcurve alt"/>'+vline(p0,rho,"vmark alt","ρ");
     read.push(["Fisher's z of ρ", ze.toFixed(4)+"  (sd "+s.toFixed(4)+")"]);
     note="The teal curve is the density of r when ρ = "+rho.toFixed(2)+", obtained from Fisher's z: z = ½ln((1+r)/(1−r)) is near-normal with mean ½ln((1+ρ)/(1−ρ)) and variance 1/(n−3), and r = tanh(z). The curve is skewed even though the density of z is symmetric, because tanh squeezes the upper tail against the hard boundary at 1 — which is why the skew grows as ρ approaches 1, and why z, not r, is the right scale for a confidence interval.";
   }
   parts+=vline(p0,rc,"vmark","+r crit")+vline(p0,-rc,"vmark","−r crit");
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Density of the sample correlation coefficient on minus one to one, with the five percent critical values marked">'+
     axes(p0,"r","density",ticks(-1,1,5))+parts+'</svg>';
   return {svg:svg, read:read, note:note};
 }};

VIZ["ord-beta"]={
 title:"Order statistics from U(0, 1): each one is a Beta, evenly spaced and unequally spread",
 init:c=>{const n=c.n||5; return {n:n, r:Math.min(c.r||Math.ceil(n/2),n)};},
 controls:st=>[
   {k:"n",label:"sample size n",min:2,max:30,step:1,val:st.n,fmt:v=>v},
   {k:"r",label:"which order statistic, r  (1 = smallest, n = largest)",
    min:1,max:st.n,step:1,val:Math.min(st.r,st.n),fmt:v=>v}],
 draw(st){
   const n=Math.round(st.n), r=Math.max(1,Math.min(Math.round(st.r),n));
   // X_(r) ~ Beta(r, n-r+1); mean r/(n+1), var r(n-r+1)/((n+1)^2 (n+2))
   const bd=(x,a,b)=>x<=0||x>=1?0:Math.exp((a-1)*Math.log(x)+(b-1)*Math.log(1-x)
                                            +lgamma(a+b)-lgamma(a)-lgamma(b));
   const A=r,B=n-r+1;
   const f=x=>bd(x,A,B), fmin=x=>bd(x,1,n), fmax=x=>bd(x,n,1);
   const mean=r/(n+1), vr=r*(n-r+1)/((n+1)*(n+1)*(n+2));
   const med=Math.ceil(n/2), vmed=med*(n-med+1)/((n+1)*(n+1)*(n+2));
   const vend=1*n/((n+1)*(n+1)*(n+2));
   const p=plot(f,0,1,{ymin:0,pad:1.12});
   let parts='<path d="'+p.d+'" class="vcurve"/>';
   if(r!==1) parts+='<path d="'+plot(fmin,0,1,{ymin:0,ymax:p.ymax}).d+'" class="vcurve aux"/>';
   if(r!==n) parts+='<path d="'+plot(fmax,0,1,{ymin:0,ymax:p.ymax}).d+'" class="vcurve alt"/>';
   parts+=vline(p,mean,"vmark","E = "+mean.toFixed(3));
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Density of the r-th order statistic from a uniform sample on the unit interval, with the smallest and largest shown faintly for contrast">'+
     axes(p,"x","density",ticks(0,1,5))+parts+'</svg>';
   return {svg:svg,
     read:[["distribution of X₍"+r+"₎","Beta("+A+", "+B+")"],
           ["mean  r/(n+1)",mean.toFixed(4)],
           ["variance",vr.toFixed(5)],
           ["spacing between consecutive means","1/(n+1) = "+(1/(n+1)).toFixed(4)]],
     note:"X₍ᵣ₎ ~ Beta(r, n − r + 1), so its mean is r/(n+1): the n order statistics sit at equally spaced points 1/(n+1) apart, whatever n is. The spread is NOT equal, and for the uniform it runs the way most people expect backwards — the variance "+
       vmed.toFixed(5)+" at the middle exceeds "+vend.toFixed(5)+" at either end, because the uniform has hard boundaries at 0 and 1 that pin the extremes down while the middle is free to move. For a normal population the ordering reverses, since its tails are unbounded. Move r from 1 to n and watch the peak sweep across while the shape turns from a decaying curve, through symmetric, to a rising one."};
 }};

VIZ["disc-pmf"]={
 title:"The four discrete families, and the variance-to-mean ratio that tells them apart",
 init:c=>({fam:c.fam===undefined?0:c.fam, sz:c.sz||12, p:c.p===undefined?0.3:c.p}),
 controls(st){
   const F=["Binomial","Poisson","Geometric","Negative binomial"], f=Math.round(st.fam);
   const szlab=["n, the number of trials","λ, the mean","(not used by the geometric)","r, the number of successes wanted"][f];
   const plab=f===1?"(not used by the Poisson)":"p, the success probability";
   return [
    {k:"fam",label:"family",min:0,max:3,step:1,val:f,fmt:v=>F[Math.round(v)]},
    {k:"sz",label:szlab,min:1,max:30,step:1,val:st.sz,fmt:v=>v},
    {k:"p",label:plab,min:0.05,max:0.95,step:0.05,val:st.p,fmt:v=>v.toFixed(2)}];
 },
 draw(st){
   const f=Math.round(st.fam), sz=Math.round(st.sz), p=st.p, q=1-p;
   const lf=n=>lgamma(n+1);                       // log factorial
   let pmf,mean,vari,name,support0;
   if(f===0){                                     // Binomial(n, p): k = 0..n
     name="Binomial("+sz+", "+p.toFixed(2)+")"; mean=sz*p; vari=sz*p*q; support0=0;
     pmf=k=>(k<0||k>sz)?0:Math.exp(lf(sz)-lf(k)-lf(sz-k)+k*Math.log(p)+(sz-k)*Math.log(q));
   }else if(f===1){                               // Poisson(lambda), lambda = sz
     name="Poisson("+sz+")"; mean=sz; vari=sz; support0=0;
     pmf=k=>k<0?0:Math.exp(-sz+k*Math.log(sz)-lf(k));
   }else if(f===2){                               // Geometric(p), counting TRIALS: k = 1,2,...
     name="Geometric("+p.toFixed(2)+"), counting trials"; mean=1/p; vari=q/(p*p); support0=1;
     pmf=k=>k<1?0:p*Math.exp((k-1)*Math.log(q));
   }else{                                         // NegBin(r, p), counting FAILURES: k = 0,1,...
     name="Negative binomial(r = "+sz+", "+p.toFixed(2)+"), counting failures";
     mean=sz*q/p; vari=sz*q/(p*p); support0=0;
     pmf=k=>k<0?0:Math.exp(lf(k+sz-1)-lf(k)-lf(sz-1)+sz*Math.log(p)+k*Math.log(q));
   }
   const K=Math.max(support0+4,Math.min(60,Math.ceil(mean+4*Math.sqrt(vari))+1));
   let ymax=0; const pts=[];
   for(let k=support0;k<=K;k++){const y=pmf(k); pts.push([k,y]); if(y>ymax)ymax=y;}
   if(!(ymax>0)) ymax=1;
   const p0=plot(()=>0,support0-0.5,K+0.5,{ymin:0,ymax:ymax*1.12});
   const X=x=>VP.l+(x-(support0-0.5))/((K+0.5)-(support0-0.5))*(VW-VP.l-VP.r);
   const Y=y=>VH-VP.b-(y/(ymax*1.12))*(VH-VP.t-VP.b);
   let stems="";
   for(const [k,y] of pts){
     stems+='<line x1="'+X(k).toFixed(1)+'" y1="'+Y(0).toFixed(1)+'" x2="'+X(k).toFixed(1)+
            '" y2="'+Y(y).toFixed(1)+'" stroke="var(--accent)" stroke-width="'+(K-support0>40?1.4:2.6)+'"/>';
     if(K-support0<=30) stems+='<circle cx="'+X(k).toFixed(1)+'" cy="'+Y(y).toFixed(1)+'" r="2.6" class="vdot"/>';
   }
   const ratio=vari/mean;
   // A geometric with p = 0.5 also has ratio 1, so only the Poisson may be called its signature.
   const verdict = Math.abs(ratio-1)<1e-9
                 ? (f===1 ? "exactly 1 — the Poisson signature"
                          : "exactly 1 here, which for the geometric happens only at p = 0.5")
                 : ratio<1 ? "below 1 — underdispersed" : "above 1 — overdispersed";
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Probability mass function of the selected discrete distribution, drawn as stems, with the mean marked">'+
     axes(p0,"k","P(X = k)",ticks(support0,K,Math.min(6,K-support0+1)))+stems+
     vline(p0,mean,"vmark","mean "+mean.toFixed(2))+'</svg>';
   return {svg:svg,
     read:[["distribution",name],
           ["mean",mean.toFixed(4)],
           ["variance",vari.toFixed(4)],
           ["variance ÷ mean",ratio.toFixed(4)]],
     note:"The variance-to-mean ratio is "+ratio.toFixed(4)+", "+verdict+". The ratio is the cleanest way to tell these families apart: it is q for the binomial (always below 1), exactly 1 for the Poisson, and 1/p for the negative binomial (always above 1). The geometric is the awkward one — its ratio is q/p, so it is overdispersed when p < 0.5, exactly equal at p = 0.5, and underdispersed above. Set the family to Binomial with a large n and a small p and watch the shape settle onto the Poisson with the same mean, which is the limit the exam question describes."};
 }};

VIZ["series-conv"]={
 title:"Partial sums of a power series: inside the radius they settle, outside they run away",
 init:c=>({ser:c.ser===undefined?0:c.ser, N:c.N||8}),
 controls(st){
   const L=["Σ|x−5|ⁿ/((n+1)(n+2))","Σ(x−2)ⁿ/n","Σxⁿ/n!","Σ(x+3)ⁿ/2ⁿ"];
   return [{k:"ser",label:"series",min:0,max:3,step:1,val:Math.round(st.ser),fmt:v=>L[Math.round(v)]},
           {k:"N",label:"terms kept, N",min:1,max:60,step:1,val:st.N,fmt:v=>v}];
 },
 draw(st){
   const s=Math.round(st.ser), N=Math.round(st.N);
   const SER=[
     {name:"Σ |x−5|ⁿ / ((n+1)(n+2))", x0:2, x1:8, lo:4, hi:6, open:false, R:"1 about x = 5",
      iv:"converges on [4, 6] — the radius gives (4, 6) and the endpoints converge too",
      term:(x,n)=>Math.pow(Math.abs(x-5),n)/((n+1)*(n+2)), n0:0},
     {name:"Σ (x−2)ⁿ / n", x0:0, x1:4, lo:1, hi:3, open:"right", R:"1 about x = 2",
      iv:"converges on [1, 3) — alternating harmonic at x = 1, harmonic at x = 3",
      term:(x,n)=>Math.pow(x-2,n)/n, n0:1},
     {name:"Σ xⁿ / n!  (= eˣ)", x0:-3, x1:3, lo:null, hi:null, open:false, R:"infinite",
      iv:"converges for every real x", term:(x,n)=>Math.pow(x,n)/gfact(n), n0:0},
     {name:"Σ (x+3)ⁿ / 2ⁿ", x0:-6, x1:0, lo:-5, hi:-1, open:true, R:"2 about x = −3",
      iv:"converges on (−5, −1) — diverges at both endpoints, where the terms are ±1",
      term:(x,n)=>Math.pow((x+3)/2,n), n0:0}][s];
   const SN=x=>{let t=0; for(let n=SER.n0;n<SER.n0+N;n++){const v=SER.term(x,n); if(!isFinite(v))return NaN; t+=v;} return t;};
   // Scale to what happens INSIDE the interval, then clamp, so the inside stays readable
   // while a divergent tail visibly leaves the frame instead of flattening everything.
   const a=SER.lo===null?SER.x0:SER.lo, b=SER.hi===null?SER.x1:SER.hi;
   let lo=Infinity, hi=-Infinity;
   for(let i=0;i<=200;i++){const x=a+(b-a)*i/200, y=SN(x); if(isFinite(y)){if(y<lo)lo=y; if(y>hi)hi=y;}}
   if(!isFinite(lo)||!isFinite(hi)||hi-lo<1e-9){lo=0;hi=1;}
   const pad=(hi-lo)*0.45, YL=lo-pad, YH=hi+pad;
   const clamp=y=>!isFinite(y)?YH:Math.max(YL,Math.min(YH,y));
   const p=plot(x=>clamp(SN(x)),SER.x0,SER.x1,{ymin:YL,ymax:YH});
   let marks="";
   if(SER.lo!==null) marks+=vline(p,SER.lo,"vmark","x = "+SER.lo)+vline(p,SER.hi,"vmark","x = "+SER.hi);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Partial sum of the selected power series plotted against x, with the endpoints of the interval of convergence marked">'+
     axes(p,"x","S_N(x)",ticks(SER.x0,SER.x1,5))+
     '<path d="'+p.d+'" class="vcurve"/>'+marks+'</svg>';
   return {svg:svg,
     read:[["series",SER.name],["radius of convergence",SER.R],["terms kept",String(N)],
           ["S_N at the centre",(SER.lo===null?SN(0):SN((SER.lo+SER.hi)/2)).toFixed(5)]],
     note:"The curve is the partial sum of the first "+N+" terms. "+SER.iv+". Raise N and watch the two behaviours separate: between the marked endpoints the curve stops moving, while outside them it climbs away and is clipped at the top of the frame — the clipping IS the divergence, not a drawing artefact. The radius is decided by the coefficients alone; what happens AT the endpoints has to be checked separately, series by series, which is why two series with the same radius can have different intervals."};
 }};

// factorial via lgamma, for series whose terms carry n!
function gfact(n){ return Math.exp(lgamma(n+1)); }

VIZ["gamma-sum"]={
 title:"Adding exponentials: Gamma(n, λ), and the shape changing as n grows",
 init:c=>({n:c.n||1, lam:c.lam||1.5}),
 controls:st=>[
   {k:"n",label:"how many exponentials are added, n",min:1,max:30,step:1,val:st.n,fmt:v=>v},
   {k:"lam",label:"rate λ of each exponential",min:0.25,max:4,step:0.25,val:st.lam,fmt:v=>v.toFixed(2)}],
 draw(st){
   const n=Math.round(st.n), lam=st.lam;
   // S_n = sum of n iid exponential(lam) ~ Gamma(n, lam): mean n/lam, var n/lam^2
   const mean=n/lam, vr=n/(lam*lam), sd=Math.sqrt(vr);
   const g=x=>x<=0?0:Math.exp(n*Math.log(lam)+(n-1)*Math.log(x)-lam*x-lgamma(n));
   const nrm=x=>Math.exp(-(x-mean)*(x-mean)/(2*vr))/(Math.sqrt(2*Math.PI)*sd);
   const hi=mean+4.5*sd, p=plot(g,0,hi,{ymin:0,pad:1.15});
   let parts='<path d="'+p.d+'" class="vcurve"/>';
   if(n>1) parts+='<path d="'+plot(nrm,0,hi,{ymin:0,ymax:p.ymax}).d+'" class="vcurve alt"/>';
   parts+=vline(p,mean,"vmark","mean "+mean.toFixed(2));
   // skewness of a Gamma is 2/sqrt(n): the CLT arriving, at a rate you can watch
   const skew=2/Math.sqrt(n);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Density of the sum of n independent exponential variables, with a normal curve of the same mean and variance for comparison">'+
     axes(p,"s","density",ticks(0,hi,5))+parts+'</svg>';
   return {svg:svg,
     read:[["distribution of the sum", n===1?("Exponential("+lam.toFixed(2)+")"):("Gamma("+n+", "+lam.toFixed(2)+")")],
           ["mean  n/λ",mean.toFixed(4)],
           ["variance  n/λ²",vr.toFixed(4)],
           ["skewness  2/√n",skew.toFixed(4)]],
     note:(n===1
       ? "At n = 1 the sum is just one exponential: the density is highest at 0 and decays, with skewness 2. Raise n and watch a peak form and move away from the origin."
       : "The teal curve is the normal with the same mean and variance. The Gamma's skewness is 2/√n = "+skew.toFixed(3)+", so it falls as n grows and the two curves converge — this is the central limit theorem happening at a rate you can read off the control. ")+
       " Note that the mean n/λ and the variance n/λ² both grow linearly in n, so the relative spread sd/mean = 1/√n shrinks. A sum of n exponentials is Gamma(n, λ) exactly, for every n — the Gamma shape parameter counts how many exponentials went in, which is why waiting for the nth event of a Poisson process has a Gamma distribution."};
 }};

VIZ["spectral"]={
 title:"The spectral density: where a process keeps its variance, by frequency",
 init:c=>({kind:c.kind===undefined?1:c.kind, phi:c.phi===undefined?0.8:c.phi}),
 controls(st){
   const L=["White noise","AR(1)","MA(1)"];
   const k=Math.round(st.kind);
   return [{k:"kind",label:"process",min:0,max:2,step:1,val:k,fmt:v=>L[Math.round(v)]},
           {k:"phi",label:k===0?"(not used by white noise)":(k===1?"φ, the AR coefficient":"θ, the MA coefficient"),
            min:-0.95,max:0.95,step:0.05,val:st.phi,fmt:v=>v.toFixed(2)}];
 },
 draw(st){
   const k=Math.round(st.kind), a=st.phi;
   // sigma^2 = 1 throughout. MA uses the MINUS convention y_t = e_t - theta e_{t-1},
   // which is the convention this question bank's answer keys use.
   let f,name,g0,note;
   if(k===0){
     name="White noise"; g0=1;
     f=()=>1/(2*Math.PI);
     note="Flat: a white-noise process holds equal variance at every frequency, which is where the name comes from. Its total area is γ₀ = 1, the variance.";
   }else if(k===1){
     name="AR(1), φ = "+a.toFixed(2); g0=1/(1-a*a);
     f=w=>1/(2*Math.PI*(1-2*a*Math.cos(w)+a*a));
     note=(a>0
       ? "A positive φ puts the mass at LOW frequencies — slow, smooth wandering. At φ = 0.8 the density is 3.979 at ω = 0 against 0.049 at ω = π, a ratio of 81."
       : a<0
       ? "A negative φ puts the mass at HIGH frequencies — rapid alternation, because the process tends to reverse sign each step."
       : "At φ = 0 the AR(1) IS white noise, so the density is flat.");
   }else{
     name="MA(1), θ = "+a.toFixed(2); g0=1+a*a;
     f=w=>(1+a*a-2*a*Math.cos(w))/(2*Math.PI);
     note=(a>0
       ? "With the minus convention yₜ = εₜ − θεₜ₋₁, a positive θ SUPPRESSES low frequencies: at θ = 0.7 the density is proportional to 1.49 − 1.4cos ω, which is 0.09 at ω = 0 and 2.89 at ω = π."
       : a<0
       ? "A negative θ under the minus convention boosts low frequencies instead, since −2θcos ω is then positive near ω = 0."
       : "At θ = 0 the MA(1) IS white noise, so the density is flat.");
   }
   const p=plot(f,0,Math.PI,{ymin:0,pad:1.15});
   // Simpson over (0, pi), doubled by symmetry: a midpoint sum left the readout at 0.9997
   // where the exact answer is 1, which reads like a discrepancy rather than a rounding.
   const area=(()=>{const M=2000,h=Math.PI/M;let s=f(0)+f(Math.PI);
     for(let i=1;i<M;i++)s+=f(i*h)*(i%2?4:2); return 2*s*h/3;})();
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Spectral density of the selected process plotted against frequency from zero to pi">'+
     axes(p,"ω  in radians, 0 to π","f(ω)",ticks(0,Math.PI,5))+
     '<path d="'+p.d+'" class="vcurve"/>'+'</svg>';
   return {svg:svg,
     read:[["process",name],
           ["f(0)",f(0).toFixed(4)],
           ["f(π)",f(Math.PI).toFixed(4)],
           ["area over (−π, π)",area.toFixed(4)+"  = γ₀ = "+g0.toFixed(4)]],
     note:note+" The area under the density over the full range (−π, π) is always γ₀, the process variance — here "+area.toFixed(4)+" against the exact "+g0.toFixed(4)+". That is what makes the spectral density a decomposition of the variance by frequency rather than merely a curve."};
 }};

VIZ["ineq-bounds"]={
 title:"Chebyshev's bound against the truth: how much slack an inequality carries",
 init:c=>({dist:c.dist===undefined?0:c.dist, k:c.k===undefined?2:c.k}),
 controls(st){
   const D=["Normal","Exponential","Uniform","Laplace","Tight 3-point"];
   const d=Math.round(st.dist);
   return [{k:"dist",label:"distribution of X (standardised to mean 0, variance 1)",min:0,max:4,step:1,val:d,fmt:v=>D[Math.round(v)]},
           {k:"k",label:"k, measured in standard deviations",min:1,max:4,step:0.1,val:st.k,fmt:v=>v.toFixed(1)}];
 },
 draw(st){
   const d=Math.round(st.dist), kk=st.k;
   // Every distribution below is standardised: mean 0, variance 1. So the Chebyshev
   // bound is 1/k^2 for all of them and the only thing that changes is the true tail.
   let tail,name,note0;
   if(d===0){                                        // standard normal
     name="Normal(0, 1)";
     tail=k=>2*(1-nphi(k));
     note0="The normal is the case most people carry in their heads, and it is where Chebyshev is at its loosest.";
   }else if(d===1){                                  // Exponential(1) shifted to mean 0: X = E - 1, sd 1
     name="Exponential(1) − 1";
     tail=k=>{ const up=Math.exp(-(1+k));             // P(E - 1 >= k) = P(E >= 1+k)
               const lo=k<1?(1-Math.exp(-(1-k))):0;   // P(E - 1 <= -k) = P(E <= 1-k), empty once k >= 1
               return up+lo; };
     note0="Skewed and one-sided: beyond k = 1 the lower tail is empty because an exponential cannot go below 0, so the whole tail probability sits above the mean.";
   }else if(d===2){                                  // Uniform standardised: support +-sqrt(3)
     name="Uniform, standardised";
     tail=k=>k>=Math.sqrt(3)?0:(1-k/Math.sqrt(3));
     note0="A uniform has bounded support, so its tail probability hits exactly zero at k = √3 ≈ 1.732 while the bound is still 1/3.";
   }else if(d===3){                                  // Laplace with variance 1: scale b = 1/sqrt(2)
     name="Laplace, standardised";
     tail=k=>Math.exp(-Math.sqrt(2)*k);
     note0="Heavier tails than the normal, so the truth sits closer to the bound — but still well under it.";
   }else{                                            // the three-point distribution that ATTAINS the bound at k
     name="3-point at ±k (attains the bound)";
     tail=k=>1/(k*k);
     note0="This is the distribution Chebyshev's proof cannot improve on: mass 1/(2k²) at each of ±k and the rest at 0.";
   }
   const bound=k=>1/(k*k);
   const p=plot(bound,1,4,{ymin:0,ymax:1.05});
   const pt=plot(tail,1,4,{ymin:0,ymax:p.ymax});
   const tv=tail(kk), bv=bound(kk);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Chebyshev upper bound one over k squared plotted against the true tail probability of the selected distribution, as a function of k">'+
     axes(p,"k (standard deviations)","P(|X − μ| ≥ kσ)",ticks(1,4,7))+
     '<path d="'+p.d+'" class="vcurve"/>'+
     '<path d="'+pt.d+'" class="vcurve alt"/>'+
     vline(p,kk,"vmark","k = "+kk.toFixed(1))+'</svg>';
   const ratio=bv>0?tv/bv:0;
   return {svg:svg,
     read:[["distribution",name],
           ["Chebyshev bound  1/k²",bv.toFixed(6)],
           ["true P(|X − μ| ≥ kσ)",tv.toFixed(6)],
           ["truth ÷ bound",ratio.toFixed(4)]],
     note:"The accent curve is the bound 1/k², the teal curve the real tail probability. At k = "+kk.toFixed(1)+" the bound is "+bv.toFixed(4)+
          " while the truth is "+tv.toFixed(4)+" — a ratio of "+ratio.toFixed(3)+
          (d===4?". ":", so the bound overstates the tail by a factor of "+(ratio>0?(1/ratio).toFixed(1):"∞")+". ")+
          note0+" The point of the comparison is not that Chebyshev is a bad inequality but that it is a DISTRIBUTION-FREE one: it holds for every distribution with a finite variance, so it must accommodate the worst case, and the worst case is the 3-point distribution on this list. Select that option and the two curves coincide exactly — the bound is attained, so it cannot be improved without assuming more about the distribution."};
 }};

VIZ["rank-null"]={
 title:"The exact null distribution of Spearman's ρ, from every permutation",
 init:c=>({n:c.n||6, k:c.k===undefined?0:c.k}),
 controls(st){
   const n=Math.round(st.n), mx=n*(n*n-1)/3;
   return [{k:"n",label:"n, the number of ranked pairs",min:3,max:8,step:1,val:n,fmt:v=>Math.round(v)},
           {k:"k",label:"Σd² of an observed sample (0 = perfect agreement)",min:0,max:mx,step:Math.max(2,Math.round(mx/40)*2),val:Math.min(st.k,mx),fmt:v=>Math.round(v)}];
 },
 draw(st){
   const n=Math.round(st.n);
   const mx=n*(n*n-1)/3;                             // the largest Sum d^2 can be, at reversed ranks
   const obs=Math.min(Math.round(st.k),mx);
   // Enumerate every permutation of the ranks 1..n and tabulate Sum d^2. For n <= 8 that is
   // at most 40320 permutations, which is instant, and it gives the EXACT null distribution
   // rather than an approximation — the whole point of a permutation test.
   const idx=[]; for(let i=0;i<n;i++) idx.push(i);
   const cnt={}; let total=0;
   const perm=[];
   (function rec(rem){
     if(!rem.length){
       let s=0; for(let i=0;i<n;i++){const dd=(i+1)-perm[i]; s+=dd*dd;}
       cnt[s]=(cnt[s]||0)+1; total++; return;
     }
     for(let i=0;i<rem.length;i++){
       perm.push(rem[i]);
       rec(rem.slice(0,i).concat(rem.slice(i+1)));
       perm.pop();
     }
   })(idx.map(i=>i+1));
   const keys=Object.keys(cnt).map(Number).sort((a,b)=>a-b);
   const rho=s=>1-6*s/(n*(n*n-1));
   let ymax=0; for(const s of keys){const y=cnt[s]/total; if(y>ymax)ymax=y;}
   if(!(ymax>0)) ymax=1;
   const p0=plot(()=>0,-1.08,1.08,{ymin:0,ymax:ymax*1.14});
   const X=x=>VP.l+(x+1.08)/2.16*(VW-VP.l-VP.r);
   const Y=y=>VH-VP.b-(y/(ymax*1.14))*(VH-VP.t-VP.b);
   let stems="";
   for(const s of keys){
     const x=rho(s), y=cnt[s]/total;
     stems+='<line x1="'+X(x).toFixed(1)+'" y1="'+Y(0).toFixed(1)+'" x2="'+X(x).toFixed(1)+
            '" y2="'+Y(y).toFixed(1)+'" stroke="var(--accent)" stroke-width="'+(keys.length>40?1.3:2.4)+'"/>';
   }
   // one-sided exact p-value for the observed Sum d^2: P(Sum d^2 <= obs) under the null,
   // which is the upper-tail test on rho since small Sum d^2 means large positive rho.
   let le=0; for(const s of keys) if(s<=obs) le+=cnt[s];
   const pv=le/total;
   const robs=rho(obs);
   // normal approximation: rho is asymptotically N(0, 1/(n-1))
   const sd=1/Math.sqrt(n-1);
   const nap=x=>Math.exp(-x*x/(2*sd*sd))/(Math.sqrt(2*Math.PI)*sd);
   let napmax=0; for(let i=0;i<=200;i++){const v=nap(-1.08+2.16*i/200); if(v>napmax)napmax=v;}
   let napd=""; 
   for(let i=0;i<=200;i++){
     const x=-1.08+2.16*i/200, y=nap(x)/napmax*ymax;
     napd+=(i?"L":"M")+X(x).toFixed(1)+" "+Y(y).toFixed(1)+" ";
   }
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Exact null distribution of Spearman rank correlation for n ranked pairs, drawn as stems over every permutation, with a normal approximation and the observed value marked">'+
     axes(p0,"ρ","P(ρ = value)",ticks(-1,1,5))+
     '<path d="'+napd.trim()+'" class="vcurve alt"/>'+stems+
     vline(p0,robs,"vmark","observed ρ = "+robs.toFixed(3))+'</svg>';
   return {svg:svg,
     read:[["permutations enumerated",total+" = "+n+"!"],
           ["distinct values of ρ",keys.length],
           ["observed ρ  (Σd² = "+obs+")",robs.toFixed(6)],
           ["exact one-sided P(ρ ≥ observed)",pv.toFixed(6)]],
     note:"Every stem is a value ρ can take, with height equal to its probability when the two rankings are unrelated — computed by running through all "+total+
          " orderings of "+n+" ranks, not by any approximation. The distribution is symmetric about 0 and supported on ±1, with the extremes ρ = 1 (Σd² = 0) and ρ = −1 (Σd² = "+mx+
          ") each having probability 1/"+total+". The teal curve is the normal approximation ρ ≈ N(0, 1/(n−1)), scaled to the same height; at n = "+n+" its standard deviation is "+sd.toFixed(4)+
          ". The approximation is poor at these sample sizes and is the reason exact tables are used for small n — raise n to 8 and watch it improve. The exact one-sided p-value shown is P(Σd² ≤ "+obs+
          ") = "+pv.toFixed(4)+", obtained by counting permutations, which is what a permutation test is. Note also that ρ = 1 − 2(Σd²/"+mx+"), so Σd² at exactly half its maximum gives ρ = 0."};
 }};

/* ARMA(2, 2) with the minus convention used by the answer keys: yₜ − φ₁yₜ₋₁ − φ₂yₜ₋₂ = εₜ − θ₁εₜ₋₁ − θ₂εₜ₋₂.
   A polynomial 1 − a₁B − a₂B² has both roots outside the unit circle exactly when a₁ + a₂ < 1, a₂ − a₁ < 1 and |a₂| < 1:
   the same triangle decides stationarity (for the φs) and invertibility (for the θs). A point ON an edge is outside. */
function inTri(a1,a2){const r=x=>Math.round(x*1e9)/1e9;return r(a1+a2)<1&&r(a2-a1)<1&&r(Math.abs(a2))<1}
function armaAcf(p1,p2,t1,t2,K){
  // psi weights, then gamma(h) = sum psi_j psi_{j+h} (sigma^2 = 1); PACF by Durbin-Levinson
  const N=600,psi=[1];
  for(let j=1;j<N+K;j++)psi.push((p1*psi[j-1])+(j>=2?p2*psi[j-2]:0)-(j===1?t1:j===2?t2:0));
  const g=[];for(let h=0;h<=K;h++){let s=0;for(let j=0;j<N;j++)s+=psi[j]*psi[j+h];g.push(s)}
  const r=g.map(x=>x/g[0]),pac=[];let prev=[];
  for(let k=1;k<=K;k++){let num=r[k],den=1;
    for(let j=1;j<k;j++){num-=prev[j-1]*r[k-j];den-=prev[j-1]*r[j]}
    const pkk=Math.abs(den)>1e-12?num/den:0,cur=new Array(k).fill(0);cur[k-1]=pkk;
    for(let j=1;j<k;j++)cur[j-1]=prev[j-1]-pkk*prev[k-j-1];prev=cur;pac.push(pkk)}
  return {g:g,r:r,pac:pac};
}
VIZ["ar2-triangle"]={
 title:"The stationarity triangle: where (φ₁, φ₂) must sit, and the same test for (θ₁, θ₂)",
 init:c=>({p1:c.p1===undefined?0.5:c.p1,p2:c.p2===undefined?0.2:c.p2,t1:c.t1===undefined?0:c.t1,t2:c.t2===undefined?0:c.t2,
           ma:(c.t1!==undefined||c.t2!==undefined)?1:0}),
 controls:st=>[
   {k:"p1",label:"φ₁",min:-2.2,max:2.2,step:0.05,val:st.p1,fmt:v=>v.toFixed(2)},
   {k:"p2",label:"φ₂",min:-1.2,max:1.2,step:0.05,val:st.p2,fmt:v=>v.toFixed(2)},
   {k:"t1",label:"θ₁ (MA, minus convention)",min:-2.2,max:2.2,step:0.05,val:st.t1,fmt:v=>v.toFixed(2)},
   {k:"t2",label:"θ₂",min:-1.2,max:1.2,step:0.05,val:st.t2,fmt:v=>v.toFixed(2)}],
 draw(st){
   // its own canvas: the triangle needs height to read, and labels sit in a legend so close points never collide
   const TW=620,TH=330,L=50,R=14,T=58,B=40,W=TW-L-R,H=TH-T-B,x0=-2.5,x1=2.5,y0=-1.35,y1=1.35;
   const X=x=>L+W*(Math.max(x0,Math.min(x1,x))-x0)/(x1-x0),Y=y=>T+H*(1-(Math.max(y0,Math.min(y1,y))-y0)/(y1-y0));
   const tri='<polygon points="'+[[-2,-1],[2,-1],[0,1]].map(v=>X(v[0]).toFixed(1)+","+Y(v[1]).toFixed(1)).join(" ")+
     '" fill="var(--accent)" fill-opacity=".09" stroke="var(--accent)" stroke-width="2"/>';
   let par="";for(let i=0;i<=60;i++){const a=-2+4*i/60;par+=(i?"L":"M")+X(a).toFixed(1)+" "+Y(-a*a/4).toFixed(1)+" "}
   let ax='<line x1="'+X(0).toFixed(1)+'" y1="'+T+'" x2="'+X(0).toFixed(1)+'" y2="'+(T+H)+'" stroke="var(--line2)"/>'+
          '<line x1="'+L+'" y1="'+Y(0).toFixed(1)+'" x2="'+(L+W)+'" y2="'+Y(0).toFixed(1)+'" stroke="var(--line2)"/>';
   [-2,-1,0,1,2].forEach(v=>{ax+='<text x="'+X(v).toFixed(1)+'" y="'+(T+H+20)+'" text-anchor="middle" class="vt">'+v+'</text>'});
   [-1,1].forEach(v=>{ax+='<text x="'+(L-8)+'" y="'+(Y(v)+4).toFixed(1)+'" text-anchor="end" class="vt">'+v+'</text>'});
   ax+='<text x="'+(L+W/2)+'" y="'+(TH-2)+'" text-anchor="middle" class="vt">first coefficient (φ₁ or θ₁)</text>';
   const st1=inTri(st.p1,st.p2),iv=inTri(st.t1,st.t2),f=x=>+x.toFixed(2);
   const ar='<circle cx="'+X(st.p1).toFixed(1)+'" cy="'+Y(st.p2).toFixed(1)+'" r="6" class="vdot"/>';
   const ma=st.ma?'<circle cx="'+X(st.t1).toFixed(1)+'" cy="'+Y(st.t2).toFixed(1)+'" r="7" fill="none" stroke="var(--ok)" stroke-width="2.6"/>':"";
   const leg='<circle cx="'+(L+8)+'" cy="16" r="6" class="vdot"/><text x="'+(L+20)+'" y="21" class="vt vl">AR (φ₁, φ₂) = ('+f(st.p1)+', '+f(st.p2)+'): '+(st1?'stationary':'not stationary')+'</text>'+
     (st.ma?'<circle cx="'+(L+8)+'" cy="42" r="6" fill="none" stroke="var(--ok)" stroke-width="2.4"/><text x="'+(L+20)+'" y="47" class="vt" style="fill:var(--ok);font-weight:700">MA (θ₁, θ₂) = ('+f(st.t1)+', '+f(st.t2)+'): '+(iv?'invertible':'not invertible')+'</text>':"");
   const svg='<svg viewBox="0 0 '+TW+' '+(TH+6)+'" class="viz" role="img" aria-label="The triangle of stationary AR(2) coefficients, with the process AR point'+(st.ma?' and MA point':'')+' marked">'+
     leg+ax+tri+'<path d="'+par.trim()+'" class="vcurve aux"/>'+ar+ma+'</svg>';
   const read=[["AR: φ₁ + φ₂",f(st.p1+st.p2)],["AR: φ₂ − φ₁",f(st.p2-st.p1)],["AR: |φ₂|",f(Math.abs(st.p2))],["stationary",st1?"yes":"no"]];
   if(st.ma)read.push(["MA: θ₁ + θ₂",f(st.t1+st.t2)],["MA: θ₂ − θ₁",f(st.t2-st.t1)],["MA: |θ₂|",f(Math.abs(st.t2))],["invertible",iv?"yes":"no"]);
   return {svg:svg,read:read,
     note:"Inside the triangle every condition holds strictly; on an edge one of them equals 1, which is a root on the unit circle. The dotted parabola φ₂ = −φ₁²/4 separates real roots (above) from complex roots (below), where the ACF oscillates like a damped wave."};
 }};
VIZ["arma-acf"]={
 title:"Theoretical ACF and PACF: which one cuts off identifies the order",
 init:c=>({p1:c.p1||0,p2:c.p2||0,t1:c.t1||0,t2:c.t2||0,K:c.K||10}),
 controls:st=>[
   {k:"p1",label:"φ₁",min:-1.9,max:1.9,step:0.05,val:st.p1,fmt:v=>v.toFixed(2)},
   {k:"p2",label:"φ₂",min:-0.95,max:0.95,step:0.05,val:st.p2,fmt:v=>v.toFixed(2)},
   {k:"t1",label:"θ₁ (minus convention)",min:-1.5,max:1.5,step:0.05,val:st.t1,fmt:v=>v.toFixed(2)},
   {k:"t2",label:"θ₂",min:-0.95,max:0.95,step:0.05,val:st.t2,fmt:v=>v.toFixed(2)}],
 draw(st){
   // ACF above PACF, each the full width: side by side, the lag labels collide on a phone
   const K=Math.round(st.K),TW=620,TH=360,L=46,R=14,PH=128,G=52,T0=16,ymin=-1.1,ymax=1.1,PW=TW-L-R;
   if(!inTri(st.p1,st.p2)){
     return {svg:'<svg viewBox="0 0 '+TW+' 120" class="viz" role="img" aria-label="No autocorrelation function: the process is not stationary">'+
       '<text x="'+(TW/2)+'" y="64" text-anchor="middle" class="vt vl">not stationary — no ACF or PACF exists</text></svg>',
       read:[["stationary","no"]],note:"The AR coefficients sit outside the stationarity triangle."};
   }
   const a=armaAcf(st.p1,st.p2,st.t1,st.t2,K);
   const panel=(top,vals,from,lab)=>{
     const Y=y=>top+PH*(1-(y-ymin)/(ymax-ymin)),X=k=>L+PW*(k-from+0.5)/(K-from+1);let s="",d="";
     s+='<line x1="'+L+'" y1="'+Y(0).toFixed(1)+'" x2="'+(L+PW)+'" y2="'+Y(0).toFixed(1)+'" stroke="var(--line2)"/>'+
        '<line x1="'+L+'" y1="'+top+'" x2="'+L+'" y2="'+(top+PH)+'" stroke="var(--line2)"/>'+
        [-1,0,1].map(v=>'<text x="'+(L-8)+'" y="'+(Y(v)+5).toFixed(1)+'" text-anchor="end" class="vt">'+v+'</text>').join("")+
        '<text x="'+(L+6)+'" y="'+(top+2)+'" class="vt vl">'+lab+'</text>';
     for(let k=from;k<=K;k++){const v=vals[k-from],x=X(k).toFixed(1);
       d+="M"+x+" "+Y(0).toFixed(1)+"L"+x+" "+Y(v).toFixed(1)+" ";
       s+='<circle cx="'+x+'" cy="'+Y(v).toFixed(1)+'" r="3.5" class="vdot"/>'+
          '<text x="'+x+'" y="'+(top+PH+20)+'" text-anchor="middle" class="vt">'+k+'</text>'}
     return '<path d="'+d.trim()+'" class="vcurve"/>'+s};
   const svg='<svg viewBox="0 0 '+TW+' '+(TH+6)+'" class="viz" role="img" aria-label="Theoretical autocorrelation function above, partial autocorrelation function below, drawn as stems by lag">'+
     panel(T0,a.r,0,"ACF ρ(k)")+panel(T0+PH+G,a.pac,1,"PACF α(k)")+
     '<text x="'+(L+PW/2)+'" y="'+(TH-2)+'" text-anchor="middle" class="vt">lag k</text></svg>';
   const cut=v=>{for(let k=v.length;k>=1;k--)if(Math.abs(v[k-1])>1e-9)return k===v.length?"does not cut off":"after lag "+k;return "zero at every lag"};
   const f=x=>Math.abs(x)<5e-5?"0":x.toFixed(4);
   return {svg:svg,
     read:[["ρ(1)",f(a.r[1])],["ρ(2)",f(a.r[2])],["ρ(3)",f(a.r[3])],["α(1)",f(a.pac[0])],["α(2)",f(a.pac[1])],["α(3)",f(a.pac[2])],
           ["ACF cuts off",cut(a.r.slice(1))],["PACF cuts off",cut(a.pac)],["γ(0) / σ²",a.g[0].toFixed(4)]],
     note:"An AR(p) has a PACF that is exactly zero after lag p while its ACF tails off; an MA(q) is the mirror image. A mixed ARMA tails off in both."};
 }};

/* ---------- charts drawn for worked bank explanations (stochastic processes and probability) ---------- */
// a probability as a short fraction where one exists (1/3, 2/9), else two decimals
function vfrac(x){if(Math.abs(x-Math.round(x))<1e-9)return String(Math.round(x));
  const sg=x<0?"−":"";x=Math.abs(x);
  for(let d=2;d<=1000;d++){const n=Math.round(x*d);if(n&&Math.abs(n/d-x)<1e-9){let a=n,b=d;const g=(u,v)=>v?g(v,u%v):u;const k=g(a,b);return sg+(a/k)+"/"+(b/k)}}
  return sg+(+x.toFixed(4)).toString()}
function mcInfo(P){
  const n=P.length,R=[];for(let i=0;i<n;i++){R.push(P[i].map((v,j)=>v>0||i===j))}
  for(let k=0;k<n;k++)for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(R[i][k]&&R[k][j])R[i][j]=true;
  const cls=[],of=new Array(n).fill(-1);
  for(let i=0;i<n;i++){if(of[i]>=0)continue;const c=[];for(let j=0;j<n;j++)if(R[i][j]&&R[j][i]){c.push(j);of[j]=cls.length}cls.push(c)}
  // period of each class: gcd of the n <= 4N at which a return has positive probability
  const per=cls.map(c=>{const i=c[0];let M=P.map(r=>r.slice()),g=0;const gcd=(a,b)=>b?gcd(b,a%b):a;
    for(let s=1;s<=4*n;s++){if(M[i][i]>1e-12)g=gcd(g,s);M=M.map(r=>P[0].map((_,j)=>r.reduce((t,v,k)=>t+v*P[k][j],0)))}return g});
  let pi=null;
  if(cls.length===1){let v=new Array(n).fill(1/n);for(let s=0;s<4000;s++){const w=new Array(n).fill(0);for(let i=0;i<n;i++)for(let j=0;j<n;j++)w[j]+=v[i]*(0.5*P[i][j]+(i===j?0.5:0));v=w}pi=v}
  return {cls:cls,of:of,per:per,pi:pi};
}
/* P(i to j in k steps), and the mean number of steps to first reach j from each state (Infinity where j can be missed) */
function mcStep(P,k,i,j){let r=P.map((_,m)=>m===i?1:0);for(let t=0;t<k;t++)r=P.map((_,m)=>r.reduce((s,x,l)=>s+x*P[l][m],0));return r[j]}
function mcHit(P,j){
  const n=P.length,out=Array(n).fill(0),R=Array.from({length:n},(_,i)=>{const s=new Set([i]);for(let t=0;t<n;t++)s.forEach(a=>{if(a!==j)P[a].forEach((x,b)=>{if(x>0)s.add(b)})});return s});
  const T=[];for(let i=0;i<n;i++)if(i!==j){if([...R[i]].every(a=>R[a].has(j)))T.push(i);else out[i]=Infinity}
  const M=T.map(i=>T.map(l=>(i===l?1:0)-P[i][l]).concat([1])),m=T.length;
  for(let c=0;c<m;c++){let b=c;for(let r=c;r<m;r++)if(Math.abs(M[r][c])>Math.abs(M[b][c]))b=r;const w=M[c];M[c]=M[b];M[b]=w;
    for(let r=0;r<m;r++)if(r!==c){const q=M[r][c]/M[c][c];for(let k=c;k<=m;k++)M[r][k]-=q*M[c][k]}}
  T.forEach((i,k)=>{out[i]=M[k][m]/M[k][k]});return out}
/* cfg: m (the matrix row by row); z: 1 when the states are numbered from 0; k, i, j: ask for P(i to j in k steps); hi, hj: ask for the mean steps from hi to hj (as the states are named) */
VIZ["markov"]={
 title:"State diagram of a Markov chain, states coloured by communicating class",
 init:c=>{const qp=c.qp===1,p=c.p===undefined?0.4:c.p,n=c.n||(qp?3:Math.round(Math.sqrt((c.m||[]).length)));
   const P=qp?[[1-p,p,0],[1-p,0,p],[0,1-p,p]]:Array.from({length:n},(_,i)=>(c.m||[]).slice(i*n,i*n+n));
   return {P:P,n:n,qp:qp,sym:c.sym===1,p:p,z:c.z?1:0,k:c.k,i:c.i,j:c.j,hi:c.hi,hj:c.hj}},
 controls:()=>[],
 draw(st){
   const P=st.P,n=st.n,TW=620,TH=n===4?330:n===3?380:300,info=mcInfo(P),C=["var(--accent)","var(--ok)","var(--ochre)","var(--bad)"];
   const pos=n===4?[[170,85],[450,85],[450,245],[170,245]]:n===3?[[160,285],[310,95],[460,285]]:[[200,150],[420,150]];
   const lab=(i,j)=>{const v=P[i][j];if(!st.sym)return vfrac(v);if(st.qp)return j>i||(i===2&&j===2)?"p":"q";if(Math.abs(v-st.p)<1e-12&&Math.abs(v-(1-st.p))>1e-12)return "p";return Math.abs(v-(1-st.p))<1e-12?"q":vfrac(v)};
   let e="",sl="";const R=26;
   for(let i=0;i<n;i++)for(let j=0;j<n;j++){if(!(P[i][j]>0))continue;const col=C[info.of[i]%4];
     if(i===j){const [x,y]=pos[i],up=y<TH/2?-1:1,cy=y+up*(R+16);
       sl+='<path d="M'+(x-12)+' '+(y+up*R*0.8)+' C'+(x-34)+' '+(cy+up*20)+' '+(x+34)+' '+(cy+up*20)+' '+(x+12)+' '+(y+up*R*0.8)+'" fill="none" stroke="'+col+'" stroke-width="2.2" marker-end="url(#mkarr)"/>'+
         '<text x="'+x+'" y="'+(cy+up*24+(up>0?12:0))+'" text-anchor="middle" class="vt" style="font-weight:700">'+svgText(lab(i,j))+'</text>';continue}
     const [x1,y1]=pos[i],[x2,y2]=pos[j],dx=x2-x1,dy=y2-y1,L=Math.hypot(dx,dy),ux=dx/L,uy=dy/L,nx=-uy,ny=ux,off=P[j][i]>0?22:0;
     const sx=x1+ux*R+nx*off*0.4,sy=y1+uy*R+ny*off*0.4,ex=x2-ux*(R+6)+nx*off*0.4,ey=y2-uy*(R+6)+ny*off*0.4,mx=(x1+x2)/2+nx*off,my=(y1+y2)/2+ny*off,
       clear=14+(off&&n===3?0:16)*Math.abs(nx),back=off&&n===3?L*0.1:0;          // the label stands clear of a slanted arrow; in a triangle, nearer to where the arrow starts
     e+='<path d="M'+sx.toFixed(1)+' '+sy.toFixed(1)+' Q'+mx.toFixed(1)+' '+my.toFixed(1)+' '+ex.toFixed(1)+' '+ey.toFixed(1)+'" fill="none" stroke="'+col+'" stroke-width="2.2" marker-end="url(#mkarr)"/>'+
       '<text x="'+(mx-ux*back+nx*clear).toFixed(1)+'" y="'+(my-uy*back+ny*clear+5).toFixed(1)+'" text-anchor="middle" class="vt" style="font-weight:700">'+svgText(lab(i,j))+'</text>'}
   let nodes="";for(let i=0;i<n;i++){const [x,y]=pos[i],col=C[info.of[i]%4];
     nodes+='<circle cx="'+x+'" cy="'+y+'" r="'+R+'" fill="var(--surface)" stroke="'+col+'" stroke-width="3"/><text x="'+x+'" y="'+(y+8)+'" text-anchor="middle" class="vt vl" style="font-size:24px;fill:'+col+'">'+(i+1-st.z)+'</text>'}
   const xs=pos.map(v=>v[0]),bx=Math.min(...xs)-100,bw=Math.max(...xs)-Math.min(...xs)+200;
   const svg='<svg viewBox="'+bx+' 0 '+bw+' '+TH+'" class="viz" role="img" aria-label="State diagram of the Markov chain with its transition probabilities">'+
     '<defs><marker id="mkarr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="var(--fg3)"/></marker></defs>'+e+sl+nodes+'</svg>';
   const set=c=>"{"+c.map(k=>k+1-st.z).join(", ")+"}",o=1-st.z;
   const read=[["communicating classes",info.cls.map(set).join(", ")],["irreducible",info.cls.length===1?"yes":"no"],
     ["period",info.cls.map((c,k)=>(info.cls.length>1?set(c)+": ":"")+info.per[k]).join("; ")]];
   if(info.pi&&!st.sym)read.push(["stationary π","("+info.pi.map(vfrac).join(", ")+")"]);
   if(st.k){const v=mcStep(P,st.k,st.i-o,st.j-o);read.push(["P("+st.i+" → "+st.j+" in "+st.k+" step"+(st.k>1?"s":"")+")",vval(v),v])}
   if(st.hj!==undefined){const v=mcHit(P,st.hj-o)[st.hi-o];read.push(["mean steps from "+st.hi+" to "+st.hj,v===Infinity?"∞":vval(v),v])}
   return {svg:svg,read:read,note:"An arrow is a one-step transition with positive probability; states of one colour communicate."};
 }};
VIZ["exp-tail"]={
 title:"Memorylessness: the exponential tail beyond t, relative to the tail beyond s",
 init:c=>({lam:c.lam||1,s:c.s||1,t:c.t||2}),
 controls:st=>[{k:"lam",label:"rate λ",min:0.1,max:5,step:0.1,val:st.lam,fmt:v=>v.toFixed(1)}],
 draw(st){
   const l=st.lam,f=x=>l*Math.exp(-l*x),x1=st.t+Math.max(st.t-st.s,1/l)*1.2;
   const p=plot(f,0,x1,{ymin:0,pad:1.12});
   const area=(a)=>{let d="M"+p.X(a).toFixed(1)+" "+p.Y(0).toFixed(1);for(let i=0;i<=80;i++){const x=a+(x1-a)*i/80;d+=" L"+p.X(x).toFixed(1)+" "+p.Y(f(x)).toFixed(1)}return d+" L"+p.X(x1).toFixed(1)+" "+p.Y(0).toFixed(1)+"Z"};
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Exponential density with the tails beyond s and beyond t shaded">'+
     '<path d="'+area(st.s)+'" fill="var(--accent)" fill-opacity=".12"/><path d="'+area(st.t)+'" fill="var(--accent)" fill-opacity=".35"/>'+
     axes(p,"waiting time","density",[0,st.s,st.t])+'<path d="'+p.d+'" class="vcurve"/>'+vline(p,st.s,"vmark","s = "+(+st.s.toFixed(3)))+vline(p,st.t,"vmark3","t = "+(+st.t.toFixed(3)))+'</svg>';
   const e=x=>"e^(−"+vfrac(x)+")";
   return {svg:svg,read:[["P(T > s)",e(l*st.s)],["P(T > t)",e(l*st.t)],["P(T > t | T > s)",e(l*(st.t-st.s))]],
     note:"The conditional probability is the dark area divided by the whole shaded area, and that ratio depends only on t − s."};
 }};
VIZ["ruin"]={
 title:"Gambler's ruin against an infinitely rich adversary: ruin probability by starting capital",
 init:c=>({p:c.p===undefined?0.6:c.p,i:c.i||10}),
 controls:st=>[{k:"p",label:"win probability p",min:0.05,max:0.95,step:0.01,val:st.p,fmt:v=>v.toFixed(2)}],
 draw(st){
   const p=st.p,q=1-p,K=Math.min(Math.max(st.i,10),40),r=k=>p>q?Math.pow(q/p,k):1;
   const pl=plot(r,0,K,{ymin:0,ymax:1.08});
   let dots="";for(let k=0;k<=K;k++)dots+='<circle cx="'+pl.X(k).toFixed(1)+'" cy="'+pl.Y(r(k)).toFixed(1)+'" r="2.6" class="vdot"/>';
   const fair=plot(()=>1,0,K,{ymin:0,ymax:1.08});
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Probability of ultimate ruin plotted against starting capital">'+
     axes(pl,"starting capital (Rs.)","P(ruin)",ticks(0,K,Math.min(K,8)))+'<path d="'+fair.d+'" class="vcurve aux"/>'+dots+
     (st.i<=K?vline(pl,st.i,"vmark","start "+st.i):"")+'</svg>';
   return {svg:svg,read:[["q/p",p>q?vfrac(q/p):"≥ 1"],["P(ruin) from "+st.i,p>q?"("+vfrac(q/p)+")^"+st.i:"1"]],
     note:"The dotted line at 1 is any game with p ≤ 1/2: ruin is certain. A favourable game makes ruin fall geometrically with capital."};
 }};
VIZ["binom-k"]={
 title:"Binomial probabilities, with the one asked for highlighted",
 init:c=>({n:c.n||4,p:c.p===undefined?0.5:c.p,k:c.k===undefined?1:c.k}),
 controls:()=>[],
 draw(st){
   const n=st.n,p=st.p,C=(a,b)=>{let r=1;for(let i=1;i<=b;i++)r=r*(a-b+i)/i;return r},f=k=>C(n,k)*Math.pow(p,k)*Math.pow(1-p,n-k);
   const W=VW-VP.l-VP.r,H=VH-VP.t-VP.b,ym=Math.max(...Array.from({length:n+1},(_,k)=>f(k)))*1.15;
   const X=k=>VP.l+W*(k+0.5)/(n+1),Y=y=>VP.t+H*(1-y/ym);let s="";
   for(let k=0;k<=n;k++){const hi=k===st.k,w=Math.min(46,W/(n+1)*0.6);
     s+='<rect x="'+(X(k)-w/2).toFixed(1)+'" y="'+Y(f(k)).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+(Y(0)-Y(f(k))).toFixed(1)+'" fill="'+(hi?"var(--accent)":"var(--line2)")+'"/>'+
        '<text x="'+X(k).toFixed(1)+'" y="'+(Y(0)+18)+'" text-anchor="middle" class="vt">'+k+'</text>'+
        (hi?'<text x="'+X(k).toFixed(1)+'" y="'+(Y(f(k))-6).toFixed(1)+'" text-anchor="middle" class="vt vl">'+vfrac(f(k))+'</text>':"")}
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Binomial probability bars with the requested value highlighted">'+
     '<line x1="'+VP.l+'" y1="'+Y(0)+'" x2="'+(VP.l+W)+'" y2="'+Y(0)+'" stroke="var(--line2)"/>'+s+
     '<text x="'+(VP.l+W/2)+'" y="'+(VH-2)+'" text-anchor="middle" class="vt">count from the first process</text></svg>';
   return {svg:svg,read:[["n",n],["p",vfrac(p)],["P(k = "+st.k+")",vfrac(f(st.k))]],note:"Given the total, the split between the two processes is binomial."};
 }};
VIZ["laplace"]={
 title:"The Laplace density and the exponential density of |X|",
 init:c=>({lam:c.lam||1}),
 controls:st=>[{k:"lam",label:"rate λ",min:0.2,max:6,step:0.1,val:st.lam,fmt:v=>v.toFixed(1)}],
 draw(st){
   const l=st.lam,R=4/l,f=x=>l/2*Math.exp(-l*Math.abs(x)),g=x=>x<0?null:l*Math.exp(-l*x);
   const p=plot(f,-R,R,{ymin:0,ymax:l*1.12}),p2=plot(g,-R,R,{ymin:0,ymax:l*1.12});
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Laplace density, symmetric about zero, with the exponential density of the absolute value">'+
     axes(p,"x","density",ticks(-R,R,4))+'<path d="'+p2.d+'" class="vcurve aux"/><path d="'+p.d+'" class="vcurve"/>'+
     '<text x="'+(p.X(R*0.45)).toFixed(1)+'" y="'+(p.Y(l*0.85)).toFixed(1)+'" class="vt vl aux">|X|: λe<tspan dy="-4" font-size=".75em">−λy</tspan></text></svg>';
   return {svg:svg,read:[["E(X)","0"],["Var(X) = 2/λ²",vfrac(2/l/l)],["E|X| = 1/λ",vfrac(1/l)],["Var|X| = 1/λ²",vfrac(1/l/l)]],
     note:"Folding the left half onto the right doubles the height: |X| is exponential with rate λ."};
 }};
VIZ["normal-mom"]={
 title:"The normal density read off its MGF",
 init:c=>({mu:c.mu||0,s2:c.s2||1}),
 controls:()=>[],
 draw(st){
   const m=st.mu,s=Math.sqrt(st.s2),f=x=>Math.exp(-(x-m)*(x-m)/(2*st.s2))/(s*Math.sqrt(2*Math.PI));
   const p=plot(f,m-3.6*s,m+3.6*s,{ymin:0,pad:1.15});
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Normal density with the mean and one standard deviation either side marked">'+
     axes(p,"x","density",[m-2*s,m-s,m,m+s,m+2*s])+'<path d="'+p.d+'" class="vcurve"/>'+vline(p,m,"vmark","μ = "+vfrac(m))+vline(p,m-s,"vmark3","")+vline(p,m+s,"vmark3","")+'</svg>';
   return {svg:svg,read:[["μ",vfrac(m)],["σ²",vfrac(st.s2)],["μ₃",0],["μ₄ = 3σ⁴",vfrac(3*st.s2*st.s2)],["E(X²) = σ² + μ²",vfrac(st.s2+m*m)]],
     note:"Symmetry about μ makes every odd central moment zero."};
 }};
VIZ["support2d"]={
 title:"Where the joint density is positive",
 init:c=>({shape:c.shape||0}),
 controls:()=>[],
 draw(st){
   // 0: −1<x,y<1  1: 0<x,y<1  2: 0<x<y<1  3: |x|+|y|<1  4: x,y>0 (drawn to 3)
   const k=Math.round(st.shape),sq=k===0||k===3,lo=sq?-1.25:-0.15,hi=k===4?3.2:(sq?1.25:1.2);
   const TW=420,TH=330,cx=TW/2,S=(TH-60)/(hi-lo),X=x=>cx+(x-(lo+hi)/2)*S,Y=y=>TH-30-(y-lo)*S;
   const poly={0:[[-1,-1],[1,-1],[1,1],[-1,1]],1:[[0,0],[1,0],[1,1],[0,1]],2:[[0,0],[1,1],[0,1]],3:[[1,0],[0,1],[-1,0],[0,-1]],4:[[0,0],[3.1,0],[3.1,3.1],[0,3.1]]}[k];
   const rect=k===0||k===1||k===4;
   const svg='<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="The region of the plane where the joint density is positive">'+
     '<line x1="'+X(lo)+'" y1="'+Y(0)+'" x2="'+X(hi)+'" y2="'+Y(0)+'" stroke="var(--line2)"/><line x1="'+X(0)+'" y1="'+Y(lo)+'" x2="'+X(0)+'" y2="'+Y(hi)+'" stroke="var(--line2)"/>'+
     '<polygon points="'+poly.map(v=>X(v[0]).toFixed(1)+","+Y(v[1]).toFixed(1)).join(" ")+'" fill="var(--accent)" fill-opacity=".16" stroke="var(--accent)" stroke-width="2.4"'+(k===4?' stroke-dasharray="6 4"':'')+'/>'+
     '<text x="'+(X(hi)-4)+'" y="'+(Y(0)-8)+'" text-anchor="end" class="vt">x</text><text x="'+(X(0)+10)+'" y="'+(Y(hi)+16)+'" class="vt">y</text>'+
     (sq?'<text x="'+X(1)+'" y="'+(Y(0)+22)+'" text-anchor="middle" class="vt">1</text><text x="'+X(-1)+'" y="'+(Y(0)+22)+'" text-anchor="middle" class="vt">−1</text>':
         '<text x="'+X(1)+'" y="'+(Y(0)+22)+'" text-anchor="middle" class="vt">1</text>')+'</svg>';
   return {svg:svg,read:[["support is a product set",rect?"yes":"no"]],
     note:rect?"A rectangular support allows independence; it still needs the density to factorise.":"A support that is not a rectangle rules out independence at once."};
 }};

/* ---- charts for the worked inference and regression questions (drawn at each question's own numbers) ---- */
// "1/(4n)", "4/n", "θ + 1/3": a rate written with the symbol n or θ
function vfracN(r){const f=vfrac(r),m=f.match(/^(\d+)\/(\d+)$/);return m?m[1]+"/("+m[2]+"n)":f+"/n"}
VIZ["shift-exp"]={
 title:"A shifted exponential and its sample minimum",
 init:c=>({lam:c.lam||1,n:c.n||5}),
 controls:()=>[],
 draw(st){
   const l=st.lam,n=st.n,x1=4/l,top=l*1.7,fX=x=>l*Math.exp(-l*x),fM=x=>Math.min(n*l*Math.exp(-n*l*x),top);
   const p=plot(fX,0,x1,{ymin:0,ymax:top}),q=plot(fM,0,x1,{ymin:0,ymax:top});
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Density of one observation and of the sample minimum, both starting at theta">'+
     axes(p,"x − θ","density",ticks(0,x1,4))+'<path d="'+q.d+'" class="vcurve aux"/><path d="'+p.d+'" class="vcurve"/>'+
     vline(p,1/l,"vmark","E(X)")+vline(p,1/(n*l),"vmark3","E(min)")+'</svg>';
   return {svg:svg,read:[["E(X)","θ + "+vfrac(1/l)],["Var(X)",vfrac(1/(l*l))],["Var(X̄ₙ)",vfracN(1/(l*l))],["E(min)","θ + "+vfracN(1/l)]],
     note:"Solid: one observation, θ plus an exponential with rate λ. Dotted: the minimum of n = "+n+", θ plus an exponential with rate nλ, squeezed against θ."};
 }};
VIZ["sprt-bounds"]={
 title:"Wald's SPRT boundaries on the likelihood-ratio scale",
 init:c=>({alpha:c.alpha||0.05,beta:c.beta||0.1}),
 controls:()=>[],
 draw(st){
   const a=st.alpha,b=st.beta,A=(1-b)/a,B=b/(1-a),lo=Math.log(B/3),hi=Math.log(A*3),TW=620,TH=170,L=30,R=TW-30;
   const X=v=>L+(R-L)*(Math.log(v)-lo)/(hi-lo),y=95;
   const mark=(v,lab,cls)=>'<line x1="'+X(v).toFixed(1)+'" y1="'+(y-26)+'" x2="'+X(v).toFixed(1)+'" y2="'+(y+26)+'" class="'+cls+'"/><text x="'+X(v).toFixed(1)+'" y="'+(y+52)+'" text-anchor="middle" class="vt vl">'+svgText(lab)+'</text>';
   const svg='<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="Likelihood ratio axis with the two SPRT boundaries">'+
     '<rect x="'+X(B).toFixed(1)+'" y="'+(y-18)+'" width="'+(X(A)-X(B)).toFixed(1)+'" height="36" fill="var(--accent)" fill-opacity=".12"/>'+
     '<line x1="'+L+'" y1="'+y+'" x2="'+R+'" y2="'+y+'" stroke="var(--line2)" stroke-width="2"/>'+
     mark(B,"B","vhline alt")+mark(1,"1","vmark3")+mark(A,"A","vhline")+
     '<text x="'+((X(B)+X(A))/2).toFixed(1)+'" y="'+(y-34)+'" text-anchor="middle" class="vt">continue</text>'+
     '<text x="'+L+'" y="'+(y-34)+'" class="vt">accept H₀</text><text x="'+R+'" y="'+(y-34)+'" text-anchor="end" class="vt">accept H₁</text></svg>';
   return {svg:svg,read:[["A ≈ (1 − β)/α",vfrac(A)],["B ≈ β/(1 − α)",vfrac(B)]],
     note:"The likelihood ratio L₁/L₀ is recomputed after every observation; sampling stops the first time it leaves the shaded band. The scale is logarithmic."};
 }};
VIZ["dw"]={
 title:"The Durbin–Watson statistic and the residual autocorrelation",
 init:c=>({rho:c.rho===undefined?0.25:c.rho}),
 controls:()=>[],
 draw(st){
   const r=st.rho,d=2*(1-r),TW=620,TH=170,L=40,R=TW-40,X=v=>L+(R-L)*v/4,y=90;
   let s='<rect x="'+L+'" y="'+(y-14)+'" width="'+(X(1.5)-L).toFixed(1)+'" height="28" fill="var(--accent)" fill-opacity=".14"/>'+
     '<rect x="'+X(2.5).toFixed(1)+'" y="'+(y-14)+'" width="'+(R-X(2.5)).toFixed(1)+'" height="28" fill="var(--ochre)" fill-opacity=".18"/>'+
     '<line x1="'+L+'" y1="'+y+'" x2="'+R+'" y2="'+y+'" stroke="var(--line2)" stroke-width="2"/>';
   [0,1,2,3,4].forEach(t=>{s+='<line x1="'+X(t)+'" y1="'+(y+14)+'" x2="'+X(t)+'" y2="'+(y+22)+'" stroke="var(--line2)"/><text x="'+X(t)+'" y="'+(y+46)+'" text-anchor="middle" class="vt">'+t+'</text>'});
   s+='<line x1="'+X(d).toFixed(1)+'" y1="'+(y-30)+'" x2="'+X(d).toFixed(1)+'" y2="'+(y+14)+'" class="vmark"/><circle cx="'+X(d).toFixed(1)+'" cy="'+y+'" r="7" class="vdot"/>'+
     '<text x="'+X(d).toFixed(1)+'" y="'+(y-38)+'" text-anchor="middle" class="vt vl">d</text>'+
     '<text x="'+L+'" y="'+(y-38)+'" class="vt">ρ &gt; 0</text><text x="'+R+'" y="'+(y-38)+'" text-anchor="end" class="vt">ρ &lt; 0</text>';
   return {svg:'<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="Number line from 0 to 4 with the Durbin-Watson statistic marked">'+s+'</svg>',
     read:[["ρ̂",(r<0?"−":"")+Math.abs(r).toFixed(2)],["d ≈ 2(1 − ρ̂)",d.toFixed(2)]],
     note:"d runs from 0 to 4: near 2 means no first-order autocorrelation, towards 0 positive, towards 4 negative."};
 }};
VIZ["projection"]={
 title:"Least squares as a projection: fitted values and residuals",
 init:c=>({n:c.n||20,k:c.k||3}),
 controls:()=>[],
 draw(st){
   const TW=620,TH=300,O=[150,235],Y=[400,40],H=[430,205];
   const pl='<polygon points="40,270 330,270 590,160 300,160" fill="var(--accent)" fill-opacity=".10" stroke="var(--accent)" stroke-opacity=".5"/>';
   const arr=(a,b,cls,col)=>'<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'" stroke="'+col+'" stroke-width="3" '+cls+' marker-end="url(#prarr)"/>';
   const svg='<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="The data vector, its projection onto the column space of X, and the perpendicular residual">'+
     '<defs><marker id="prarr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="var(--fg3)"/></marker></defs>'+pl+
     arr(O,Y,"","var(--fg2)")+arr(O,H,"","var(--accent)")+arr(H,Y,'stroke-dasharray="7 4"',"var(--ochre)")+
     '<path d="M'+(H[0]-2)+' '+(H[1]-22)+' L'+(H[0]-22)+' '+(H[1]-24)+' L'+(H[0]-20)+' '+(H[1]-2)+'" fill="none" stroke="var(--fg3)" stroke-width="2"/>'+
     '<text x="'+(Y[0]-14)+'" y="'+(Y[1]+8)+'" text-anchor="end" class="vt vl">y</text>'+
     '<text x="'+(H[0]+12)+'" y="'+(H[1]+30)+'" class="vt vl">ŷ = Py</text>'+
     '<text x="'+(Y[0]+40)+'" y="'+((Y[1]+H[1])/2)+'" class="vt vl">e = (Iₙ − P)y</text>'+
     '<text x="60" y="292" class="vt">column space of X</text></svg>';
   return {svg:svg,read:[["tr(P) = rank(P) = k",String(st.k)],["tr(Iₙ − P) = n − k",String(st.n-st.k)]],
     note:"P drops y onto the column space of X; Iₙ − P keeps the perpendicular part. The two pieces are orthogonal, and Iₙ − P removes Xβ entirely, so e = (Iₙ − P)u."};
 }};
VIZ["adj-r2"]={
 title:"Adjusted R² falls as more columns are fitted",
 init:c=>({r2:c.r2===undefined?0.55:c.r2,n:c.n||50,k:c.k||5}),
 controls:()=>[],
 draw(st){
   const r=st.r2,n=st.n,k=st.k,km=Math.min(n-2,Math.max(2*k,10)),f=x=>1-(1-r)*(n-1)/(n-x);
   const p=plot(f,1,km,{ymax:1,ymin:Math.max(-0.2,Math.min(f(km),r)-0.1)});
   const py=p.Y(r).toFixed(1);
   const svg='<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Adjusted R squared against the number of columns of X">'+
     axes(p,"columns of X (k)","adjusted R²",ticks(1,km,Math.min(km-1,6)).map(Math.round))+
     '<line x1="'+VP.l+'" y1="'+py+'" x2="'+(VW-VP.r)+'" y2="'+py+'" class="vhline"/><path d="'+p.d+'" class="vcurve"/>'+
     '<circle cx="'+p.X(k).toFixed(1)+'" cy="'+p.Y(f(k)).toFixed(1)+'" r="4" class="vdot"/>'+vline(p,k,"vmark","k = "+k)+'</svg>';
   return {svg:svg,read:[["R²",r.toFixed(2)],["(n − 1)/(n − k)",vfrac((n-1)/(n-k))],["1 − R²",(1-r).toFixed(2)],["adjusted R²",f(k).toFixed(3)]],
     note:"The dashed line is R² itself. With R² held fixed, every extra column of X lowers the adjusted value, by more as k approaches n."};
 }};

/* ---- charts for the worked maths, design and sampling questions (drawn at each question's own numbers) ---- */
// 0.4 stays 0.4; 1/3 stays a fraction
function vdec(x){const r=Math.round(x*1e4);return Math.abs(r-x*1e4)<1e-6?(x<0?"−":"")+String(+Math.abs(x).toFixed(4)):vfrac(x)}
VIZ["fcurve"]={
 title:"The function on its interval",
 init:c=>({c:c.c||[0,1],c2:c.c2||null,j:c.j===undefined?null:c.j,a:c.a===undefined?0:c.a,b:c.b===undefined?1:c.b,base:c.base||0,pts:c.pts||[],level:c.level||0}),
 controls:()=>[],
 draw(st){
   const vm=x=>vfrac(x).replace(/^-/,"−");
   const P=(k,x)=>k.reduce((s,v,i)=>s+v*Math.pow(x,i),0),D=(k,x)=>k.reduce((s,v,i)=>i?s+i*v*Math.pow(x,i-1):s,0),
     D2=(k,x)=>k.reduce((s,v,i)=>i>1?s+i*(i-1)*v*Math.pow(x,i-2):s,0),pw=st.c2&&st.j!==null;
   const g=x=>pw&&x>st.j?P(st.c2,x):P(st.c,x),f=x=>st.base?Math.pow(st.base,g(x)):g(x),a=st.a,b=st.b;
   const p0=plot(f,a,b),sp=(p0.ymax-p0.ymin)||1,o={ymin:p0.ymin-0.12*sp,ymax:p0.ymax+0.18*sp};
   const lab=x=>vm(x),fx=x=>st.base?(Math.abs(g(x)-Math.round(g(x)))<1e-9?vm(Math.pow(st.base,g(x))):st.base+"^("+vm(g(x))+")"):vm(f(x));
   let s,read=[];
   if(pw){const L=plot(x=>x<=st.j?f(x):null,a,b,o),R=plot(x=>x>st.j+1e-9?f(x):null,a,b,o);
     s=axes(L,"x","f(x)",ticks(a,b,4))+'<path d="'+L.d+'" class="vcurve"/><path d="'+R.d+'" class="vcurve"/>';
     const yl=P(st.c,st.j),yr=P(st.c2,st.j);
     s+='<circle cx="'+L.X(st.j).toFixed(1)+'" cy="'+L.Y(yl).toFixed(1)+'" r="4" class="vdot"/>';
     if(Math.abs(yl-yr)>1e-9)s+='<circle cx="'+L.X(st.j).toFixed(1)+'" cy="'+L.Y(yr).toFixed(1)+'" r="4" fill="var(--surface)" stroke="var(--ochre)" stroke-width="2"/>';
     s+=vline(L,st.j,"vmark","x = "+lab(st.j));
     if(st.level)s+='<line x1="'+L.X(a).toFixed(1)+'" y1="'+L.Y(f(a)).toFixed(1)+'" x2="'+L.X(b).toFixed(1)+'" y2="'+L.Y(f(b)).toFixed(1)+'" class="vhline"/>';
     const J=lab(st.j);
     read=[["f("+lab(a)+")",vm(f(a))],["f("+lab(b)+")",vm(f(b))],["left value at "+J,vm(yl)],["right value at "+J,vm(yr)],
       ["left slope at "+J,vm(D(st.c,st.j))],["right slope at "+J,vm(D(st.c2,st.j))]];
   }else{const p=plot(f,a,b,o);
     s=axes(p,"x","f(x)",ticks(a,b,4))+'<path d="'+p.d+'" class="vcurve"/>';
     if(st.level)s+='<line x1="'+p.X(a).toFixed(1)+'" y1="'+p.Y(f(a)).toFixed(1)+'" x2="'+p.X(b).toFixed(1)+'" y2="'+p.Y(f(b)).toFixed(1)+'" class="vhline"/>';
     read=[["f("+lab(a)+")",fx(a)],["f("+lab(b)+")",fx(b)]];
     st.pts.forEach(x=>{s+=vline(p,x,"vmark","x = "+lab(x))+'<circle cx="'+p.X(x).toFixed(1)+'" cy="'+p.Y(f(x)).toFixed(1)+'" r="5" class="vdot"/>';
       read.push(["f("+lab(x)+")",fx(x)]);
       if(st.base)read.push(["exponent at x = "+lab(x),vm(g(x))]);
       else read.push(["f′("+lab(x)+")",vm(D(st.c,x))],["f″("+lab(x)+")",vm(D2(st.c,x))]);});
   }
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Graph of the function on its interval with the key points marked">'+s+'</svg>',read:read,
     note:pw?"The two pieces meet at x = "+lab(st.j)+(st.level?". The dashed line joins the two end values.":".")+" A jump shows as an open circle; a corner shows as a sudden change of slope.":
       st.base?"The base is above 1, so the curve rises and falls with its exponent.":st.level?"The dashed line joins the two end values. Where the tangent is flat inside the interval, f′ = 0.":"Marked: the points where the tangent is flat."};
 }};
VIZ["anova-split"]={
 title:"How the total splits into its sources",
 init:c=>({ss:c.ss||null,df:c.df||[3,16]}),
 controls:()=>[],
 draw(st){
   const names=st.df.length===3?["Treatments","Blocks","Error"]:["Treatments","Error"],cols=["var(--accent)","var(--ochre)","var(--fg3)"],
     cl=names.length===3?cols:[cols[0],cols[2]],TW=620,L=70,R=TW-14,rows=[];
   if(st.ss)rows.push(["SS",st.ss]);rows.push(["df",st.df]);
   const TH=44*rows.length+64;let s="";
   rows.forEach(([lb,v],r)=>{const y=14+r*44,tot=v.reduce((u,w)=>u+w,0);let x=L;
     s+='<text x="'+(L-10)+'" y="'+(y+24)+'" text-anchor="end" class="vt">'+lb+'</text>';
     v.forEach((w,i)=>{const wd=(R-L)*w/tot;s+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+Math.max(wd-2,1).toFixed(1)+'" height="34" fill="'+cl[i]+'" fill-opacity="'+(i===v.length-1?.28:.55)+'"/>';
       const t=vdec(w);if(wd>t.length*14+8)s+='<text x="'+(x+wd/2).toFixed(1)+'" y="'+(y+24)+'" text-anchor="middle" class="vt">'+t+'</text>';x+=wd;});});
   let lx=L;const ly=TH-16;
   names.forEach((n,i)=>{s+='<rect x="'+lx+'" y="'+(ly-13)+'" width="14" height="14" fill="'+cl[i]+'" fill-opacity="'+(i===names.length-1?.28:.55)+'"/><text x="'+(lx+20)+'" y="'+ly+'" class="vt">'+n+'</text>';lx+=n.length*12+56;});
   const d=st.df,read=[["total df",String(d.reduce((u,w)=>u+w,0))],["error df",String(d[d.length-1])]];
   if(st.ss){const ms=st.ss.map((v,i)=>v/d[i]);read.push(["MS treatments",vdec(ms[0])]);if(ms.length===3)read.push(["MS blocks",vdec(ms[1])]);
     read.push(["MS error",vdec(ms[ms.length-1])],["F = MS treatments / MS error",(ms[0]/ms[ms.length-1]).toFixed(4)]);}
   return {svg:'<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="Bars showing how the total sum of squares and degrees of freedom split into their sources">'+s+'</svg>',read:read,
     note:"Each mean square is its slice of SS divided by its slice of df; the error slice is whatever is left of the total."};
 }};
VIZ["alloc"]={
 title:"Proportional against Neyman allocation",
 init:c=>({N:c.N||[150,350],S:c.S||[2,2],n:c.n||50}),
 controls:()=>[],
 draw(st){
   const N=st.N,S=st.S,n=st.n,NS=N.map((v,i)=>v*S[i]),sN=N.reduce((u,v)=>u+v,0),sNS=NS.reduce((u,v)=>u+v,0),
     prop=N.map(v=>n*v/sN),ney=NS.map(v=>n*v/sNS),TW=620,L=180,R=TW-14,TH=170,cl=["var(--accent)","var(--ochre)"];
   let s="";
   [["Proportional",prop],["Neyman",ney]].forEach(([lb,v],r)=>{const y=14+r*50;let x=L;
     s+='<text x="'+(L-10)+'" y="'+(y+25)+'" text-anchor="end" class="vt">'+lb+'</text>';
     v.forEach((w,i)=>{const wd=(R-L)*w/n;s+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+Math.max(wd-2,1).toFixed(1)+'" height="36" fill="'+cl[i]+'" fill-opacity=".45"/>';
       const t=vdec(w);if(wd>t.length*14+8)s+='<text x="'+(x+wd/2).toFixed(1)+'" y="'+(y+25)+'" text-anchor="middle" class="vt">'+t+'</text>';x+=wd;});});
   s+='<rect x="'+L+'" y="'+(TH-29)+'" width="14" height="14" fill="'+cl[0]+'" fill-opacity=".45"/><text x="'+(L+20)+'" y="'+(TH-16)+'" class="vt">stratum 1</text>'+
     '<rect x="'+(L+170)+'" y="'+(TH-29)+'" width="14" height="14" fill="'+cl[1]+'" fill-opacity=".45"/><text x="'+(L+190)+'" y="'+(TH-16)+'" class="vt">stratum 2</text>';
   return {svg:'<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="Two bars splitting the sample between the strata, by proportional and by Neyman allocation">'+s+'</svg>',
     read:[["N₁S₁",vdec(NS[0])],["N₂S₂",vdec(NS[1])],["n₁ Neyman",vdec(ney[0])],["n₂ Neyman",vdec(ney[1])],["n₁ proportional",vdec(prop[0])],["n₂ proportional",vdec(prop[1])]],
     note:"Proportional allocation splits n by Nₕ; Neyman splits it by NₕSₕ, so the more variable stratum gets more units. With equal Sₕ the two bars coincide."};
 }};
VIZ["lahiri"]={
 title:"Lahiri's accept–reject grid",
 init:c=>({X:c.X||[2,5,3,8,2],i:c.i||1}),
 controls:()=>[],
 draw(st){
   const X=st.X,N=X.length,M=Math.max(...X),k=st.i-1,TW=620,TH=250,L=60,R=TW-20,T=14,B=TH-44,cw=(R-L)/N,ch=(B-T)/M;let s="";
   for(let j=0;j<N;j++)for(let m=1;m<=M;m++){const acc=m<=X[j],y=B-m*ch;
     s+='<rect x="'+(L+j*cw+1).toFixed(1)+'" y="'+(y+1).toFixed(1)+'" width="'+(cw-2).toFixed(1)+'" height="'+Math.max(ch-2,1).toFixed(1)+'" fill="'+(acc?(j===k?"var(--ochre)":"var(--accent)"):"var(--line2)")+'" fill-opacity="'+(acc?(j===k?.75:.35):.25)+'"/>';}
   for(let j=0;j<N;j++)s+='<text x="'+(L+(j+.5)*cw).toFixed(1)+'" y="'+(B+24)+'" text-anchor="middle" class="vt">'+(j+1)+'</text>';
   s+='<text x="'+((L+R)/2)+'" y="'+(TH-2)+'" text-anchor="middle" class="vt">unit</text>'+
     '<text x="'+(L-10)+'" y="'+(B-ch*M+16)+'" text-anchor="end" class="vt">M = '+M+'</text><text x="'+(L-10)+'" y="'+B+'" text-anchor="end" class="vt">1</text>';
   const sum=X.reduce((u,v)=>u+v,0);
   return {svg:'<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="Grid of N units by M numbers; a pair is accepted when the number is at most the unit size">'+s+'</svg>',
     read:[["Xᵢ",String(X[k])],["N × M",String(N*M)],["ΣXⱼ",String(sum)],["one trial accepts unit i",vfrac(X[k]/(N*M))],["a trial accepts some unit",vfrac(sum/(N*M))],["P(unit i on a draw)",vdec(X[k]/sum)]],
     note:"Each trial picks one of the N × M cells at random; shaded cells are accepted. Rejected trials are repeated, so a completed draw lands on unit i with probability Xᵢ/ΣXⱼ."};
 }};

/* ---- charts for the worked June 2026 paper questions ---- */
VIZ["scree"]={
 title:"Eigenvalues and the share of variance each carries",
 init:c=>({ev:c.ev||[2,0.5,0.5]}),
 controls:()=>[],
 draw(st){
   const ev=st.ev,p=ev.length,tot=ev.reduce((u,v)=>u+v,0),TW=620,TH=230,L=50,R=TW-20,T=40,B=TH-40,mx=Math.max(...ev),bw=(R-L)/p;let s="";
   s+='<line x1="'+L+'" y1="'+B+'" x2="'+R+'" y2="'+B+'" stroke="var(--line2)"/>';
   ev.forEach((v,i)=>{const h=(B-T)*v/mx,x=L+i*bw+bw*0.18,w=bw*0.64;
     s+='<rect x="'+x.toFixed(1)+'" y="'+(B-h).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h.toFixed(1)+'" fill="'+(i?"var(--accent)":"var(--ochre)")+'" fill-opacity="'+(i?.35:.7)+'"/>'+
       '<text x="'+(x+w/2).toFixed(1)+'" y="'+(B-h-8).toFixed(1)+'" text-anchor="middle" class="vt">'+vdec(v)+'</text>'+
       '<text x="'+(x+w/2).toFixed(1)+'" y="'+(B+24)+'" text-anchor="middle" class="vt">λ'+"₁₂₃₄₅₆₇₈₉"[i]+'</text>';});
   const pc=x=>(+(100*x).toFixed(1))+"%";
   return {svg:'<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="Bar chart of the eigenvalues in decreasing order">'+s+'</svg>',
     read:[["λ₁",vdec(ev[0])],["trace = sum of eigenvalues",vdec(tot)],["share of λ₁",pc(ev[0]/tot)],["share of λ₁ + λ₂",pc((ev[0]+(ev[1]||0))/tot)]],
     note:"Each principal component's variance is its eigenvalue; its share of the total variability is that eigenvalue over the trace."};
 }};
VIZ["binom-test"]={
 title:"Size and power of a binomial test",
 init:c=>({n:c.n||5,p0:c.p0===undefined?0.5:c.p0,p1:c.p1===undefined?0.75:c.p1,c:c.c===undefined?4:c.c}),
 controls:()=>[],
 draw(st){
   const n=st.n,lg=k=>{let s=0;for(let i=2;i<=k;i++)s+=Math.log(i);return s},pmf=(k,p)=>Math.exp(lg(n)-lg(k)-lg(n-k)+k*Math.log(p)+(n-k)*Math.log(1-p));
   const P0=[],P1=[];for(let k=0;k<=n;k++){P0.push(pmf(k,st.p0));P1.push(pmf(k,st.p1))}
   const TW=620,TH=270,L=50,R=TW-20,T=44,B=TH-70,mx=Math.max(...P0,...P1),cw=(R-L)/(n+1);let s="";
   s+='<rect x="'+(L+st.c*cw).toFixed(1)+'" y="'+T+'" width="'+(R-L-st.c*cw).toFixed(1)+'" height="'+(B-T)+'" fill="var(--bad)" fill-opacity=".07"/>';
   for(let k=0;k<=n;k++){const x=L+k*cw,w=cw*0.36,h0=(B-T)*P0[k]/mx,h1=(B-T)*P1[k]/mx;
     s+='<rect x="'+(x+cw*0.12).toFixed(1)+'" y="'+(B-h0).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h0.toFixed(1)+'" fill="var(--accent)" fill-opacity=".55"/>'+
       '<rect x="'+(x+cw*0.52).toFixed(1)+'" y="'+(B-h1).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h1.toFixed(1)+'" fill="var(--ochre)" fill-opacity=".75"/>'+
       '<text x="'+(x+cw/2).toFixed(1)+'" y="'+(B+26)+'" text-anchor="middle" class="vt">'+k+'</text>';}
   s+='<line x1="'+L+'" y1="'+B+'" x2="'+R+'" y2="'+B+'" stroke="var(--line2)"/><text x="'+(R-4)+'" y="'+(T-14)+'" text-anchor="end" class="vt">reject H₀</text>'+
     '<text x="'+((L+R)/2)+'" y="'+(TH-8)+'" text-anchor="middle" class="vt">number of successes</text>';
   let a=0,b=0;for(let k=st.c;k<=n;k++){a+=P0[k];b+=P1[k]}
   const both=x=>{const f=vfrac(x),d=vdec(x);return f===d||d.indexOf("/")>=0?f:f+" = "+d};
   return {svg:'<svg viewBox="0 0 '+TW+' '+TH+'" class="viz" role="img" aria-label="Binomial probabilities under the null and the alternative, with the rejection region shaded">'+s+'</svg>',
     read:[["p under H₀",vdec(st.p0)],["p under H₁",vdec(st.p1)],["size = P(reject | H₀)",both(a)],["power = P(reject | H₁)",both(b)]],
     note:"Left bar of each pair: H₀; right bar: H₁. Size adds the H₀ bars in the shaded region, power adds the H₁ bars there."};
 }};

/* ---- charts for estimation questions: move the sample size or θ, or press Play ---- */
/* Each estimator in a question, by its average and its spread at sample size n, against the value it should hit.
   v: the target value; t: its name; rows(n): [label, mean, standard deviation]. The numbers are exact formulas;
   tests/explain.test.js re-derives every one of them by simulation. */
// A question names its row by position (viz.k = 1 for the first), so add new ones at the end.
const c4n=n=>Math.sqrt(2/(n-1))*Math.exp(lgamma(n/2)-lgamma((n-1)/2));
const maxU=n=>[n/(n+1),Math.sqrt(n/((n+1)*(n+1)*(n+2)))];
const ESTK={
  "power-mean":{t:"1/θ",v:0.5,lo:3,rows:n=>[["A: −(1/n)∑ ln Xᵢ",0.5,0.5/Math.sqrt(n)],["B: −n/(∑ ln Xᵢ)",2*n/(n-1),2*n/((n-1)*Math.sqrt(n-2))],["C: −(n − 1)/(∑ ln Xᵢ)",2,2/Math.sqrt(n-2)],["D: −(2/n)∑ ln Xᵢ",1,1/Math.sqrt(n)]]},
  "shift-min":{t:"θ",v:1,lo:2,rows:n=>[["X̄",2,1/Math.sqrt(n)],["X₍₁₎",1+1/n,1/n],["X₍₁₎ − 1/n",1,1/n]]},
  "two-n":{t:"μ",v:1,lo:2,rows:n=>[["T₁: n values ÷ n",1,1/Math.sqrt(n)],["T₂: 2n values ÷ n",2,Math.sqrt(2/n)],["T₃: n odd values ÷ n",1,1/Math.sqrt(n)]]},
  "pair-var":{t:"σ²",v:1,lo:2,rows:n=>[["1: squared pair gaps ÷ n",2,Math.sqrt(8/n)],["2: ∑(Xᵢ − X̄)²/n",(n-1)/n,Math.sqrt(2*(n-1))/n],["3: ∑Xᵢ²/n",1,Math.sqrt(2/n)],["4: ∑(Xᵢ − X̄)²/(n − 1)",1,Math.sqrt(2/(n-1))]]},
  "known-mean":{t:"σ²",v:1,lo:2,rows:n=>[["A: ∑Xᵢ²/n",1,Math.sqrt(2/n)],["B: ∑Xᵢ²/(n − 1)",n/(n-1),Math.sqrt(2*n)/(n-1)],["C: ∑(Xᵢ − X̄)²/n",(n-1)/n,Math.sqrt(2*(n-1))/n],["D: ∑(Xᵢ − X̄)²/(n − 1)",1,Math.sqrt(2/(n-1))]]},
  "var-div":{t:"σ²",v:1,lo:2,rows:n=>[["divide by n − 1",1,Math.sqrt(2/(n-1))],["divide by n",(n-1)/n,Math.sqrt(2*(n-1))/n],["divide by n + 1",(n-1)/(n+1),Math.sqrt(2*(n-1))/(n+1)]]},
  "square-div":{t:"σ²",v:1,lo:2,rows:n=>[["C = 1/(n − 1)",n/(n-1),Math.sqrt(2*n)/(n-1)],["C = 1/n",1,Math.sqrt(2/n)],["C = 1/(n + 1)",n/(n+1),Math.sqrt(2*n)/(n+1)],["C = 1/(n + 2)",n/(n+2),Math.sqrt(2*n)/(n+2)]]},
  "circle":{t:"πR²",v:4*Math.PI,lo:2,rows:n=>{const b=4*4/n+2/(n*n),p=Math.PI;return [["A: πX̄²",p*(4+1/n),p*Math.sqrt(b)],["B: (π/n)∑Xᵢ²",p*5,p*Math.sqrt(18/n)],["C: π[∑Xᵢ²/n − s²]",p*4,p*Math.sqrt(b+2/((n-1)*n*n))],["D: π(X̄² − s²)",p*(3+1/n),p*Math.sqrt(b+2/(n-1))]]}},
  "max-third":{t:"θ",v:1,lo:1,rows:n=>{const m=maxU(n);return [["max/3",m[0],m[1]],["(n + 1)/n × max/3",1,m[1]*(n+1)/n]]}},
  "max-shift":{t:"θ",v:2,lo:1,rows:n=>{const m=maxU(n);return [["max",3*m[0],3*m[1]],["max − 1",3*m[0]-1,3*m[1]]]}},
  "min-max-unit":{t:"θ",v:1,lo:1,rows:n=>{const m=maxU(n);return [["min",1+1/(n+1),m[1]],["max",1+m[0],m[1]]]}},
  "root-var":{t:"σ",v:1,lo:2,rows:n=>[["S",c4n(n),Math.sqrt(1-c4n(n)*c4n(n))],["S² (aims at σ² = 1)",1,Math.sqrt(2/(n-1))]]},
  "exp-rate":{t:"θ",v:1,lo:3,rows:n=>[["1/X̄",n/(n-1),n/((n-1)*Math.sqrt(n-2))],["(n − 1)/(nX̄)",1,1/Math.sqrt(n-2)]]},
  "gamma-rate":{t:"λ",v:1,lo:2,rows:n=>[["(2/n)∑(1/Xᵢ)",1,1/Math.sqrt(n)],["3n/∑Xᵢ",3*n/(3*n-1),3*n/((3*n-1)*Math.sqrt(3*n-2))]]},
  "cut-zero":{t:"μ",v:0.2,lo:1,rows:n=>{const r=Math.sqrt(n),h=0.2*r,f=Math.exp(-h*h/2)/Math.sqrt(2*Math.PI),e=0.2*nphi(h)+f/r,e2=(0.04+1/n)*nphi(h)+0.2*f/r;return [["X̄",0.2,1/r],["max(X̄, 0)",e,Math.sqrt(e2-e*e)]]}},
  "noisy":{t:"μ",v:0,lo:1,rows:n=>{let h=0;for(let i=1;i<=n;i++)h+=1/i;return [["X̄ₙ",0,Math.sqrt((n+1)/(2*n))],["Sₙ (weights 1/i)",0,1/Math.sqrt(h)]]}}
};
VIZ["est-compare"]={
 shows:r=>r.map(x=>String(x[0])).filter(x=>x!=="target"&&x!=="your θ"&&x!=="your N"),
 title:"Where each estimator lands",
 legend:"Dot: the average over many samples, green if it is on the target. Bar: one standard deviation each way.",
 init:c=>{const k=Object.keys(ESTK)[c.k-1];return {k:k,n:Math.max(c.n||8,ESTK[k].lo)}},
 controls:st=>[{k:"n",label:"sample size n",min:ESTK[st.k].lo,max:120,step:1,val:st.n,fmt:v=>v}],
 draw(st){
   const E=ESTK[st.k],n=st.n,R=E.rows(n),all=E.rows(E.lo).concat(E.rows(Math.max(8,E.lo)));
   let a=E.v,b=E.v;all.forEach(r=>{const w=Math.min(r[2],1.2*Math.max(Math.abs(E.v),0.5));a=Math.min(a,r[1]-w);b=Math.max(b,r[1]+w)});
   const pad=(b-a)*0.04;a-=pad;b+=pad;
   const L=14,VB=400,W=VB-14,H=26+R.length*44,X=x=>L+(W-L)*(Math.min(Math.max(x,a),b)-a)/(b-a),tx=X(E.v).toFixed(1);
   let s='<svg viewBox="0 0 '+VB+' '+(H+4)+'" class="viz vsmall" role="img" aria-label="Average and spread of each estimator against the target">'+
     '<line x1="'+tx+'" y1="20" x2="'+tx+'" y2="'+H+'" class="vmark"/><text x="'+tx+'" y="13" text-anchor="middle" class="vt vl">target '+svgText(E.t)+'</text>';
   R.forEach((r,i)=>{const y=56+i*44,hit=Math.abs(r[1]-E.v)<1e-9;
     s+='<text x="'+L+'" y="'+(y-14)+'" class="vt" style="fill:var(--fg);paint-order:stroke;stroke:var(--surface);stroke-width:5px">'+svgText(r[0])+'</text><line x1="'+X(r[1]-r[2]).toFixed(1)+'" y1="'+y+'" x2="'+X(r[1]+r[2]).toFixed(1)+'" y2="'+y+'" stroke="var(--line2)" stroke-width="7" stroke-linecap="round"/>'+
       '<circle cx="'+X(r[1]).toFixed(1)+'" cy="'+y+'" r="6" fill="'+(hit?"var(--ok)":"var(--bad)")+'"/>'});
   return {svg:s+'</svg>',read:R.map(r=>[r[0],vdec4(r[1])+" ± "+vdec4(r[2])]).concat([["target",vdec4(E.v)]]),
     note:"Dot: the average over many samples. Bar: one standard deviation each way. Green dots sit exactly on the target."};
 }};
function vdec4(x){return (x<0?"−":"")+String(+Math.abs(x).toFixed(3))}

/* A distribution that lives on a window (a₁θ + b₁, a₂θ + b₂). Slide θ: the window must cover every observation, and among
   the windows that do, the likelihood is (its size)⁻ⁿ. cube = 1 is the density (1 + x²)/[3θ(1 + θ²)]; pw is the power of the size. */
VIZ["window-mle"]={
 shows:r=>r.map(x=>String(x[0])).filter(x=>x!=="target"&&x!=="your θ"&&x!=="your N"),
 title:"Slide the window over the data",
 init:c=>({X:c.X||[1,2,3],a1:c.a1||0,b1:c.b1||0,a2:c.a2===undefined?1:c.a2,b2:c.b2||0,cube:c.cube||0,pw:c.pw||1,from:c.from===undefined?0:c.from,to:c.to||10,th:c.th===undefined?1:c.th,step:c.step||0.05}),
 controls:st=>[{k:"th",label:"candidate θ",min:st.from,max:st.to,step:st.step,val:st.th,fmt:v=>+(+v).toFixed(2)}],
 draw(st){
   const lo=t=>st.a1*t+st.b1,hi=t=>st.a2*t+st.b2,mn=Math.min(...st.X),mx=Math.max(...st.X),n=st.X.length,e=1e-9;
   const size=t=>st.cube?3*t*(1+t*t):hi(t)-lo(t),ok=t=>hi(t)>lo(t)&&lo(t)<=mn+e&&hi(t)>=mx-e;
   // the θ allowed by the data, as an interval: each end of the window gives one linear condition
   let tL=st.from,tH=st.to;const cond=(a,b,up)=>{if(!a)return;const v=b/a;if((a>0)===up)tH=Math.min(tH,v);else tL=Math.max(tL,v)};
   cond(st.a1,mn-st.b1,true);cond(st.a2,mx-st.b2,false);
   const flat=Math.abs(size(tL)-size(tH))<1e-9,best=flat?null:(size(tL)<size(tH)?tL:tH),ref=size(flat?tL:best);
   const L=t=>ok(t)?Math.pow(ref/size(t),n*st.pw):0,t=st.th,A=ok(t);
   const x0=Math.min(mn,lo(st.from),lo(st.to)),x1=Math.max(mx,hi(st.from),hi(st.to)),pd=(x1-x0)*0.03;
   const X=x=>VP.l+(VW-VP.l-VP.r)*(x-x0+pd)/(x1-x0+2*pd),wl=X(Math.min(lo(t),hi(t))),wr=X(Math.max(lo(t),hi(t)));
   const p=plot(L,st.from,st.to,{ymin:0,ymax:1.2}),off=78,col=A?"var(--ok)":"var(--bad)";
   let s='<svg viewBox="0 0 '+VW+' '+(VH+off)+'" class="viz" role="img" aria-label="A window over the data and the likelihood of theta">'+
     '<text x="'+VP.l+'" y="12" class="vt">the data, and the window for your θ</text>'+
     '<rect x="'+wl.toFixed(1)+'" y="22" width="'+Math.max(1,wr-wl).toFixed(1)+'" height="30" rx="4" fill="'+col+'" fill-opacity=".16" stroke="'+col+'"/>'+
     '<line x1="'+VP.l+'" y1="37" x2="'+(VW-VP.r)+'" y2="37" stroke="var(--line2)"/>'+
     st.X.map(x=>{const inb=x>=lo(t)-e&&x<=hi(t)+e;return '<circle cx="'+X(x).toFixed(1)+'" cy="37" r="5" fill="'+(inb?"var(--accent)":"var(--bad)")+'"/>'}).join("")+
     '<text x="'+wl.toFixed(1)+'" y="66" text-anchor="middle" class="vt">'+vdec4(lo(t))+'</text><text x="'+wr.toFixed(1)+'" y="66" text-anchor="middle" class="vt">'+vdec4(hi(t))+'</text>'+
     '<g transform="translate(0 '+off+')">'+axes(p,"candidate θ","likelihood ÷ its peak",ticks(st.from,st.to,6))+'<path d="'+p.d+'" class="vcurve"/>'+
     (best===null?"":vline(p,best,"vmark","θ̂ = "+vdec4(best)))+
     '<circle cx="'+p.X(t).toFixed(1)+'" cy="'+p.Y(L(t)).toFixed(1)+'" r="5" class="vdot"/></g></svg>';
   return {svg:s,read:[["your θ",vdec4(t)],["window",vdec4(lo(t))+" to "+vdec4(hi(t))],["covers all the data?",A?"yes":"no, so the likelihood is 0"],["allowed θ",vdec4(tL)+" to "+(tH>=st.to?"any larger value":vdec4(tH))],
     ["best θ",best===null?"every allowed value ties":vdec4(best)]],note:""};
 }};

/* L(θ) ∝ θᵃ(1 − kθ)ᵇ, with its peak at a/[k(a + b)] */
VIZ["power-lik"]={
 shows:r=>r.map(x=>String(x[0])).filter(x=>x!=="target"&&x!=="your θ"&&x!=="your N"),
 title:"The likelihood of θ",
 init:c=>({a:c.a||1,b:c.b||1,k:c.k||1,th:c.th===undefined?0.3:c.th}),
 controls:st=>[{k:"th",label:"candidate θ",min:0.01,max:0.99,step:0.01,val:st.th,fmt:v=>(+v).toFixed(2)}],
 draw(st){
   const l=t=>st.a*Math.log(t)+st.b*Math.log(1-st.k*t),pk=st.a/(st.k*(st.a+st.b)),f=t=>Math.exp(l(t)-l(pk)),p=plot(f,0.001,0.999,{ymin:0,ymax:1.2}),t=st.th;
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Likelihood curve with its peak">'+axes(p,"candidate θ","likelihood ÷ its peak",ticks(0,1,5))+
     '<path d="'+p.d+'" class="vcurve"/>'+vline(p,pk,"vmark","peak "+vdec4(pk))+'<circle cx="'+p.X(t).toFixed(1)+'" cy="'+p.Y(f(t)).toFixed(1)+'" r="5" class="vdot"/></svg>',
     read:[["your θ",(+t).toFixed(2)],["likelihood ÷ peak",(100*f(t)).toFixed(1)+"%"],["peak at",vfrac(pk)]],note:""};
 }};

/* Capture–recapture: x marked in n drawn from N, m of them marked */
VIZ["hyper-lik"]={
 shows:r=>r.map(x=>String(x[0])).filter(x=>x!=="target"&&x!=="your θ"&&x!=="your N"),
 title:"The likelihood of N",
 init:c=>({m:c.m||40,n:c.n||30,x:c.x||10,N:c.N||90}),
 controls:st=>[{k:"N",label:"candidate N",min:st.m+st.n-st.x,max:260,step:1,val:st.N,fmt:v=>v}],
 draw(st){
   const C=(a,b)=>lgamma(a+1)-lgamma(b+1)-lgamma(a-b+1),l=N=>C(N-st.m,st.n-st.x)-C(N,st.n),pk=Math.floor(st.m*st.n/st.x),lo=st.m+st.n-st.x;
   const f=N=>Math.exp(l(N)-l(pk)),p=plot(f,lo,260,{ymin:0,ymax:1.25}),N=st.N,r=(N+1-st.m)*(N+1-st.n)/((N+1-st.m-st.n+st.x)*(N+1));
   const tie=Math.abs(l(pk)-l(pk-1))<1e-9;
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Likelihood of the population size">'+axes(p,"candidate N","likelihood ÷ its peak",ticks(lo,260,5).map(Math.round))+
     '<path d="'+p.d+'" class="vcurve"/>'+vline(p,pk,"vmark",tie?(pk-1)+" and "+pk+" tie":"peak "+pk)+'<circle cx="'+p.X(N).toFixed(1)+'" cy="'+p.Y(f(N)).toFixed(1)+'" r="5" class="vdot"/></svg>',
     read:[["your N",String(N)],["likelihood ÷ peak",(100*f(N)).toFixed(2)+"%"],["L(N + 1)/L(N)",r.toFixed(4)+(Math.abs(r-1)<1e-9?" (level)":r>1?" (still rising)":" (falling)")]],note:""};
 }};

/* Points with their least-squares line; a second group is fitted on its own and pooled with the first */
VIZ["scatter-fit"]={
 shows:r=>r.map(x=>String(x[0])).filter(x=>x!=="target"&&x!=="your θ"&&x!=="your N"),
 title:"The points and the fitted line",
 init:c=>({x:c.x||[0,1],y:c.y||[0,1],x2:c.x2||[],y2:c.y2||[]}),
 controls:()=>[],
 draw(st){
   const fit=(x,y)=>{const n=x.length,mx=x.reduce((a,b)=>a+b,0)/n,my=y.reduce((a,b)=>a+b,0)/n;let sxy=0,sxx=0;x.forEach((v,i)=>{sxy+=(v-mx)*(y[i]-my);sxx+=(v-mx)*(v-mx)});const b=sxy/sxx;return {a:my-b*mx,b:b}};
   const two=st.x2.length>1,ax=st.x.concat(st.x2),ay=st.y.concat(st.y2),x0=Math.min(...ax),x1=Math.max(...ax),d=(x1-x0)*0.08,y0=Math.min(0,...ay),y1=Math.max(...ay),q=fit(ax,ay);
   const p=plot(()=>0,x0-d,x1+d,{ymin:y0-(y1-y0)*0.05,ymax:y1+(y1-y0)*0.15});
   const line=(f,a,b,c,w)=>'<line x1="'+p.X(a).toFixed(1)+'" y1="'+p.Y(f.a+f.b*a).toFixed(1)+'" x2="'+p.X(b).toFixed(1)+'" y2="'+p.Y(f.a+f.b*b).toFixed(1)+'" stroke="'+c+'" stroke-width="2"'+(w?' stroke-dasharray="6 5"':"")+'/>';
   const dots=(x,y,c)=>x.map((v,i)=>'<circle cx="'+p.X(v).toFixed(1)+'" cy="'+p.Y(y[i]).toFixed(1)+'" r="5" fill="'+c+'"/>').join("");
   const f1=fit(st.x,st.y),f2=two?fit(st.x2,st.y2):null;
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Scatter of the points with fitted lines">'+axes(p,"x","y",(k=>Array.from({length:Math.floor((x1-x0)/k)+1},(_,i)=>x0+i*k))(Math.max(1,Math.ceil((x1-x0)/6))))+
     (two?line(f1,x0-d,Math.max(...st.x)+d,"var(--accent)")+line(f2,Math.min(...st.x2)-d,x1+d,"var(--ok)")+line(q,x0,x1,"var(--bad)",1):line(q,x0-d,x1+d,"var(--accent)"))+
     dots(st.x,st.y,"var(--accent)")+dots(st.x2,st.y2,"var(--ok)")+'</svg>',
     read:two?[["slope in set 1",vdec4(f1.b)],["slope in set 2",vdec4(f2.b)],["slope of all points together",vdec4(q.b)]]:[["slope",vdec4(q.b)],["height at x = 0",vdec4(q.a)]],note:""};
 }};

/* ---- charts for probability questions: a count, a density, and causes with an observed event ----
   Each readout row has a third entry, the plain number, so that tests/explain.test.js can hold it against the keyed answer.
   Numbers may be written as fractions in the seed ("1/3"). */
function vnum(x){if(typeof x==="number")return x;const m=String(x).split("/");return m.length===2?+m[0]/+m[1]:+x}
/* four decimals, or three figures for a small number, which must not read as 0 */
function vtiny(x){const y=Math.abs(x);return y>1e-9&&y<0.001?x.toFixed(2-Math.floor(Math.log10(y))).replace(/0+$/,""):String(+x.toFixed(4))}
function vval(x){const f=vfrac(x);return (Math.abs(x)>1e-9&&Math.abs(x)<0.001?vtiny(x):f.indexOf("/")<0?f:f.length>9?vtiny(x):f+" = "+vtiny(x)).replace(/-/g,"−")}
const VDIST={
 // n, p: the number of successes in n trials
 binom:{name:"binomial",par:[["n","number of trials n",1,40,1],["p","chance of success p",0.02,0.98,0.01]],lo:()=>0,hi:a=>a[0],f:(k,a)=>binpmf(k,a[0],a[1]),mean:a=>a[0]*a[1],vari:a=>a[0]*a[1]*(1-a[1])},
 pois:{name:"Poisson",par:[["l","mean λ",0.1,12,0.1]],lo:()=>0,hi:a=>Math.ceil(a[0]+5*Math.sqrt(a[0])+3),open:1,f:(k,a)=>Math.exp(-a[0]+k*Math.log(a[0])-lgamma(k+1)),mean:a=>a[0],vari:a=>a[0]},
 // trials up to and including the r-th success
 nbin:{name:"trials to the r-th success",par:[["r","successes wanted r",1,8,1],["p","chance of success p",0.05,0.95,0.01]],lo:a=>a[0],hi:a=>Math.ceil(a[0]/a[1]+4.5*Math.sqrt(a[0]*(1-a[1]))/a[1])+2,open:1,f:(k,a)=>k<a[0]?0:Math.exp(lchoose(k-1,a[0]-1)+a[0]*Math.log(a[1])+(k-a[0])*Math.log(1-a[1])),mean:a=>a[0]/a[1],vari:a=>a[0]*(1-a[1])/a[1]/a[1]},
 // failures before the r-th success
 fails:{name:"failures before the r-th success",par:[["r","successes wanted r",1,8,1],["p","chance of success p",0.05,0.95,0.01]],lo:()=>0,hi:a=>Math.ceil(a[0]*(1-a[1])/a[1]+4.5*Math.sqrt(a[0]*(1-a[1]))/a[1])+2,open:1,f:(k,a)=>Math.exp(lchoose(k+a[0]-1,k)+a[0]*Math.log(a[1])+k*Math.log(1-a[1])),mean:a=>a[0]*(1-a[1])/a[1],vari:a=>a[0]*(1-a[1])/a[1]/a[1]},
 // a: one chance for each independent event; the count of events that happen
 events:{name:"number of independent events that happen",par:[],lo:()=>0,hi:a=>a.length,f:(k,a)=>{let d=[1];a.forEach(p=>{const e=Array(d.length+1).fill(0);d.forEach((x,i)=>{e[i]+=x*(1-p);e[i+1]+=x*p});d=e});return d[k]||0},mean:a=>a.reduce((s,p)=>s+p,0),vari:a=>a.reduce((s,p)=>s+p*(1-p),0)},
 // n drawn without replacement from N of which K are special
 hyper:{name:"hypergeometric",par:[],lo:a=>Math.max(0,a[2]-a[0]+a[1]),hi:a=>Math.min(a[1],a[2]),f:(k,a)=>Math.exp(lchoose(a[1],k)+lchoose(a[0]-a[1],a[2]-k)-lchoose(a[0],a[2])),mean:a=>a[2]*a[1]/a[0],vari:a=>a[2]*a[1]/a[0]*(1-a[1]/a[0])*(a[0]-a[2])/(a[0]-1)}
};
/* cfg: d, a (parameters), hi ([from, to], to null for no upper end; or "odd"/"even"; or {s:[values]}), x (the count's letter), xl (axis title) */
VIZ["pmf"]={
 title:"A counting distribution, with the asked values highlighted",
 init:c=>({d:c.d||"binom",a:(c.a||[4,0.5]).map(vnum),hi:c.hi===undefined?null:c.hi,x:c.x||"X",xl:c.xl||"value"}),
 controls:st=>{const P=VDIST[st.d].par;return P.map((p,i)=>({k:"a"+i,label:p[1],min:p[2],max:Math.max(p[3],st["a"+i]===undefined?st.a[i]:p[3]),step:p[4],val:st["a"+i]===undefined?st.a[i]:st["a"+i],fmt:v=>+v.toFixed(3)})).reverse()},
 draw(st){
   const D=VDIST[st.d],a=st.a.map((v,i)=>st["a"+i]===undefined?v:st["a"+i]),lo=D.lo(a),top=D.hi(a),h=st.hi,X=st.x;
   const on=k=>h===null?false:h==="odd"?k%2===1:h==="even"?k%2===0:h.s?h.s.indexOf(k)>=0:k>=h[0]&&(h[1]===null||k<=h[1]);
   const pr=[];for(let k=lo;k<=top;k++)pr.push([k,D.f(k,a)]);
   let P=0,out=0;pr.forEach(r=>{if(on(r[0]))P+=r[1];else out+=r[1]});
   if(D.open&&h&&h[1]===null)P=1-out;                                        // the part of the tail past the drawing
   if(D.open&&(h==="odd"||h==="even"))for(let k=top+1;k<=top+600;k++)if(on(k))P+=D.f(k,a);
   const lab=h===null?"":h==="odd"||h==="even"?"P("+X+" is "+h+")":h.s?"P("+X+" = "+h.s.join(" or ")+")":h[1]===null?"P("+X+" ≥ "+h[0]+")":h[0]===h[1]?"P("+X+" = "+h[0]+")":h[0]<=lo?"P("+X+" ≤ "+h[1]+")":"P("+h[0]+" ≤ "+X+" ≤ "+h[1]+")";
   const W=VW-VP.l-VP.r,H=VH-VP.t-VP.b,n=pr.length,ym=Math.max(...pr.map(r=>r[1]))*1.15,step=n>45?10:n>26?5:n>13?2:1;
   const px=i=>VP.l+W*(i+0.5)/n,Y=y=>VP.t+H*(1-y/ym),w=Math.min(46,W/n*0.68);let s="";
   pr.forEach((r,i)=>{const hi=on(r[0]);
     s+='<rect x="'+(px(i)-w/2).toFixed(1)+'" y="'+Y(r[1]).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+(Y(0)-Y(r[1])).toFixed(1)+'" fill="'+(hi||h===null?"var(--accent)":"var(--line2)")+'"/>'+
       ((r[0]-(step>1?0:lo))%step===0?'<text x="'+px(i).toFixed(1)+'" y="'+(Y(0)+18)+'" text-anchor="middle" class="vt">'+r[0]+'</text>':"")});
   const m=D.mean(a),v=D.vari(a);
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Bars for the probability of each value, '+D.name+(lab?', with the values in '+svgText(lab)+' highlighted':'')+'">'+
     '<line x1="'+VP.l+'" y1="'+Y(0)+'" x2="'+(VP.l+W)+'" y2="'+Y(0)+'" stroke="var(--line2)"/>'+s+
     '<text x="'+(VP.l+W/2)+'" y="'+(VH-2)+'" text-anchor="middle" class="vt">'+svgText(st.xl)+'</text></svg>',
     read:(lab?[[lab,vval(P),P],["all other values",vval(1-P),1-P]]:[]).concat([["mean",vval(m),m],["variance",vval(v),v],["standard deviation",vval(Math.sqrt(v)),Math.sqrt(v)]]),note:""};
 }};

function v4(x){return x===Infinity?"infinite":isNaN(x)?"does not exist":(x<0?"−":"")+vtiny(Math.abs(x))}
/* round numbers for an axis, about five of them inside [a, b] */
function niceTicks(a,b){const w=(b-a)/5,e=Math.pow(10,Math.floor(Math.log10(w))),k=[1,2,2.5,5,10].map(m=>m*e).find(m=>m>=w*0.8),o=[];
  for(let i=Math.ceil(a/k-1e-9);i*k<b-(b-a)*0.02;i++)o.push(+(i*k).toPrecision(6));return o}
// regularised incomplete beta I(x; a, b), by its continued fraction
function betai(a,b,x){
  if(x<=0)return 0;if(x>=1)return 1;if(x>(a+1)/(a+b+2))return 1-betai(b,a,1-x);
  let c=1,d=1-(a+b)*x/(a+1);d=1/(Math.abs(d)<1e-300?1e-300:d);let h=d;
  for(let m=1;m<400;m++){let z=m*(b-m)*x/((a+2*m-1)*(a+2*m));d=1/(1+z*d);c=1+z/c;h*=d*c;
    z=-(a+m)*(a+b+m)*x/((a+2*m)*(a+2*m+1));d=1/(1+z*d);c=1+z/c;h*=d*c;if(Math.abs(d*c-1)<1e-14)break}
  return h*Math.exp(lgamma(a+b)-lgamma(a)-lgamma(b)+a*Math.log(x)+b*Math.log(1-x))/a;
}
const lbeta=(a,b)=>lgamma(a)+lgamma(b)-lgamma(a+b);
const VDENS={
 norm:{f:(x,a)=>Math.exp(-(x-a[0])*(x-a[0])/2/a[1]/a[1])/a[1]/Math.sqrt(2*Math.PI),F:(x,a)=>nphi((x-a[0])/a[1]),span:a=>[a[0]-3.7*a[1],a[0]+3.7*a[1]],mean:a=>a[0],sd:a=>a[1]},
 exp:{f:(x,a)=>x<0?0:a[0]*Math.exp(-a[0]*x),F:(x,a)=>x<0?0:1-Math.exp(-a[0]*x),span:a=>[0,4.6/a[0]],mean:a=>1/a[0],sd:a=>1/a[0]},
 // shape, rate
 gamma:{f:(x,a)=>x<=0?0:Math.exp(a[0]*Math.log(a[1])+(a[0]-1)*Math.log(x)-a[1]*x-lgamma(a[0])),F:(x,a)=>x<=0?0:gammap(a[0],a[1]*x),span:a=>[0,(a[0]+4*Math.sqrt(a[0]))/a[1]],mean:a=>a[0]/a[1],sd:a=>Math.sqrt(a[0])/a[1]},
 unif:{f:(x,a)=>x<a[0]||x>a[1]?0:1/(a[1]-a[0]),F:(x,a)=>Math.min(1,Math.max(0,(x-a[0])/(a[1]-a[0]))),span:a=>[a[0]-(a[1]-a[0])*0.12,a[1]+(a[1]-a[0])*0.12],mean:a=>(a[0]+a[1])/2,sd:a=>(a[1]-a[0])/Math.sqrt(12)},
 // p, q, and the ends of the interval (0 and 1 if left out); the r-th of n uniform values has p = r, q = n − r + 1
 beta:{e:a=>[a[2]||0,a[3]===undefined?1:a[3]],f(x,a){const e=this.e(a),w=e[1]-e[0],u=(x-e[0])/w;return u<0||u>1?0:Math.exp((a[0]-1)*Math.log(Math.max(u,1e-12))+(a[1]-1)*Math.log(Math.max(1-u,1e-12))-lbeta(a[0],a[1]))/w},F(x,a){const e=this.e(a);return betai(a[0],a[1],(x-e[0])/(e[1]-e[0]))},span(a){const e=this.e(a),w=e[1]-e[0];return [e[0]-w*0.06,e[1]+w*0.06]},mean(a){const e=this.e(a);return e[0]+(e[1]-e[0])*a[0]/(a[0]+a[1])},sd(a){const e=this.e(a);return (e[1]-e[0])*Math.sqrt(a[0]*a[1]/(a[0]+a[1]+1))/(a[0]+a[1])}},
 // degrees of freedom
 t:{f:(x,a)=>Math.exp(lgamma((a[0]+1)/2)-lgamma(a[0]/2)-(a[0]+1)/2*Math.log(1+x*x/a[0]))/Math.sqrt(a[0]*Math.PI),F:(x,a)=>{const z=betai(a[0]/2,0.5,a[0]/(a[0]+x*x))/2;return x>0?1-z:z},span:a=>a[0]<4?[-6,6]:[-4.4,4.4],mean:a=>a[0]>1?0:NaN,sd:a=>a[0]>2?Math.sqrt(a[0]/(a[0]-2)):NaN},
 f:{f:(x,a)=>x<=0?0:Math.exp(a[0]/2*Math.log(a[0]/a[1])+(a[0]/2-1)*Math.log(x)-(a[0]+a[1])/2*Math.log(1+a[0]*x/a[1])-lbeta(a[0]/2,a[1]/2)),F:(x,a)=>x<=0?0:betai(a[0]/2,a[1]/2,a[0]*x/(a[0]*x+a[1])),span:a=>[0,a[1]<6?12:6],mean:a=>a[1]>2?a[1]/(a[1]-2):NaN,sd:a=>a[1]>4?a[1]/(a[1]-2)*Math.sqrt(2*(a[0]+a[1]-2)/a[0]/(a[1]-4)):NaN},
 // centre, scale
 cauchy:{f:(x,a)=>a[1]/Math.PI/(a[1]*a[1]+(x-a[0])*(x-a[0])),F:(x,a)=>0.5+Math.atan((x-a[0])/a[1])/Math.PI,span:a=>[a[0]-6*a[1],a[0]+6*a[1]],mean:()=>NaN,sd:()=>NaN},
 lap:{f:(x,a)=>Math.exp(-Math.abs(x-a[0])/a[1])/2/a[1],F:(x,a)=>x<a[0]?Math.exp((x-a[0])/a[1])/2:1-Math.exp((a[0]-x)/a[1])/2,span:a=>[a[0]-4.6*a[1],a[0]+4.6*a[1]],mean:a=>a[0],sd:a=>a[1]*Math.SQRT2},
 // P(X > x) = e^(−rate·(x − start)^shape): shape, rate, start
 weib:{f:(x,a)=>{const u=x-(a[2]||0);return u<=0?0:a[0]*a[1]*Math.pow(u,a[0]-1)*Math.exp(-a[1]*Math.pow(u,a[0]))},F:(x,a)=>{const u=x-(a[2]||0);return u<=0?0:1-Math.exp(-a[1]*Math.pow(u,a[0]))},span:a=>{const w=Math.pow(4.6/a[1],1/a[0]),c=a[2]||0;return [c-(c?w*0.15:0),c+w]},mean:a=>(a[2]||0)+Math.exp(lgamma(1+1/a[0]))*Math.pow(a[1],-1/a[0]),sd:a=>Math.pow(a[1],-1/a[0])*Math.sqrt(Math.exp(lgamma(1+2/a[0]))-Math.exp(2*lgamma(1+1/a[0])))},
 // the largest of n exponential values: n, rate
 emax:{f:(x,a)=>x<=0?0:a[0]*a[1]*Math.exp(-a[1]*x)*Math.pow(1-Math.exp(-a[1]*x),a[0]-1),F:(x,a)=>x<=0?0:Math.pow(1-Math.exp(-a[1]*x),a[0]),span:a=>[0,(Math.log(a[0])+4.6)/a[1]],mean:a=>{let s=0;for(let k=1;k<=a[0];k++)s+=1/k;return s/a[1]},sd:a=>{let s=0;for(let k=1;k<=a[0];k++)s+=1/k/k;return Math.sqrt(s)/a[1]}},
 // the limit of (largest of n unit exponentials) − ln n
 gumbel:{f:x=>Math.exp(-x-Math.exp(-x)),F:x=>Math.exp(-Math.exp(-x)),span:()=>[-2.5,6],mean:()=>0.5772156649015329,sd:()=>Math.PI/Math.sqrt(6)},
 // the larger (1) or the smaller (−1) of two N(0, 1) values
 norm2:{f:(x,a)=>2*Math.exp(-x*x/2)/Math.sqrt(2*Math.PI)*nphi(a[0]*x),F:(x,a)=>a[0]>0?nphi(x)*nphi(x):1-(1-nphi(x))*(1-nphi(x)),span:()=>[-3.6,3.6],mean:a=>a[0]/Math.sqrt(Math.PI),sd:()=>Math.sqrt(1-1/Math.PI)},
 // density shape·scale^shape ÷ (x + shift)^(shape + 1) from scale − shift on: shape, scale, shift
 pareto:{f:(x,a)=>{const u=x+(a[2]||0);return u<a[1]?0:a[0]*Math.pow(a[1],a[0])/Math.pow(u,a[0]+1)},F:(x,a)=>{const u=x+(a[2]||0);return u<=a[1]?0:1-Math.pow(a[1]/u,a[0])},span:a=>[0,a[1]*6-(a[2]||0)],mean:a=>a[0]>1?a[0]*a[1]/(a[0]-1)-(a[2]||0):Infinity,sd:a=>a[0]>2?a[1]/(a[0]-1)*Math.sqrt(a[0]/(a[0]-2)):Infinity},
 // straight pieces: from, height there, to, height there, and so on
 lines:{f:(x,a)=>{for(let i=a.length-4;i>=0;i-=4)if(x>=a[i]&&x<=a[i+2])return a[i+1]+(a[i+3]-a[i+1])*(x-a[i])/(a[i+2]-a[i]);return 0},F:(x,a)=>{let s=0;for(let i=0;i<a.length;i+=4){const u=Math.min(x,a[i+2]);if(u>a[i]){const h=a[i+1]+(a[i+3]-a[i+1])*(u-a[i])/(a[i+2]-a[i]);s+=(u-a[i])*(a[i+1]+h)/2}}return s},span:a=>{const l=a[0],h=a[a.length-2];return [l-(h-l)*0.06,h+(h-l)*0.06]},
  mom(a,k){let s=0;for(let i=0;i<a.length;i+=4){const l=a[i],w=a[i+2]-l,g=u=>Math.pow(l+w*u,k)*(a[i+1]+(a[i+3]-a[i+1])*u),r=Math.sqrt(0.6)/2;s+=w*(5*g(0.5-r)+8*g(0.5)+5*g(0.5+r))/18}return s},mean(a){return this.mom(a,1)},sd(a){return Math.sqrt(this.mom(a,2)-Math.pow(this.mom(a,1),2))}},
 // from, to, then the polynomial's coefficients, constant term first
 poly:{at:(a,x)=>{let s=0;for(let i=a.length-1;i>=2;i--)s=s*x+a[i];return s},in:(a,x,k)=>{let s=0;for(let i=2;i<a.length;i++)s+=a[i]*(Math.pow(x,i-1+k)-Math.pow(a[0],i-1+k))/(i-1+k);return s},
  f(x,a){return x<a[0]||x>a[1]?0:this.at(a,x)},F(x,a){return x<=a[0]?0:this.in(a,Math.min(x,a[1]),0)},span:a=>[a[0]-(a[1]-a[0])*0.08,a[1]+(a[1]-a[0])*0.08],mean(a){return this.in(a,a[1],1)},sd(a){return Math.sqrt(this.in(a,a[1],2)-Math.pow(this.mean(a),2))}},
 // the largest of n values from U(0, b)
 umax:{f:(x,a)=>x<0||x>a[1]?0:a[0]*Math.pow(x/a[1],a[0]-1)/a[1],F:(x,a)=>x<=0?0:x>=a[1]?1:Math.pow(x/a[1],a[0]),span:a=>[-a[1]*0.05,a[1]*1.12],mean:a=>a[0]*a[1]/(a[0]+1),sd:a=>a[1]*Math.sqrt(a[0]/(a[0]+2))/(a[0]+1)}
};
/* cfg: d, a (parameters under H₀, or of the only density), b (parameters under H₁, optional), r ([from, to], null for no end), x, xl */
VIZ["area"]={
 title:"A probability as the shaded area under a density",
 init:c=>({d:c.d||"norm",a:(c.a||[0,1]).map(vnum),b:c.b?c.b.map(vnum):null,r:(c.r||[1,null]).map(v=>v===null?null:vnum(v)),out:!!c.out,x:c.x||"X",xl:c.xl||"x"}),
 controls:st=>{const D=VDENS[st.d],s=D.span(st.a),t=st.b?D.span(st.b):s,lo=Math.min(s[0],t[0]),hi=Math.max(s[1],t[1]),i=st.r[0]===null?1:0,k="c"+i;
   return [{k:k,label:"boundary of the shaded part",min:+lo.toFixed(2),max:+hi.toFixed(2),step:+((hi-lo)/200).toPrecision(1),val:st[k]===undefined?st.r[i]:st[k],fmt:v=>+v.toFixed(3)}]},
 draw(st){
   const D=VDENS[st.d],s=D.span(st.a),t=st.b?D.span(st.b):s,x0=Math.min(s[0],t[0]),x1=Math.max(s[1],t[1],st.d==="f"&&st.r[0]!==null?st.r[0]*1.15:-1/0);
   const r=[st.c0===undefined?st.r[0]:st.c0,st.c1===undefined?st.r[1]:st.c1];if(r[0]!==null&&r[1]!==null&&r[0]>r[1])r[0]=r[1];
   const f0=x=>D.f(x,st.a),f1=x=>D.f(x,st.b),N=240,top=f=>{let m=0;for(let i=0;i<=N;i++)m=Math.max(m,f(x0+(x1-x0)*i/N));return m};
   const ym=Math.max(top(f0),st.b?top(f1):0)*1.12,p=plot(f0,x0,x1,{ymin:0,ymax:ym}),q=st.b?plot(f1,x0,x1,{ymin:0,ymax:ym}):null;
   const parts=st.out?[[null,r[0]],[r[1],null]]:[r],u=v=>Math.min(x1,Math.max(x0,v));
   const fill=(f,c)=>parts.map(w=>{const A=u(w[0]===null?x0:w[0]),B=u(w[1]===null?x1:w[1]);let d="M"+p.X(A).toFixed(1)+" "+p.Y(0).toFixed(1);
     for(let i=0;i<=120;i++){const x=A+(B-A)*i/120;d+=" L"+p.X(x).toFixed(1)+" "+p.Y(f(x)).toFixed(1)}
     return '<path d="'+d+" L"+p.X(B).toFixed(1)+" "+p.Y(0).toFixed(1)+' Z" fill="'+c+'" fill-opacity=".28"/>'}).join("");
   const pr=a=>parts.reduce((z,w)=>z+(w[1]===null?1:D.F(w[1],a))-(w[0]===null?0:D.F(w[0],a)),0),e=v=>String(+v.toFixed(3)).replace("-","−"),X=st.x;
   const lab=st.out?"P("+X+" < "+e(r[0])+" or "+X+" > "+e(r[1])+")":r[1]===null?"P("+X+" > "+e(r[0])+")":r[0]===null?"P("+X+" < "+e(r[1])+")":"P("+e(r[0])+" < "+X+" < "+e(r[1])+")";
   const P0=pr(st.a),P1=st.b?pr(st.b):0;
   const med=()=>{let l=x0,h=x1;for(let i=0;i<60;i++){const m=(l+h)/2;if(D.F(m,st.a)<0.5)l=m;else h=m}return (l+h)/2};
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="'+(st.b?"Densities under the null and the alternative hypothesis with the rejection region shaded":"Density with the area for "+svgText(lab)+" shaded")+'">'+
       fill(f0,"var(--accent)")+(st.b?fill(f1,"var(--ok)"):"")+axes(p,st.xl+(st.b?" (solid: H₀, dashed: H₁)":""),"density",niceTicks(x0,x1))+'<path d="'+p.d+'" class="vcurve"/>'+(q?'<path d="'+q.d+'" class="vcurve alt"/>':"")+
       r.map(v=>v===null?"":vline(p,v,"vmark","")).join("")+'</svg>',
     read:st.b?[["rejection region",lab.slice(2,-1)],["size: area under H₀",v4(P0),P0],["power: area under H₁",v4(P1),P1],["type II error β",v4(1-P1),1-P1]]
       :[[lab,v4(P0),P0],["the rest",v4(1-P0),1-P0],["mean",v4(D.mean(st.a)),D.mean(st.a)],["variance",v4(D.sd(st.a)*D.sd(st.a)),D.sd(st.a)*D.sd(st.a)],["median",v4(med()),med()]],note:""};
 }};

/* cfg: g (names of the causes), pr (their probabilities), l (chance of the event under each), e (the event's name), t (index asked about) */
VIZ["causes"]={
 title:"How each cause contributes to the event",
 init:c=>({g:c.g||["A","B"],pr:(c.pr||[0.5,0.5]).map(vnum),l:(c.l||[0.5,0.2]).map(vnum),e:c.e||"event",t:c.t===undefined?0:c.t}),
 controls:st=>[{k:"p",label:"P("+st.g[st.t]+") before the event",min:0.01,max:0.99,step:0.01,val:st.p===undefined?st.pr[st.t]:st.p,fmt:v=>+v.toFixed(3)}],
 draw(st){
   const q=st.pr[st.t],pr=st.pr.map((v,i)=>st.p===undefined?v:i===st.t?st.p:v*(1-st.p)/(1-q)),J=pr.map((v,i)=>v*st.l[i]),T=J.reduce((a,b)=>a+b,0);
   const L=16,R=604,M=Math.max(...pr),W=R-L,h=58,HH=st.g.length*h+34;let s="";
   st.g.forEach((g,i)=>{const y=22+i*h,c=i===st.t?"var(--accent)":"var(--ochre)";
     s+='<text x="'+L+'" y="'+y+'" class="vt">'+svgText(g)+'</text>'+
       '<rect x="'+L+'" y="'+(y+6)+'" width="'+(W*pr[i]/M).toFixed(1)+'" height="22" fill="var(--line2)" fill-opacity=".55"/>'+
       '<rect x="'+L+'" y="'+(y+6)+'" width="'+(W*J[i]/M).toFixed(1)+'" height="22" fill="'+c+'"/>'});
   s+='<text x="310" y="'+(HH-8)+'" text-anchor="middle" class="vt">whole bar: cause; coloured part: '+svgText(st.e)+' too</text>';
   const g=st.g[st.t],e=st.e;
   return {svg:'<svg viewBox="0 0 620 '+HH+'" class="viz" role="img" aria-label="One bar for each cause, as long as its probability, with the part where the event also happens coloured">'+s+'</svg>',
     read:[["P("+e+")",vval(T),T],["P("+g+" and "+e+")",vval(J[st.t]),J[st.t]],["P("+g+" | "+e+")",vval(J[st.t]/T),J[st.t]/T],["P("+g+" | not "+e+")",vval((pr[st.t]-J[st.t])/(1-T)),(pr[st.t]-J[st.t])/(1-T)]],note:""};
 }};

/* cfg: rule — "sum" with v (the totals wanted), or "any" (at least one die shows v[0]), "same", "less" (first below second), "upto" (first not above second) */
VIZ["dice2"]={
 title:"The 36 equally likely results of two dice",
 init:c=>({rule:c.rule||"sum",v:c.v||[7]}),
 controls:()=>[],
 draw(st){
   const ok=(i,j)=>st.rule==="sum"?st.v.indexOf(i+j)>=0:st.rule==="any"?i===st.v[0]||j===st.v[0]:st.rule==="same"?i===j:st.rule==="less"?i<j:i<=j;
   const L=96,T=34,cw=84,ch=33,HH=T+6*ch+34;let s="",n=0;
   for(let i=1;i<=6;i++){
     s+='<text x="'+(L-14)+'" y="'+(T+(i-0.5)*ch+6)+'" text-anchor="end" class="vt">'+i+'</text><text x="'+(L+(i-0.5)*cw)+'" y="'+(T-10)+'" text-anchor="middle" class="vt">'+i+'</text>';
     for(let j=1;j<=6;j++){const h=ok(i,j);if(h)n++;
       s+='<rect x="'+(L+(j-1)*cw+2)+'" y="'+(T+(i-1)*ch+2)+'" width="'+(cw-4)+'" height="'+(ch-4)+'" rx="3" fill="'+(h?"var(--accent)":"var(--line2)")+'" fill-opacity="'+(h?".32":".28")+'"'+(h?' stroke="var(--accent)" stroke-width="1.5"':"")+'/>'+
         '<text x="'+(L+(j-0.5)*cw)+'" y="'+(T+(i-0.5)*ch+6)+'" text-anchor="middle" class="vt">'+(st.rule==="sum"?i+j:i+", "+j)+'</text>'}}
   s+='<text x="'+(L+3*cw)+'" y="'+(HH-8)+'" text-anchor="middle" class="vt">row: first die, column: second die'+(st.rule==="sum"?"; cell: the total":"")+'</text>';
   return {svg:'<svg viewBox="0 0 620 '+HH+'" class="viz" role="img" aria-label="Grid of the 36 results of two dice with the '+n+' favourable ones highlighted">'+s+'</svg>',
     read:[["favourable cells",String(n),n],["all cells","36",36],["probability",vval(n/36),n/36]],note:""};
 }};

/* cfg: p = P(A), q = P(B), on: the part to colour — "both", "either", "one", "neither", "same", "a" (A only), "b" (B only) */
VIZ["square"]={
 title:"Two independent events as a unit square cut into four rectangles",
 init:c=>({p:vnum(c.p===undefined?0.5:c.p),q:vnum(c.q===undefined?0.5:c.q),on:c.on||"both"}),
 controls:st=>[{k:"p",label:"P(A)",min:0.01,max:0.99,step:0.01,val:st.p,fmt:v=>+v.toFixed(3)},{k:"q",label:"P(B)",min:0.01,max:0.99,step:0.01,val:st.q,fmt:v=>+v.toFixed(3)}],
 draw(st){
   const p=st.p,q=st.q,L=104,T=34,W=490,H=236,x=L+W*p,y=T+H*(1-q),A={both:["ab"],either:["ab","a","b"],one:["a","b"],neither:["n"],same:["ab","n"],a:["a"],b:["b"]}[st.on];
   const cell=(k,x0,y0,w,h,v)=>'<rect x="'+x0.toFixed(1)+'" y="'+y0.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h.toFixed(1)+'" fill="'+(A.indexOf(k)>=0?"var(--accent)":"var(--line2)")+'" fill-opacity="'+(A.indexOf(k)>=0?".34":".25")+'" stroke="var(--fg3)" stroke-width="1.5"/>'+
     (w>74&&h>24?'<text x="'+(x0+w/2).toFixed(1)+'" y="'+(y0+h/2+6).toFixed(1)+'" text-anchor="middle" class="vt" style="font-weight:700">'+vfour(v)+'</text>':"");
   const vfour=v=>{const f=vfrac(v);return f.length<8?f:String(+v.toFixed(4))};
   const s=cell("ab",L,y,W*p,H*q,p*q)+cell("a",L,T,W*p,H*(1-q),p*(1-q))+cell("b",x,y,W*(1-p),H*q,(1-p)*q)+cell("n",x,T,W*(1-p),H*(1-q),(1-p)*(1-q))+
     '<text x="'+(L+W*p/2).toFixed(1)+'" y="'+(T-10)+'" text-anchor="middle" class="vt">A</text><text x="'+(x+W*(1-p)/2).toFixed(1)+'" y="'+(T-10)+'" text-anchor="middle" class="vt">not A</text>'+
     '<text x="'+(L-10)+'" y="'+(y+H*q/2+6).toFixed(1)+'" text-anchor="end" class="vt">B</text><text x="'+(L-10)+'" y="'+(T+H*(1-q)/2+6).toFixed(1)+'" text-anchor="end" class="vt">not B</text>';
   const r=(l,v)=>[l,vval(v),v];
   return {svg:'<svg viewBox="0 0 620 '+(T+H+12)+'" class="viz" role="img" aria-label="Unit square: the width of a column is the chance of A or not A, the height of a row the chance of B or not B">'+s+'</svg>',
     read:[r("P(A and B)",p*q),r("P(A or B)",p+q-p*q),r("P(exactly one)",p+q-2*p*q),r("P(neither)",(1-p)*(1-q)),r("P(A and B agree)",1-p-q+2*p*q),r("P(A only)",p*(1-q)),r("P(B only)",(1-p)*q),r("P(A)",p),r("P(B)",q)],note:""};
 }};

/* cfg: s (steps written as x, left limit at x, height at x, x, …), pw (power of the curve between steps, 1 = straight), at (marked values), xl */
VIZ["cdf"]={
 title:"A distribution function and its jumps",
 init:c=>({s:(c.s||[0,0,0.5,1,1,1]).map(vnum),pw:c.pw||1,at:(c.at||[0]).map(vnum),xl:c.xl||"x"}),
 controls:()=>[],
 draw(st){
   const S=[];for(let i=0;i<st.s.length;i+=3)S.push(st.s.slice(i,i+3));
   const n=S.length,seg=(i,x)=>S[i][2]+(S[i+1][1]-S[i][2])*Math.pow((x-S[i][0])/(S[i+1][0]-S[i][0]),st.pw);
   const F=x=>{if(x<S[0][0])return S[0][1];for(let i=n-1;i>=0;i--)if(x>=S[i][0])return i===n-1?S[i][2]:seg(i,x)};
   const Fl=x=>{const i=S.findIndex(r=>Math.abs(r[0]-x)<1e-12);return i<0?F(x):S[i][1]};
   const w=(S[n-1][0]-S[0][0])||1,x0=S[0][0]-w*0.25,x1=S[n-1][0]+w*0.25,p=plot(()=>0,x0,x1,{ymin:0,ymax:1.08}),pt=(x,y)=>p.X(x).toFixed(1)+" "+p.Y(y).toFixed(1);
   let s="",line=d=>s+='<path d="'+d+'" class="vcurve"/>';
   line("M"+pt(x0,S[0][1])+" L"+pt(S[0][0],S[0][1]));
   S.forEach((r,i)=>{if(i===n-1)line("M"+pt(r[0],r[2])+" L"+pt(x1,r[2]));
     else{let d="M"+pt(r[0],r[2]);for(let k=1;k<=40;k++){const x=r[0]+(S[i+1][0]-r[0])*k/40;d+=" L"+pt(x,seg(i,x))}line(d)}});
   s+=st.at.map(x=>vline(p,x,"vmark","")).join("");
   S.forEach(r=>{if(Math.abs(r[2]-r[1])>1e-9){const X=p.X(r[0]).toFixed(1);
     s+='<circle cx="'+X+'" cy="'+p.Y(r[1]).toFixed(1)+'" r="5" fill="var(--surface)" stroke="var(--accent)" stroke-width="2"/><circle cx="'+X+'" cy="'+p.Y(r[2]).toFixed(1)+'" r="5" fill="var(--accent)"/>'}});
   const read=[];st.at.forEach(x=>{const l=vdec(x).replace("-","−");read.push(["F("+l+")",vval(F(x)),F(x)],["left limit at "+l,vval(Fl(x)),Fl(x)],["jump at "+l,vval(F(x)-Fl(x)),F(x)-Fl(x)])});
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Graph of the distribution function, with open and filled circles at each jump">'+axes(p,st.xl+" (height of the graph: F(x))","",S.map(r=>r[0]))+s+
     [0.5,1].map(y=>'<text x="'+(VP.l-5)+'" y="'+(p.Y(y)+5).toFixed(1)+'" text-anchor="end" class="vt">'+y+'</text>').join("")+'</svg>',read:read,note:""};
 }};

/* cfg: o (observed counts, row by row), e (expected counts or a ratio; left out for a table: then row total × column total ÷ n),
   c (columns of the table), g (column or class names), h (row names), est (parameters estimated), y:1 (Yates' correction), t (index of a marked cell), xl */
VIZ["counts"]={
 title:"Observed counts beside the expected ones",
 init:c=>({o:(c.o||[12,18]).map(vnum),e:c.e?c.e.map(vnum):null,c:c.c||0,g:c.g||[],h:c.h||[],est:c.est||0,y:c.y?1:0,t:c.t===undefined?null:c.t,xl:c.xl||"class"}),
 controls:()=>[],
 draw(st){
   const o=st.o,N=o.reduce((a,b)=>a+b,0),C=st.c||o.length,R=o.length/C,sum=f=>o.reduce((a,v,i)=>a+(f(i)?v:0),0);
   const es=st.e?st.e.reduce((a,b)=>a+b,0):0,E=o.map((v,i)=>st.e?st.e[i]*N/es:sum(j=>Math.floor(j/C)===Math.floor(i/C))*sum(j=>j%C===i%C)/N);
   const T=o.map((v,i)=>{const d=Math.max(0,Math.abs(v-E[i])-(st.y?0.5:0));return d*d/E[i]}),X=T.reduce((a,b)=>a+b,0),df=st.e?o.length-1-st.est:(R-1)*(C-1),P=1-chi2cdf(X,df);
   const L=16,W=588,top=30,H=170,M=Math.max(...o,...E)*1.02,Y=v=>top+H*(1-v/M),gap=R>1?14:0,cw=(W-gap*(R-1))/o.length,bw=Math.min(34,cw*0.36);let s="";
   o.forEach((v,i)=>{const r=Math.floor(i/C),x=L+cw*(i+0.5)+gap*r,rc=(a,w,f)=>'<rect x="'+a.toFixed(1)+'" y="'+Y(w).toFixed(1)+'" width="'+bw.toFixed(1)+'" height="'+(top+H-Y(w)).toFixed(1)+'" fill="'+f+'"/>';
     s+=rc(x-bw-1,v,i===st.t?"var(--bad)":"var(--accent)")+rc(x+1,E[i],"var(--ochre)")+'<text x="'+x.toFixed(1)+'" y="'+(top+H+20)+'" text-anchor="middle" class="vt">'+svgText(st.g[i%C]===undefined?i%C+1:st.g[i%C])+'</text>'});
   if(R>1)for(let r=0;r<R;r++)s+='<text x="'+(L+cw*C*(r+0.5)+gap*r).toFixed(1)+'" y="'+(top+H+44)+'" text-anchor="middle" class="vt">'+svgText(st.h[r]===undefined?"row "+(r+1):st.h[r])+'</text>';
   const b=top+H+(R>1?70:46),k=Math.max.apply(null,T);
   s='<line x1="'+L+'" y1="'+(top+H)+'" x2="'+(L+W)+'" y2="'+(top+H)+'" stroke="var(--line2)"/>'+s+'<text x="310" y="'+(b-2)+'" text-anchor="middle" class="vt">'+svgText(st.xl)+' (left bar observed, right bar expected)</text>';
   const read=[["χ²",v4(X),X],["degrees of freedom",String(df),df],["P(χ² this large or larger)",v4(P),P],["largest term",v4(k),k],["√(χ²/n)",v4(Math.sqrt(X/N)),Math.sqrt(X/N)],["sum of O − E","0",o.reduce((a,v,i)=>a+v-E[i],0)]];
   if(st.t!==null)read.push(["observed count",v4(o[st.t]),o[st.t]],["expected count",v4(E[st.t]),E[st.t]]);
   return {svg:'<svg viewBox="0 0 620 '+(b+6)+'" class="viz" role="img" aria-label="Pairs of bars, the observed count beside the expected count, for each '+svgText(st.xl)+'">'+s+'</svg>',read:read,note:""};
 }};

/* cfg: m (mean, for Markov's bound m ÷ a) or v (variance, for Chebyshev's bound v ÷ c²), c (the value asked about), top (right end), level (a wanted bound),
   tr (true chance: "exp" for an exponential with mean m, "norm" for a normal with variance v), xl */
VIZ["bound"]={
 title:"An upper bound for a tail probability",
 init:c=>({m:c.m===undefined?null:vnum(c.m),v:c.v===undefined?null:vnum(c.v),c:vnum(c.c===undefined?2:c.c),top:c.top===undefined?0:vnum(c.top),level:c.level===undefined?null:vnum(c.level),tr:c.tr||"",xl:c.xl||"distance"}),
 controls:st=>[{k:"c",label:"the value asked about",min:+(st.top/20||0.1).toFixed(2),max:st.top||4*st.c,step:0.1,val:st.c,fmt:v=>+v.toFixed(2)}],
 draw(st){
   const mk=st.m!==null,B=x=>x<=0?1:Math.min(1,mk?st.m/x:st.v/x/x),t=x=>st.tr==="exp"?Math.exp(-x/st.m):2*(1-nphi(x/Math.sqrt(st.v))),top=st.top||2.2*st.c;
   const p=plot(B,0,top,{ymin:0,ymax:1.1}),q=st.tr?plot(t,0,top,{ymin:0,ymax:1.1}):null,y=p.Y(B(st.c)).toFixed(1);
   const read=[["upper bound",vval(B(st.c)),B(st.c)],["lower bound for the rest",vval(1-B(st.c)),1-B(st.c)]];
   if(st.tr)read.push(["true chance",v4(t(st.c)),t(st.c)]);
   if(st.level!==null){const x=mk?st.m/st.level:Math.sqrt(st.v/st.level);read.push(["bound reaches "+vdec(st.level)+" at",vval(x),x])}
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="'+(mk?"Markov":"Chebyshev")+' bound against the value asked about, with that value marked">'+axes(p,st.xl+(st.tr?" (dashed: true chance)":""),"bound",niceTicks(0,top))+
     '<path d="'+p.d+'" class="vcurve"/>'+(q?'<path d="'+q.d+'" class="vcurve alt"/>':"")+(st.level===null?"":'<line x1="'+VP.l+'" y1="'+p.Y(st.level).toFixed(1)+'" x2="'+(VW-VP.r)+'" y2="'+p.Y(st.level).toFixed(1)+'" class="vhline"/>')+
     vline(p,st.c,"vmark","")+'<circle cx="'+p.X(st.c).toFixed(1)+'" cy="'+y+'" r="6" fill="var(--bad)"/></svg>',read:read,note:""};
 }};

/* cfg: p (chance of a step up), N (upper barrier), i (start), t: 1 to draw the mean number of steps instead of the chance of reaching N */
VIZ["barriers"]={
 title:"A walk between two barriers, 0 and N",
 init:c=>({p:vnum(c.p===undefined?0.5:c.p),N:c.N||10,i:c.i||4,t:c.t?1:0}),
 controls:st=>[{k:"p",label:"chance of a step up p",min:0.05,max:0.95,step:0.01,val:st.p,fmt:v=>+v.toFixed(3)},{k:"i",label:"start",min:0,max:st.N,step:1,val:st.i,fmt:v=>v}],
 draw(st){
   const p=st.p,q=1-p,N=st.N,fair=Math.abs(p-q)<1e-9,u=i=>fair?i/N:(1-Math.pow(q/p,i))/(1-Math.pow(q/p,N)),m=i=>fair?i*(N-i):(i-N*u(i))/(q-p),g=st.t?m:u;
   const ym=st.t?Math.max(...Array.from({length:N+1},(_,i)=>m(i)))*1.15:1.08,pl=plot(g,0,N,{ymin:0,ymax:ym});let d="";
   for(let k=0;k<=N;k++)d+='<circle cx="'+pl.X(k).toFixed(1)+'" cy="'+pl.Y(g(k)).toFixed(1)+'" r="'+(k===st.i?7:4)+'" fill="'+(k===st.i?"var(--bad)":"var(--accent)")+'"/>';
   const e=Math.max(1,Math.ceil(N/8)),tk=[];for(let k=0;k<=N;k+=e)tk.push(k);const r=(l,v)=>[l,vval(v),v];
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="'+(st.t?"Mean number of steps until a barrier":"Chance of reaching the upper barrier first")+' for each starting point">'+
       axes(pl,"starting point",st.t?"mean steps":"chance",tk)+'<path d="'+pl.d+'" class="vcurve aux"/>'+d+'</svg>',
     read:[r("P(reach "+N+" before 0)",u(st.i)),r("P(reach 0 before "+N+")",1-u(st.i)),r("mean number of steps",m(st.i))],note:""};
 }};

/* cfg: a (chances of 0, 1, 2, … offspring), n (generations to draw as a staircase) */
VIZ["branch"]={
 title:"Extinction of a branching process: where the curve f(s) meets the line s",
 init:c=>({a:(c.a||[0.25,0.25,0.5]).map(vnum),n:c.n||6}),
 controls:st=>[{k:"n",label:"generations",min:1,max:30,step:1,val:st.n,fmt:v=>v}],
 draw(st){
   const f=s=>st.a.reduceRight((z,p)=>z*s+p,0),m=st.a.reduce((z,p,k)=>z+k*p,0),g=s=>f(s)-s;
   // f(s) − s is convex and zero at 1: with mean above 1 it has one more zero below 1
   let e=1;if(st.a[0]===0)e=0;else if(m>1+1e-12){let lo=0,hi=1;for(let k=0;k<200;k++){const c=(lo+hi)/2;const d=st.a.reduce((z,p,j)=>z+(j?j*p*Math.pow(c,j-1):0),0)-1;if(d<0&&g(c)>0)lo=c;else hi=c}e=lo}
   const P=plot(f,0,1,{ymin:0,ymax:1.04}),X=v=>P.X(v).toFixed(1),Y=v=>P.Y(v).toFixed(1);let d="M"+X(0)+" "+Y(0),s=0;const Q=[0];
   for(let k=1;k<=st.n;k++){const t=f(s);d+=" L"+X(s)+" "+Y(t)+" L"+X(t)+" "+Y(t);s=t;Q.push(s)}
   const r=(l,v)=>[l,vval(v),v];
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Generating function of the offspring number with the diagonal; the staircase climbs to the extinction probability">'+
       axes(P,"s","f(s)",[0,0.25,0.5,0.75,1])+'<line x1="'+X(0)+'" y1="'+Y(0)+'" x2="'+X(1)+'" y2="'+Y(1)+'" stroke="var(--fg3)" stroke-width="1.5" stroke-dasharray="6 5"/><path d="'+P.d+'" class="vcurve"/>'+
       '<path d="'+d+'" fill="none" stroke="var(--ochre)" stroke-width="2"/><circle cx="'+X(e)+'" cy="'+Y(e)+'" r="7" fill="var(--bad)"/></svg>',
     read:[r("mean number of offspring",m),r("extinct by generation 1",f(0)),r("extinct by generation "+Math.max(2,st.n),Array.from({length:Math.max(2,st.n)}).reduce(z=>f(z),0)),r("extinct in the end",e)],note:""};
 }};

/* ---- a joint density on its region ----
   cfg: x [from, to], lo and hi: the lower and upper limit of y as polynomials in x ([0, 1] is x, [1] is 1); null for no upper end;
   f: the density as terms [c, i, j, …] for c·xⁱ·yʲ, times e^(−ax−by) with e: [a, b]; ev: [a, b, c] shades ax + by < c;
   at: ["x", v] or ["y", v], the slice at a given value; cut: a value on the slice; top: where an endless region is cut off in the drawing */
function rgInfo(st){
  const pol=(c,x)=>c.reduceRight((s,v)=>s*x+v,0),G=[[0,128/225],[0.5384693101056831,0.47862867049936647],[-0.5384693101056831,0.47862867049936647],[0.906179845938664,0.23692688505618908],[-0.906179845938664,0.23692688505618908]];
  const quad=(g,a,b,m)=>{let s=0;const h=(b-a)/m/2;if(!(b>a))return 0;for(let k=0;k<m;k++)for(const q of G)s+=q[1]*h*g(a+h*(2*k+1+q[0]));return s};
  const f=(x,y)=>{let s=0;for(let i=0;i<st.f.length;i+=3)s+=st.f[i]*Math.pow(x,st.f[i+1])*Math.pow(y,st.f[i+2]);return s*Math.exp(-st.e[0]*x-st.e[1]*y)};
  const FAR=45,X1=st.x[1]===null?st.x[0]+FAR/(st.e[0]||st.e[1]):st.x[1],lo=x=>pol(st.lo,x),hi=x=>st.hi===null?lo(x)+FAR/st.e[1]:pol(st.hi,x);
  const my=st.hi===null?24:st.f.some((v,i)=>i%3===2&&v<0)?10:2,mx=st.x[1]===null?300:240;
  const R={area:0,total:0,x:0,y:0,xx:0,yy:0,xy:0,vy:0,ev:0};
  const over=(x,a,b,g)=>quad(y=>g(y)*f(x,y),a,b,my);
  const add=(k,g)=>{R[k]=quad(g,st.x[0],X1,mx)};
  const p0=new Map(),col=x=>{let v=p0.get(x);if(!v){const a=lo(x),b=hi(x);v=[over(x,a,b,()=>1),over(x,a,b,y=>y),over(x,a,b,y=>y*y)];p0.set(x,v)}return v};
  add("total",x=>col(x)[0]);add("x",x=>x*col(x)[0]);add("xx",x=>x*x*col(x)[0]);add("y",x=>col(x)[1]);add("yy",x=>col(x)[2]);add("xy",x=>x*col(x)[1]);
  add("vy",x=>{const c=col(x);return c[0]>0?c[2]-c[1]*c[1]/c[0]:0});
  if(st.x[1]!==null&&st.hi!==null)add("area",x=>hi(x)-lo(x));
  // the part of the column at x where ax + by < c
  const part=(x,H)=>{const a=lo(x),b=H===undefined?hi(x):H,E=st.ev;if(!E)return [a,b];const r=E[2]-E[0]*x;if(!E[1])return r>0?[a,b]:[a,a];const y=r/E[1];return E[1]>0?[a,Math.max(a,Math.min(b,y))]:[Math.min(b,Math.max(a,y)),b]};
  if(st.ev)add("ev",x=>{const w=part(x);return over(x,w[0],w[1],()=>1)});
  let s=null;
  if(st.at){const v=st.at[1],onX=st.at[0]==="x",iv=[];
    if(onX)iv.push([lo(v),hi(v)]);
    else{const inn=x=>lo(x)<v&&v<hi(x),N=900,cr=(a,b)=>{const ia=inn(a);for(let i=0;i<50;i++){const m=(a+b)/2;if(inn(m)===ia)a=m;else b=m}return (a+b)/2};let open=null,pv=st.x[0]+1e-9;if(inn(pv))open=st.x[0];
      for(let i=1;i<=N;i++){const x=st.x[0]+(X1-st.x[0])*i/N-(i===N?1e-9:0);if(inn(x)!==inn(pv)){const c=cr(pv,x);if(inn(x))open=c;else{iv.push([open,c]);open=null}}pv=x}
      if(open!==null)iv.push([open,X1])}
    const g=u=>onX?f(v,u):f(u,v),I=h=>iv.reduce((z,w)=>z+quad(u=>h(u)*g(u),w[0],w[1],60),0),m=I(()=>1),e=I(u=>u)/m;
    s={iv:iv,m:m,mean:e,vari:I(u=>u*u)/m-e*e,c:u=>iv.some(w=>u>w[0]&&u<w[1])?g(u)/m:0,below:c=>iv.reduce((z,w)=>z+quad(g,w[0],Math.min(w[1],Math.max(w[0],c)),60),0)/m}}
  return {R:R,f:f,lo:lo,hi:hi,part:part,slice:s};
}
VIZ["region"]={
 title:"A joint density on its region",
 init:c=>{const N=a=>a===undefined||a===null?null:a.map(v=>v===null?null:vnum(v));
   return {x:N(c.x)||[0,1],lo:N(c.lo)||[0],hi:c.hi===null?null:N(c.hi)||[1],f:N(c.f)||[1,0,0],e:N(c.e)||[0,0],ev:N(c.ev),at:c.at?[c.at[0],vnum(c.at[1])]:null,cut:c.cut===undefined?null:vnum(c.cut),top:c.top?vnum(c.top):4,n:c.n||["X","Y"]}},
 controls:st=>st.at?[{k:"v",label:"the given value of "+(st.at[0]==="x"?st.n[0]:st.n[1]),min:+((st.at[0]==="x"?st.x[0]:0)+0.05).toFixed(2),max:+((st.at[0]==="x"?(st.x[1]===null?st.top:st.x[1]):(st.hi===null||st.x[1]===null?st.top:Math.max(...[0,0.25,0.5,0.75,1].map(t=>st.hi.reduceRight((s,c)=>s*(st.x[0]+(st.x[1]-st.x[0])*t)+c,0)))))-0.05).toFixed(2),step:0.05,val:st.v===undefined?st.at[1]:st.v,fmt:v=>+(+v).toFixed(2)}]:[],
 draw(st){
   if(st.v!==undefined)st=Object.assign({},st,{at:[st.at[0],+st.v]});
   const I=rgInfo(st),R=I.R,T=R.total,[A,B]=st.n,top=st.top,xe=st.x[1]===null?top:st.x[1],hiD=x=>st.hi===null?top:Math.min(I.hi(x),st.x[1]===null?top:1/0);
   const n=36,xs=Array.from({length:n+1},(_,i)=>st.x[0]+(xe-st.x[0])*i/n),yM=Math.max(...xs.map(hiD)),ym=Math.min(0,...xs.map(I.lo)),x0=Math.min(0,st.x[0]);
   const H=300,W=Math.min(400,Math.max(240,(xe-x0)/(yM-ym)*250)),L=310-W/2,X=x=>L+(x-x0)/(xe-x0)*W*0.94,Y=y=>H-40-(y-ym)/(yM-ym)*(H-80),pt=(x,y)=>X(x).toFixed(1)+","+Y(y).toFixed(1);
   const flat=st.f.length===3&&!st.f[1]&&!st.f[2]&&!st.e[0]&&!st.e[1],J=14,cells=[];let mx=0,s="";
   const loD=x=>Math.min(I.lo(x),hiD(x));
   const edge=xs.map(x=>pt(x,hiD(x))).concat(xs.slice().reverse().map(x=>pt(x,loD(x)))).join(" ");
   if(flat)s+='<polygon points="'+edge+'" fill="var(--accent)" fill-opacity=".2"/>';
   else{for(let i=0;i<n;i+=2)for(let j=0;j<J;j++){const a=xs[i],b=xs[i+2],y=(x,k)=>loD(x)+(hiD(x)-loD(x))*k/J,m=xs[i+1],v=I.f(m,y(m,j+0.5));mx=Math.max(mx,v);cells.push([[pt(a,y(a,j)),pt(b,y(b,j)),pt(b,y(b,j+1)),pt(a,y(a,j+1))].join(" "),v])}
     const cap=cells.map(c=>c[1]).sort((a,b)=>a-b)[Math.floor(cells.length*0.97)]||mx;
     s+=cells.map(c=>'<polygon points="'+c[0]+'" fill="var(--accent)" fill-opacity="'+(0.05+0.6*Math.min(1,c[1]/cap)).toFixed(2)+'"/>').join("")}
   if(st.ev){const q=Array.from({length:161},(_,i)=>st.x[0]+(xe-st.x[0])*i/160).map(x=>[x,I.part(x,Math.max(hiD(x),loD(x)))]).filter(w=>w[1][1]-w[1][0]>1e-9);
     s+='<polygon points="'+q.map(w=>pt(w[0],w[1][1])).concat(q.reverse().map(w=>pt(w[0],w[1][0]))).join(" ")+'" fill="var(--ochre)" fill-opacity=".45" stroke="var(--ochre)" stroke-width="2"/>'}
   s+='<polygon points="'+edge+'" fill="none" stroke="var(--accent)" stroke-width="2"'+(st.x[1]===null||st.hi===null?' stroke-dasharray="6 5"':"")+'/>';
   s+='<line x1="'+X(x0).toFixed(1)+'" y1="'+Y(0).toFixed(1)+'" x2="'+(X(xe)+22).toFixed(1)+'" y2="'+Y(0).toFixed(1)+'" stroke="var(--line2)"/><line x1="'+X(0).toFixed(1)+'" y1="'+Y(ym).toFixed(1)+'" x2="'+X(0).toFixed(1)+'" y2="'+(Y(yM)-24).toFixed(1)+'" stroke="var(--line2)"/>'+
     '<text x="'+(X(xe)+34).toFixed(1)+'" y="'+(Y(0)+7).toFixed(1)+'" class="vt">'+svgText(A.toLowerCase())+'</text><text x="'+(X(0)+10).toFixed(1)+'" y="'+(Y(yM)-10).toFixed(1)+'" class="vt">'+svgText(B.toLowerCase())+'</text>'+
     [...new Set([x0,xe])].filter(v=>v!==0||x0===0).map(v=>'<text x="'+X(v).toFixed(1)+'" y="'+(Y(ym)+22).toFixed(1)+'" text-anchor="middle" class="vt">'+vdec(v).replace("-","−")+'</text>').join("")+'<text x="'+(X(x0)-8).toFixed(1)+'" y="'+(Y(yM)+7).toFixed(1)+'" text-anchor="end" class="vt">'+vdec(yM)+'</text>';
   const S=I.slice,read=[["total probability",vval(T),T]];let h=H;
   if(R.area)read.push(["area of the region",vval(R.area),R.area]);
   const mX=R.x/T,mY=R.y/T,V=(l,v)=>read.push([l,vval(Math.abs(v)<1e-7?0:v),v]);
   V("E("+A+")",mX);V("E("+B+")",mY);V("Var("+A+")",R.xx/T-mX*mX);V("Var("+B+")",R.yy/T-mY*mY);V("E("+A+B+")",R.xy/T);V("Cov("+A+", "+B+")",R.xy/T-mX*mY);
   V("mean of Var("+B+" | "+A+")",R.vy/T);
   if(st.ev)V("probability of the marked part",R.ev/T);
   if(S){const onX=st.at[0]==="x",g=onX?A:B,o=onX?B:A,l=vdec(st.at[1]),end=w=>[w[0],Math.min(w[1],top)];
     s+=S.iv.map(end).map(w=>{const a=onX?[st.at[1],w[0]]:[w[0],st.at[1]],b=onX?[st.at[1],w[1]]:[w[1],st.at[1]];return '<line x1="'+X(a[0]).toFixed(1)+'" y1="'+Y(a[1]).toFixed(1)+'" x2="'+X(b[0]).toFixed(1)+'" y2="'+Y(b[1]).toFixed(1)+'" stroke="var(--bad)" stroke-width="4"/>'}).join("");
     const u0=onX?ym:x0,u1=onX?yM:xe;let mxs=0;for(let i=0;i<=200;i++)mxs=Math.max(mxs,S.c(u0+(u1-u0)*(i+0.5)/201));
     const p=plot(S.c,u0,u1,{ymin:0,ymax:mxs*1.2}),fl=S.iv.map(end).map(w=>{let d="M"+p.X(w[0]).toFixed(1)+" "+p.Y(0).toFixed(1);for(let i=0;i<=80;i++){const u=w[0]+(w[1]-w[0])*Math.min(1-1e-9,Math.max(1e-9,i/80));d+=" L"+p.X(u).toFixed(1)+" "+p.Y(S.c(u)).toFixed(1)}return d+" L"+p.X(w[1]).toFixed(1)+" "+p.Y(0).toFixed(1)});
     s+='<g transform="translate(0 '+(H+4)+')">'+axes(p,o.toLowerCase()+" on the red line ("+g+" = "+l+")","density",niceTicks(u0,u1))+fl.map(d=>'<path d="'+d+'" fill="var(--bad)" fill-opacity=".14" stroke="var(--bad)" stroke-width="2.4"/>').join("")+vline(p,S.mean,"vmark","mean")+(st.cut===null?"":vline(p,st.cut,"vmark3",vdec(st.cut)))+'</g>';h=H+VH+8;
     V("density of "+g+" at "+l,S.m/T);V("mean of "+o+" given "+g+" = "+l,S.mean);V("variance of "+o+" given "+g+" = "+l,S.vari);
     if(st.cut!==null)V("P("+o+" < "+vdec(st.cut)+" given "+g+" = "+l+")",S.below(st.cut))}
   return {svg:'<svg viewBox="0 0 620 '+h+'" class="viz" role="img" aria-label="The region where the joint density is positive, darker where the density is larger'+(S?", and the conditional density along one line across it":"")+'">'+s+'</svg>',read:read,note:""};
 }};

/* ---- a likelihood and the values it may use ----
   cfg: k with a: "beta" θᵃ(1−θ)ᵇ, "gamma" θᵃe^(−bθ), "inv" θ^(−a)e^(−b/θ), "norm" peak a and variance b, "max" θ^(−a) for θ ≥ b;
   r [from, to]: the allowed θ (null for no limit); pts: the only allowed θ; h: a value to mark; w [from, to]: the part drawn; t: the letter */
function lkInfo(st){
  const [a,b]=st.a,l={beta:t=>t>0&&t<1?a*Math.log(t)+b*Math.log(1-t):(t===0&&a===0)||(t===1&&b===0)?0:-1/0,gamma:t=>t>0?a*Math.log(t)-b*t:-1/0,inv:t=>t>0?-a*Math.log(t)-b/t:-1/0,norm:t=>-(t-a)*(t-a)/(2*b),max:t=>t>=b-1e-12?-a*Math.log(t/b):-1/0}[st.k];
  const peak={beta:a/(a+b),gamma:a/b,inv:b/a,norm:a,max:b}[st.k];let best=peak;
  if(st.r){if(st.r[0]!==null)best=Math.max(best,st.r[0]);if(st.r[1]!==null)best=Math.min(best,st.r[1])}
  if(st.pts)best=st.pts.reduce((m,t)=>l(t)>l(m)?t:m,st.pts[0]);
  return {l:l,peak:peak,best:best,rel:t=>Math.exp(l(t)-l(peak))};
}
VIZ["like"]={
 title:"The likelihood and its highest allowed point",
 init:c=>({k:c.k||"gamma",a:(c.a||[12,5]).map(vnum),r:c.r?c.r.map(v=>v===null?null:vnum(v)):null,pts:c.pts?c.pts.map(vnum):null,h:c.h===undefined?null:vnum(c.h),w:c.w?c.w.map(vnum):null,t:c.t||"θ"}),
 controls:st=>{const I=lkInfo(st),w=st.w||[0,2.5*I.peak];return st.pts?[]:[{k:"th",label:"candidate "+st.t,min:w[0],max:w[1],step:+((w[1]-w[0])/200).toPrecision(1),val:st.th===undefined?I.best:st.th,fmt:v=>+(+v).toFixed(3)}]},
 draw(st){
   const I=lkInfo(st),w=st.w||[0,st.k==="beta"?1:2.5*I.peak],rel=t=>{const v=I.rel(t);return isFinite(v)?v:0},p=plot(rel,w[0],w[1],{ymin:0,ymax:1.25}),th=st.th===undefined?I.best:+st.th;
   const bar=(a,b)=>b>a?'<rect x="'+p.X(a).toFixed(1)+'" y="'+VP.t+'" width="'+(p.X(b)-p.X(a)).toFixed(1)+'" height="'+(VH-VP.t-VP.b)+'" fill="var(--line2)" fill-opacity=".35"/>':"";
   let s="";if(st.r)s+=(st.r[0]===null?"":bar(w[0],Math.max(w[0],st.r[0])))+(st.r[1]===null?"":bar(Math.min(w[1],st.r[1]),w[1]));
   s+=axes(p,"candidate "+st.t+(st.r?" (grey: not allowed)":st.pts?" (dots: the allowed values)":""),"likelihood",niceTicks(w[0],w[1]));
   if(st.k==="max"){let d="M"+p.X(w[0]).toFixed(1)+" "+p.Y(0).toFixed(1)+" L"+p.X(I.peak).toFixed(1)+" "+p.Y(0).toFixed(1)+" L"+p.X(I.peak).toFixed(1)+" "+p.Y(1).toFixed(1);for(let i=1;i<=120;i++){const t=I.peak+(w[1]-I.peak)*i/120;d+=" L"+p.X(t).toFixed(1)+" "+p.Y(rel(t)).toFixed(1)}s+='<path d="'+d+'" class="vcurve"/>'}
   else s+='<path d="'+p.d+'" class="vcurve'+(st.pts?" aux":"")+'"/>';
   if(st.pts)s+=st.pts.filter(t=>t>=w[0]&&t<=w[1]).map(t=>'<line x1="'+p.X(t).toFixed(1)+'" y1="'+p.Y(0).toFixed(1)+'" x2="'+p.X(t).toFixed(1)+'" y2="'+p.Y(rel(t)).toFixed(1)+'" stroke="var(--line2)" stroke-width="2"/><circle cx="'+p.X(t).toFixed(1)+'" cy="'+p.Y(rel(t)).toFixed(1)+'" r="6" fill="'+(t===I.best?"var(--bad)":"var(--accent)")+'"/>').join("");
   s+=vline(p,I.best,"vmark","highest at "+vdec4(I.best))+(st.h===null?"":vline(p,st.h,"vmark3",""))+(st.pts?"":'<circle cx="'+p.X(th).toFixed(1)+'" cy="'+p.Y(rel(th)).toFixed(1)+'" r="5" class="vdot"/>');
   const read=[["estimate",vval(I.best),I.best],["peak of the whole curve",vval(I.peak),I.peak],["your "+st.t,vtiny(th),th],["likelihood ÷ peak",vtiny(rel(th)),rel(th)]];
   if(st.h!==null)read.push(["height at "+vdec4(st.h),vtiny(rel(st.h)),rel(st.h)]);
   return {svg:'<svg viewBox="0 0 '+VW+' '+(VH+6)+'" class="viz" role="img" aria-label="Likelihood curve with its highest allowed point marked">'+s+'</svg>',read:read,note:""};
 }};

/* ---- the weights of past shocks, and the variance they add up to ----
   cfg: p1, p2 (AR coefficients), t1 (MA coefficient, minus convention), s2 (shock variance), h (steps ahead to mark), K (weights drawn) */
VIZ["psi"]={
 title:"How long a shock lasts, and the variance it builds up",
 init:c=>({p1:c.p1||0,p2:c.p2||0,t1:c.t1||0,s2:c.s2||1,h:c.h||0,K:c.K||12}),
 controls:st=>[{k:"p1",label:"φ₁",min:-0.95,max:0.95,step:0.05,val:st.p1,fmt:v=>(+v).toFixed(2)},{k:"t1",label:"θ₁",min:-0.95,max:0.95,step:0.05,val:st.t1,fmt:v=>(+v).toFixed(2)}],
 draw(st){
   const w=[1,st.p1-st.t1],ok=st.p1+st.p2<1&&st.p2-st.p1<1&&Math.abs(st.p2)<1;for(let j=2;j<6000;j++)w.push(st.p1*w[j-1]+st.p2*w[j-2]);
   if(!ok)return {svg:'<svg viewBox="0 0 '+VW+' 60" class="viz" role="img" aria-label="Not stationary"><text x="310" y="34" text-anchor="middle" class="vt">not stationary: the variance has no limit</text></svg>',read:[["variance of the series","no limit"]],note:""};
   const sum=w.reduce((a,b)=>a+b,0),sq=w.reduce((a,b)=>a+b*b,0),V=st.s2*sq,K=st.K,cum=[];let c=0;for(let j=0;j<=K;j++){c+=w[j]*w[j]*st.s2;cum.push(c)}
   const mn=Math.min(0,...w.slice(0,K+1)),p=plot(()=>0,-0.6,K+0.6,{ymin:mn*1.15,ymax:1.15}),q=plot(()=>0,0.4,K+1.6,{ymin:0,ymax:V*1.2}),bars=(P,a,f,x0)=>a.map((v,j)=>'<rect x="'+(P.X(j+x0)-11).toFixed(1)+'" y="'+Math.min(P.Y(0),P.Y(v)).toFixed(1)+'" width="22" height="'+Math.abs(P.Y(v)-P.Y(0)).toFixed(1)+'" fill="'+f(j)+'"/>').join("");
   const ax=Array.from({length:Math.floor(K/2)+1},(_,i)=>2*i);
   const s=axes(p,"steps since the shock","weight",ax)+(mn<0?'<line x1="'+VP.l+'" y1="'+p.Y(0).toFixed(1)+'" x2="'+(VW-VP.r)+'" y2="'+p.Y(0).toFixed(1)+'" stroke="var(--line2)"/>':"")+bars(p,w.slice(0,K+1),()=>"var(--accent)",0)+
     '<g transform="translate(0 '+(VH+10)+')">'+axes(q,"steps ahead (line: variance of the series)","error variance",ax.map(v=>v+1))+bars(q,cum,j=>j+1===st.h?"var(--bad)":"var(--ochre)",1)+'<line x1="'+VP.l+'" y1="'+q.Y(V).toFixed(1)+'" x2="'+(VW-VP.r)+'" y2="'+q.Y(V).toFixed(1)+'" class="vhline"/></g>';
   const read=[["weight at step 1",v4(w[1]),w[1]],["sum of the weights",v4(sum),sum],["sum of the squared weights",v4(sq),sq],["variance of the series",v4(V),V],["σ² × (sum of the weights)²",v4(st.s2*sum*sum),st.s2*sum*sum]];
   if(st.h){const e=cum[st.h-1];read.push(["error variance "+st.h+" steps ahead",v4(e),e],["share of the limit",v4(e/V),e/V])}
   return {svg:'<svg viewBox="0 0 '+VW+' '+(2*VH+16)+'" class="viz" role="img" aria-label="Bars for the weight of a shock after each number of steps, and bars for the forecast error variance rising to its limit">'+s+'</svg>',read:read,note:""};
 }};

/* a frame with numbers on both axes: x0, x1, y0, y1 are the ends of the axes */
function vframe(x0,x1,y0,y1,xl,yl,H){
  const L=66,R=VW-16,T=30,B=H-52,X=x=>L+(R-L)*(x-x0)/(x1-x0),Y=y=>B-(B-T)*(y-y0)/(y1-y0),e=v=>String(v).replace("-","−");
  const s='<line x1="'+L+'" y1="'+B+'" x2="'+R+'" y2="'+B+'" stroke="var(--line2)"/><line x1="'+L+'" y1="'+T+'" x2="'+L+'" y2="'+B+'" stroke="var(--line2)"/>'+
    niceTicks(x0,x1).map(t=>'<line x1="'+X(t).toFixed(1)+'" y1="'+B+'" x2="'+X(t).toFixed(1)+'" y2="'+(B+4)+'" stroke="var(--line2)"/><text x="'+X(t).toFixed(1)+'" y="'+(B+22)+'" text-anchor="middle" class="vt">'+e(t)+'</text>').join("")+
    niceTicks(y0,y1).filter(t=>Y(t)<B-8||y0===t).map(t=>'<line x1="'+(L-4)+'" y1="'+Y(t).toFixed(1)+'" x2="'+L+'" y2="'+Y(t).toFixed(1)+'" stroke="var(--line2)"/><text x="'+(L-7)+'" y="'+(Y(t)+5).toFixed(1)+'" text-anchor="end" class="vt">'+e(t)+'</text>').join("")+
    '<text x="'+((L+R)/2)+'" y="'+(H-5)+'" text-anchor="middle" class="vt">'+svgText(xl)+'</text><text x="'+(L-14)+'" y="18" class="vt">'+svgText(yl)+'</text>';
  const seg=(a,b,c,d,o)=>'<line x1="'+X(a).toFixed(1)+'" y1="'+Y(b).toFixed(1)+'" x2="'+X(c).toFixed(1)+'" y2="'+Y(d).toFixed(1)+'" '+o+'/>';
  // the part of the line y = p + q·x that lies inside the frame; a null q is an upright line at x = p
  const line=(p,q,o)=>{if(q===null)return seg(p,y0,p,y1,o);let a=x0,b=x1;if(q){const u=(y0-p)/q,v=(y1-p)/q;a=Math.max(a,Math.min(u,v));b=Math.min(b,Math.max(u,v))}return a<b?seg(a,p+q*a,b,p+q*b,o):""};
  return {X:X,Y:Y,s:s,seg:seg,line:line};
}

/* ---- two variables that move together: ellipses and the two regression lines ----
   cfg: m [mean of X, mean of Y], v [Var X, Var Y], c: their covariance; or pts [x, y, x, y, …], from which these are computed (divisor n);
   at: ["x", v] or ["y", v], a given value; both: 1 draws the line of X on Y too; flat: 1 for data that need not be normal (no ellipses);
   n: the names of the two variables */
VIZ["bvn"]={
 title:"Two variables that move together",
 init(c){let m=(c.m||[0,0]).map(vnum),v=(c.v||[1,1]).map(vnum),k=vnum(c.c||0),P=null;
   if(c.pts){P=[];const z=c.pts.map(vnum);for(let i=0;i<z.length;i+=2)P.push([z[i],z[i+1]]);const n=P.length,A=f=>P.reduce((s,p)=>s+f(p),0)/n;m=[A(p=>p[0]),A(p=>p[1])];v=[A(p=>(p[0]-m[0])*(p[0]-m[0])),A(p=>(p[1]-m[1])*(p[1]-m[1]))];k=A(p=>(p[0]-m[0])*(p[1]-m[1]))}
   return {m:m,v:v,c:k,pt:P,at:c.at?[c.at[0],vnum(c.at[1])]:null,both:!!c.both,flat:!!c.flat,n:c.n||["X","Y"]}},
 controls:st=>{if(!st.at)return [];const i=st.at[0]==="x"?0:1,s=Math.sqrt(st.v[i]);return [{k:"g",label:"the given value of "+st.n[i],min:+(st.m[i]-2.5*s).toPrecision(3),max:+(st.m[i]+2.5*s).toPrecision(3),step:+(s/40).toPrecision(1),val:st.g===undefined?st.at[1]:st.g,fmt:v=>v4(+(+v).toFixed(3))}]},
 draw(st){
   const [mx,my]=st.m,[vx,vy]=st.v,c=st.c,sx=Math.sqrt(vx),sy=Math.sqrt(vy),r=c/sx/sy,[A,B]=st.n,byx=c/vx,bxy=c/vy,H=330,g=st.at?(st.g===undefined?st.at[1]:+st.g):0,onX=st.at&&st.at[0]==="x";
   let x0=mx-2.9*sx,x1=mx+2.9*sx,y0=my-2.9*sy,y1=my+2.9*sy;
   if(st.pt){const xs=st.pt.map(p=>p[0]),ys=st.pt.map(p=>p[1]);x0=Math.min(x0,...xs);x1=Math.max(x1,...xs);y0=Math.min(y0,...ys);y1=Math.max(y1,...ys)}
   if(st.at){const e=onX?my+byx*(g-mx):mx+bxy*(g-my);if(onX){x0=Math.min(x0,g-0.3*sx);x1=Math.max(x1,g+0.3*sx);y0=Math.min(y0,e-1.2*sy);y1=Math.max(y1,e+1.2*sy)}else{y0=Math.min(y0,g-0.3*sy);y1=Math.max(y1,g+0.3*sy);x0=Math.min(x0,e-1.2*sx);x1=Math.max(x1,e+1.2*sx)}}
   const F=vframe(x0,x1,y0,y1,A.length>2?A:A.toLowerCase(),B.length>2?B:B.toLowerCase(),H);let s=F.s;
   const el=k=>Array.from({length:97},(_,i)=>{const t=i*Math.PI/48;return F.X(mx+k*sx*Math.cos(t)).toFixed(1)+","+F.Y(my+k*sy*(r*Math.cos(t)+Math.sqrt(1-r*r)*Math.sin(t))).toFixed(1)}).join(" ");
   if(!st.flat)s+=[2.4477,1.1774].map(k=>'<polygon points="'+el(k)+'" fill="var(--accent)" fill-opacity=".13" stroke="var(--accent)" stroke-opacity=".5"/>').join("");
   s+=F.seg(mx,y0,mx,y1,'stroke="var(--line2)" stroke-dasharray="3 4"')+F.seg(x0,my,x1,my,'stroke="var(--line2)" stroke-dasharray="3 4"');
   const twoLines=st.both||(st.at&&!onX);
   if(!st.at||onX||st.both)s+=F.line(my-byx*mx,byx,'stroke="var(--accent)" stroke-width="3"');
   if(twoLines)s+=bxy?F.line(my-mx/bxy,1/bxy,'stroke="var(--ochre)" stroke-width="3" stroke-dasharray="9 5"'):F.line(mx,null,'stroke="var(--ochre)" stroke-width="3" stroke-dasharray="9 5"');
   if(st.pt)s+=st.pt.map(p=>'<circle cx="'+F.X(p[0]).toFixed(1)+'" cy="'+F.Y(p[1]).toFixed(1)+'" r="6" fill="var(--bad)"/>').join("");
   const read=[["mean of "+A,vval(mx),mx],["mean of "+B,vval(my),my],["Var("+A+")",vval(vx),vx],["Var("+B+")",vval(vy),vy],["Cov("+A+", "+B+")",vval(c),c],["correlation",vval(r),r],["r²",vval(r*r),r*r],["slope of "+B+" on "+A,vval(byx),byx],["slope of "+A+" on "+B,vval(bxy),bxy],
     ["Var("+B+" | "+A+")",vval(vy-c*byx),vy-c*byx],["Var("+A+" | "+B+")",vval(vx-c*bxy),vx-c*bxy]];
   if(!st.flat){const q=0.25+Math.asin(r)/2/Math.PI;read.push(["P(both above their means)",vval(q),q])}
   if(st.at){const e=onX?my+byx*(g-mx):mx+bxy*(g-my),w=Math.sqrt(Math.max(0,onX?vy-c*byx:vx-c*bxy)),o='stroke="var(--bad)" stroke-width="2" stroke-dasharray="5 4"',t='stroke="var(--bad)" stroke-width="6" stroke-opacity=".55"';
     s+=onX?F.seg(g,y0,g,y1,o)+F.seg(g,e-w,g,e+w,t):F.seg(x0,g,x1,g,o)+F.seg(e-w,g,e+w,g,t);
     s+='<circle cx="'+F.X(onX?g:e).toFixed(1)+'" cy="'+F.Y(onX?e:g).toFixed(1)+'" r="7" fill="var(--bad)" stroke="var(--surface)" stroke-width="2"/>';
     read.push(["E("+(onX?B+" | "+A:A+" | "+B)+" = "+v4(g)+")",vval(e),e])}
   return {svg:'<svg viewBox="0 0 '+VW+' '+H+'" class="viz" role="img" aria-label="'+(st.flat?"":"Ellipses that hold 50% and 95% of a bivariate normal distribution, with ")+(twoLines?"regression lines of the two variables":"the regression line of "+svgText(B)+" on "+svgText(A))+'">'+s+'</svg>',read:read,note:""};
 }};

/* ---- how a design shares out its degrees of freedom and its sum of squares ----
   cfg: src [name, …] with the error last; df [ … ]; ss [ … ] (null where it is not known); to: the degrees of freedom after a change of the design */
VIZ["anova"]={
 title:"How a design shares out its degrees of freedom",
 init:c=>({src:c.src||["Treatments","Error"],df:(c.df||[3,16]).map(vnum),ss:c.ss?c.ss.map(v=>v===null?null:vnum(v)):null,to:c.to?c.to.map(vnum):null}),
 controls:()=>[],
 draw(st){
   const n=st.src.length,E=n-1,L=88,R=VW-10,C=["var(--accent)","var(--ochre)","var(--ok)","var(--bad)","var(--accent2,var(--accent))"],col=i=>i===E?"var(--fg3)":C[i%4],op=i=>i===E?.3:i>3?.3:.6,sum=a=>a.reduce((u,w)=>u+w,0),rows=[];
   const known=st.ss&&st.ss.every(v=>v!==null);if(known)rows.push(["SS",st.ss]);rows.push([st.to?"before":"df",st.df]);if(st.to)rows.push(["after",st.to]);
   const big=st.to?Math.max(sum(st.df),sum(st.to)):0;let s="";
   rows.forEach((w,j)=>{const y=12+j*48,T=big||sum(w[1]);let x=L;s+='<text x="'+(L-10)+'" y="'+(y+25)+'" text-anchor="end" class="vt">'+w[0]+'</text>';
     w[1].forEach((v,i)=>{const wd=(R-L)*v/T,t=vdec(v);s+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+Math.max(wd-2,1).toFixed(1)+'" height="36" fill="'+col(i)+'" fill-opacity="'+op(i)+'"/>'+(wd>t.length*13+8?'<text x="'+(x+wd/2).toFixed(1)+'" y="'+(y+25)+'" text-anchor="middle" class="vt vl">'+t+'</text>':"");x+=wd})});
   const y=12+rows.length*48+22;st.src.forEach((t,i)=>{const X=i%2?330:24,Y=y+Math.floor(i/2)*30;s+='<rect x="'+X+'" y="'+(Y-13)+'" width="16" height="16" fill="'+col(i)+'" fill-opacity="'+op(i)+'"/><text x="'+(X+24)+'" y="'+(Y+1)+'" class="vt">'+svgText(t)+'</text>'});
   const H=y+Math.floor((n-1)/2)*30+14,read=[];
   st.src.forEach((t,i)=>read.push(["df "+t,vval(st.df[i]),st.df[i]]));read.push(["df total",vval(sum(st.df)),sum(st.df)]);
   if(st.to)read.push(["df "+st.src[E]+", after",vval(st.to[E]),st.to[E]],["change in df "+st.src[E],vval(st.to[E]-st.df[E]),st.to[E]-st.df[E]]);
   if(st.ss){const ms=st.ss.map((v,i)=>v===null?null:v/st.df[i]);if(known)read.push(["SS total",vval(sum(st.ss)),sum(st.ss)]);
     st.src.forEach((t,i)=>{if(ms[i]!==null){read.push(["SS "+t,vval(st.ss[i]),st.ss[i]],["MS "+t,vval(ms[i]),ms[i]]);if(i<E)read.push(["F "+t,vval(ms[i]/ms[E]),ms[i]/ms[E]])}})}
   return {svg:'<svg viewBox="0 0 '+VW+' '+H+'" class="viz" role="img" aria-label="Bars split between '+svgText(st.src.join(", "))+'">'+s+'</svg>',read:read,note:""};
 }};

/* ---- a polynomial, its slope at a point and its largest and smallest value ----
   cfg: p: coefficients, constant term first; w [from, to]; at: a point with its tangent; ch: 1 draws the chord between the two ends; g: "exp", "sin" or "cos", a dashed curve to compare with */
VIZ["curve"]={
 title:"A curve, its slope and its highest and lowest points",
 init:c=>({p:(c.p||[0,0,1]).map(vnum),w:(c.w||[0,2]).map(vnum),at:c.at===undefined?null:vnum(c.at),ch:!!c.ch,g:c.g||null}),
 controls:st=>st.at===null?[]:[{k:"x",label:"point x",min:st.w[0],max:st.w[1],step:+((st.w[1]-st.w[0])/100).toPrecision(1),val:st.x===undefined?st.at:st.x,fmt:v=>v4(+(+v).toFixed(2))}],
 draw(st){
   const f=x=>st.p.reduceRight((s,c)=>s*x+c,0),d=x=>{let s=0;for(let i=st.p.length-1;i>=1;i--)s=s*x+i*st.p[i];return s},g=st.g?Math[st.g]:null,[a,b]=st.w,N=400,H=300,V=Array.from({length:N+1},(_,i)=>f(a+(b-a)*i/N)),G=g?V.map((_,i)=>g(a+(b-a)*i/N)):[];
   const mn=Math.min(...V),mxv=Math.max(...V),lo=Math.min(mn,...G),hi=Math.max(mxv,...G),pad=(hi-lo)*0.12,F=vframe(a-(b-a)*0.04,b+(b-a)*0.04,lo-pad,hi+pad,"x","f(x)",H),path=(h,c)=>'<path d="'+Array.from({length:161},(_,i)=>{const x=a+(b-a)*i/160;return(i?"L":"M")+F.X(x).toFixed(1)+" "+F.Y(h(x)).toFixed(1)}).join(" ")+'" class="'+c+'"/>';
   let s=F.s;if(lo<0&&hi>0)s+=F.seg(a,0,b,0,'stroke="var(--line2)" stroke-dasharray="3 4"');
   if(g)s+=path(g,"vcurve alt");s+=path(f,"vcurve");const ch=(f(b)-f(a))/(b-a),dot=(x,c)=>'<circle cx="'+F.X(x).toFixed(1)+'" cy="'+F.Y(f(x)).toFixed(1)+'" r="6" fill="'+c+'"/>';
   if(st.ch)s+=F.seg(a,f(a),b,f(b),'stroke="var(--ochre)" stroke-width="2.5" stroke-dasharray="8 5"')+dot(a,"var(--ochre)")+dot(b,"var(--ochre)");
   const read=[["largest value",vval(mxv),mxv],["smallest value",vval(mn),mn],["f("+v4(a)+")",vval(f(a)),f(a)],["f("+v4(b)+")",vval(f(b)),f(b)]];
   if(st.ch)read.push(["slope of the chord",vval(ch),ch]);
   if(st.at!==null){const x=st.x===undefined?st.at:+st.x,q=d(x);s+=F.line(f(x)-q*x,q,'stroke="var(--bad)" stroke-width="2.5"')+dot(x,"var(--bad)");read.push(["height at the point",vval(f(x)),f(x)],["slope at the point",vval(q),q]);if(g)read.push(["true value at the point",vtiny(g(x)),g(x)])}
   return {svg:'<svg viewBox="0 0 '+VW+' '+H+'" class="viz" role="img" aria-label="A curve'+(st.ch?", the straight line between its ends":"")+(st.at!==null?" and the tangent at one point":"")+'">'+s+'</svg>',read:read,note:""};
 }};

/* ---- points, the least squares line and what it leaves over ----
   cfg: x, y; o: 1 for a line through the origin; hi: which point to mark (1 for the first); xl, yl */
VIZ["fit"]={
 title:"The least squares line and the gaps it leaves",
 init:c=>({x:(c.x||[0,1,2]).map(vnum),y:(c.y||[1,3,2]).map(vnum),o:!!c.o,h:c.hi||0,xl:c.xl||"x",yl:c.yl||"y"}),
 controls:()=>[],
 draw(st){
   const x=st.x,y=st.y,n=x.length,S=a=>a.reduce((s,v)=>s+v,0),mx=S(x)/n,my=S(y)/n,cx=st.o?0:mx,cy=st.o?0:my,sxx=S(x.map(v=>(v-cx)*(v-cx))),b=S(x.map((v,i)=>(v-cx)*(y[i]-cy)))/sxx,a=cy-b*cx,rss=S(x.map((v,i)=>Math.pow(y[i]-a-b*v,2))),tss=S(y.map(v=>(v-my)*(v-my))),k=st.o?1:2;
   const lx=Math.min(...x,st.o?0:1/0),hx=Math.max(...x),ly=Math.min(...y,...x.map(v=>a+b*v),st.o?0:1/0),hy=Math.max(...y,...x.map(v=>a+b*v)),px=(hx-lx)*0.1,py=(hy-ly)*0.14,F=vframe(lx-px,hx+px,ly-py,hy+py,st.xl,st.yl,300);
   let s=F.s+x.map((v,i)=>F.seg(v,y[i],v,a+b*v,'stroke="var(--bad)" stroke-width="2.5" stroke-dasharray="4 3"')).join("")+F.line(a,b,'stroke="var(--accent)" stroke-width="3"')+x.map((v,i)=>'<circle cx="'+F.X(v).toFixed(1)+'" cy="'+F.Y(y[i]).toFixed(1)+'" r="'+(i===st.h-1?9:6)+'" fill="'+(i===st.h-1?"var(--ochre)":"var(--accent)")+'"/>').join("");
   const R=1-rss/tss,z=v=>Math.abs(v)<1e-12?0:v,V=(l,v)=>read.push([l,vval(z(v)),z(v)]),read=[];V("slope",b);if(!st.o)V("height at x = 0",a);V("sum of squared gaps",rss);if(tss>0){V("R²",R);if(!st.o&&n>2)V("adjusted R²",1-(rss/(n-k))/(tss/(n-1)))}if(n>k)V("s²",rss/(n-k));
   if(st.h){const u=x[st.h-1];V("leverage of the marked point",(st.o?0:1/n)+(u-cx)*(u-cx)/sxx);V("fitted value at the marked point",a+b*u)}
   return {svg:'<svg viewBox="0 0 '+VW+' 300" class="viz" role="img" aria-label="Points, the least squares line and the vertical gaps between them">'+s+'</svg>',read:read,note:""};
 }};
