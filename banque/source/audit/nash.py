"""Exact unilateral reply audit from ordered.c. No equilibrium solver imports."""
from fractions import Fraction
from hashlib import sha256
from json import loads
from math import lcm, perm
from pathlib import Path
from subprocess import Popen, PIPE, run
from sys import argv
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
DIGEST = "135d1ed2b0bbfa72d4a82ce6e3a9b87bb7bd6cb8aba9f6cf38343e3da9dbe679"
NB = 143*44  # s=t=11 is padding, never a Banker decision


def flatten(data, shape):
    if not shape:
        if not isinstance(data, (int, str)):
            raise ValueError("expected exact draw probability")
        r=Fraction(data)
        if not 0<=r<=1:
            raise ValueError("invalid probability")
        return [r]
    if not isinstance(data,list) or len(data)!=shape[0]:
        raise ValueError("wrong strategy dimensions")
    return [p for x in data for p in flatten(x,shape[1:])]


def parse(file):
    obj=loads(file.read_text())
    probs=[flatten(obj[k],shape) for k,shape in zip("xyz",[(5,),(12,5),(12,12,44)])]
    if any(probs[2][NB:]):
        raise ValueError("both-natural filler must be zero")
    del probs[2][NB:]
    return probs


def numeric(p):
    d=lcm(*(v.denominator for v in p))
    return d,[v.numerator*(d//v.denominator) for v in p]


def audit(exe,probs):
    (X,x),(Y,y),(Z,z)=map(numeric,probs)
    denom=perm(312,9)*X*Y*Z
    pays=[0,0,0]
    # Sums against each player's two possible pure choices at each decision.
    # All actions are indexed [stand, draw]. Fixed actions have no choices.
    choices=[[[0,0] for _ in p] for p in probs]
    fixed=[0,0,0]
    signature=sha256()
    count=0
    with Popen([str(exe)], stdout=PIPE) as job:
        for row in job.stdout:
            signature.update(row)
            count+=1
            s,t,b,i,k,e1,e2,d1,d2=map(int,row.split())
            j=5*s+k-1
            r=44*(12*s+t)+b
            wx=X if not i else X-x[i-1] if s==10 else x[i-1]
            wy=Y if not k else Y-y[j] if t==10 else y[j]
            u=(Z*e1+z[r]*d1)*wy
            v=(Z*e2+z[r]*d2)*wx
            pays[0]+=u*wx
            pays[1]+=v*wy
            joint=wx*wy
            stand=-(e1+e2)*joint
            draw=stand-(d1+d2)*joint
            pays[2]+=stand*(Z-z[r])+draw*z[r]
            if i:
                choices[0][i-1][s!=10]+=u*X
            else:
                fixed[0]+=u*X
            if k:
                choices[1][j][t!=10]+=v*Y
            else:
                fixed[1]+=v*Y
            choices[2][r][0]+=stand*Z
            choices[2][r][1]+=draw*Z
    if job.returncode or count!=197472 or signature.hexdigest()!=DIGEST:
        raise RuntimeError("invalid ordered ledger")
    if sum(pays):
        raise ArithmeticError("zero-sum identity failed")
    results=[]
    for h,(weight,params) in enumerate([(X,x),(Y,y),(Z,z)]):
        win=fixed[h]
        mixed=0
        largest=(0,0,0)
        ties=0
        for loc,((a,b),p) in enumerate(zip(choices[h],params)):
            win+=max(a,b)
            mixed+=a*(weight-p)+b*p
            largest=max(largest,(abs(a-b),loc,int(a>b)))
            ties+=(a==b)
        if (pays[h]-fixed[h])*weight!=mixed or win<pays[h]:
            raise ArithmeticError("independent response sum mismatch")
        results.append((Fraction(pays[h],denom), Fraction(win,denom), ties, largest))
    return results,denom


def location(h,j):
    if h==0:return (j,)
    if h==1:return divmod(j,5)
    a,b=divmod(j,44)
    return (*divmod(a,12),b)


def main():
    args=[a for a in argv[1:] if a!="--mutations"]
    file=Path(args[0]) if args else HERE.parent / "nash.json"
    probs=parse(file)
    print("policy",sha256(file.read_bytes()).hexdigest(),flush=True)
    with TemporaryDirectory(dir=HERE) as tmp:
        exe=Path(tmp)/"ordered"
        run(["cc","-O1","-std=c11",str(HERE/"ordered.c"),"-o",str(exe)], check=True)
        rows,denom=audit(exe,probs)
        for label,p,(pay,win,ties,_) in zip(("P1","P2","Banker"),probs,rows):
            print(label,"choices",len(p),"ties",ties,"interior",sum(0<v<1 for v in p))
            print("  payoff",pay,"decimal",float(pay),"best",win,"gain",win-pay,flush=True)
        if any(win>pay for pay,win,_,_ in rows):
            raise ValueError("profitable deviation")
        if "--mutations" in argv:
            # Independently replace one strict decision in each seat and rerun.
            for h,(_,_,_,(difference,j,target)) in enumerate(rows):
                other=[p[:] for p in probs]
                other[h][j]=Fraction(target)
                modified,_=audit(exe,other)
                pay,win,_,_=modified[h]
                if win-pay<=0 or win-pay!=Fraction(difference,denom):
                    raise ValueError("negative control failed")
                print("rejected", "xyz"[h],location(h,j),"draw",target,
                      "gain",win-pay,"decimal",float(win-pay), flush=True)
        print("PASS exact individual best responses")

if __name__=="__main__":
    main()
