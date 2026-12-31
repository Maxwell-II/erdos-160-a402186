"""Second check of a no-solution claim: SAT solver on every starting case. usage: n k L q w enc workers"""
import sys,subprocess,time,json,os
from multiprocessing.pool import ThreadPool
from gen import gen; from cubes import cubes
n,k,L,q,w=map(int,sys.argv[1:6]); enc=sys.argv[6]; W=int(sys.argv[7]); lim=int(sys.argv[8]) if len(sys.argv)>8 else 0
lo,cs=cubes(n,k,L,q,w); nv,C=gen(n,k,L,q,enc,sym=False)
base=''.join(' '.join(map(str,c))+' 0\n' for c in C); t0=time.time()
if lim: cs=cs[::max(1,len(cs)//lim)][:lim]
def one(j):
    s=cs[j]; f=f'/dev/shm/c_{os.getpid()}_{j}.cnf'
    open(f,'w').write(f"p cnf {nv} {len(C)+w}\n"+base+''.join(f"{(lo+i-1)*k+c+1} 0\n" for i,c in enumerate(s)))
    r=subprocess.run(['cryptominisat5','--verb','0',f],capture_output=True,text=True).stdout; os.remove(f)
    return 'UNSAT' if 's UNSATISFIABLE' in r else ('SAT' if 's SATISFIABLE' in r else 'UNKNOWN')
with ThreadPool(W) as p: res=p.map(one,range(len(cs)),chunksize=1)
out=dict(n=n,k=k,L=L,q=q,block=[lo,lo+w-1],enc=enc,cases=len(cs),**{x:res.count(x) for x in('UNSAT','SAT','UNKNOWN')},seconds=round(time.time()-t0))
print(json.dumps(out));
if not lim: json.dump(out,open(f'cnc_{L}_{q}_{n}_{k}_{enc}.json','w'))
