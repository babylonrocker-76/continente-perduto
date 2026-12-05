import sys
s=open(sys.argv[1]).read()
def rep(x,y):
    global s
    if s.count(x)!=1: print('!!',s.count(x),x[:70]); sys.exit(1)
    s=s.replace(x,y)
rep("function btEnd(){","// prospettiva di chi guarda: 'a' attaccante, 'd' difensore, null = spettatore/stesso schermo\nconst pvView=o=>{if(MY==null||!o||!G||!G.P[MY])return null;if(o.ai===MY)return'a';return G.P[MY].n===o.d?'d':null};\nconst pvWin=(o,won)=>{const v=pvView(o);return v=='d'?!won:won};\nfunction btEnd(){")
rep("const t=B.pv?(B.wins?(o.kind=='Duello'?'Vince '+o.a:'Territorio conquistato'):(o.kind=='Duello'?'Vince '+o.d:'Attacco respinto')):(B.wins?'Vittoria!':'Sconfitta');",
"const vv=B.pv?pvView(o):null,mw=B.pv&&vv?pvWin(o,B.wins):B.wins,du=o.kind=='Duello';\n const t=B.pv?(vv?(mw?(du?'Hai vinto il duello':vv=='a'?'Territorio conquistato':'Attacco respinto'):(du?'Hai perso il duello':vv=='a'?'Attacco fallito':'Territorio perso')):(B.wins?(du?'Vince '+o.a:'Territorio conquistato'):(du?'Vince '+o.d:'Attacco respinto'))):(B.wins?'Vittoria!':'Sconfitta');")
rep("$('btres').innerHTML=`<h3 class=\"${B.wins?'win':'lose'}\">${B.pv?(B.wins?'🏆 ':'🛡️ ')+t:(B.wins?'🏆 ':'💀 ')+t}</h3>${L.length?`<div class=\"bt-loot\"><b>${B.pv?(B.wins?'🎁 Bottino e conseguenze':'📜 Conseguenze'):(B.wins?'🎁 Ricompense':'📜 Conseguenze')}</b>",
"$('btres').innerHTML=`<h3 class=\"${mw?'win':'lose'}\">${B.pv&&vv?(mw?'🏆 VITTORIA · ':'💀 SCONFITTA · ')+t:B.pv?(B.wins?'🏆 ':'🛡️ ')+t:(B.wins?'🏆 ':'💀 ')+t}</h3>${L.length?`<div class=\"bt-loot\"><b>${B.pv?(mw?'🎁 Bottino e conseguenze':'📜 Conseguenze'):(B.wins?'🎁 Ricompense':'📜 Conseguenze')}</b>")
# suono: usa la stessa prospettiva
rep("let win=B.wins;if(B.pv&&MY!=null){const n=G.P[MY]&&G.P[MY].n;if(n===B.o.d)win=!B.wins;else if(n!==B.o.a)win=B.wins}","let win=B.pv?pvWin(B.o,B.wins):B.wins;")
# cronaca nel pannello laterale
rep("const evs=`${P_?`<div class=\"ev ${P_.won?'win':'lose'}\">","const pwin=P_?pvWin(P_,P_.won):false,pvv=P_?pvView(P_):null;\n const evs=`${P_?`<div class=\"ev ${pwin?'win':'lose'}\">")
rep("${P_.won?'✅ Attacco riuscito!':'❌ Attacco respinto.'} ${P_.extra}","${pvv?(pwin?'🏆 <b>Vittoria!</b>':'💀 <b>Sconfitta.</b>')+' '+(P_.kind=='Duello'?(pwin?'Hai vinto il duello.':'Hai perso il duello.'):pvv=='a'?(pwin?'Territorio conquistato.':'Attacco fallito.'):(pwin?'Attacco respinto.':'Territorio perso.')):(P_.won?'✅ Attacco riuscito!':'❌ Attacco respinto.')} ${P_.extra}")
open(sys.argv[2],'w').write(s);print('ok')
