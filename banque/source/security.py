from team import *
from nash import save, read
def digest(H,C,p,write=False):
    G=setup(H)
    w=p.weights();D=p.D
    mix=[(F(v,D),plan) for v,plan in zip(w,p.plans) if v]
    Z=dict(C);Z.update({k:F(q,D) for k,q in zip(keylist(G),p.z())})
    val=F(p.B[0][0],D*N)
    const=0;l=[0]*len(keylist(G))
    for f,plan in mix:
        u,v=price(G,plan)
        const+=f*u
        inc(l,[f*h for h in v])
    assert (const+sum(min(0,a) for a in l))/N==val
    assert F(best(G,p.z(),D)[0],D*N)==val
    print('value to team',str(val),float(val))
    print('Banker guarantee percent combined',-float(val)*50)
    for q,(x,y) in mix:
        print('plan',round(float(q),9),''.join(map(str,x)),','.join(''.join(map(str,o)) for o in y))
    print('Banker mixed')
    for (s,t,j),q in sorted(Z.items()):
        if 0<q<1:print(s,t,bank[j],float(q))
    print('Banker indifference count',l.count(0))
    T=read(BASE/'nash.json')[2]
    old=F(best(G,[T[k] for k in keylist(G)],1)[0],N)
    print('ordinary Banker guarantee',-float(old)*50)
    print('margin saved bp',5000*float(old-val))
    if write:
        assert len({x for f,(x,y) in mix})==1
        x=mix[0][1][0]
        Y=[[sum(q*plan[1][s][k] for q,plan in mix) for k in range(5)] for s in range(12)]
        if not (BASE/'safe.json').exists():save(BASE/'safe.json',x,Y,Z)
        assert read(BASE/'safe.json')==(list(x),Y,Z)
        print("fixed P1",x)
        for i,y in enumerate(Y):print('P2',i,' '.join(str(p) for p in y))
if __name__=='__main__':
    H,C=load();G=setup(H)
    p=solve(G,start(G),limit=1500,verbose=False)
    print('plans tested, pivots',len(p.plans),p.pivots)
    digest(H,C,p,True)
