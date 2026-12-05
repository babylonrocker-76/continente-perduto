import sys,re
s=open(sys.argv[1]).read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    if n<1 or (cnt and n!=cnt): print('!! ',n,a[:70]); sys.exit(1)
    s=s.replace(a,b)
# --- Karak: niente balestrieri speciali
rep("un:{pic:1,bal:0}","un:{pic:1}")
rep("'Maestri d’armi: picchieri con la Torre, balestrieri con la Città'","'Maestri d’armi: i picchieri si sbloccano già con la Torre'")
# --- rimbalzo costruzioni: solo quelle nuove
rep(".bld{animation:pop .6s}",".bld.nw{animation:pop .6s}")
rep("ov+=`<g class=\"bld\" transform","ov+=`<g class=\"bld${BLDS[k]===G.B[k]?'':' nw'}\" transform")
rep("const MB=","const BLDS={};const MB=")
rep("function render(){battleCheck();","function render(){battleCheck();const _b=BLDS;")
rep("$('svg').innerHTML=s;","$('svg').innerHTML=s;for(const k in G.B)BLDS[k]=G.B[k];")
# --- mostri piu' duri
rep("fight(p,t,'Incontro',0)","fight(p,t,'Incontro',1)")
rep("fight(p,t,'Razzia',0)","fight(p,t,'Razzia',1)")
# --- mappa
rep("const S=46,R=3,","const S=46,R=4,")
rep('viewBox="-340 -300 680 600"','viewBox="-440 -385 880 770"')
i=s.index("function gen(){H={};"); j=s.index("let TAB='az'")
gen='''function gen(){H={};const dist=(q,r)=>Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r)),N=50+rnd(5),have=new Set([K(0,0)]);
 const cnt=(q,r)=>DIR.filter(([a,b])=>have.has(K(q+a,r+b))).length;
 while(have.size<N){const cand=new Map();have.forEach(k=>{const[q,r]=k.split(',').map(Number);DIR.forEach(([a,b])=>{const x=q+a,y=r+b,n=K(x,y);if(!have.has(n)&&dist(x,y)<=R&&!cand.has(n)){const c=cnt(x,y);cand.set(n,[x,y,c*c*(dist(x,y)>=R?.4:1)*(.5+Math.random())])}})});
  let tot=0;cand.forEach(v=>tot+=v[2]);let t=Math.random()*tot,pick=null;for(const v of cand.values()){t-=v[2];if(t<=0){pick=v;break}}if(!pick)pick=[...cand.values()][0];have.add(K(pick[0],pick[1]))}
 for(let ch=1;ch;){ch=0;[...have].forEach(k=>{const[q,r]=k.split(',').map(Number);if(k!='0,0'&&cnt(q,r)<=1){have.delete(k);ch=1}})}
 const L=[...have].map(k=>k.split(',').map(Number)),n=L.length,pool=[];[['m',.1],['f',.2],['h',.28]].forEach(([t,f])=>{for(let i=Math.round(n*f);i>0;i--)pool.push(t)});while(pool.length<n)pool.push('p');
 pool.sort(()=>Math.random()-.5);L.forEach(([q,r],i)=>H[K(q,r)]={q,r,t:pool[i]});
 const c=L.filter(([q,r])=>dist(q,r)<=1);const[a,b]=c[rnd(c.length)];H[K(a,b)].t='v';
 const co=L.filter(([q,r])=>DIR.some(([x,y])=>!H[K(q+x,r+y)])).sort((a,b)=>{const A=px(...a),B=px(...b);return Math.atan2(A[1],A[0])-Math.atan2(B[1],B[0])}),st=Math.max(1,Math.floor(co.length/8));
 LAND=co.filter((_,i)=>i%st==0).map(([q,r])=>K(q,r))}
'''
s=s[:i]+gen+s[j:]
rep("const[x,y]=px(H[k].q,H[k].r);s+=`<g class=\"boat\"","const[x,y]=bpos(k);s+=`<g class=\"boat\"")
b=s.index('class="boat" onclick'); e=s.index('\n',b)
line=s[b:e].replace('x*1.3','x').replace('y*1.3','y'); s=s[:b]+line+s[e:]
rep("const nb=k=>","const bpos=k=>{const h=H[k],[x,y]=px(h.q,h.r);let sx=0,sy=0,n=0;DIR.forEach(([a,b])=>{if(!H[K(h.q+a,h.r+b)]){const[u,v]=px(h.q+a,h.r+b);sx+=u-x;sy+=v-y;n++}});return n?[x+sx/n*.8,y+sy/n*.8]:[x,y]};const nb=k=>")
rep('<feDisplacementMap in="SourceGraphic" in2="n" scale="26"/>','<feDisplacementMap in="SourceGraphic" in2="n" scale="36"/>')
# --- mostri erranti
rep("thr:{i:-1,n:0},pvp:null,","thr:{i:-1,n:0},wm:[],pvp:null,")
rep("function fight(p,t,ctx,boost){const k=p.pos,e=E[t][rnd(20)],","function fight(p,t,ctx,boost,fm){const k=p.pos,e=fm||E[t][rnd(20)],")
rep("G.ap--;if(G.disc.has(k)){setPos(p,p.sel,k);","G.ap--;const wm=(G.wm||[]).find(m=>m.k==k);if(wm){wmFight(p,k,wm);return draw()}if(G.disc.has(k)){setPos(p,p.sel,k);")
rep("if(!G.cur)G.turn++;if(G.fin","if(!G.cur){G.turn++;wmTick()}if(G.fin")
wm='''const WMN=[['Drago Antico','m','🐲'],['Titano di Pietra','h','🗿'],['Lich Errante','f','💀'],['Idra delle Paludi','p','🐍'],['Re dei Lupi','f','🐺'],['Cavaliere Nero','p','🏴']];
const wmPw=m=>m.p+MB+5+Math.min(10,Math.floor(G.turn/2));
function wmTick(){G.wm=G.wm||[];const busy=k=>G.own[k]!=null||G.P.some(q=>q.armies.some(a=>a.pos==k))||G.wm.some(m=>m.k==k)||H[k].t=='v';
 G.wm.forEach(m=>{if(Math.random()<.6){const o=nb(m.k).filter(k=>!busy(k));if(o.length)m.k=C(o)}});
 if(G.turn>=4&&G.wm.length<2&&Math.random()<.45){const o=Object.keys(H).filter(k=>!busy(k)&&!nb(k).some(n=>G.P.some(q=>q.armies.some(a=>a.pos==n))));if(o.length){const w=C(WMN);G.wm.push({k:C(o),n:w[0],t:w[1],ic:w[2],p:6});say('info','⚠️ Un mostro errante, '+w[0]+', si aggira per le terre selvagge!')}}}
function wmFight(p,k,m){const old=p.pos;G.disc.add(k);G.last=null;setPos(p,p.sel,k);const w=fight(p,m.t,'Mostro errante',5,{n:m.n,p:m.p});
 if(w){G.wm=G.wm.filter(x=>x!==m);const c=mkc(C(SPR));p.hand.push(c);add(p,{g:3,l:2,f:2,o:2});G.last.extra=(G.last.extra+' 🏆 Mostro errante abbattuto! Bottino: carta rara «'+c.n+'» + 3🪙 2🪵 2🌾 2⛏️').trim();say('gain','🏆 '+p.n+' abbatte '+m.n+' e ottiene «'+c.n+'»!')}
 else{setPos(p,p.sel,old);lose(p);lose(p);say('lose','💀 '+m.n+' è troppo forte: l’esercito si ritira.')}}
'''
rep("function hx(k){",wm+"function hx(k){")
rep("G.P.forEach((q,i)=>q.armies.forEach((ar,j)=>{if(ar.pos){","(G.wm||[]).forEach(m=>{if(!G.disc.has(m.k))return;const[x,y]=px(H[m.k].q,H[m.k].r);s+=`<g style=\"pointer-events:none\" transform=\"translate(${x},${y+2})\"><circle class=\"wmg\" r=\"24\"/><text y=\"2\" font-size=\"30\" style=\"text-anchor:middle;dominant-baseline:central\">${m.ic}</text><rect x=\"-27\" y=\"16\" width=\"54\" height=\"16\" rx=\"8\" fill=\"#300\" stroke=\"#f55\"/><text y=\"24.500\" font-size=\"11\" font-weight=\"bold\" fill=\"#fff\" style=\"text-anchor:middle;dominant-baseline:central\">☠ ${wmPw(m)}</text></g>`});\n G.P.forEach((q,i)=>q.armies.forEach((ar,j)=>{if(ar.pos){")
rep('<filter id="rough" x="-10%" y="-10%" width="120%" height="120%">','<filter id="rough" x="-30%" y="-30%" width="160%" height="160%">')
rep('<filter id="b8">','<filter id="b8" x="-30%" y="-30%" width="160%" height="160%">')
# --- giocatore in turno
rep("c=i==G.cur&&j===q.sel,ox=","c=i==G.cur&&j===q.sel;if(c)s+=`<polygon class=\"curh\" style=\"pointer-events:none;--pc:${q.col}\" points=\"${hp(x,y,S-3)}\"/>`;const ox=")
rep('<div class="pl ${i==G.cur?\'me\':\'\'}" style="border-left-color:${q.col}"><div class="plh">','<div class="pl ${i==G.cur?\'me\':\'\'}" style="border-left-color:${q.col};--pc:${q.col}"><div class="plh">${i==G.cur?\'<span class="tt">▶ IN TURNO</span>\':\'\'}')
rep("e.className=MT&&MY!=null?'me':'';","e.className=MT&&MY!=null?'me':'';e.style.setProperty('--pc',p.col);")
css='''
.wmg{fill:#5a0a0acc;stroke:#ff5a3a;stroke-width:3;animation:wmp 1.2s ease-in-out infinite alternate}@keyframes wmp{to{stroke:#ffd0a0;filter:drop-shadow(0 0 8px #f33)}}
.curh{fill:none;stroke:var(--pc);stroke-width:5;filter:drop-shadow(0 0 7px var(--pc)) drop-shadow(0 0 14px var(--pc));animation:curh 1.1s ease-in-out infinite alternate}@keyframes curh{from{stroke-opacity:.35;stroke-width:3}to{stroke-opacity:1;stroke-width:7}}
.pl.me{background:linear-gradient(90deg,color-mix(in srgb,var(--pc) 38%,#2a2014),#3b2f21);box-shadow:0 0 0 2px var(--pc),0 0 18px var(--pc);animation:plg 1.3s ease-in-out infinite alternate;position:relative}@keyframes plg{to{box-shadow:0 0 0 2px var(--pc),0 0 32px var(--pc)}}
.pl .tt{float:right;font-size:11px;font-weight:800;letter-spacing:.1em;color:#1a1208;background:var(--pc);border-radius:99px;padding:2px 9px;box-shadow:0 0 10px var(--pc)}
#turnb{border-color:var(--pc,var(--line));box-shadow:0 0 16px var(--pc,transparent),0 0 34px var(--pc,transparent);animation:tbg 1.4s ease-in-out infinite alternate}@keyframes tbg{to{box-shadow:0 0 28px var(--pc,transparent),0 0 56px var(--pc,transparent)}}
@media (prefers-reduced-motion:reduce){.curh,.pl.me,#turnb,.wmg{animation:none}}
'''
rep("</style>",css+"</style>",0 if s.count("</style>")>1 else 1) if False else None
k=s.index("</style>"); s=s[:k]+css+s[k:]
# testo guida
rep("Come si gioca</summary><ul>","Come si gioca</summary><ul><li><b>Mostri erranti:</b> dal turno 4 creature leggendarie vagano per le terre (☠ = forza). Sconfiggerne una dà una carta rara e molte risorse; se perdi subisci perdite doppie.</li>")
open(sys.argv[2],'w').write(s); print('ok',len(s))
