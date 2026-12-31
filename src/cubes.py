"""Cubes: colourings of a centre block (contiguous w positions) up to colour names and reversal, all APs inside satisfied."""
import sys
def cubes(n,k,L,q,w):
    lo=(n-w)//2+1  # positions lo..lo+w-1 ; symmetric iff (n-w) even
    assert (n-w)%2==0
    res=[];c=[0]*w
    def canon(s):
        m={};return tuple(m.setdefault(x,len(m)) for x in s)
    def rec(i,mx):
        if i==w:
            t=tuple(c)
            if t<=canon(t[::-1]): res.append(t)
            return
        for x in range(min(mx+1,k)):
            c[i]=x;ok=True
            for d in range(1,i//(L-1)+1):
                if len({c[i-t*d] for t in range(L)})<q: ok=False;break
            if ok: rec(i+1,max(mx,x+1))
    rec(0,0); return lo,res
if __name__=='__main__':
    for w in range(8,15):
        for n in (53,54):
            if (n-w)%2==0: print(n,w,len(cubes(n,7,5,4,w)[1]))
