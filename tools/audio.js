// Audio: musica generativa a modi (menu / mappa / battaglia) + effetti sonori sintetizzati (Web Audio, nessun file esterno)
const music=(()=>{let ac,mg,mb,sb,wet,rev,IR,nz,bus,dr,mode='none',want='menu',nxt=0,st=0,mel=11,inten=.55,seen=null,
muted=localStorage.mute==='1',vol=+(localStorage.vol||.5),sv=+(localStorage.sv||.8),smuted=localStorage.smute==='1';
const ES={map:.22,menu:.3,battle:.105,none:1};
const SC=[0,2,3,5,7,9,10],PR=[0,-1,3,0,4,-1,3,0],mi=d=>62+12*Math.floor(d/7)+SC[((d%7)+7)%7],fr=m=>440*Math.pow(2,(m-69)/12);
const O=(ty,f,t,d)=>{const o=ac.createOscillator();o.type=ty;o.frequency.value=f;o.start(t);o.stop(t+d+.15);return o};
const G=v=>{const g=ac.createGain();g.gain.value=v;return g};
const F=(ty,f,q=1)=>{const b=ac.createBiquadFilter();b.type=ty;b.frequency.value=f;b.Q.value=q;return b};
const NS=(t,d)=>{const n=ac.createBufferSource();n.buffer=nz;n.loop=true;n.start(t,Math.random()*1.5);n.stop(t+d+.1);return n};
// inviluppo: attacco lineare, (sostegno), decadimento esponenziale; mandata al riverbero
function V(src,t,a,d,pk,rv=.3,dst,sus){const g=ac.createGain();g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(pk,t+a);if(sus)g.gain.setValueAtTime(pk,t+Math.max(a,d*.6));g.gain.exponentialRampToValueAtTime(.0001,t+d);src.connect(g);g.connect(dst||bus);if(rv){const s=G(rv);g.connect(s);s.connect(wet)}}
// ---- strumenti
function pluck(f,t,pk,d=.9,dst){const o=O('triangle',f,t,d),o2=O('sine',f*2,t,d),fl=F('lowpass',3500);fl.frequency.setValueAtTime(3500,t);fl.frequency.exponentialRampToValueAtTime(700,t+.3);o.connect(fl);o2.connect(G(.3)).connect(fl);V(fl,t,.005,d,pk,.4,dst)}
function flute(f,t,d,pk,dst){const o=O('sine',f,t,d),o2=O('triangle',f*2,t,d),l=O('sine',5.3,t,d),lg=G(f*.008),m=G(1);l.connect(lg);lg.connect(o.frequency);o.connect(m);o2.connect(G(.12)).connect(m);V(m,t,.07,d,pk,.6,dst);
 const n=NS(t,.12),bp=F('bandpass',3200);n.connect(bp);V(bp,t,.01,.12,.02,.3,dst)}
function pad(f,t,d,pk=.02,dst){const o=O('sawtooth',f,t,d),fl=F('lowpass',550);o.connect(fl);V(fl,t,.9,d,pk,.8,dst)}
function strings(f,t,d,pk,dst,a=.3){const m=G(1),fl=F('lowpass',2200),l=O('sine',5.4,t,d),lg=G(f*.004);[-8,8].forEach(c=>{const o=O('sawtooth',f,t,d);o.detune.value=c;l.connect(lg);lg.connect(o.frequency);o.connect(m)});m.connect(fl);V(fl,t,a,d,pk,.5,dst,1)}
function stac(f,t,d,pk,dst){const o=O('sawtooth',f,t,d),fl=F('lowpass',f*3);fl.frequency.setValueAtTime(f*6,t);fl.frequency.exponentialRampToValueAtTime(f*1.5,t+d);o.connect(fl);V(fl,t,.004,d,pk,.15,dst)}
function bassN(f,t,d,pk,dst){const o=O('sawtooth',f,t,d),o2=O('square',f/2,t,d),m=G(1),fl=F('lowpass',420);o.connect(m);o2.connect(G(.6)).connect(m);m.connect(fl);V(fl,t,.006,d,pk,.1,dst)}
function brass(f,t,d,pk,dst,a=.06){const o=O('sawtooth',f,t,d),o2=O('sawtooth',f*1.005,t,d),o3=O('square',f*.5,t,d),m=G(1),fl=F('lowpass',f*1.2,2);fl.frequency.setValueAtTime(f*1.2,t);fl.frequency.linearRampToValueAtTime(f*5,t+a+.12);fl.frequency.exponentialRampToValueAtTime(f*2.2,t+d);o.connect(m);o2.connect(m);o3.connect(G(.3)).connect(m);m.connect(fl);V(fl,t,a,d,pk,.4,dst,1)}
function choir(f,t,d,pk,dst){const m=G(1);[-12,0,12].forEach(c=>{const o=O('sawtooth',f,t,d);o.detune.value=c;o.connect(m)});const a=F('bandpass',720,5),b=F('bandpass',1150,6),s=G(1);m.connect(a);m.connect(b);a.connect(s);b.connect(s);V(s,t,.6,d,pk,.7,dst,1)}
function bell(f,t,pk,d=2.4,dst){[[1,1],[2.01,.5],[2.76,.4],[4.07,.2],[5.4,.12]].forEach(([r,g],i)=>{const o=O('sine',f*r,t,d);V(o,t,.003,d/(1+i*.5),pk*g,i?.35:.5,dst)})}
function taiko(t,pk,dst){const o=O('sine',100,t,.5);o.frequency.setValueAtTime(100,t);o.frequency.exponentialRampToValueAtTime(46,t+.22);V(o,t,.004,.55,pk,.3,dst);const n=NS(t,.14),fl=F('lowpass',420);n.connect(fl);V(fl,t,.002,.14,pk*.5,.2,dst)}
function tom(t,f,pk,dst){const o=O('sine',f,t,.3);o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*.6,t+.2);V(o,t,.004,.3,pk,.25,dst)}
function snare(t,pk,dst){const n=NS(t,.14),bp=F('bandpass',1900,.8);n.connect(bp);V(bp,t,.002,.14,pk,.25,dst);const o=O('triangle',190,t,.1);V(o,t,.002,.1,pk*.6,.1,dst)}
function cym(t,pk,d=.8,dst){const n=NS(t,d),h=F('highpass',6500);n.connect(h);V(h,t,.004,d,pk,.4,dst)}
function tk(t,pk,dst){const n=NS(t,.08),bp=F('bandpass',1800);n.connect(bp);V(bp,t,.003,.08,pk,.2,dst)}
function thud(t,pk,dst){const o=O('sine',120,t,.3);o.frequency.setValueAtTime(120,t);o.frequency.exponentialRampToValueAtTime(45,t+.18);V(o,t,.005,.3,pk,.25,dst)}
// ---- sequenziatori (uno per modo)
function pMap(s,t){const bar=Math.floor(s/6)%8,p=s%6,r=PR[bar],ch=[r,r+2,r+4];
 pluck(fr(mi(ch[[0,2,1,2,1,2][p]])),t,p?.07:.11);
 if(p==0){pluck(fr(mi(r-14)),t,.16,1.6);thud(t,.4);ch.forEach(d=>pad(fr(mi(d-7)),t,ES.map*6*1.1));if(bar%2==0)ch.forEach(d=>strings(fr(mi(d-7)),t,ES.map*12,.007,0,.9))}
 if(p==3){pluck(fr(mi(r+4-14)),t,.1,1);tk(t,.1)}
 if(p==4&&bar%4==3)thud(t,.18);
 if(p==2&&bar%8==5)bell(fr(mi(r+7)),t,.012,2);
 if(p==0&&Math.random()<.78){const rh=[[3,3],[2,1,3],[3,2,1],[2,2,2],[6],[1,2,3],[4,2],[2,4]][Math.floor(Math.random()*8)];let q=0;
  rh.forEach((n,i)=>{let d=mel+[-2,-1,-1,0,1,1,2][Math.floor(Math.random()*7)];
   if(i==0&&bar%2==0)d=ch.map(x=>x+7*Math.round((mel-x)/7)).reduce((a,b)=>Math.abs(a-mel)<Math.abs(b-mel)?a:b);
   if(bar==7&&i==rh.length-1)d=Math.random()<.5?7:11;d=Math.max(7,Math.min(14,d));mel=d;flute(fr(mi(d)),t+q*ES.map,n*ES.map*.95,.075);q+=n})}}
const MCH=[[50,53,57],[46,50,53],[53,57,60],[48,52,55],[50,53,57],[46,50,53],[48,52,55],[45,49,52]];
const MMEL=[[[4,69,6],[10,67,3],[13,65,3]],[[0,65,4],[4,67,4],[8,69,8]],[[0,72,8],[8,69,4],[12,65,4]],[[0,64,6],[6,67,4],[10,69,6]],[[4,74,8],[12,72,4]],[[0,70,4],[4,69,4],[8,67,8]],[[0,67,4],[4,72,6],[10,71,2],[12,72,4]],[[0,69,8],[8,64,4],[12,61,4]]];
function pMenu(s,t){const bar=Math.floor(s/16)%8,i=s%16,c=MCH[bar],E=ES.menu;
 if(i==0){c.forEach(n=>choir(fr(n+12),t,E*16.5,.012));strings(fr(c[0]-12),t,E*16.5,.03,0,.5);strings(fr(c[0]),t,E*16.5,.016,0,.7);taiko(t,.38);if(bar%4==0)bell(fr(c[0]+24),t,.03,3.5)}
 if(i==8)taiko(t,.16);if(i==12&&bar%2==1)tom(t,150,.12);
 (MMEL[bar]||[]).forEach(([k,n,l])=>{if(k==i){brass(fr(n),t,l*E*.98,.05,0,.14);flute(fr(n+12),t,l*E*.95,.035)}});
 if(i%4==2&&bar>=4)pluck(fr(c[(i>>2)%3]+12),t,.05,.9)}
const BR=[38,34,36,33],BM=[[[0,69,3],[3,69,1],[4,72,4],[8,69,4],[12,67,2],[14,65,2]],[[0,65,3],[3,65,1],[4,70,4],[8,69,8]],[[0,67,3],[3,67,1],[4,72,4],[8,76,4],[12,74,2],[14,72,2]],[[0,69,6],[6,68,2],[8,69,4],[12,64,4]],
 [[0,74,3],[3,74,1],[4,77,4],[8,74,4],[12,72,2],[14,70,2]],[[0,70,3],[3,70,1],[4,74,4],[8,72,8]],[[0,72,3],[3,72,1],[4,76,4],[8,79,4],[12,77,2],[14,76,2]],[[0,76,4],[4,73,4],[8,69,4],[12,64,2],[14,61,2]]];
const KICK={0:.75,6:.42,8:.6,10:.42,14:.3},GAL='x.xxx.xxx.xxx.xx';
function pBattle(s,t){const bar=Math.floor(s/16)%8,i=s%16,r=BR[bar%4],E=ES.battle,I=inten;
 if(GAL[i]=='x')bassN(fr(r),t,E*.85,i%4==0?.075:.055);
 if(I>.4)stac(fr(r+24+[0,7,12,7][i%4]),t,E*.8,i%4==0?.03:.018);
 if(KICK[i])taiko(t,KICK[i]*(.7+.3*I));
 if(I>.35&&(i==4||i==12))snare(t,.13);
 if(I>.55&&i%2==1)tk(t,.035);
 if(I>.6&&bar%4==3&&i>=12)tom(t,[170,150,125,100][i-12],.28);
 if(i==0){brass(fr(r+24),t,E*5,.045,0,.03);brass(fr(r+31),t,E*5,.035,0,.03);if(bar%4==0&&I>.7)cym(t,.06,1.3);if(I>.75)choir(fr(r+24),t,E*16.5,.016)}
 if(i==10&&I>.5)brass(fr(r+24),t,E*2,.03,0,.02);
 if(I>.5)BM[bar].forEach(([k,n,l])=>{if(k==i){brass(fr(n),t,l*E*.95,.055,0,.03);if(I>.8)strings(fr(n-12),t,l*E,.02,0,.05)}})}
const PL={map:pMap,menu:pMenu,battle:pBattle,none:()=>{}};
const tick=(la=.4)=>{if(!ac||mode=='none')return;while(nxt<ac.currentTime+la){PL[mode](st++,nxt);nxt+=ES[mode]}};
// ---- effetti sonori
const SX={
 click(t){V(O('triangle',1300,t,.05),t,.002,.06,.13,.1,sb)},
 dice(t){[0,.06,.12,.19,.27,.36,.46,.58,.72,.88].forEach(k=>{const n=NS(t+k,.04),bp=F('bandpass',2200+Math.random()*2200,2);n.connect(bp);V(bp,t+k,.002,.04,.1,.15,sb);const o=O('sine',480+Math.random()*340,t+k,.05);V(o,t+k,.002,.05,.05,.1,sb)})},
 clash(t){const n=NS(t,.2),h=F('highpass',2500);n.connect(h);V(h,t,.002,.2,.17,.3,sb);[1760,2640,3520,4980].forEach((f,i)=>{const o=O('sine',f*(.98+Math.random()*.04),t,.5);V(o,t,.002,.5/(1+i*.4),.04,.4,sb)});thud(t,.28,sb)},
 hit(t){thud(t,.35,sb);const n=NS(t,.2),l=F('lowpass',900);n.connect(l);V(l,t,.003,.2,.18,.15,sb)},
 step(t){[0,.13].forEach(k=>{const n=NS(t+k,.07),bp=F('bandpass',420);n.connect(bp);V(bp,t+k,.004,.07,.1,.1,sb);V(O('sine',85,t+k,.06),t+k,.003,.06,.07,.05,sb)})},
 sail(t){const n=NS(t,1),l=F('lowpass',700);l.frequency.setValueAtTime(300,t);l.frequency.linearRampToValueAtTime(1100,t+.5);l.frequency.linearRampToValueAtTime(300,t+1);n.connect(l);V(l,t,.4,1,.12,.4,sb)},
 explore(t){brass(fr(50),t,1.1,.05,sb,.3);brass(fr(57),t+.28,1,.045,sb,.3);bell(fr(86),t+.55,.03,2,sb)},
 build(t){[0,.17,.34].forEach((k,i)=>{tk(t+k,.2,sb);const o=O('sine',1400*(1+.12*i),t+k,.12);V(o,t+k,.002,.12,.06,.3,sb)});thud(t+.55,.3,sb)},
 loot(t){[74,78,81,86,90].forEach((n,k)=>{const o=O('sine',fr(n),t+k*.07,.5),o2=O('sine',fr(n+12),t+k*.07,.4);V(o,t+k*.07,.003,.5,.05,.5,sb);V(o2,t+k*.07,.003,.4,.02,.5,sb)})},
 coin(t){[88,93].forEach((n,k)=>V(O('sine',fr(n),t+k*.09,.25),t+k*.09,.002,.25,.09,.4,sb))},
 card(t){const n=NS(t,.25),bp=F('bandpass',700,1.5);bp.frequency.setValueAtTime(700,t);bp.frequency.exponentialRampToValueAtTime(3500,t+.2);n.connect(bp);V(bp,t,.03,.25,.16,.2,sb);pluck(fr(79),t+.12,.09,.6,sb)},
 roar(t){const o=O('sawtooth',80,t,1.2),l=O('sine',17,t,1.2),lg=G(.5),m=G(1),fl=F('lowpass',500,3);o.frequency.setValueAtTime(95,t);o.frequency.exponentialRampToValueAtTime(38,t+1.1);fl.frequency.setValueAtTime(700,t);fl.frequency.exponentialRampToValueAtTime(140,t+1.1);l.connect(lg);lg.connect(m.gain);o.connect(m);m.connect(fl);V(fl,t,.08,1.2,.3,.4,sb);const n=NS(t,.9),b=F('bandpass',300,1);n.connect(b);V(b,t,.1,.9,.1,.3,sb)},
 gong(t){bell(fr(38),t,.13,4.5,sb);bell(fr(45),t+.04,.08,4,sb);SX.roar(t+.4)},
 boom(t){taiko(t,.9,sb);cym(t,.07,1.2,sb);thud(t,.4,sb)},
 ping(t){bell(fr(86),t,.07,1.8,sb);bell(fr(90),t+.2,.07,2.2,sb)},
 endturn(t){bell(fr(62),t,.06,1.6,sb)},
 err(t){const o=O('square',140,t,.14);V(o,t,.004,.14,.12,.05,sb)},
 fanfare(t){[[62,0,.28],[67,.24,.28],[69,.48,.28],[74,.72,1.1]].forEach(([n,k,d])=>{brass(fr(n),t+k,d,.06,sb,.04);brass(fr(n+7),t+k,d,.04,sb,.04)});taiko(t,.5,sb);taiko(t+.72,.6,sb);bell(fr(86),t+.74,.04,2.5,sb)},
 win(t){[[62,0,.3],[66,.26,.3],[69,.52,.3],[74,.78,.5],[69,1.3,.3],[74,1.56,.3],[78,1.82,1.6]].forEach(([n,k,d])=>{brass(fr(n),t+k,d,.07,sb,.04);brass(fr(n-12),t+k,d,.05,sb,.04)});[0,.78,1.82].forEach(k=>taiko(t+k,.6,sb));cym(t+1.82,.07,1.8,sb);strings(fr(62),t+1.82,2.6,.03,sb,.2);bell(fr(86),t+1.85,.04,3,sb)},
 lose(t){[[62,0,.55],[58,.5,.55],[55,.98,1.7]].forEach(([n,k,d])=>{brass(fr(n),t+k,d,.06,sb,.18);brass(fr(n-12),t+k,d,.05,sb,.18)});bell(fr(38),t+.98,.1,4.5,sb);thud(t,.4,sb);strings(fr(43),t+.98,2.6,.03,sb,.3)},
 vict(t){SX.win(t);[2.4,3.1].forEach((k,i)=>{brass(fr(74+i*4),t+k,1.6,.07,sb,.05);taiko(t+k,.7,sb)});choir(fr(62),t+2.4,4.5,.03,sb);bell(fr(98),t+3.2,.04,4,sb)}};
function sfx(n){if(!ac||smuted)return;if(ac.state=='suspended')ac.resume();const f=SX[n];if(f){try{f(ac.currentTime+.02)}catch(e){}}}
// log di gioco -> effetti (funziona per tutti i giocatori, anche quelli che non hanno agito)
const LOGS=[[/Esplori/,'explore'],[/si sposta/,'step'],[/approda|sbarcato/,'sail'],[/mostro errante.*si aggira|si aggira/,'gong'],[/abbatte/,'fanfare'],[/conquistata/,'fanfare'],[/Nuova capitale/,'fanfare'],[/Costruisci/,'build'],[/Bottino: nuova carta|Acquisti|Trovi la carta/,'card'],[/Razzia riuscita/,'loot'],[/Rendita dei territori/,'coin'],[/regna sul Vulcano/,'ping']];
function logs(L){if(!L||!L.length)return;const key=x=>x.c+'|'+x.s;if(seen===null){seen=key(L[0]);return}
 let n=0;while(n<L.length&&key(L[n])!==seen)n++;if(n===0)return;if(n>=L.length)n=Math.min(3,L.length);seen=key(L[0]);
 const out=[];for(let i=Math.min(n,6)-1;i>=0;i--){for(const[re,s]of LOGS)if(re.test(L[i].s)){out.push(s);break}}
 [...new Set(out)].slice(0,2).forEach((s,i)=>setTimeout(()=>sfx(s),i*350))}
// ---- grafo audio
const gain=()=>{if(!ac)return;mb.gain.setTargetAtTime(muted?0:vol*.7,ac.currentTime,.15);sb.gain.setTargetAtTime(smuted?0:sv*1.6,ac.currentTime,.05)};
function init(){ac=new(window.AudioContext||window.webkitAudioContext)();const cp=ac.createDynamicsCompressor();cp.threshold.value=-14;cp.ratio.value=4;mg=ac.createGain();mg.connect(cp);cp.connect(ac.destination);mb=G(.35);mb.connect(mg);sb=G(.7);sb.connect(mg);
 const n=Math.floor(ac.sampleRate*2.8),b=ac.createBuffer(2,n,ac.sampleRate);for(let c=0;c<2;c++){const d=b.getChannelData(c);let lp=0;for(let i=0;i<n;i++){lp+=((Math.random()*2-1)-lp)*(.25+.6*(1-i/n));d[i]=lp*Math.pow(1-i/n,2.6)*1.6}}
 IR=b;rev=newRev();nz=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate);const d=nz.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
 dr=G(0);dr.connect(mb);[73.4,110].forEach(f=>{const o=ac.createOscillator();o.type='sawtooth';o.frequency.value=f;const fl=F('lowpass',260);o.connect(fl);fl.connect(dr);o.start()});
 bus=G(0);bus.connect(mb);gain();mode='none';setMode(want);setInterval(tick,60)}
function newRev(){const cv=ac.createConvolver();cv.buffer=IR;const w=G(.45),o=G(1);w.connect(cv);cv.connect(o);o.connect(mg);wet=w;return{w,o}}
function setMode(m){want=m;if(!ac)return;if(m===mode)return;const now=ac.currentTime,fast=m=='battle',ob=bus;
 ob.gain.cancelScheduledValues(now);ob.gain.setTargetAtTime(0,now,fast?.025:.5);
 if(fast||m=='none'){const o=rev;o.w.gain.cancelScheduledValues(now);o.w.gain.setValueAtTime(0,now);o.o.gain.cancelScheduledValues(now);o.o.gain.setTargetAtTime(0,now,fast?.03:.12);setTimeout(()=>{try{o.o.disconnect()}catch(e){}},900);rev=newRev()}setTimeout(()=>{try{ob.disconnect()}catch(e){}},3500);
 bus=G(0);bus.connect(mb);bus.gain.setTargetAtTime(m=='none'?0:1,now+(fast?0:.25),fast?.04:.7);dr.gain.cancelScheduledValues(now);dr.gain.setTargetAtTime({map:.05,menu:.06}[m]||0,now,fast||m=='none'?.04:.8);
 mode=m;st=0;nxt=now+(fast?.05:.3);mel=11;if(fast){inten=.55;sfx('boom')}}
const btn=()=>{$('mu').textContent=muted?'🔇':'🎵';const x=$('sx');if(x)x.textContent=smuted?'🔕':'🔔'};
document.addEventListener('visibilitychange',()=>{if(ac)document.hidden?ac.suspend():ac.resume()});
return{btn,sfx,logs,tick,
 vol(v){vol=+v;localStorage.vol=v;gain()},svol(v){sv=+v;localStorage.sv=v;gain();sfx('click')},
 mode:setMode,inten(v){inten=Math.max(0,Math.min(1,v))},
 ping(){sfx('ping')},
 start(){if(!ac)init();else if(ac.state=='suspended')ac.resume()},
 toggle(){muted=!muted;localStorage.mute=muted?'1':'0';if(!ac)init();else if(ac.state=='suspended')ac.resume();gain();btn()},
 stoggle(){smuted=!smuted;localStorage.smute=smuted?'1':'0';if(!ac)init();gain();btn();sfx('click')},
 _ac:()=>ac,_m:()=>mode}})();
