import re
s=open('index_v11.html').read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    assert n==cnt,(a[:60],n)
    s=s.replace(a,b)

# ---------- 1. stato, piazzamento, calibrazione ----------
NV_JS=r'''
// ===== Indigeni: fazione neutrale giocata dal "bot" del gioco (solo difesa) =====
const NATV={e:'🛖',n:'Indigeni',c:'#c89b5a'};
const hd2=(q1,r1,q2,r2)=>{const a=q1-q2,b=r1-r2;return Math.max(Math.abs(a),Math.abs(b),Math.abs(a+b))};
function placeNv(){const ks=Object.keys(H),Lh=LAND.map(k=>H[k]),ml=h=>Math.min(...Lh.map(l=>hd2(h.q,h.r,l.q,l.r))),dc=h=>hd2(h.q,h.r,0,0);
 const ok=ks.filter(k=>H[k].t!='v'&&!LAND.includes(k));if(!ok.length)return{hs:[],v:null,base:null,who:-1};
 let best=null,bs=-1e9;ok.forEach(k=>{const h=H[k],sc=Math.min(ml(h),4)*3-dc(h)*2+Math.random()*.9;if(sc>bs){bs=sc;best=k}});
 const hs=[best],nbs=DIR.map(([a,b])=>K(H[best].q+a,H[best].r+b)).filter(x=>H[x]&&H[x].t!='v'&&!LAND.includes(x)).sort((a,b)=>ml(H[b])-ml(H[a])+(Math.random()-.5));
 nbs.slice(0,1+rnd(2)).forEach(x=>hs.push(x));
 return{hs,v:best,base:null,who:-1,wn:''}}
const nvOn=k=>!!(G&&G.nv&&G.nv.hs&&G.nv.hs.includes(k));
const nvDef=k=>{const N=G.nv,b=N.base==null?5:N.base,vil=k==N.v,pp=[['🛖 Guerrieri indigeni',b],vil?['🪵 Palizzata del villaggio',2]:['🌿 Terreno familiare',1]];return{v:b+(vil?2:1),p:pp}};
const nvCards=k=>{const d=nvDef(k).v,A=Math.ceil(d/2),D=d-A,sp=(t,i)=>Math.floor(t/3)+(i<t%3?1:0);return[['Capo Clan','h','🪶','Guida la tribù',0],['Cacciatori','t','🏹','Arcieri del bosco',1],['Lancieri della Tribù','t','🛡️','Difendono il villaggio',2]].map(([n,kk,i,x,j])=>({k:kk,n,a:sp(A,j),d:sp(D,j),i,x,cl:kk=='t'?(j==1?'R':'F'):undefined}))};
function nvCal(p,j,k){const N=G.nv;if(!N||N.base!=null||!N.hs.length)return;if(!N.hs.some(x=>x==k||nb(x).includes(k)))return;
 const v=pw(p,j,k,-1,false,null,0,true).v;N.base=Math.max(4,Math.round(v*.9));N.who=G.P.indexOf(p);N.wn=p.n;
 say('info','🛖 Gli Indigeni avvistano l’esercito di '+p.n+': la loro forza si adegua alla sua ('+N.base+').')}
function assaultN(){if(!myTurn())return;const p=me(),k=p.pos;if(!nvOn(k)||G.ap<2)return;if(!lead(p))return noHero();
 const N=G.nv,ja=p.sel,A=pw(p,ja,k,-1,false,null,0,true),B=nvDef(k),vil=k==N.v,need=vil?3:2,{R,won,wa,wd}=rounds(A.v,B.v,need),ND={nat:'nv',col:'#c89b5a'};
 G.ap-=2;p.buff=null;G.last=null;
 G.pvp={...snapP(p,ND,ja,-1,k,false),ld:nvCards(k).map(sn),ga:[],kind:'Assalto',need,a:p.n,d:'Indigeni',ai:G.cur,hex:T[H[k].t].n+(vil?' · Villaggio':''),at:A.v,dv:B.v,R,won,extra:'',ma:A.s,md:'',pa:A.p,pd:B.p,nv:1,nvg:vil?1:0};
 if(won){N.hs=N.hs.filter(x=>x!=k);G.own[k]=G.cur;G.prot[k]=G.turn+2;const gain={},rs=['g','l','f','o'];for(let i=0;i<(vil?5:3);i++){const r=rs[rnd(4)];gain[r]=(gain[r]||0)+1}add(p,gain);
  let ex='🚩 Territorio conquistato · bottino: '+fmt(gain);if(vil){G.B[k]='t';ex+=' · 🗼 il villaggio diventa una Torre tua';const c1=drop(p,'v'),c2=dropS(p,.5);ex+=' · 🃏 «'+c1+'» e «'+c2.n+'»'+(c2.r?' ✨':'')}else if(Math.random()<.6){const c=dropS(p,.3);ex+=' · 🃏 «'+c.n+'»'+(c.r?' ✨':'')}
  if(!N.hs.length){ex+=' · 🛖 Gli Indigeni sono stati sconfitti!';say('gain','🛖 Gli Indigeni sono stati sconfitti da '+p.n)}
  G.pvp.extra=ex}
 else{const eq=eqc(p,ja);if(eq.length){const c=C(eq);if(wd==need&&wa==0&&Math.random()<.4){p.hand.splice(p.hand.indexOf(c),1);G.pvp.extra='💀 Perdi per sempre «'+c.n+'»'}else{c.w=2;G.pvp.extra='🩸 «'+c.n+'» è ferita (inutilizzabile per un turno)'}}}
 say(won?'win':'lose','🛖 '+p.n+' attacca gli Indigeni ('+G.pvp.hex+'): '+(won?'conquistato!':'respinto'));chk();draw()}
function nvPrev(p,k){const a=pw(p,p.sel,k,-1,false,null,0,true),b=nvDef(k);return'tua forza +'+a.v+' contro +'+b.v+(G.nv.base==null?'':' (calibrata su '+G.nv.wn+')')}
'''
# inserisci prima di "function assault()"
rep("function assault(){if(!myTurn())return;",NV_JS+"function assault(){if(!myTurn())return;")

# setPos con calibrazione
rep("const setPos=(p,j,k)=>{p.armies[j].pos=k;if(p.sel===j)p.pos=k};","const setPos=(p,j,k)=>{p.armies[j].pos=k;if(p.sel===j)p.pos=k;if(typeof nvCal=='function'&&G&&G.nv)nvCal(p,j,k)};")

# start: crea indigeni
rep("for(let i=0;i<n;i++)G.P.push(mkPlayer(","G.nv=placeNv();for(let i=0;i<n;i++)G.P.push(mkPlayer(")

# movimento: entrare in territorio indigeno senza incontri
rep("if(wm){wmFight(p,k,wm);return draw()}if(G.disc.has(k)){","if(wm){wmFight(p,k,wm);return draw()}if(nvOn(k)){G.disc.add(k);setPos(p,p.sel,k);say('info','🛖 L’esercito '+(p.sel+1)+' entra nel territorio degli Indigeni: sono difensivi, ma attaccarli è rischioso.');return draw()}if(G.disc.has(k)){")

# razzia/conquista bloccate
rep("if(G.ap<1||G.own[k]!=null)return;if(!lead(p))return noHero();G.ap--;p.rz++","if(G.ap<1||G.own[k]!=null||nvOn(k))return;if(!lead(p))return noHero();G.ap--;p.rz++")
rep("if(G.ap<2||G.own[k]!=null)return;if(!lead(p))return noHero();G.ap-=2;G.last=null;\n if(fight(","if(G.ap<2||G.own[k]!=null||nvOn(k))return;if(!lead(p))return noHero();G.ap-=2;G.last=null;\n if(fight(")
rep("${can&&o==null?'':'disabled'} onclick=\"raid()\"","${can&&o==null&&!nvOn(k)?'':'disabled'} onclick=\"raid()\"")
rep("${can&&G.ap>=2&&o==null?'':'disabled'} onclick=\"conq()\"","${can&&G.ap>=2&&o==null&&!nvOn(k)?'':'disabled'} onclick=\"conq()\"")
# pulsante assalto agli indigeni
rep(" ${duels}\n"," ${pl&&MT&&nvOn(k)?`<button ${can&&G.ap>=2?'':'disabled'} onclick=\"assaultN()\">🛖 <b>Assalto agli Indigeni</b><em>2 azioni</em><small>${nvPrev(p,k)}</small><small>${k==G.nv.v?'villaggio fortificato: <b>al meglio di 5 round</b> (ne servono 3) · se vinci ottieni territorio, bottino, carte e una <b>Torre</b>':'avamposto: al meglio di 3 round · se vinci ottieni territorio e bottino'} · gli Indigeni non attaccano mai</small></button>`:''}\n ${duels}\n")
# info esagono
rep("${bu?` · ${BU[bu].e} ${BU[bu].n} (difesa +${bd(k)})`:''}","${bu?` · ${BU[bu].e} ${BU[bu].n} (difesa +${bd(k)})`:''}${nvOn(k)?` · 🛖 <b>Territorio indigeno</b>${G.nv.base==null?' (forza non ancora definita)':' · difesa +'+nvDef(k).v}`:''}")
# mostri vaganti non entrano
rep("const busy=k=>G.own[k]!=null||","const busy=k=>G.own[k]!=null||nvOn(k)||")
# battle UI
s=s.replace("NAT[o.nd]","(NAT[o.nd]||NATV)")
rep('<div class="bt-cards">${btCards(o.ld,o.ga)||','${o.nvg?`<div class="bt-bld"><svg viewBox="-60 -105 120 112">${BSVG.i(\'#d9a55f\')}</svg></div>`:\'\'}<div class="bt-cards">${btCards(o.ld,o.ga)||')
# mappa: overlay
rep("  if(sn)ov+=`<text x=\"${x}\" y=\"${y}\" font-size=\"30\"","  if(kn&&nvOn(k))ov+=`<polygon points=\"${hp(x,y,S-4)}\" fill=\"#b7864a\" fill-opacity=\".25\" stroke=\"#e2b06a\" stroke-width=\"3\" stroke-dasharray=\"7 5\" pointer-events=\"none\"/><g transform=\"translate(${x},${y+(k==G.nv.v?14:10)}) scale(${k==G.nv.v?1:.6})\" filter=\"url(#ds)\" pointer-events=\"none\">${BSVG.i('#d9a55f')}</g>${k==G.nv.v?`<text x=\"${x-8}\" y=\"${y-30}\" font-size=\"15\" fill=\"#fff\">🛖${G.nv.base==null?'':nvDef(k).v}</text>`:''}`;\n  if(sn)ov+=`<text x=\"${x}\" y=\"${y}\" font-size=\"30\"")
# arte villaggio
rep("const BSVG={\n","const BSVG={\ni:c=>`<ellipse cy=\"3\" rx=\"38\" ry=\"7\" fill=\"#0007\"/><path d=\"M-38 3Q0 11 38 3Q0 -3 -38 3Z\" fill=\"#8a6a3c\" opacity=\".6\"/>`\n +[[-22,0,.9],[20,1,.85],[0,-6,1.1]].map(([x,y,z])=>`<g transform=\"translate(${x},${y}) scale(${z})\"><path d=\"M-11 0L0 -26L11 0Z\" fill=\"#c9a066\" stroke=\"#3b2a14\" stroke-width=\".8\"/><path d=\"M-3 0L0 -11L3 0Z\" fill=\"#2a1c0e\"/><path d=\"M0 -26V-32M-2 -30L2 -30\" stroke=\"#3b2a14\" stroke-width=\"1.2\"/><path d=\"M-8 -8L8 -8M-6 -16L6 -16\" stroke=\"#8a5a2a\" stroke-width=\"1\"/></g>`).join('')\n +`<path d=\"M-36 4V-8M-30 5V-10M30 5V-10M36 4V-8\" stroke=\"#5b3b1a\" stroke-width=\"3\" stroke-linecap=\"round\"/><path d=\"M26 0V-34\" stroke=\"#4a2e14\" stroke-width=\"4\"/><circle cx=\"26\" cy=\"-30\" r=\"4\" fill=\"#d6a52a\" stroke=\"#3b2a14\" stroke-width=\".8\"/><path d=\"M22 -22h8M22 -16h8\" stroke=\"${c}\" stroke-width=\"3\"/>`,\n")
# BU.i non enumerabile (solo per etichette)
rep("const BU={","const BU={")
open('index_v12.html','w').write(s)
print('ok',len(s))
