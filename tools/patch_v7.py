import sys
s=open(sys.argv[1]).read()
a=s.index("// Musica generativa medievale-fantasy"); e=s.index("gain();btn()}}})();",a)+len("gain();btn()}}})();")
s=s[:a]+open('/home/claude/v3/audio.js').read().rstrip()+s[e:]
def rep(x,y):
    global s
    if s.count(x)!=1: print('!!',s.count(x),x[:60]); sys.exit(1)
    s=s.replace(x,y)
rep('<button id="mu" onclick="music.toggle()" title="Musica on/off">🎵</button><input type="range" id="vl" min="0" max="1" step=".05" oninput="music.vol(this.value)" title="Volume">',
 '<button id="mu" onclick="music.toggle()" title="Musica on/off">🎵</button><input type="range" id="vl" min="0" max="1" step=".05" oninput="music.vol(this.value)" title="Volume musica"><button id="sx" onclick="music.stoggle()" title="Effetti sonori on/off">🔔</button><input type="range" id="sv" min="0" max="1" step=".05" oninput="music.svol(this.value)" title="Volume effetti">')
rep("$('vl').value=localStorage.vol||.5;","$('vl').value=localStorage.vol||.5;$('sv').value=localStorage.sv||.8;")
hooks='''
// ---- collegamenti audio
(()=>{const w=(n,f)=>{const o=window[n];if(typeof o!='function')return;window[n]=function(){const r=o.apply(this,arguments);try{f.apply(this,[r,...arguments])}catch(e){}return r}};
 const inB=()=>BT&&$('battle')&&$('battle').classList.contains('on');
 w('menu',()=>music.mode('menu'));w('lobby',()=>music.mode('menu'));w('localSetup',()=>music.mode('menu'));
 w('showBattle',()=>{music.mode('battle');music.inten(.5)});
 w('btRound',(r,i)=>{if(BT&&!BT.done&&i<BT.R.length){music.sfx('dice');music.inten(.5+.14*i+(BT.pv?0:.1))}});
 w('btShow',(r,i)=>{music.sfx('clash');setTimeout(()=>music.sfx('hit'),90)});
 const _be=window.btEnd;window.btEnd=function(){const B=BT,was=B&&!B.done&&$('btr');const r=_be.apply(this,arguments);if(was&&B.done){let win=B.wins;if(B.pv&&MY!=null){const n=G.P[MY]&&G.P[MY].n;if(n===B.o.d)win=!B.wins;else if(n!==B.o.a)win=B.wins}
  music.mode('none');music.inten(.9);setTimeout(()=>music.sfx(win?'win':'lose'),150)}return r};
 w('btClose',()=>{if(!BT)music.mode(G&&G.phase=='over'?'menu':'map')});
 let ov=false;w('render',()=>{if(!G)return;music.logs(G.log);if(G.phase=='over'){if(!ov){ov=true;music.mode('menu');music.sfx('vict')}return}ov=false;if(!inB()&&!BT)music.mode('map')});
 w('end',()=>music.sfx('endturn'));
 document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button,.nc,.mk');if(b&&b.id!='mu'&&b.id!='sx')music.sfx('click')},true);
})();
'''
rep("try{NET=JSON.parse(sessionStorage.net||'null')}catch(e){}",hooks+"try{NET=JSON.parse(sessionStorage.net||'null')}catch(e){}")
open(sys.argv[2],'w').write(s);print('ok',len(s))
