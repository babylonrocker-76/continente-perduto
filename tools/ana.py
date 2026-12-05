import json,sys,collections as C
N=['Aurelia','Karak-Thûl','Silvania','Orda di Gron']
def rep(f):
    r=json.load(open(f));n=len(r);print(f'== {f}: {n} partite')
    w=C.Counter(g['wn'] for g in r)
    print('Vittorie (atteso 25%):',{N[i]:f'{100*w[i]/n:.1f}%' for i in range(4)})
    print('Turni medi %.1f  mediana %d | fine:'%(sum(g['turns'] for g in r)/n,sorted(g['turns'] for g in r)[n//2]),dict(C.Counter(g['end'] for g in r)))
    seat=C.Counter(g['perm'].index(g['wn']) for g in r);print('Vittorie per posto di gioco:',{f'posto {i+1}':f'{100*seat[i]/n:.1f}%' for i in range(4)})
    print('Per fazione: pt finali | esagoni | edifici | eserciti | win-rate throne')
    for f_ in range(4):
        P=[p for g in r for p in g['P'] if p['nat']==f_];m=lambda k:sum(p[k] for p in P)/len(P)
        thr=sum(1 for g in r if g['wn']==f_ and g['end']=='trono')
        print(f'  {N[f_]:13} vp {m("vp"):5.1f} hex {m("hex"):5.1f} bld {m("bld"):4.1f} arm {m("arm"):3.2f} pen {m("pen"):.2f}  vittorie col trono: {thr}')
    for T in ('10','20'):
        S=[(g['perm'],g['snap'][T]) for g in r if T in g['snap']]
        if S:print(f'  punti medi al turno {T}:',{N[f_]:round(sum(s[g.index(f_)] if False else s[1][s[0].index(f_)] for s in S)/len(S),1) for f_ in range(4)})
    a=C.defaultdict(lambda:[0,0]);d=C.defaultdict(lambda:[0,0])
    for g in r:
        for e in g['pvp']:
            a[e['an']][0]+=1;a[e['an']][1]+=e['w'];d[e['dn']][0]+=1;d[e['dn']][1]+=1-e['w']
    print('Attacchi PvP: fatti / vinti% ; subiti / difesi%')
    for f_ in range(4):print(f'  {N[f_]:13} att {a[f_][0]/n:5.2f}/partita vinti {100*a[f_][1]/max(1,a[f_][0]):.0f}%  | subiti {d[f_][0]/n:5.2f}/partita difesi {100*d[f_][1]/max(1,d[f_][0]):.0f}%')
    m=C.defaultdict(lambda:[0,0])
    for g in r:
        for e in g['mon']:m[e['n']][0]+=1;m[e['n']][1]+=e['w']
    print('Mostri: scontri/partita, vinti%:',{N[f_]:(round(m[f_][0]/n,1),round(100*m[f_][1]/max(1,m[f_][0]))) for f_ in range(4)})
    # significativita'
    import math
    for f_ in range(4):
        p=w[f_]/n;se=math.sqrt(.25*.75/n);print(f'   {N[f_]}: z={(p-.25)/se:+.1f}',end=';')
    print()
rep(sys.argv[1])
