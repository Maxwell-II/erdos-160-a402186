#!/usr/bin/env python3
"""CNF for: colour 1..n with k colours, every L-term AP has at least q colours.
Encoding A (q=L-1 only): e_ij true if i,j share a colour; in each AP at most one equal pair.
Encoding B (any q): for every AP and every (q-1)-set S of colours, some term has a colour outside S."""
import sys, itertools as I
def aps(n,L):
    for d in range(1,(n-1)//(L-1)+1):
        for a in range(1,n-(L-1)*d+1): yield tuple(a+t*d for t in range(L))
def gen(n,k,L,q,enc,sym=True,pre=()):
    X=lambda i,c:(i-1)*k+c+1
    nv=n*k; C=[]
    for i in range(1,n+1):
        C.append([X(i,c) for c in range(k)])
        for a,b in I.combinations(range(k),2): C.append([-X(i,a),-X(i,b)])
    if enc=='A':
        assert q==L-1
        E={}
        S=set()
        for p in aps(n,L):
            prs=list(I.combinations(p,2))
            for pr in prs:
                if pr not in E: nv+=1; E[pr]=nv
            for u,v in I.combinations(prs,2): S.add((min(E[u],E[v]),max(E[u],E[v])))
        for (i,j),e in E.items():
            for c in range(k): C.append([-X(i,c),-X(j,c),e])
        C+= [[-a,-b] for a,b in S]
    else:
        for p in aps(n,L):
            for s in I.combinations(range(k),q-1):
                C.append([X(i,c) for i in p for c in range(k) if c not in s])
    if sym: # colours appear in order along the centre-out ordering
        m=(n+1)//2; order=sorted(range(1,n+1),key=lambda i:(abs(2*i-n-1),i))
        s_={}
        for t,i in enumerate(order):
            for c in range(k):
                if c>t: C.append([-X(i,c)])
        for t in range(n):
            for c in range(k-1):
                nv+=1; s_[t,c]=nv
        for t,i in enumerate(order):
            for c in range(k-1):
                C.append([-X(i,c),s_[t,c]])
                if t: C.append([-s_[t-1,c],s_[t,c]]); C.append([-s_[t,c],s_[t-1,c],X(i,c)])
                else: C.append([-s_[t,c],X(i,c)])
            for c in range(1,k):
                if t and c<=t: C.append([-X(i,c),s_[t-1,c-1]])
    for l in pre: C.append([l])
    return nv,C
if __name__=='__main__':
    n,k,L,q=map(int,sys.argv[1:5]); enc=sys.argv[5]; out=sys.argv[6]; sym=len(sys.argv)<8 or sys.argv[7]!='nosym'
    nv,C=gen(n,k,L,q,enc,sym)
    with open(out,'w') as f:
        f.write(f"p cnf {nv} {len(C)}\n"); f.write('\n'.join(' '.join(map(str,c))+' 0' for c in C)+'\n')
