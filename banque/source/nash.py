"""Solve traditional full-information-within-each-hand baccara banque.
State dependent actions. Dealer is called Banker below. 1 always means draw."""
from ledger import *
from hunt import line
import json
if not __debug__:raise RuntimeError("assertions required")

def root(H,X,Y,Z):
    # P1 and P2 draw advantages with chance and all other policies integrated.
    D=[0]*6; T=[];v=[0,0]; berrors=[]
    for s,(a,b,u) in enumerate(H):
        y=Y[s];A=a[:];B=b[:]
        for (t,j),(d,e,m) in u.items():
            q=Z[s,t,j];cost=dot(left(X,m),y)
            if q*cost>min(cost,0):berrors.append(((s,t,j),cost))
            if q:
                inc(A,[q*r for r in d]);inc(B,[q*r for r in e])
        inc(D,mv(A,y));T.append(left(X,B))
        v[0]+=dot(left(X,A),y);v[1]+=dot(T[-1],y)
    return v,D[1:],[r[1:] for r in T],berrors

def check(H,C,X,Y,Z,den=N):
    assert len(X)==5 and len(Y)==12 and all(len(r)==5 for r in Y)
    assert set(Z)=={(s,t,j) for s in range(12) for t in range(12) if s+t<22 for j in range(44)}
    assert all(isinstance(p,(int,F)) and 0<=p<=1 for p in list(X)+sum(Y,[])+list(Z.values()))
    assert all(Z[k]==b for k,b in C.items())
    v,D,T,berrors=root(H,X,Y,Z)
    assert not berrors,berrors[:4]
    assert all(p*w==max(w,0) for p,w in zip(X,D)),list(map(float,D))
    for s,(y,t) in enumerate(zip(Y,T)):
        assert all(p*w==max(w,0) for p,w in zip(y,t)),(s,t)
    return [F(a,den) for a in v]
def save(path,X,Y,Z):
    z=[[[str(Z.get((s,t,j),0)) for j in range(44)] for t in range(12)] for s in range(12)]
    path.write_text(json.dumps(dict(x=list(map(str,X)),y=[list(map(str,row)) for row in Y],z=z),separators=(',',':'))+'\n')
def read(path):
    p=json.loads(path.read_text())
    return list(map(F,p['x'])),[list(map(F,row)) for row in p['y']],{(s,t,j):F(v) for s,a in enumerate(p['z']) for t,b in enumerate(a) if s+t<22 for j,v in enumerate(b)}
def profile(H,C,x,near,o,h,bkey):
    # Pivot in a natural branch. One mixed P1 coordinate and one
    # more Banker indifference than P2 mixes. Determine them by equalities.
    s,t,j=bkey
    assert t==11 and x[h]==0
    m=H[s][2][t,j][2]
    v=mv(m,[0]*5)
    X=x[:]
    X[h]=-F(dot(v,X),v[h+1])
    Y=[];Z=C.copy()
    for i,(a,b,u) in enumerate(H):
        y,z=near[i]
        r=[int(v==1) for v in y]
        trans=[k for k,p in enumerate(y) if 0<p<1]
        free=[key for key,q in z.items() if 0<q<1]
        assert len(trans)==len(free)<=1
        for key in u: Z[i,*key]=int(z.get(key,0)==1)
        Z[bkey]=0
        if trans:
            k=trans[0]
            key=free[0]
            m=left(X,u[key][2])
            r[k]=-F(dot(m,r),m[k+1])
            H2=left(X,b)
            for f,(_,e,_) in u.items():
                if Z[i,*f]:inc(H2,left(X,e))
            Z[i,*key]=-F(H2[k+1],left(X,u[key][1])[k+1])
        Y.append(r)
    _,D,_,_=root(H,X,Y,Z)
    Z[bkey]=-F(D[h],mv(H[s][2][t,j][0],Y[s])[h+1])
    return X,Y,Z
def solve(H,C):
    x=[1,0,0,1,1]
    lo=0.0;hi=1.0
    for _ in range(24):
        p=(lo+hi)*.5
        d,near=line(H,[1,p,0,1,1])
        if d[1]>0:lo=p
        else:hi=p
    L,R=[line(H,[1,u,0,1,1])[1] for u in [lo,hi]]
    flips=[(s,t,j) for s,(_,_,u) in enumerate(H) for t,j in u if abs(L[s][1].get((t,j),0)-R[s][1].get((t,j),0))>.5]
    o,=flips
    return profile(H,C,x,L,None,1,o)
def report(H,C,X,Y,Z):
    net=check(H,C,X,Y,Z)
    print('N',N,'ledger',chunks.signature)
    print('P1',X)
    for s,row in enumerate(Y):print('P2',s,' '.join(map(str,row)))
    print('Banker: draw, stand, mix',sum(x==1 for x in Z.values()),sum(x==0 for x in Z.values()),sum(0<x<1 for x in Z.values()))
    for (s,t,j),w in sorted(Z.items()):
        if 0<w<1:print('B',s,t,bank[j],str(w),float(w))
    for name,v in zip(['P1','P2','Banker'],net+[-sum(net)]):print(name,'net',str(v),float(v))
    print('Banker percent of total',-50*float(sum(net)))
    print('GAIN FROM DEVIATING: 0 0 0')
if __name__=='__main__':
    H,C=load()
    X,Y,Z=solve(H,C)
    report(H,C,X,Y,Z)
    path=BASE/'nash.json'
    if not path.exists():save(path,X,Y,Z)
    assert read(path)==(X,Y,Z)
