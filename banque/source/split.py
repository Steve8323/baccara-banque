"""Solve a rational stake split in the physical six-deck security game."""
from team import *
from nash import read

def scaled(H,a,b):
    return [([a*x+b*y for x,y in zip(p,q)],{k:m for k,(d,e,m) in u.items()}) for p,q,u in H]
def certify(G,C,p,a,b):
    w=p.weights();D=p.D
    nz=[(v,x,y) for v,(x,y) in zip(w,p.plans) if v]
    assert min(v for v,x,y in nz)>0 and sum(v for v,x,y in nz)==D
    table=[];base=0
    for v,x,y in nz:
        assert x in V and len(y)==12 and all(r in V for r in y)
        c,d=price(G,(x,y))
        base+=v*c
        if not table:table=[0]*len(d)
        inc(table,[v*t for t in d])
    z=p.z()
    assert len(table)==len(z)==6292-len(C) and all(0<=q<=D for q in z)
    guaranteed=base+sum(min(0,d) for d in table)
    upper,_=best(G,z,D)
    assert guaranteed==upper==p.B[0][0]
    val=-F(upper,D*N*(a+b))
    Z=C.copy();Z.update({key:F(q,D) for key,q in zip(keylist(G),z)})
    # Group by P1 table. Only the conditional marginals for P2 are needed.
    plans=[]
    for x in sorted({xx for _,xx,_ in nz}):
        mass=sum(v for v,xx,y in nz if xx==x)
        Y=[[F(sum(v*y[s][k] for v,xx,y in nz if x==xx),mass) for k in range(5)] for s in range(12)]
        plans.append((F(mass,D),x,Y))
    return val,Z,plans
def compact(G,seed,cap=260,limit=1800,trace=False):
    # Discard old strictly slack constraints. Final certificate reprices
    # all team plans including any discarded ones, whether revisited or not.
    p=Game(G,seed)
    while True:
        while p.step():
            if p.pivots>limit:raise RuntimeError("pivot cap")
        z=p.z()
        top,plan=best(G,z,p.D)
        gap=top-p.B[0][0]
        if trace and len(p.plans)%20==0:print('step',len(p.plans),len(p.B),p.pivots,p.D.bit_length(),gap/p.D/N,flush=True)
        if gap==0:return p
        assert gap>0
        if len(p.plans)>=cap:raise RuntimeError("support cap")
        if len(p.B)>18:
            for j in list(p.B):
                if p.n<j<=p.n+len(p.plans)-5 and p.B[j][0]>0:del p.B[j]
        p.cut(plan)
def requirements(G,Z,plans):
    # Against optimum Banker, characterize the first-seat tables supporting
    # any optimal team strategy. The second player must best respond for each.
    ties={x:[] for x in V};values={x:0 for x in V}
    ideal={x:[] for x in V}
    for s,(a,u) in enumerate(G):
        h=a.copy()
        for (t,j),m in u.items():
            q=Z[s,t,j]
            if q:inc(h,[q*v for v in m])
        for x in V:
            r=left(x,h)
            values[x]+=r[0]+sum(max(v,0) for v in r[1:])
            ideal[x].append(tuple(int(v>0) for v in r[1:]))
            ties[x].extend((s,k) for k,v in enumerate(r[1:]) if not v)
    top=max(values.values())
    active=[x for x in V if values[x]==top]
    mixed=[(s,t,j) for (s,t,j),q in Z.items() if 0<q<1]
    # Unknowns are plan masses and cross-probabilities mass*x conditional draw.
    # Matrix of Banker indifference constraints, plus normalization.
    M=[[1]*len(active)+[0]*sum(len(ties[x]) for x in active)]
    for s,t,j in mixed:
        m=G[s][1][t,j]
        M.append([dot(left(x,m),ideal[x][s]) for x in active]+
                 [left(x,m)[k+1] if r==s else 0 for x in active for r,k in ties[x]])
    # A P1 natural means P1 never uses the preselected table. Thus the
    # tie for a given P2 hand here uses a single unconditional mass.
    cross=[(x,s,k) for x in active for s,k in ties[x]]
    used={}
    omit=set()
    for j,(x,s,k) in enumerate(cross,len(active)):
        if s==11:
            if k in used:
                assert all(row[j]==row[used[k]] for row in M)
                omit.add(j)
            else:used[k]=j
    M=[[x for j,x in enumerate(row) if j not in omit] for row in M]
    rank=0
    for c in range(len(M[0])):
        i=next((i for i in range(rank,len(M)) if M[i][c]),None)
        if i is None:continue
        M[i],M[rank]=M[rank],M[i]
        for r in range(rank+1,len(M)):
            if M[r][c]:
                g=gcd(M[r][c],M[rank][c])
                a,b=M[rank][c]//g,M[r][c]//g
                M[r]=[a*v-b*w for v,w in zip(M[r],M[rank])]
        rank+=1
    unique=rank==len(M[0])
    coupled=unique and any(Y[:11]!=plans[0][2][:11] for _,x,Y in plans)
    # A disjoint-value conditional difference rules out even label-dependent
    # independent policies, by the deal-slot coupling in PROOF.md.
    if coupled:
        varies=set(''.join(five[h] for h in range(5) if len({x[h] for _,x,_ in plans})>1))
        witness=[(s,five[k]) for s in range(11) for k in range(5) if
                 not (set(five[k]+(str(s) if s<10 else '')) & varies)
                 and len({Y[s][k] for q,x,Y in plans})>1]
        assert witness
        print('  disjoint witness',witness[0])
        print('  policies',[(float(w),x) for w,x,y in plans],flush=True)
        for s in range(11):
            for k in range(5):
                vals=[float(Y[s][k]) for _,x,Y in plans]
                if len(set(vals))>1: print('  conditional',s,five[k],vals)
    return len(active),len(mixed),rank,len(M[0]),unique,coupled
def get(a,b):
    assert type(a)==type(b)==int and a>0 and b>0
    H,C=load(a,b);G=scaled(H,a,b)
    p=compact(G,start(G))
    val,Z,plans=certify(G,C,p,a,b)
    req=requirements(G,Z,plans)
    print(f"{a}/{a+b}", "cuts",len(p.plans),"pivots",p.pivots,"plans",len(plans),
          "security %",f'{100*float(val):.11f}',"active/mixed/rank/columns/full rank/conditional difference",*req,flush=True)
    return val,Z,plans
if __name__=='__main__':
    if len(sys.argv)==1:
        certs=[]
        for k in range(1,10):
            v,z,p=get(k,10-k)
            bits=sum(1<<(44*(12*s+t)+j) for (s,t,j),r in z.items() if r==1)
            mix=[(s,t,j,str(v)) for (s,t,j),v in sorted(z.items()) if 0<v<1]
            certs.append(dict(stake=k,value=str(v),draw=hex(bits),mix=mix,plans=p))
        raw=json.dumps(certs,default=str,separators=(',',':'))+'\n'
        out=BASE/'deciles.json'
        if not out.exists():out.write_text(raw)
        assert out.read_text()==raw
    else:
        a,b=map(int,sys.argv[1:])
        v,z,p=get(a,b)
        print('exact fraction of total guaranteed to Banker',v)
        for q,x,Y in p:
            print('plan',q,x,'P2',[[str(v) for v in row] for row in Y])
        mask=sum(1<<(44*(12*s+t)+j) for (s,t,j),r in z.items() if r==1)
        print('Banker draw bits, low bit first',hex(mask))
        print('overrides',[(s,t,bank[j],str(v)) for (s,t,j),v in sorted(z.items()) if 0<v<1])
