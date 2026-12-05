import sys
s=open(sys.argv[1]).read()
def rep(x,y,n=1):
    global s
    if s.count(x)!=n: print('!!',s.count(x),x[:70]); sys.exit(1)
    s=s.replace(x,y)
# --- 1. round: al meglio di 5 se c'e' una costruzione
rep("function rounds(at,dv){const R=[];let wa=0,wd=0;while(wa<2&&wd<2){","function rounds(at,dv,need=2){const R=[];let wa=0,wd=0;while(wa<need&&wd<need){")
rep("{R,won,wa,wd}=rounds(A.v,B.v);p.buff=null;\n G.pvp={...snapP(p,D,ja,jd,k,true),kind:'Assalto',","{R,won,wa,wd}=rounds(A.v,B.v,G.B[k]?3:2);p.buff=null;\n G.pvp={...snapP(p,D,ja,jd,k,true),kind:'Assalto',need:G.B[k]?3:2,")
# --- 2. la costruzione passa al vincitore
rep("let n=Aw.sg>=4?2:1;while(bb&&n-->0&&G.B[k]){if(DOWN[G.B[k]])G.B[k]=DOWN[G.B[k]];else delete G.B[k]}\n","")
rep("(bb?' · costruzione danneggiata':'')","(bb?' · 🏰 '+BU[bb].n+' conquistata: ora è tua':'')")
# --- 3. carte speciali piu' frequenti
rep("function drop(p,t){const r=Math.random();let tp;if(t=='v'&&r<.45||r<.04)tp=C(SPR);else if(r<.18)tp=C(HER);else if(r<.32)tp=C(SHOP.filter(x=>x.k=='g'));else if(r<.55)tp=C(SHOP.filter(x=>x.k=='s'));",
 "function dropS(p,rare){const c=mkc(Math.random()<rare?C(SPR):C(SHOP.filter(x=>x.k=='s')));p.hand.push(c);return c}\nfunction drop(p,t){const r=Math.random();let tp;if(t=='v'&&r<.45||r<.07)tp=C(SPR);else if(r<.2)tp=C(HER);else if(r<.3)tp=C(SHOP.filter(x=>x.k=='g'));else if(r<.62)tp=C(SHOP.filter(x=>x.k=='s'));")
rep("if(w&&Math.random()<.2)G.last.extra+='🎁 Trovi la carta «'+drop(p,t)+'»';return w}",
 "if(w){const strong=e.p+boost>=7||e.p>=T[t].b+2;if(strong&&Math.random()<.5){const c=dropS(p,.3);G.last.extra+='🃏 Mostro forte: ottieni la carta speciale «'+c.n+'»'+(c.r?' ✨ (rara!)':'')+' ';say('gain','🃏 '+p.n+' ottiene «'+c.n+'»')}else if(Math.random()<.25)G.last.extra+='🎁 Trovi la carta «'+drop(p,t)+'»'}return w}")
rep("say('gain',`🚩 ${T[t].n} conquistata! Genererà risorse ogni turno.`);G.last.extra+=' 🚩 Territorio tuo!'}",
 "say('gain',`🚩 ${T[t].n} conquistata! Genererà risorse ogni turno.`);G.last.extra+=' 🚩 Territorio tuo!';if(Math.random()<.75){const c=dropS(p,.3);G.last.extra+=' 🃏 Trofeo di conquista: «'+c.n+'»'+(c.r?' ✨ (rara!)':'');say('gain','🃏 '+p.n+' ottiene «'+c.n+'» dalla conquista')}}")
# --- 4. testi assalto / duello
rep("su un territorio nemico: 3 round, vince chi ne vince 2 · le armi d’assedio abbassano edifici e presidio","attacchi il <b>territorio</b>: esercito presente + presidio + edificio combattono insieme · con una costruzione si gioca al meglio di <b>5 round</b> (ne servono 3), altrimenti 3 · se vinci prendi territorio, <b>costruzione</b> e presidio")
rep("onclick=\"duel(${i})\">🤺 <b>Duello con ${q.n}</b><em>2 azioni</em><small>${duelPrev(p,k,q,i)}</small></button>","onclick=\"duel(${i})\">🤺 <b>Duello con ${q.n}</b><em>2 azioni</em><small>${duelPrev(p,k,q,i)}</small><small>combatti <b>solo l’esercito</b> nemico (3 round): chi perde si ritira · territorio e costruzione non cambiano</small></button>")
rep("const acts=`<div class=\"acts\"><div class=\"hint\">","const both=pl&&o!=null&&!mine&&G.P.some((q,i)=>i!=G.cur&&dA(q,k)>=0),dvs=both?`<div class=\"box\" style=\"border-color:var(--gold)\"><b>⚔️ Qui c’è un esercito nemico <u>e</u> un territorio nemico</b><br>🤺 <b>Duello</b>: affronti solo l’esercito; se vinci lui si ritira, ma il territorio resta suo.<br>🗡️ <b>Assalto</b>: un unico scontro contro esercito, presidio ed edificio insieme; se vinci conquisti tutto (costruzione compresa).</div>`:'';\n const acts=`<div class=\"acts\">${dvs}<div class=\"hint\">")
# battle panel
rep("Vince lo scontro chi conquista <b>2 round su 3</b>.","Vince lo scontro chi conquista <b>'+(o.need||2)+' round su '+((o.need||2)*2-1)+'</b>'+(o.need==3?' (c’è una costruzione: scontro al meglio di 5)':'')+'.")
# --- 5. tooltip mercato / costruzioni
tip='''
// ---- tooltip dettagliato (mercato e costruzioni)
const TIERN=['Città','Torre','Castello','Fortezza'],CLB={P:['Picchieri','Cavalleria','Tiro'],C:['Cavalleria','Tiro','Picchieri'],R:['Tiro','Picchieri','Cavalleria']};
function tipMk(i){const v=G.P[MY==null?G.cur:MY],t=SHOP[i],c=cst(v,t),nt=NAT[v.nat],tb=t.k=='t'&&nt.tb[t.u]||0,rows=[];
 const st=[`⚔️ Attacco <b>${t.a}</b>${tb?` <span class="tg">+${tb} ${nt.n}</span>`:''}`,`🛡️ Difesa <b>${t.d}</b>`];if(t.sg)st.push('🏗️ Assedio <b>'+t.sg+'</b> (abbatte le difese di edifici e presidio)');if(t.vm)st.push('🐺 +'+t.vm+' contro i mostri');if(t.ap)st.push('⚡ +'+t.ap+' azione a ogni turno');if(t.inc)st.push('💰 Rendita +'+fmt(t.inc)+' a turno');
 let h=`<div class="tp-h">${t.i} <b>${t.n}</b><span>${CATN[t.k]}${t.k=='t'?' · '+TCL[t.cl]:''}</span></div><div class="tp-s">${st.join('<br>')}</div>`;
 if(t.x)h+=`<div class="tp-x">${t.x}</div>`;
 if(t.k=='t'&&CLB[t.cl])h+=`<div class="tp-x">⚖️ Contro-bonus +2 contro ${CLB[t.cl][1]} · subisce +2 da ${CLB[t.cl][2]}</div>`.replace('Cavalleria · subisce','Cavalleria · subisce');
 const base=t.c,disc=cst(v,t)!==t.c;h+=`<div class="tp-c"><b>Costo${disc?' (scontato '+nt.n+')':''}</b><div>${Object.entries(c).map(([r,n])=>`<span class="${v.res[r]>=n?'ok':'no'}">${RN[r]} ${n} <small>(hai ${v.res[r]||0})</small></span>`).join('')}</div></div>`;
 if(t.k=='t'&&NEEDT[t.u]!=null){const un=nt.un||{},nd=un[t.u]!=null?un[t.u]:NEEDT[t.u],ok=unl(v,t),mine=G.P.indexOf(v),bl=Object.keys(G.B).filter(k=>G.own[k]===mine).map(k=>TIERN[TIER[G.B[k]]]);
  h+=`<div class="tp-r ${ok?'ok':'no'}"><b>${ok?'✅ Sbloccata':'🔒 Requisito'}</b>: ${TIERN[nd]}${nd<3?' o superiore':''}${un[t.u]!=null&&un[t.u]!==NEEDT[t.u]?' <span class="tg">privilegio '+nt.n+'</span>':''}<br><small>Le tue costruzioni: ${bl.length?[...new Set(bl)].join(', '):'nessuna'}</small></div>`}
 else if(t.k=='t')h+='<div class="tp-r ok"><b>✅ Sempre disponibile</b>: nessuna costruzione richiesta</div>';
 if(t.k=='t')h+=`<div class="tp-x">Occupa uno slot truppa dell’esercito selezionato (max ${CAP.t})</div>`;if(t.k=='g')h+=`<div class="tp-x">Occupa uno slot assedio (max ${CAP.g}) · conta solo negli assalti</div>`;if(t.k=='s')h+=`<div class="tp-x">Occupa uno slot speciale (max ${CAP.s})</div>`;
 return h}
function tipBd(b){const v=G.P[MY==null?G.cur:MY],x=BU[b],c=bc(v,b),un=Object.entries(NEEDT).filter(([u,n])=>n==TIER[b]).map(([u])=>UNLN[u]&&SHOP.filter(t=>t.u==u).map(t=>t.n).join(', ')).filter(Boolean);
 return `<div class="tp-h">${x.e} <b>${x.n}</b><span>Costruzione · 1 azione</span></div><div class="tp-s">🛡️ Difesa <b>+${x.d}</b> al territorio<br>⭐ <b>+${x.vp}</b> punti vittoria${x.ap?'<br>⚡ +1 azione a ogni esercito':''}</div><div class="tp-x">${x.x}</div>${un.length?`<div class="tp-x">🔓 Sblocca: ${un.join(' · ')}</div>`:''}<div class="tp-c"><b>Costo</b><div>${Object.entries(c).map(([r,n])=>`<span class="${v.res[r]>=n?'ok':'no'}">${RN[r]} ${n} <small>(hai ${v.res[r]||0})</small></span>`).join('')}</div></div><div class="tp-r"><b>Requisito</b>: un tuo territorio senza costruzioni, con il tuo esercito sopra.</div>`}
function showTip(e,kind,id){let el=$('tip');if(!el){el=document.createElement('div');el.id='tip';document.body.appendChild(el)}
 try{el.innerHTML=kind=='mk'?tipMk(id):tipBd(id)}catch(x){return}el.style.display='block';moveTip(e)}
function moveTip(e){const el=$('tip');if(!el||el.style.display=='none')return;const w=el.offsetWidth,h=el.offsetHeight;let x=e.clientX-w-18,y=e.clientY-12;if(x<8)x=e.clientX+18;y=Math.max(8,Math.min(innerHeight-h-8,y));el.style.left=x+'px';el.style.top=y+'px'}
function hideTip(){const el=$('tip');if(el)el.style.display='none'}
document.addEventListener('mouseover',e=>{const b=e.target.closest&&e.target.closest('[data-tip]');if(b){const[k,i]=b.dataset.tip.split(':');showTip(e,k,i)}else hideTip()});document.addEventListener('mousemove',moveTip);document.addEventListener('scroll',hideTip,true);
'''
rep("function hx(k){",tip+"function hx(k){")
rep("<button class=\"mk ${lk?'lk':''}\" ${pl&&MT&&afford(v,c)&&!lk?'':'disabled'} onclick=\"buy(${i})\">","<button class=\"mk ${lk?'lk':''}\" data-tip=\"mk:${i}\" ${pl&&MT&&afford(v,c)&&!lk?'':'disabled'} onclick=\"buy(${i})\">")
rep("<button class=\"bd\" ${can&&afford(p,c)?'':'disabled'} onclick=\"build('${b}')\">","<button class=\"bd\" data-tip=\"bd:${b}\" ${can&&afford(p,c)?'':'disabled'} onclick=\"build('${b}')\">")
css='''
#tip{position:fixed;display:none;z-index:60;width:310px;pointer-events:none;background:linear-gradient(#2c2216,#1b150d);border:2px solid var(--gold);border-radius:12px;padding:12px 14px;box-shadow:0 10px 34px #000c,0 0 22px #e0ac4533;font-size:14px;line-height:1.45}
#tip .tp-h{font-size:18px;color:#ffe9a8;margin-bottom:6px;display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}#tip .tp-h span{font-size:12px;color:var(--mut);letter-spacing:.06em;text-transform:uppercase}
#tip .tp-s{margin-bottom:6px}#tip .tp-x{color:#d8caa4;margin:5px 0;font-size:13px}#tip .tg{font-size:11px;background:#e0ac4533;border:1px solid var(--gold);border-radius:99px;padding:0 7px;color:#ffe9a8}
#tip .tp-c{margin-top:8px;padding-top:7px;border-top:1px solid #ffffff22}#tip .tp-c div{display:flex;gap:6px;flex-wrap:wrap;margin-top:4px}#tip .tp-c span{padding:2px 9px;border-radius:8px;background:#0006;border:1px solid #ffffff2a}#tip .tp-c .ok{border-color:#58c06a;color:#c8f5cf}#tip .tp-c .no{border-color:#e0524a;color:#ffc7c2}#tip small{color:var(--mut)}
#tip .tp-r{margin-top:8px;padding:6px 9px;border-radius:8px;background:#0005;border-left:4px solid var(--gold)}#tip .tp-r.ok{border-color:#58c06a}#tip .tp-r.no{border-color:#e0524a}
'''
k=s.index("</style>");s=s[:k]+css+s[k:]
open(sys.argv[2],'w').write(s);print('ok',len(s))
