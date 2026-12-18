from subprocess import Popen,PIPE
from itertools import groupby,product,combinations
from math import perm
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import sys
BASE=Path(__file__).resolve().parent
five=['05','14','23','69','78']
bank=[str(i)+str(j) for i in range(10) for j in range(i,10) if (i+j)%10<8]
N=perm(312,9)
V=list(product([0,1],repeat=5))
def mv(m,y):
    return [r+sum(a*b for a,b in zip(y,m[i+1:i+6]) if a and b) for i,r in zip(range(0,36,6),m[::6])]
def left(x,m):
    return [m[k]+sum(x[j]*m[6+6*j+k] for j in range(5) if x[j] and m[6+6*j+k]) for k in range(6)]
def dot(r,x):
    return r[0]+sum(a*b for a,b in zip(r[1:],x) if a and b)
def forms(lines):
    R=[[0]*36 for h in range(4)]
    for s,t,j,i,k,a,b,c,d in lines:
        for row,e in zip(R,(a,b,c,d)):
            h=i*6+k
            if i and s==10:
                if k and t==10:
                    row[0]+=e;row[k]-=e;row[6*i]-=e;row[h]+=e
                else:row[k]+=e;row[h]-=e
            elif k and t==10:
                row[6*i]+=e;row[h]-=e
            else:row[h]+=e
    return R
def chunks(exe='counts',decks=6):
    H=sha256()
    with Popen([str(BASE/exe),str(decks)],stdout=PIPE) as p:
        def rows():
            for line in p.stdout:
                H.update(line)
                yield tuple(map(int,line.split()))
        for key,lines in groupby(rows(),lambda r:r[:3]):
            yield key,forms(lines)
        assert not p.wait()
    chunks.signature=H.hexdigest()
def inc(a,b):
    for i,v in enumerate(b):a[i]+=v
def fixed(m):
    lo=m[0]+sum(min(0,v) for v in m[1:])
    if lo>0:return 0
    hi=m[0]+sum(max(0,v) for v in m[1:])
    if hi<0:return 1
    pos=neg=True
    for x in V:
        row=left(x,m)
        if row[0]+sum(min(0,v) for v in row[1:])<=0:pos=False
        if row[0]+sum(max(0,v) for v in row[1:])>=0:neg=False
        if not (pos or neg):return None
    return 0 if pos else 1
def load(a=1,b=1,decks=6):
    H=[([0]*36,[0]*36,{}) for _ in range(12)]
    chart={}
    for (s,t,j),(p,q,d,e) in chunks(decks=decks):
        A,B,U=H[s]
        inc(A,p);inc(B,q)
        m=[a*x+b*y for x,y in zip(d,e)]
        z=fixed(m)
        if z is None:U[t,j]=d,e,m
        else:
            if z:inc(A,d);inc(B,e)
            chart[s,t,j]=z
    assert len(chart)+sum(len(u) for _,_,u in H)==6292
    return H,chart
if __name__=='__main__':
    H,C=load()
    print(chunks.signature,len(C),[len(u) for _,_,u in H])
    for s,(A,B,U) in enumerate(H):
        x=[1,.46,0,1,1]
        y=x
        c=left(x,B)
        for (t,j),(d,e,m) in U.items():
            if dot(left(x,m),y)<0:inc(c,left(x,e))
        print(s, 'p2', [round(z/N*1e6,3) for z in c[1:]])
