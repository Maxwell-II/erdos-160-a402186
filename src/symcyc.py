"""Circular colourings of Z_m with an imposed symmetry col(u*x+v) = pi(col(x)). usage: m k maxtime [workers handled by xargs]"""
import sys,subprocess,itertools as I,random,os
from math import gcd
m,k,T=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); budget=float(sys.argv[4]) if len(sys.argv)>4 else 50
import time; t0=time.time(); os.makedirs("cnf",exist_ok=True); os.makedirs("wC",exist_ok=True)
def order(u):
    r=1;x=u%m
    while x!=1: x=x*u%m; r+=1
    return r
def build(u,v,pi):
    rep={}  # x -> (rep, power)
    for x in range(m):
        if x in rep: continue
        y=x;j=0
        while y not in rep: rep[y]=(x,j); y=(u*y+v)%m; j+=1
    ids={x:i for i,x in enumerate(sorted({r for r,_ in rep.values()}))}
    ip=[0]*k
    for a,b in enumerate(pi): ip[b]=a
    def back(c,j):
        for _ in range(j): c=ip[c]
        return c
    X=lambda x,c: ids[rep[x][0]]*k+back(c,rep[x][1])+1
    nv=len(ids)*k; C=set()
    for x0 in ids:
        C.add(tuple(X(x0,c) for c in range(k)))
        for a,b in I.combinations(range(k),2): C.add((-X(x0,a),-X(x0,b)))
        y=x0;j=0
        while True:
            y=(u*y+v)%m;j+=1
            if y==x0: break
        for c in range(k):
            b=back(c,j)
            if b!=c: C.add((-X(x0,c),X(x0,b)))
    E={}
    def canon(p):
        best=p;q=p
        while True:
            q=tuple(sorted(((u*q[0]+v)%m,(u*q[1]+v)%m)))
            if q==p: break
            best=min(best,q)
        return best
    cache={}
    def e(a,b):
        nonlocal nv
        p=(a,b) if a<b else (b,a)
        if p in cache: return cache[p]
        q=canon(p)
        if q not in E:
            nv+=1;E[q]=nv
            for c in range(k):
                a1,b1=X(q[0],c),X(q[1],c); C.add(tuple(sorted({-a1,-b1}))+(nv,))
        cache[p]=E[q]; return E[q]
    for d in range(1,(m-1)//2+1):
        for a in range(m):
            s=[(a+t*d)%m for t in range(4)]
            if 3*d%m==0:
                for p,q in I.combinations(s[:3],2): C.add((-e(p,q),))
            else:
                es=[e(p,q) for p,q in I.combinations(s,2)]
                for p,q in I.combinations(es,2): C.add((-p,-q) if p<q else (-q,-p)) if p!=q else C.add((-p,))
    return nv,[c for c in C if not any(-l in c for l in c)],X
def run(u,v,pi,tag):
    nv,C,X=build(u,v,pi); f=f"cnf/s_{os.getpid()}.cnf"
    with open(f,'w') as g: g.write(f"p cnf {nv} {len(C)}\n"+''.join(' '.join(map(str,c))+' 0\n' for c in C))
    r=subprocess.run(['cryptominisat5','--verb','0','--maxtime',str(T),f],capture_output=True,text=True).stdout
    if 's SAT' in r:
        S={int(t) for l in r.splitlines() if l[0]=='v' for t in l.split()[1:]}
        return [next(c for c in range(k) if X(x,c) in S) for x in range(m)]
    return False if 's UNSAT' in r else None
confs=[]
us={}
for u in range(2,m):
    if gcd(u,m)==1:
        r=order(u)
        us.setdefault(r,[]).append(u)
for r in sorted(us):
    seen=set()
    for u in us[r]:
        H=frozenset(pow(u,j,m) for j in range(r))
        if H in seen: continue
        seen.add(H)
        for L in [x for x in range(2,k+1) if r%x==0]:
            for nc in range(k//L,0,-1):
                if k-nc*L>max(2,k//3): continue
                pi=list(range(k))
                for z in range(nc):
                    for t in range(L): pi[z*L+t]=z*L+(t+1)%L
                confs.append((u,0,pi,f"u={u} ord={r} pi={nc}x{L}"))
        if r>=3 and (m-1)//r<k and r%2: confs.append((u,0,list(range(k)),f"u={u} ord={r} pi=id"))
random.seed(1); random.shuffle(confs)
st=[0,0]
for u,v,pi,tag in confs:
    if time.time()-t0>budget: break
    w=run(u,v,pi,tag)
    if w:
        print(f"k={k} m={m} SAT {tag} -> M({k})>={3*m}",flush=True); open(f"wC/c_{k}_{m}.txt",'w').write(' '.join(map(str,w))+'\n'); break
    st[w is None]+=1
else: print(f"k={k} m={m} none: {st[0]} unsat {st[1]} timeouts of {len(confs)}"); sys.exit()
if not w: print(f"k={k} m={m} budget out: {st[0]} unsat {st[1]} timeouts of {len(confs)}")
