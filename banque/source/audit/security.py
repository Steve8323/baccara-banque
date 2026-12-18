"""Independent team security using the ordered physical enumerator, equal stakes."""
from fractions import Fraction as F
from itertools import product
from hashlib import sha256
from pathlib import Path
from math import perm
from subprocess import run, Popen, PIPE
from tempfile import TemporaryDirectory

# Local audit parser only. No production optimization, forms or index builders.
from nash import HERE, DIGEST, NB, parse, numeric, location

N=perm(312,9)


def determinant(matrix):
    """Exact elimination. Fraction arithmetic is cheap for seven unknowns."""
    n=len(matrix)
    if any(len(r)!=n for r in matrix):
        raise ValueError("not square")
    m=[list(map(F,r)) for r in matrix]
    d=F(1)
    for j in range(n):
        if not m[j][j]:
            i=next((i for i in range(j+1,n) if m[i][j]),None)
            if i is None:return 0
            d=-d
            m[i],m[j]=m[j],m[i]
        d*=m[j][j]
        for i in range(j+1,n):
            factor=m[i][j]/m[j][j]
            m[i]=[x-factor*y for x,y in zip(m[i],m[j])]
    if d.denominator!=1:
        raise ArithmeticError
    return d.numerator


class Security:
    def __init__(self,file):
        self.file=file
        self.probs=parse(file)
        (self.X,self.x),(self.Y,self.y),(self.Z,self.z)=map(numeric,self.probs)
        # Eleven first-player events. Forced, five stands, five draws.
        # Each stores second-player forced action plus 60 pairs of alternatives.
        self.team=[[0]*121 for _ in range(11)]
        self.bank=[[0,0] for _ in range(NB)]
        self.cross={r:[0]*60 for r,w in enumerate(self.z) if 0<w<self.Z}

    def push(self,s,t,b,i,k,e,d):
        r=(12*s+t)*44+b
        j=5*s+k-1
        xevent=(i+5*(s<10)) if i else 0
        yevent=(1+2*j+(t<10)) if k else 0
        self.team[xevent][yevent]+=self.Z*e+self.z[r]*d
        wx=self.X if not i else self.x[i-1] if s<10 else self.X-self.x[i-1]
        wy=self.Y if not k else self.y[j] if t<10 else self.Y-self.y[j]
        self.bank[r][0]+=wx*wy*e
        self.bank[r][1]+=wx*wy*(e+d)
        # Change in the team draw-minus-stand payoff when y[j] moves 0 to 1.
        if r in self.cross and k:
            self.cross[r][j]+=wx*d*(1 if t<10 else -1)

    def upper(self):
        plans=[]
        for x in product((0,1),repeat=5):
            selected=[self.team[0]]+[self.team[1+i+5*b] for i,b in enumerate(x)]
            v=[sum(group) for group in zip(*selected)]
            gains=[v[j+2]-v[j+1] for j in range(0,120,2)]
            val=v[0]+sum(v[1::2])+sum(max(g,0) for g in gains)
            plans.append((val,x,gains))
        return sorted(plans,reverse=True)

    def verdict(self,require_exact):
        print("profile",self.file.name,sha256(self.file.read_bytes()).hexdigest())
        lower=F(sum(min(p) for p in self.bank),N*self.X*self.Y)
        realized=F(sum((self.Z-z)*a+z*b for (a,b),z in zip(self.bank,self.z)),
                   N*self.X*self.Y*self.Z)
        plans=self.upper()
        val,x,g=plans[0]
        upper=F(val,N*self.Z)
        gap=F(val-plans[1][0],N*self.Z)
        print("total team per one unit on each hand")
        for title,score in (("lower",lower),("given",realized),("upper",upper),
                            ("banker security",-upper)):
            print(title,score,float(score))
        print("best x",x,"strict margin",gap,float(gap))
        if not lower<=realized<=upper:
            raise ArithmeticError("bounds crossed")
        if not require_exact:return
        if lower!=upper or gap<=0 or list(x)!=self.probs[0]:
            raise ArithmeticError("security or strict x failed")
        I=[j for j,v in enumerate(g) if not v]
        R=[r for r,(a,b) in enumerate(self.bank) if a==b]
        print("tied y",[location(1,j) for j in I])
        print("tied z",[location(2,r) for r in R])
        if I!=[j for j,y in enumerate(self.y) if 0<y<self.Y] or R!=list(self.cross):
            raise ArithmeticError("ties and mixed supports differ")
        if len(I)!=7 or len(R)!=7 or self.X!=1:
            raise ArithmeticError("unexpected active set")
        matrix=[[self.cross[r][j] for j in I] for r in R]
        d=determinant(matrix)
        if not d:raise ArithmeticError("singular")
        print("rank 7, raw determinant",d)
        print("strict x, unique behavioral y and z, equal security bounds")


def compare(exe):
    settings=[Security(HERE.parent/file) for file in ("safe.json","nash.json")]
    h=sha256()
    count=0
    with Popen([str(exe)],stdout=PIPE) as job:
        for line in job.stdout:
            count+=1
            h.update(line)
            s,t,b,i,k,a,c,d,f=map(int,line.split())
            for obj in settings:obj.push(s,t,b,i,k,a+c,d+f)
    if job.returncode or h.hexdigest()!=DIGEST or count!=197472:
        raise RuntimeError("failed physical audit")
    settings[0].verdict(True)
    settings[1].verdict(False)
    print("PASS correlated team security and ordinary Banker evaluation")


if __name__=="__main__":
    with TemporaryDirectory(dir=HERE) as tmp:
        exe=Path(tmp)/"ordered"
        run(["cc","-O1","-std=c11",str(HERE/"ordered.c"),"-o",str(exe)], check=True)
        compare(exe)
