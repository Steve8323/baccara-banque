from ledger import *
def local(x,block):
    a,b,u=block
    rows=[(key,left(x,m),left(x,e)) for key,(d,e,m) in u.items()]
    h=left(x,b)
    yes={}
    # Fixed banker choices given x
    R=[]
    for key,c,g in rows:
        if c[0]+sum(max(0,v) for v in c[1:])<0:
            yes[key]=1;inc(h,g)
        elif c[0]+sum(min(0,v) for v in c[1:])<=0:R.append((key,c,g))
    def one(y,i):
        v=[dot(c,y) for _,c,_ in R]
        if i==-1:ev=[(-1,0)]
        else:ev=[(j,-w/c[i+1]) for j,(w,(_,c,g)) in enumerate(zip(v,R)) if w*(w+c[i+1])<0]
        for j,prob in ev:
            acts=[k for k,(w,(_,c,g)) in enumerate(zip(v,R)) if k!=j and w+prob*c[i+1]<0]
            t=h.copy()
            for k in acts:inc(t,R[k][2])
            if i!=-1:
                m=R[j][2][i+1]
                if not m or not 0< -t[i+1]/m <1:continue
                q=-t[i+1]/m
                for z in range(6):t[z]+=q*R[j][2][z]
            if any(w*(1-2*y[l])>0 for l,w in enumerate(t[1:]) if l!=i):continue
            z={**yes,**{R[k][0]:1 for k in acts}}
            Y=list(y)
            if i!=-1:Y[i]=prob;z[R[j][0]]=q
            return Y,z
    for y in V:
        r=one(y,-1)
        if r:return r
    for y in V:
        for i,t in enumerate(y):
            if t:continue
            r=one(y,i)
            if r:return r
def line(H,x,verbose=False):
    total=[0]*6;trip=[]
    for s,(a,b,u) in enumerate(H):
        out=local(x,(a,b,u))
        if not out:
            if verbose:print('failed',s)
            return
        y,z=out;trip.append(out)
        v=mv(a,y)
        for key,t in z.items():inc(v,[t*g for g in mv(u[key][0],y)])
        inc(total,v)
        if verbose:print(s, [round(v,5) for v in y],[(t,bank[j],round(p,6)) for (t,j),p in z.items() if p!=1])
    return [v/N*1e6 for v in total[1:]],trip
def walk(H,x):
    r=line(H,x)
    print([round(t,6) for t in x], None if not r else [round(z,4) for z in r[0]])
if __name__=='__main__':
    H,_=load()
    line(H,[1,.46,0,1,1],True)
    for t in range(21):walk(H,[1,t/20,0,1,1])
    for x in V:
        r=line(H,x)
        if r and all((2*t-1)*v>=0 for t,v in zip(x,r[0])):print('PURE',x)
