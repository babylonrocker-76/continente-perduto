import sys
s=open(sys.argv[1]).read()
def rep(x,y):
    global s
    if s.count(x)!=1: print('!!',s.count(x),x[:60]); sys.exit(1)
    s=s.replace(x,y)
rep('<div id="map"><svg id="svg" viewBox="-440 -385 880 770"></svg><div id="turnb"></div></div>',
 '<div id="map"><svg id="seasvg" viewBox="-440 -385 880 770" preserveAspectRatio="xMidYMid slice"><defs><filter id="sea2" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".012 .03" numOctaves="3" seed="3"/><feColorMatrix values="0 0 0 0 .05  .25 0 0 0 .3  .5 0 0 0 .45  0 0 0 0 1"/></filter><radialGradient id="seag" cx=".5" cy=".5" r=".75"><stop offset="0" stop-color="#1c5a82" stop-opacity="0"/><stop offset="1" stop-color="#04121f" stop-opacity=".75"/></radialGradient></defs><rect x="-1400" y="-1100" width="2800" height="2200" fill="#2a8fc0"/><rect x="-440" y="-385" width="880" height="770" filter="url(#sea2)" opacity=".9"/><rect x="-1400" y="-1100" width="2800" height="2200" fill="url(#seag)"/></svg><svg id="svg" viewBox="-440 -385 880 770"></svg><div id="turnb"></div><div id="mapt"><button id="mzi" title="Ingrandisci">＋</button><button id="mzo" title="Riduci">－</button><button id="mfit" title="Adatta il continente alla vista (tasto 0)">⤢</button><button id="mtop" title="Mostra/nascondi la barra delle carte">🂠</button></div></div>')
rep('<rect x="-340" y="-300" width="680" height="600" filter="url(#sea)"/>','')
rep("$('svg').innerHTML=s;","$('svg').innerHTML=s;fitView();")
code='''
// ---- vista: adatta il continente al riquadro, zoom con rotellina/pulsanti, trascinamento per spostarsi
let VB=null,VB0=null,VBk='',DRAG=null,MOVED=false;
function fitView(force){const hs=Object.values(H);if(!hs.length)return;const land=G&&(G.phase=='land'||(G.phase=='play'&&G.P.some(p=>!p.pos))),k=(G&&G.seed)+'|'+hs.length+'|'+(land?1:0);
 if(k===VBk&&VB&&!force){return setVB()}
 let a=1e9,b=1e9,c=-1e9,d=-1e9;hs.forEach(h=>{const[x,y]=px(h.q,h.r);a=Math.min(a,x);b=Math.min(b,y);c=Math.max(c,x);d=Math.max(d,y)});
 const px_=S*.9+(land?88:30),py_=S+(land?84:26),top=46,w=c-a+2*px_,h=d-b+2*py_+top;VB0={x:a-px_,y:b-py_-top,w,h};VB={...VB0};VBk=k;setVB()}
function setVB(){const e=$('svg');if(e&&VB)e.setAttribute('viewBox',`${VB.x} ${VB.y} ${VB.w} ${VB.h}`)}
function zoomAt(f,cx,cy){if(!VB)return;const nw=Math.max(VB0.w/4,Math.min(VB0.w*1.25,VB.w*f)),r=nw/VB.w;
 const ex=cx==null?VB.x+VB.w/2:cx,ey=cy==null?VB.y+VB.h/2:cy;VB={x:ex-(ex-VB.x)*r,y:ey-(ey-VB.y)*r,w:nw,h:VB.h*r};setVB()}
function svgPt(e){const sv=$('svg'),m=sv.getScreenCTM();if(!m)return[null,null];const p=sv.createSVGPoint();p.x=e.clientX;p.y=e.clientY;const q=p.matrixTransform(m.inverse());return[q.x,q.y]}
(()=>{const sv=document.getElementById('svg');if(!sv)return;
 sv.addEventListener('wheel',e=>{e.preventDefault();const[x,y]=svgPt(e);zoomAt(e.deltaY<0?.85:1.18,x,y)},{passive:false});
 sv.addEventListener('pointerdown',e=>{if(e.button!==0)return;DRAG={x:e.clientX,y:e.clientY,vb:{...VB},id:e.pointerId};MOVED=false});
 addEventListener('pointermove',e=>{if(!DRAG||!VB)return;const dx=e.clientX-DRAG.x,dy=e.clientY-DRAG.y;if(!MOVED&&Math.hypot(dx,dy)<6)return;MOVED=true;const m=sv.getScreenCTM();if(!m)return;VB={...DRAG.vb,x:DRAG.vb.x-dx/m.a,y:DRAG.vb.y-dy/m.d};setVB()});
 addEventListener('pointerup',()=>{DRAG=null;setTimeout(()=>MOVED=false,0)});
 sv.addEventListener('click',e=>{if(MOVED){e.stopPropagation();e.preventDefault()}},true);
 const bt=(id,f)=>{const b=document.getElementById(id);if(b)b.onclick=f};bt('mzi',()=>zoomAt(.8));bt('mzo',()=>zoomAt(1.25));bt('mfit',()=>fitView(true));const tg=(v)=>{document.body.classList.toggle('fs',v);try{localStorage.fs=v?'1':'0'}catch(e){}setTimeout(()=>fitView(true),60)};bt('mtop',()=>tg(!document.body.classList.contains('fs')));try{if(localStorage.fs==='1')document.body.classList.add('fs')}catch(e){};
 addEventListener('resize',()=>setVB());addEventListener('keydown',e=>{if(e.key=='0'&&!/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName||''))fitView(true)})})();
'''
rep("function hx(k){",code+"function hx(k){")
css='''
#seasvg{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none}#map #svg{position:relative;cursor:grab;touch-action:none}#map #svg:active{cursor:grabbing}
body.fs #top{display:none}body.fs{grid-template-rows:0 1fr!important}body.fs #map,body.fs #side{grid-row:2}#mapt{position:absolute;right:12px;top:12px;display:flex;flex-direction:column;gap:6px;z-index:3}#mapt button{width:38px;height:38px;border-radius:10px;font-size:20px;line-height:1;padding:0;background:#000b;border:1px solid var(--line);color:#f3e6c4;cursor:pointer}#mapt button:hover{border-color:var(--gold);background:#2a1f0acc}
'''
k=s.index("</style>");s=s[:k]+css+s[k:]
open(sys.argv[2],'w').write(s);print('ok',len(s))
