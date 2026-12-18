"""Support, rank, and cross-play checks. No use of the search dictionary."""
from nash import read,root,check
from ledger import *
from math import prod
if not __debug__:raise RuntimeError("assertions required")
def det(M):
    if not M:return 1
    return sum((-1)**k*h*det([r[:k]+r[k+1:] for r in M[1:]]) for k,h in enumerate(M[0]) if h)
def test(H,C):
    X,Y,Z=read(BASE/'safe.json')
    x,y,z=read(BASE/'nash.json')
    check(H,C,x,y,z)
    assert tuple(X) in V and all(Z[k]==v for k,v in C.items())
    costs={}
    payoff=0
    attacks=[0]*32
    Ymix=[];Zmix=[]
    for s,(a,b,u) in enumerate(H):
        base=[p+q for p,q in zip(a,b)]
        for (t,j),(d,e,m) in u.items():
            w=Z[s,t,j]
            cost=dot(left(X,m),Y[s])
            assert w*cost==min(0,cost)
            if not cost:
                assert 0<w<1
                Zmix.append((s,t,j))
            if w:inc(base,[w*h for h in m])
        g=left(X,base)
        payoff+=dot(g,Y[s])
        for k,v in enumerate(g[1:]):
            assert v*Y[s][k]==max(0,v)
            if not v:
                assert 0<Y[s][k]<1
                Ymix.append((s,k))
        for i,pure in enumerate(V):
            row=left(pure,base)
            attacks[i]+=row[0]+sum(max(0,a) for a in row[1:])
    gap=sorted([payoff-h for h in attacks])
    assert gap[0]==0 and gap[1]>0
    assert len(Zmix)==len(Ymix)==7
    M=[[left(X,H[s][2][t,j][2])[k+1] if s==r else 0 for r,k in Ymix] for s,t,j in Zmix]
    A=det(M)
    assert A
    print('P1 forced',tuple(map(int,X)),'best remaining plan loses',float(gap[1]/N*5000),'bp of combined stake')
    print('P2 mixed decisions',[(s,five[k]) for s,k in Ymix])
    print('Banker mixed decisions',[(s,t,bank[j]) for s,t,j in Zmix])
    print('rank 7 determinant',str(A))
    print('security fraction of combined stake',-payoff/(2*N))
    for name,xx,yy,zz in [('Nash',x,y,z),('security',X,Y,Z)]:
        a,d,t,errs=root(H,xx,yy,zz)
        print(name,'individual net',*[float(v/N) for v in a],'individual gains',float((sum(max(0,v) for v in d)-sum(r*v for r,v in zip(xx,d)))/N),float(sum(max(0,v)-r*v for row,pr in zip(t,yy) for v,r in zip(row,pr))/N),'banker deviations',len(errs))
    print('PASS: unique security decisions as marginal probabilities')
if __name__=='__main__':test(*load())
