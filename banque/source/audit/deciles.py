"""Reprice every stake certificate from ordered.c, independently of solver."""
from fractions import Fraction as F
from itertools import product
from math import perm,lcm
from hashlib import sha256
from pathlib import Path
from subprocess import Popen,PIPE,run
from tempfile import TemporaryDirectory
from security import determinant
import json
HERE=Path(__file__).resolve().parent
N=perm(312,9); NB=6292
X=list(product((0,1),repeat=5))
hands=['05','14','23','69','78']
if not __debug__:raise RuntimeError("assertions required")
def flatten(p):
    """For each x, return mass and all joint masses of x and a P2 draw."""
    q=F(p[0]);x=tuple(p[1])
    assert x in X and 0<q<=1 and len(p[2])==12
    m=[]
    for row in p[2]:
        assert len(row)==5
        m.extend(q*F(a) for a in row)
    assert all(0<=u<=q for u in m)
    return x,[q]+m

class Test:
    def __init__(self,cert):
        self.a=cert['stake'];self.b=10-self.a
        self.target=-10*N*F(cert['value'])
        bits=int(cert['draw'],16)
        assert 0<=bits<1<<NB
        z=[F(bits>>i&1) for i in range(NB)]
        for s,t,j,w in cert['mix']:
            r=44*(12*s+t)+j
            assert not z[r] and 0<F(w)<1
            z[r]=F(w)
        self.Z=lcm(*(p.denominator for p in z))
        self.z=[int(p*self.Z) for p in z]
        self.cross={i:{} for i,w in enumerate(z) if 0<w<1}
        self.team=[[0]*121 for _ in range(11)]
        self.bank=[[0,0] for i in range(NB)]
        plans=dict(map(flatten,cert['plans']))
        assert sum(t[0] for t in plans.values())==1
        self.p=plans
        self.D=lcm(*(t.denominator for row in plans.values() for t in row))
        self.accept=[[] for _ in range(11)]
        for x,row in plans.items():
            M=[int(t*self.D) for t in row]
            self.accept[0].append(M)
            for i,m in enumerate(x,1):self.accept[i+5*m].append(M)
    def push(self,s,t,j,i,k,e1,e2,d1,d2):
        r=44*(12*s+t)+j
        e=self.a*e1+self.b*e2;d=self.a*d1+self.b*d2
        l=i+5 if i and s<10 else i
        g=5*s+k if k else 0
        u=g+60 if k and t<10 else g
        self.team[l][u]+=e*self.Z+d*self.z[r]
        amount=0
        for m in self.accept[l]:
            amount+=(m[0]-m[g] if k and t==10 else m[g])
        self.bank[r][0]+=amount*e
        self.bank[r][1]+=amount*d
        if r in self.cross:
            row=self.cross[r]
            row[l,u]=row.get((l,u),0)+d
    def check(self):
        # Lower bound from the displayed team vs all Banker plans.
        lower=sum(e+min(d,0) for e,d in self.bank)
        assert lower==self.target*self.D
        assert all(d*z==min(d,0)*self.Z for (e,d),z in zip(self.bank,self.z))
        assert [i for i,(e,d) in enumerate(self.bank) if d==0]==list(self.cross)
        best={};responses={}
        for x in X:
            L=[0]+[i+5*g for i,g in enumerate(x,1)]
            pay=[sum(self.team[l][u] for l in L) for u in range(121)]
            best[x]=pay[0]+sum(max(pay[k],pay[k+60]) for k in range(1,61))
            responses[x]=[pay[k+60]-pay[k] for k in range(1,61)]
        assert max(best.values())==self.Z*self.target
        active=sorted(x for x in X if best[x]==max(best.values()))
        assert active==sorted(self.p)
        # Unknowns are the active plan weights and each tied joint draw.
        # After a P1 natural the nominal P1 action table has no effect.
        col={}
        for x in active:
            for k,d in enumerate(responses[x],1):
                if d==0:col.setdefault((x if k<=55 else None,k),len(active)+len(col))
                else:assert self.p[x][k]==self.p[x][0]*(d>0)
        for x,k in col:
            q=(sum(self.p[t][k] for t in active) if x is None
               else self.p[x][k]/self.p[x][0])
            assert 0<q<1
        mat=[[1]*len(active)+[0]*len(col)]
        for cross in self.cross.values():
            row=[0]*len(mat[0])
            for a,x in enumerate(active):
                L=[0]+[i+5*g for i,g in enumerate(x,1)]
                for (l,u),d in cross.items():
                    if l not in L:continue
                    if u==0:row[a]+=d;continue
                    k=(u-1)%60+1
                    cost=responses[x][k-1]
                    if cost:
                        if (cost>0)==(u>60):row[a]+=d
                    else:
                        if u<=60:row[a]+=d
                        if k<=55 or a==0:row[col[x if k<=55 else None,k]]+=d if u>60 else -d
            mat.append(row)
        assert len(mat)==len(mat[0]) and determinant(mat)
        cert='independent'
        if len(active)>1:
            varied=set(''.join(hands[k] for k in range(5) if len({x[k] for x in active})>1))
            cert=None
            for k in range(1,56):
                s,h=divmod(k-1,5)
                if set(hands[h]+(str(s) if s<10 else ''))&varied:continue
                vals=[self.p[x][k]/self.p[x][0] for x in active]
                if len(set(vals))>1:
                    cert=('shared plan necessary',s,hands[h],[float(v) for v in vals])
                    break
            assert cert
        print('P1 %',self.a*10,'Banker %',float(-10*self.target/N),'plans',len(active),'rank',len(mat),cert)
def verify():
    tables=[Test(p) for p in json.loads((HERE.parent/'deciles.json').read_text())]
    assert [a.a for a in tables]==list(range(1,10))
    h=sha256()
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'ordered'
        run(['cc','-std=c11','-O1',str(HERE/'ordered.c'),'-o',str(exe)],check=True)
        with Popen([str(exe)],stdout=PIPE) as p:
            for line in p.stdout:
                h.update(line)
                args=tuple(map(int,line.split()))
                for t in tables:t.push(*args)
            assert p.wait()==0
    assert h.hexdigest()=='135d1ed2b0bbfa72d4a82ce6e3a9b87bb7bd6cb8aba9f6cf38343e3da9dbe679'
    for t in tables:t.check()
    print('PASS 9 exact finite-shoe security games')
if __name__=='__main__':verify()
