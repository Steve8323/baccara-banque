"""Exact security game versus a team that shares a random plan before play."""
from ledger import *
import json
from math import gcd
if not __debug__:raise RuntimeError('Enable assertions')
def fuse(a,b):
    return [x+y for x,y in zip(a,b)]
def setup(H):
    return [(fuse(a,b),{k:m for k,(_,_,m) in u.items()}) for a,b,u in H]
def keylist(G):return [(s,t,j) for s,(_,u) in enumerate(G) for t,j in u]

def best(G,z,den):
    # For fixed Banker, choose a pure plan. P2 can condition on the planned
    # P1 table, own two cards and signal, never the realized hidden hand.
    tot=[0]*32
    Y=[[] for x in V]
    r=0
    for s,(a,u) in enumerate(G):
        h=[v*den for v in a]
        for m in u.values():
            if z[r]:inc(h,[z[r]*v for v in m])
            r+=1
        for i,x in enumerate(V):
            row=left(x,h)
            Y[i].append(tuple(int(v>0) for v in row[1:]))
            tot[i]+=row[0]+sum(max(0,v) for v in row[1:])
    i=tot.index(max(tot))
    return tot[i],(V[i],Y[i])
def price(G,plan):
    x,Y=plan
    c=0;row=[]
    for (a,u),y in zip(G,Y,strict=True):
        c+=dot(left(x,a),y)
        for m in u.values():row.append(dot(left(x,m),y))
    return c,row

class Game:
    # Dictionary: each basic variable equals (r[0]+sum r[j]*inward[j])/D.
    # Nonbasic coordinates are distances from their current bounds.
    # Variable 0 = objective (unbounded), 1..n = Banker, n+1... = slacks.
    def __init__(self,G,plan):
        c,r=price(G,plan)
        self.n=len(r); self.plans=[plan];self.G=G
        self.D=1;self.pivots=0
        self.L=[(j+1, int(v<0)) for j,v in enumerate(r)]+[(len(r)+1,0)]
        self.B={0:[c+sum(min(0,v) for v in r)]+[abs(v) for v in r]+[1]}
    def z(self):
        ans=[0]*self.n
        for j,u in self.L:
            if j<=self.n:ans[j-1]=u*self.D
        for j,row in self.B.items():
            if 0<j<=self.n:ans[j-1]=row[0]
        return ans
    def cut(self,plan):
        self.plans.append(plan)
        c,r=price(self.G,plan)
        v=self.B[0].copy();v[0]-=c*self.D
        for j,(t,u) in enumerate(self.L,1):
            if t<=self.n:
                w=r[t-1]*self.D
                if u:v[0]-=w
                v[j]+=w if u else -w
        for t,a in self.B.items():
            if 0<t<=self.n:
                w=r[t-1]
                v=[p-w*q for p,q in zip(v,a)]
        assert v[0]<0
        self.B[self.n+len(self.plans)]=v
    def step(self):
        D=self.D;B=self.B
        bad=[i for i,row in B.items() if i and (row[0]<0 or i<=self.n and row[0]>D)]
        if not bad:return False
        i=min(bad)
        a=B.pop(i)
        hi=int(a[0]>0)
        if hi:
            a=[-x for x in a];a[0]+=D
        o=B[0]
        assert all(x>=0 for x in o[1:])
        k=0
        for j,(t,u) in enumerate(self.L,1):
            if a[j]<=0:continue
            if not k or o[j]*a[k]<o[k]*a[j] or o[j]*a[k]==o[k]*a[j] and t<self.L[k-1][0]:k=j
        assert k
        t,u=self.L[k-1]
        self.L[k-1]=(i,hi)
        f=a[k]
        for p,v in B.items():
            b=v[k]
            row=[(x*f-b*y)//D for x,y in zip(v,a)]
            row[k]=b
            B[p]=row
        a[k]=-D
        if u:a[0]+=f
        B[t]=a if u else [-x for x in a]
        self.D=f
        self.pivots+=1
        return True
    def weights(self):
        w=[0]*len(self.plans)
        for l,(j,u) in enumerate(self.L,1):
            if j>self.n:w[j-self.n-1]=self.B[0][l]
        assert sum(w)==self.D and min(w)>=0
        return w
def solve(G,seed,cap=55,limit=1500,verbose=True):
    p=Game(G,seed)
    while True:
        while p.step():
            if p.pivots>limit:raise RuntimeError('pilot pivot cap')
        z=p.z()
        top,plan=best(G,z,p.D)
        gap=top-p.B[0][0]
        if verbose:print(len(p.plans),p.pivots,p.D.bit_length(),sum(v>0 for v in p.weights()),p.B[0][0]/(p.D*N),gap/(p.D*N),flush=True)
        if gap==0:return p
        assert gap>0
        if len(p.plans)>=cap:raise RuntimeError('pilot support cap')
        p.cut(plan)

def start(G):
    from nash import read
    x,y,Z=read(BASE/'nash.json')
    zi=[Z[k] for k in keylist(G)]
    return best(G,zi,1)[1]
if __name__=='__main__':
    H,C=load()
    G=setup(H)
    p=solve(G,start(G))
