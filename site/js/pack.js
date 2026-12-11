// Pack opening: timeline, rendering and input. Settings live in config.js, the card list in cards.js.
const ALL=CARDS.base, LEGENDS=CARDS.legends||{}, UPGRADES=CARDS.upgrades||{}, ITEMS=CARDS.items||[], PACK=CFG.packSize, INF_RATE=CFG.informRate, LEG_RATE=CFG.legendRate||0, ITEM_RATE=CFG.itemRate||0;
const SHINIES=CARDS.shinies||{}, SHINY_RATE=CFG.shinyRate||0;
const INFORMS=Object.assign({},SHINIES,UPGRADES,CARDS.informs);   // rider -> the special card tucked behind their slot
const RARE_POOL=[...Object.values(CARDS.informs),...Object.values(UPGRADES)];
const SPECIALS=[...RARE_POOL,...Object.values(LEGENDS),...Object.values(SHINIES)], TOTAL=ALL.length+SPECIALS.length;
const nice=k=>k.replace('SHN_','Shiny ').replace('ITM_','').replace('UPG_','Upgrade ').replace('INF_','In form ').replace('LEG_','Legend ').replace(/_/g,' ');
const $=id=>document.getElementById(id);
// Size the 1080x1920 stage with CSS zoom (not a scale transform) so iPhone Safari/Chrome draw
// layers at their on-screen size. A scale transform made WebKit rasterise every layer at full
// 1080px x 3 retina and run out of memory.
function fit(){const s=Math.min(innerWidth/1080,innerHeight/1920), st=$('stage');
 st.style.zoom=s; window.SC=s; window.OX=(innerWidth-1080*s)/2; window.OY=(innerHeight-1920*s)/2;
 st.style.left=(window.OX/s)+'px'; st.style.top=(window.OY/s)+'px';}
addEventListener('resize',fit);fit();
let owned=new Set();
try{owned=new Set(JSON.parse(localStorage.getItem('foran27')||'[]'))}catch(e){}
const save=()=>{try{localStorage.setItem('foran27',JSON.stringify([...owned]))}catch(e){}};
// ---------- elements
const N=8, ring=[...Array(N)].map(()=>{const d=document.createElement('div');d.className='rp';d.innerHTML='<img src="img/pack.webp" alt=""><div class="sh"></div>';$('ring').appendChild(d);return d});
const cards=[...Array(PACK)].map(()=>{const c=document.createElement('div');c.className='card';
 c.innerHTML=`<div class="f"><img alt=""><div class="holo"></div><div class="foilx"></div><div class="glint"></div><div class="dim"></div></div><div class="b"><img src="img/Back.webp" alt=""><div class="dim"></div></div><div class="new">NEW</div>`;$('cards').appendChild(c);
 c._img=c.querySelector('.f img');c._holo=c.querySelector('.holo');c._foil=c.querySelector('.foilx');c._glint=c.querySelector('.glint');c._dims=c.querySelectorAll('.dim');c._new=c.querySelector('.new');return c});
const gems=[...Array(4)].map(()=>{const g=document.createElement('div');g.className='gem';$('gems').appendChild(g);return g});
let seed=11;const srnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const spk=[...Array(24)].map(()=>{const s=document.createElement('div');s.className='spk';$('cam').appendChild(s);return {el:s,x:100+srnd()*880,y:280+srnd()*1200,d:srnd(),z:0.5+srnd()*1.1}});
const SLOTS=[...ALL,...Object.keys(LEGENDS)];
const grid=SLOTS.map(n=>{const d=document.createElement('div');d.className='slot'+(LEGENDS[n]?' leg':'');
 d.innerHTML=(INFORMS[n]?'<div class="gc under"></div>':'')+'<div class="gc top"></div>';$('grid').appendChild(d);
 d.addEventListener('click',()=>openViewer(n));return d});
const kgrid=ITEMS.map((k,i)=>{const d=document.createElement('div');d.className='slot';d.innerHTML='<div class="gc top"></div>';
 d._x=((i%3)-1)*215; d._y=[-330,-50,230][Math.floor(i/3)]; d._s=1; d.style.transform=`translate(${d._x}px,${d._y}px)`;
 d.addEventListener('click',()=>openViewer(k)); $('kgrid').appendChild(d); return d});
let tab='riders';
function setTab(t){tab=t; $('sum').classList.toggle('kit',t==='kit'); [...document.querySelectorAll('#tabs button')].forEach(b=>b.classList.toggle('on',b.dataset.t===t)); if(t==='kit')$('kitNew').textContent=''; countText();}
function countText(){const r=[...owned].filter(k=>ALL.includes(k)||SPECIALS.includes(k)).length, i=ITEMS.filter(k=>owned.has(k)).length;
 $('sumCount').textContent=tab==='kit'?`KIT BAG ${i} / ${ITEMS.length}`:`COLLECTED ${r} / ${TOTAL}`;}
document.querySelectorAll('#tabs button').forEach(b=>b.addEventListener('click',()=>setTab(b.dataset.t)));
function setGC(el,key,under,dark){if(!el)return; const has=owned.has(key);
 el.className='gc'+(under?' under':' top')+(has?(ORDER.includes(key)?' got':''):' unk'+(dark?' dk':''));
 el.style.backgroundImage=has?`url(img/${key}.webp)`:'none'; el.setAttribute('aria-label',has?nice(key):'Not found yet');}
const fx=$('fx').getContext('2d'); let fxWas=true;
const HEAVY=['dim','spill','glowIn','rays','rays2','burst','rainbow','rareGlow','halo','shadow','flash','bgR'].map($);
// ---------- maths
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), p=(t,a,b)=>cl((t-a)/(b-a)), lerp=(a,b,k)=>a+(b-a)*k;
const eo=x=>1-Math.pow(1-x,3), ei=x=>x*x*x, eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2, eo5=x=>1-Math.pow(1-x,5);
const back=x=>{const c1=1.5,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const env=(t,t0,d)=>t<t0||t>t0+d?0:Math.pow(1-(t-t0)/d,2);              // instant hit, quadratic decay
const pulse=(t,t0,d,up=.15)=>{const k=p(t,t0,t0+d);return k<=0||k>=1?0:(k<up?eo(k/up):1-eio((k-up)/(1-up)))};
const hash=n=>{n=Math.sin(n*127.1+311.7)*43758.5453;return n-Math.floor(n)};
// ---------- timeline (seconds)
// jagged tear line across the pack (pack px). Top strip keeps everything above it, body everything below.
const TEAR=(()=>{const pts=[];let sd=7;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
 for(let x=0;x<=700;x+=28)pts.push([x,150+(r()-.5)*22+((x/28)%2?6:-6)]);return pts})();
const TOPCLIP=`polygon(0 0,700px 0,${TEAR.slice().reverse().map(([x,y])=>`${x}px ${y}px`).join(',')})`;
$('pBot').style.clipPath=`polygon(${TEAR.map(([x,y])=>`${x}px ${y-128}px`).join(',')},700px 952px,0 952px)`;
const RY=860, PS=0.92, PY=-40, TEARY=960+PY+(150-540)*PS, CARDY=891;
const T_ZOOM=CFG.t.zoom, T_CUT0=CFG.t.cutGate, TB=T_CUT0+0.3, T_C0=TB+CFG.t.firstCardDelay, D=CFG.t.cardStep, NC=PACK-1;
const T_R=T_C0+NC*D, T_FLIP=T_R+CFG.t.informCharge, T_REV=T_FLIP+CFG.t.informFlip; let INF=false, RD=D, T_G=T_R+D;
let ORDER=[],GEMS=[],NEW=[];
function newPack(){
 const pool=[...ALL].sort(()=>Math.random()-.5); ORDER=pool.slice(0,PACK);
 const r=Math.random(), pick=o=>{const ks=Object.values(o);return ks[Math.floor(Math.random()*ks.length)]};
 const hasS=Object.keys(SHINIES).length, hasL=Object.keys(LEGENDS).length;
 KIND=hasS&&r<SHINY_RATE?'shiny':hasL&&r<SHINY_RATE+LEG_RATE?'legend':r<SHINY_RATE+LEG_RATE+INF_RATE?'inform':null; INF=!!KIND;
 if(KIND)ORDER[NC]=KIND==='legend'?pick(LEGENDS):KIND==='shiny'?pick(SHINIES):RARE_POOL[Math.floor(Math.random()*RARE_POOL.length)];
 if(ITEMS.length&&Math.random()<ITEM_RATE)ORDER[Math.floor(Math.random()*NC)]=ITEMS[Math.floor(Math.random()*ITEMS.length)];
 $('rareTxt').textContent=KIND==='legend'?'LEGEND':KIND==='shiny'?'SHINY':ORDER[NC]&&ORDER[NC].startsWith('UPG_')?'UPGRADE':'IN FORM';
 TINT=KIND==='legend'?'#ffd98a':KIND==='shiny'?'#9fe8ff':KIND==='inform'?'#ff6680':'#ffffff'; $('wrap').style.setProperty('--tint',TINT); $('wrap').classList.toggle('legend',KIND==='legend');
 RD=INF?CFG.t.informTotal:D; T_G=T_R+RD;
 GEMS=ORDER.map((_,i)=>i===NC&&INF?4:1);
 NEW=ORDER.map(n=>!owned.has(n));
 cards.forEach((c,i)=>{c._img.src=`img/${ORDER[i]}.webp`;c._img.decode&&c._img.decode().catch(()=>{});c._img.alt=nice(ORDER[i]);c.classList.toggle('inf',SPECIALS.includes(ORDER[i]));c.classList.toggle('item',ITEMS.includes(ORDER[i]))});
}
let finished=false, TINT='#ffffff', leave=0, KIND=null, tilt={x:0,y:0}, tiltT={x:0,y:0}, hold=null, gTilt=0;
let gates=[], clock=0, last=performance.now(), waiting=null, sliceDrag=null, sliceDrag0=0;
let spin=0, spinTarget=0, autoT=0, carDrag=null;
function setGates(){gates=[{t:T_ZOOM[0],k:'tap'},{t:T_CUT0,k:'swipe'}];
 for(let i=0;i<NC;i++)gates.push({t:T_C0+i*D+D-0.3,k:'tap'}); gates.push({t:T_G-0.35,k:'tap'}); gates.push({t:T_G+1.6,k:'end'});}
function start(){finished=false;newPack();setGates();clock=0;waiting=null;spinTarget=Math.round(spin);autoT=0;$('sum').classList.remove('on');}
function release(){if(!waiting)return; const g=waiting; gates=gates.filter(x=>x!==g); waiting=null;}
// ---------- particles: pure functions of t, so scrubbing / skipping always looks right
const FOIL=[['#8c1a2b','#5e0f1c'],['#b8304a','#7a1a2f'],['#f4ecea','#bfb0ad'],['#e2bd63','#9c7a2c'],['#ffffff','#d8d0ce']];
function foil(t,t0,x,y,n,sd){const dt=t-t0; if(dt<0||dt>2.6)return; fx.globalCompositeOperation='source-over';
 for(let k=0;k<n;k++){const r1=hash(sd+k),r2=hash(sd+k*1.9+2),r3=hash(sd+k*2.7+5),r4=hash(sd+k*3.3+9);
  const life=1.6+r3*1.0, a=dt/life; if(a>=1)continue;
  const ang=-Math.PI*(0.15+0.7*r1), v=900+r2*1100, drag=Math.exp(-dt*2.4), dist=(1-drag)/2.4;
  const px=x+(r4-.5)*560+Math.cos(ang)*v*dist+Math.sin(dt*5+k)*30*dt, py=y+Math.sin(ang)*v*dist+0.5*700*dt*dt*(0.6+0.4*r3);
  const flip=Math.cos(dt*(7+r2*9)+k), c=FOIL[k%FOIL.length], w=16+r1*14, h=9+r4*8;
  fx.save(); fx.translate(px,py); fx.rotate(r3*6+dt*(1.5+r1*3)); fx.scale(1,Math.max(0.08,Math.abs(flip)));
  fx.globalAlpha=Math.min(1,(1-a)*3); fx.fillStyle=flip>0?c[0]:c[1]; fx.fillRect(-w/2,-h/2,w,h);
  if(flip>0.85){fx.globalAlpha*=0.8;fx.fillStyle='#fff';fx.fillRect(-w/2,-h/2,w,h*0.35);}
  fx.restore();}
 fx.globalAlpha=1; fx.globalCompositeOperation='lighter';}
function burst(t,t0,x,y,n,sd,o){const dt=t-t0; if(dt<0||dt>o.life)return;
 for(let k=0;k<n;k++){const r1=hash(sd+k),r2=hash(sd+k*1.7+3),r3=hash(sd+k*2.3+7),r4=hash(sd+k*3.1+11);
  const life=o.life*(0.45+0.55*r3), a=dt/life; if(a>=1)continue;
  const ang=o.a0+(o.a1-o.a0)*r1, sp=o.v*(0.35+0.65*r2);
  const x0=x+(r4-.5)*o.w, vx=Math.cos(ang)*sp, vy=Math.sin(ang)*sp;
  const drag=Math.exp(-dt*1.6), dist=(1-drag)/1.6;
  const px=x0+vx*dist, py=y+vy*dist+0.5*o.g*dt*dt, ux=vx*drag, uy=vy*drag+o.g*dt;
  const col=o.cols[k%o.cols.length], al=(1-a)*(a<.08?a/.08:1);
  fx.globalAlpha=al; fx.strokeStyle=col; fx.lineWidth=o.s*(0.5+r4)*(1-a*.6);
  fx.beginPath(); fx.moveTo(px,py); fx.lineTo(px-ux*0.045,py-uy*0.045); fx.stroke();
 }}
// ---------- render
function render(t,rt){
 const IR=INF?1:0;
 const zoom=eio(p(t,...T_ZOOM)), ringIn=eo(p(t,0,0.7));
 // carousel: flat cover-flow arc; centre pack is big, lit and lifted; sides recede without overlapping it
 ring.forEach((r,i)=>{let o=((i-spin)%N+N)%N; if(o>=N/2)o-=N; const ao=Math.abs(o), sg=Math.sign(o);
   const x=sg*(Math.min(ao,1)*350+Math.max(ao-1,0)*190)*(1+zoom*0.9);
   const sc=(1.12-0.3*Math.min(ao,1)-0.1*Math.max(ao-1,0))*(0.85+0.15*ringIn);
   const lift=(1-Math.min(ao,1))*-24+Math.sin(rt*1.6+i)*6*(1-Math.min(ao,1))+(1-ringIn)*120;
   const ry=-cl(o,-1,1)*30;
   r.style.transform=`translate3d(${x}px,${lift}px,0) perspective(1400px) rotateY(${ry}deg) scale(${sc})`;
   r.style.zIndex=100-Math.round(ao*10);
   r.lastChild.style.opacity=Math.min(ao,1.6)*0.28;
   const isC=ao<0.5&&t>=T_ZOOM[0]&&waiting?.t!==T_ZOOM[0];
   r.style.opacity=(isC?0:1)*cl(2.7-ao)*(1-zoom)*ringIn*(t<T_ZOOM[1]?1:0);});
 const sel=1-Math.min(1,Math.abs(spin-Math.round(spin))*2.2);
 $('halo').style.opacity=(0.55+0.25*Math.sin(rt*2.2))*sel*(1-zoom)*ringIn;
 $('halo').style.transform=`scale(${0.9+0.1*sel})`;
 $('shadow').style.opacity=sel*(1-zoom)*ringIn;
 // pack: picks up exactly where the centre carousel pack sits, then glides to front
 const cut=p(t,T_CUT0,T_CUT0+0.3), fall=eio(p(t,TB+0.35,TB+1.15)), pk=$('pack');
 pk.style.zIndex=t<TB+0.62?60:1; // cards rise from inside the pack, then sit in front of it as it drops
 pk.style.opacity=t>=T_ZOOM[0]&&t<TB+1.2&&!(waiting&&waiting.t===T_ZOOM[0])?1:0;
 const idle=(1-cut)*p(t,T_ZOOM[1]-0.2,T_ZOOM[1]+0.3);
 const ps=lerp(0.48,PS,back(zoom));
 pk.style.transform=`translateY(${lerp(RY-960-24,PY,eo(zoom))+fall*1100+Math.sin(rt*1.6)*6*idle}px) perspective(1800px) rotateY(${Math.sin(rt*0.9)*5*idle}deg) rotateX(${Math.cos(rt*1.1)*3*idle}deg) rotateZ(${fall*-6}deg) scale(${ps})`;
 const atCut=waiting&&waiting.k==='swipe';
 $('hintA').style.opacity=waiting&&waiting.t===T_ZOOM[0]?0.6+0.4*Math.sin(rt*4):0;
 $('hintB').style.opacity=atCut?0.6+0.4*Math.sin(rt*4):0;
 $('guide').style.opacity=atCut?0.45+0.45*Math.sin(rt*4):0;
 const fp=(rt*0.7)%1; $('finger').style.opacity=atCut&&sliceDrag==null?Math.sin(fp*Math.PI):0; $('finger').style.transform=`translateX(${-20+eio(fp)*700}px)`;
 const sl=sliceDrag!=null?sliceDrag:eo(cut);
 // 1. light from inside: the seam glows as you cut, then splits open
 const open=eo5(p(t,TB,TB+0.35)), gone=p(t,TB+0.45,TB+0.95);
 $('slice').style.width=(sl*780)+'px';
 $('slice').style.opacity=(t<T_CUT0&&sliceDrag==null)?0:(0.55+0.45*sl)*(1-gone);
 $('slice').style.transform=`scaleY(${1+open*7})`;
 $('glowIn').style.opacity=Math.max(sl*0.35*(t<TB?1:0), pulse(t,TB-0.02,1.0,.15)*0.6);
 // 2. the strip tears off along the jagged line and curls away
 const tp=p(t,TB-0.02,TB+0.85), tq=eo(tp);
 $('pTop').style.transform=`translate(${tq*430}px,${-tq*540+tp*tp*420}px) perspective(900px) rotateX(${tq*-55}deg) rotateY(${tq*25}deg) rotate(${tq*28}deg)`;
 $('pTop').style.opacity=1-p(t,TB+0.55,TB+0.85);
 const torn=t>=TB-0.02; if($('pTop')._torn!==torn){$('pTop')._torn=torn;$('pTop').style.clipPath=torn?TOPCLIP:'none';}
 // the room dims as the pack opens so the light reads
 $('dim').style.opacity=Math.max(sl*0.22*(t<TB?1:0), pulse(t,TB-0.02,1.6,.12)*0.42);
 // light spilling out of the opening only, attached to the pack
 const sp=pulse(t,TB,1.15,.12);
 $('spill').style.opacity=sp; $('spill').style.transform=`scaleY(${0.25+eo(p(t,TB,TB+0.6))*0.95}) scaleX(${0.85+0.25*open})`;
 $('spillRays').style.transform=`rotate(${Math.sin(rt*0.8)*6}deg)`;
 // 3. cards rise on a soft bloom (positioned at the opening)
 const hit=env(t,TB,0.55), bl=pulse(t,TB+0.15,1.3,.2)*0.7;
 $('burst').style.top=TEARY+'px'; $('burst').style.opacity=bl;
 $('burst').style.transform=`scale(${0.3+eo(p(t,TB,TB+1.2))*0.75})`;
 $('rays').style.opacity=0; $('rainbow').style.opacity=0;
 let flash=Math.max(env(t,TB,0.25)*0.35, env(t,T_REV,0.6)*0.95*IR);
 // camera: shake + punch-in on the tear and on the rare reveal
 const charge=INF?p(t,T_R+0.35,T_FLIP)*(t<T_FLIP?1:0):0;
 const amp=(hit*26+env(t,T_REV,0.5)*20*IR+charge*charge*7)*CFG.fx.shake;
 const punch=1+(0.07*pulse(t,TB,0.8,.12)+0.06*pulse(t,T_REV,0.9,.12)*IR)*CFG.fx.punch;
 $('cam').style.transform=`translate(${amp*Math.sin(t*93)}px,${amp*Math.cos(t*79)}px) scale(${punch})`;
 // rare atmosphere
 const rbg=IR*p(t,T_R-0.4,T_R+0.3)*(1-p(t,T_G-0.4,T_G+0.2)); $('bgR').style.opacity=rbg;
 const glowA=IR*(charge*0.6+p(t,T_REV,T_REV+0.4)*0.7)*(1-p(t,T_G-0.4,T_G));
 $('rareGlow').style.opacity=glowA*(0.85+0.15*Math.sin(rt*3)); $('rareGlow').style.transform=`scale(${0.8+charge*0.3+0.05*Math.sin(rt*2)})`;
 const r2=IR*p(t,T_REV,T_REV+0.5)*(1-p(t,T_G-0.4,T_G)); $('rays2').style.top=CARDY+'px';
 $('rays2').style.opacity=r2*0.8; $('rays2').style.transform=`rotate(${-rt*14}deg) scale(${0.9+0.4*eo(p(t,T_REV,T_REV+0.8))})`;
 $('rareTxt').style.opacity=IR*p(t,T_REV+0.3,T_REV+0.7)*(1-p(t,T_G-0.4,T_G));
 $('rareTxt').style.transform=`scale(${0.8+0.2*back(p(t,T_REV+0.3,T_REV+0.7))})`;
 // ---- cards: a stack. The next card waits behind the current one; the rare waits face-down.
 let gemN=0,gemGold=false,gemT=0;
 cards.forEach((c,i)=>{const isR=i===NC&&INF, s=i===NC?T_R:T_C0+i*D, sPrev=i===0?TB:s-D;
   const vis0=i===0?TB+0.3:sPrev+0.25, vis1=isR?T_G+0.2:s+D;
   if(t<vis0||t>=vis1){c.style.opacity=0;c._new.style.opacity=0;return;}
   let f, y, sc, x=0, rz=0, ryd=isR?180:0, rxd=0, op;
   if(i===0){f=p(t,TB+0.3,T_C0+0.25); y=lerp(230,0,back(f)); sc=lerp(0.6,1,eo(f)); op=p(t,TB+0.32,TB+0.5);}
   else{f=eo(p(t,s-0.3,s+0.2)); y=lerp(52,0,f); sc=lerp(0.92,1,f); op=p(t,sPrev+0.25,sPrev+0.55);}
   const dimv=i===0?0:(1-f)*0.5;
   if(!isR){const o=ei(p(t,s+D-0.3,s+D)); x=-o*1350; y-=o*140; rz=-o*20; op*=1-p(t,s+D-0.08,s+D);}
   else{ const fl=p(t,T_FLIP,T_REV); ryd=180-540*eo5(fl);
     x=Math.sin(rt*70)*charge*charge*10; sc*=1+0.04*charge+0.05*pulse(t,T_REV,0.7,.15);
     y-=Math.sin(fl*Math.PI)*60;
     op*=1-eio(p(t,T_G-0.3,T_G+0.2));
     const h=(KIND==='legend'?0.07:0.2)*p(t,T_REV,T_REV+0.4); c._holo.style.opacity=h; c._holo.style.backgroundPosition=gTilt>0.02?`${50+tilt.y*3}% ${50-tilt.x*3}%`:`${50+50*Math.sin(rt*2.6)}% ${50+50*Math.cos(rt*1.9)}%`;
     c._foil.style.opacity=0.16*p(t,T_REV,T_REV+0.4);}
   const settled=f*(isR?p(t,T_REV,T_REV+0.6):1)*(1-p(t,s+D-0.29,s+D-0.2)*(isR?0:1));
   const hb=c.classList.contains('inf')?(ORDER[i].startsWith('LEG_')?0.16:0.24):0.3;
   c._holo.style.opacity=hb*settled*(0.75+0.25*gTilt); c._holo.style.backgroundPosition=`${50+tilt.y*2.4+16*Math.sin(rt*0.7+i)}% ${50-tilt.x*2.4+8*Math.cos(rt*0.5)}%`;
   ryd+=Math.sin(rt*1.1)*5*settled*(1-gTilt)+tilt.y*settled; rxd=Math.cos(rt*0.9)*3*settled*(1-gTilt)+tilt.x*settled;
   c.style.opacity=op;
   c.style.transform=`translate3d(${x}px,${y}px,0) rotate(${rz}deg) rotateY(${ryd}deg) rotateX(${rxd}deg) scale(${sc})`;
   c.style.zIndex=50-i;
   c._dims.forEach(d=>d.style.opacity=dimv);
   const ns=isR?T_REV+0.35:s+0.25, na=NEW[i]?p(t,ns,ns+0.3):0; c._new.style.opacity=na>0?1:0; c._new.style.transform=`translateZ(2px) scale(${back(na)})`;
   const gs=isR?T_REV+0.4:s+0.3, gp=p(t,gs,gs+0.6); if(gTilt>0.02&&settled>0.5){c._glint.style.opacity=gTilt;c._glint.style.transform=`translateX(${110+tilt.y*7}%) rotate(18deg)`;} else {c._glint.style.opacity=gp>0&&gp<1?1:0; c._glint.style.transform=`translateX(${-120+gp*420}%) rotate(18deg)`;}
   if(t>=s&&t<s+(isR?RD:D)){gemN=GEMS[i];gemGold=isR;gemT=isR?T_REV+0.45:s+0.35;}
 });
 gems.forEach((g,k)=>{const a=k<gemN?p(t,gemT+k*0.09,gemT+k*0.09+0.28):0; g.style.transform=`rotate(45deg) scale(${back(a)})`; g.className='gem'+(gemGold?' gold':'');});
 $('gems').style.opacity=t<T_G-0.25?1:0;
 $('hintC').style.opacity=waiting&&waiting.k==='tap'&&t>T_C0&&t<T_G?0.45+0.35*Math.sin(rt*4):0;
 $('hintC').style.color=rbg>0.5?'#ffe6ee':'#8c1a2b';
 // particles
 const fxOn=(t>TB-0.05&&t<TB+2.7)||(t>T_C0&&t<T_R+0.1)||(INF&&t>T_R+0.3&&t<T_REV+1.9);
 if(fxOn||fxWas){fx.setTransform(1,0,0,1,0,0); fx.clearRect(0,0,540,960);} fxWas=fxOn; $('fx').style.visibility=fxOn?'visible':'hidden';
 if(fxOn){ fx.setTransform(.5,0,0,.5,0,0); fx.globalCompositeOperation='lighter'; fx.lineCap='round';
 foil(t,TB,540,TEARY,CFG.fx.confetti,1);
 burst(t,TB,540,TEARY,CFG.fx.tearGlints,500,{a0:-Math.PI*0.9,a1:-Math.PI*0.1,v:1500,w:600,g:500,life:0.9,s:7,cols:['#ffffff',TINT]});
 for(let i=1;i<(INF?NC:PACK);i++)burst(t,T_C0+i*D-0.05,540,CARDY,CFG.fx.cardSparks,900+i*50,{a0:-Math.PI,a1:Math.PI,v:1300,w:500,g:600,life:0.8,s:6,cols:['#ffffff','#ffd3dc']});
 if(INF)burst(t,T_REV,540,CARDY,CFG.fx.informSparks,2000,{a0:-Math.PI,a1:Math.PI,v:2600,w:300,g:900,life:1.8,s:10,cols:['#fff4cc','#ffd166','#ffffff','#ffb347','#ffe9a8']});
 if(charge>0){for(let k=0;k<18;k++){const a=hash(k*9.1)*6.283+rt*0.6, ph=(rt*0.9+hash(k*3.3))%1, R=700*(1-eo(ph));
   fx.globalAlpha=charge*Math.sin(ph*Math.PI); fx.strokeStyle='#ffe3a0'; fx.lineWidth=6;
   fx.beginPath(); fx.moveTo(540+Math.cos(a)*R,CARDY+Math.sin(a)*R*1.2); fx.lineTo(540+Math.cos(a)*(R+60),CARDY+Math.sin(a)*(R+60)*1.2); fx.stroke();}}
 fx.globalAlpha=1; }
 spk.forEach((s,k)=>{let o=0;const a=p(t,T_REV+0.2+s.d*0.8,T_REV+1.1+s.d*0.8);
   if(a>0&&a<1)o=Math.sin(a*Math.PI);
   if(waiting&&t>T_REV)o=Math.max(o,0.5+0.5*Math.sin(rt*3+k));
   if(t>=T_G||!INF)o=0;
   s.el.style.opacity=o; s.el.style.transform=`translate(${s.x}px,${s.y}px) scale(${s.z*(0.6+0.4*o)}) rotate(${rt*60}deg)`;});
 // summary
 const so=p(t,T_G,T_G+0.45)*(leave>0?eio(leave):1); $('sum').style.opacity=so*(1-0.94*eo(cl(vw.open)));
 grid.forEach((im,i)=>{const row=Math.floor(i/5),k=i<ALL.length?i%5:2,a=p(t,T_G+0.1+i*0.045,T_G+0.6+i*0.045),e=back(a);
   im._x=(k-2)*190; im._y=[-385,-130,125,380][row]; im._s=0.86;
   const lv=leave>0?1-eio(leave):0; im.style.transform=`translate(${im._x}px,${im._y+(1-e)*120-lv*60}px) scale(${im._s*(0.5+0.5*e)*(1-0.15*lv)})`;});
 $('flash').style.opacity=flash;
 HEAVY.forEach(e=>{const on=+e.style.opacity>0.002; if(e._on!==on){e._on=on; e.style.visibility=on?'visible':'hidden'; e.style.willChange=on?'transform,opacity':'auto';}});
 $('skip').style.display=t>T_C0&&t<T_G?'block':'none';
}
function finish(){ORDER.forEach(n=>owned.add(n));save();
 grid.forEach((d,i)=>{const n=SLOTS[i], ik=INFORMS[n], top=d.querySelector('.top'), und=d.querySelector('.under');
   if(LEGENDS[n]){setGC(top,LEGENDS[n],false,true);return;}
   if(ik&&owned.has(ik)){setGC(top,ik,false,false);setGC(und,n,true,false);}
   else{setGC(top,n,false,false);setGC(und,ik,true,true);}});
 let n=0; grid.forEach(d=>{const t=d.querySelector('.top'); t.classList.remove('fresh'); t.style.animationDelay='';
   if(t.classList.contains('got')){void t.offsetWidth; t.style.animationDelay=(0.8+0.14*n++)+'s'; t.classList.add('fresh');}});
 let m=0; kgrid.forEach((d,i)=>{const t=d.querySelector('.top'); setGC(t,ITEMS[i],false,false); t.classList.remove('fresh');
   if(t.classList.contains('got')){void t.offsetWidth; t.style.animationDelay=(0.3+0.14*m++)+'s'; t.classList.add('fresh');}});
 const newItems=ORDER.filter(k=>ITEMS.includes(k)).length; $('kitNew').textContent=newItems?` +${newItems}`:'';
 setTab('riders'); $('sum').classList.add('on');}
function frame(now){const dt=Math.min(0.05,(now-last)/1000);last=now;const rt=now/1000;
 if(!waiting){const g=gates[0]; if(g&&clock+dt>=g.t){clock=g.t;waiting=g;} else clock+=dt;}
 if(!finished&&clock>=T_G-0.05){finished=true;finish();}
 const atCar=clock<=T_ZOOM[0]&&(!waiting||waiting.t===T_ZOOM[0]);
 if(atCar&&!carDrag){autoT+=dt; if(autoT>CFG.t.carouselAutoTurn){autoT=0;spinTarget+=1;}}
 if(!atCar)spinTarget=Math.round(spinTarget);
 spin+=(spinTarget-spin)*Math.min(1,dt*(carDrag?18:5));
 const k=Math.min(1,dt*(hold&&hold.moved?22:7)); tilt.x+=(tiltT.x-tilt.x)*k; tilt.y+=(tiltT.y-tilt.y)*k;
 gTilt+=((hold&&hold.moved?1:0)-gTilt)*Math.min(1,dt*8); renderViewer(dt,rt);
 if(leave>0){leave-=dt/0.42; if(leave<=0){leave=0;start();}}
 render(clock,rt);requestAnimationFrame(frame);}
// ---------- input
const stagePt=e=>({x:(e.clientX-window.OX)/window.SC,y:(e.clientY-window.OY)/window.SC});
$('stage').addEventListener('pointerdown',e=>{if(e.target.closest('button'))return; const pt=stagePt(e);
 if(waiting&&waiting.t===T_ZOOM[0]){carDrag={x0:pt.x,t0:spinTarget,moved:false};return;}
 if(waiting&&waiting.k==='swipe'){sliceDrag=0;sliceDrag0=pt.x;return;}
 if(clock>T_C0-0.3&&clock<T_G){hold={x0:pt.x,y0:pt.y,t0:performance.now(),moved:false};return;}
 if(waiting&&waiting.k==='tap')release();});
addEventListener('pointermove',e=>{const pt=stagePt(e);
 if(vw.drag){vDragMove(pt);return;}
 if(hold){const dx=pt.x-hold.x0,dy=pt.y-hold.y0; if(Math.hypot(dx,dy)>14)hold.moved=true;
   if(hold.moved){tiltT.y=cl(dx*0.16,-28,28);tiltT.x=cl(-dy*0.12,-22,22);} return;}
 if(carDrag){const dx=pt.x-carDrag.x0; if(Math.abs(dx)>14)carDrag.moved=true; if(carDrag.moved)spinTarget=carDrag.t0-dx/350; return;}
 if(sliceDrag==null)return; sliceDrag=cl(Math.abs(pt.x-sliceDrag0)/620);
 if(sliceDrag>=0.75){sliceDrag=null;clock=T_CUT0+0.3;release();}});
addEventListener('pointerup',e=>{
 if(vw.drag){vDragEnd(stagePt(e));return;}
 if(hold){const h=hold;hold=null;tiltT={x:0,y:0}; if(!h.moved&&waiting&&waiting.k==='tap')release(); return;}
 if(carDrag){const d=carDrag;carDrag=null;autoT=0;
   if(d.moved){spinTarget=Math.round(spinTarget);return;}
   const pt=stagePt(e), dx=pt.x-540;
   if(Math.abs(dx)<190&&pt.y>560&&pt.y<1160){spinTarget=Math.round(spin);spin=spinTarget;release();}
   else if(Math.abs(dx)>=190)spinTarget=Math.round(spinTarget)+Math.sign(dx);
   return;}
 if(sliceDrag!=null)sliceDrag=null;});
addEventListener('pointercancel',()=>{hold=null;tiltT={x:0,y:0};vw.drag=null;carDrag=null;sliceDrag=null;spinTarget=Math.round(spinTarget)});
addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){if(waiting&&waiting.k==='swipe'){clock=T_CUT0+0.3}if(waiting&&waiting.t===T_ZOOM[0]){spinTarget=Math.round(spin);spin=spinTarget}release()}
 if(waiting&&waiting.t===T_ZOOM[0]&&(e.key==='ArrowLeft'||e.key==='ArrowRight')){spinTarget=Math.round(spinTarget)+(e.key==='ArrowRight'?1:-1);autoT=0}});
$('again').addEventListener('click',()=>{if(!leave){leave=1;closeViewer();$('sum').classList.remove('on');}});
$('reset').addEventListener('click',()=>{owned=new Set();save();finish()});
$('skip').addEventListener('click',()=>{gates=gates.filter(g=>g.k==='end');waiting=null;clock=T_G-0.3});
start();requestAnimationFrame(t=>{last=t;frame(t)});

// ---------- collection viewer: tap a rider to zoom into their card(s); drag to tilt, flick to swap
const vw={open:0,target:0,list:[],idx:0,from:null,drag:null,tilt:{x:0,y:0},tiltT:{x:0,y:0},swap:0};
function openViewer(n){if(!$('sum').classList.contains('on'))return;
 const list=(ITEMS.includes(n)?[n]:[LEGENDS[n],SHINIES[n],CARDS.informs[n],UPGRADES[n],n]).filter(k=>k&&owned.has(k)); if(!list.length)return;
 vw.list=list; vw.idx=0; vw.target=1; vw.from=ITEMS.includes(n)?kgrid[ITEMS.indexOf(n)]:grid[SLOTS.indexOf(n)]; setVCard();
 $('vdots').innerHTML=list.length>1?list.map(()=>'<i></i>').join(''):''; $('viewer').classList.add('on');}
function closeViewer(){vw.target=0; $('viewer').classList.remove('on');}
function setVCard(){const k=vw.list[vw.idx]; $('vimg').src=`img/${k}.webp`; $('vimg').alt=nice(k); $('vcard').classList.toggle('inf',SPECIALS.includes(k)); $('vcard').classList.toggle('leg',k.startsWith('LEG_')); $('vcard').classList.toggle('item',k.startsWith('ITM_'));
 [...$('vdots').children].forEach((d,i)=>d.className=i===vw.idx?'on':'');}
function vDragMove(pt){const d=vw.drag, dx=pt.x-d.x0, dy=pt.y-d.y0; if(Math.hypot(dx,dy)>14)d.moved=true;
 if(d.moved){vw.tiltT.y=cl(dx*0.16,-30,30); vw.tiltT.x=cl(-dy*0.12,-24,24);}}
function vDragEnd(pt){const d=vw.drag; vw.drag=null; vw.tiltT={x:0,y:0}; const dx=pt.x-d.x0, fast=performance.now()-d.t0<350;
 if(d.moved&&fast&&Math.abs(dx)>110&&vw.list.length>1){vw.idx=(vw.idx+(dx<0?1:-1)+vw.list.length)%vw.list.length; vw.swap=1; setVCard();}
 else if(!d.moved&&!d.onCard)closeViewer();}
$('viewer').addEventListener('pointerdown',e=>{e.stopPropagation(); const pt=stagePt(e);
 vw.drag={x0:pt.x,y0:pt.y,t0:performance.now(),moved:false,onCard:!!e.target.closest('#vcard')};});
addEventListener('keydown',e=>{if(e.key==='Escape')closeViewer();});
function renderViewer(dt,rt){
 vw.open+=(vw.target-vw.open)*Math.min(1,dt*9); vw.swap=Math.max(0,vw.swap-dt*3.2);
 const k=Math.min(1,dt*(vw.drag&&vw.drag.moved?22:7)); vw.tilt.x+=(vw.tiltT.x-vw.tilt.x)*k; vw.tilt.y+=(vw.tiltT.y-vw.tilt.y)*k;
 const v=$('viewer'); if(vw.open<0.002&&!vw.target){if(v.style.visibility!=='hidden'){v.style.visibility='hidden';$('vbg').style.visibility='hidden';}return;} v.style.visibility='visible';
 const o=eo(cl(vw.open)), f=vw.from||{_x:0,_y:0,_s:0.86}, s0=f._s*190/760;
 const x=lerp(f._x,0,o), y=lerp(f._y+69,0,o), sc=lerp(s0,1,o)*(1-0.06*Math.sin(vw.swap*Math.PI));
 $('vbg').style.opacity=0.92*o; $('vbg').style.visibility=o>0.002?'visible':'hidden';
 const idle=1-Math.min(1,Math.hypot(vw.tilt.x,vw.tilt.y)/4);
 $('vcard').style.transform=`translate3d(${x}px,${y}px,0) rotateY(${vw.tilt.y+Math.sin(rt*1.1)*4*idle+vw.swap*180}deg) rotateX(${vw.tilt.x+Math.cos(rt*0.9)*3*idle}deg) scale(${sc})`;
 const g=Math.min(1,Math.hypot(vw.tilt.x,vw.tilt.y)/14);
 $('vglint').style.opacity=0.25+0.75*g; $('vglint').style.transform=`translateX(${110+vw.tilt.y*7}%) rotate(18deg)`;
 $('vholo').style.backgroundPosition=`${50+vw.tilt.y*3+20*Math.sin(rt*0.8)}% ${50-vw.tilt.x*3}%`;
 $('vhint').style.opacity=o*0.85;
}
