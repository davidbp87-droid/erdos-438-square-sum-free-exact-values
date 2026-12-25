import sys,json,time,math
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy import sparse
def solve(N,tl=300):
    sq={s*s for s in range(2,int(math.sqrt(2*N))+2)}
    rows=[];cols=[];data=[];r=0
    # loop forbidden 2a square -> x_a=0 via ub
    ub=np.ones(N)
    for a in range(1,N+1):
        if 2*a in sq: ub[a-1]=0
    edges=[]
    for a in range(1,N+1):
        for b in range(a+1,N+1):
            if a+b in sq:
                edges.append((a,b))
                rows += [r,r]; cols += [a-1,b-1]; data += [1,1]; r+=1
    A=sparse.csr_matrix((data,(rows,cols)),shape=(r,N))
    t0=time.time()
    res=milp(-np.ones(N),integrality=np.ones(N),bounds=Bounds(np.zeros(N),ub),
             constraints=LinearConstraint(A,-np.inf*np.ones(r),np.ones(r)),
             options={'time_limit':tl,'mip_rel_gap':0,'disp':True})
    out={'N':N,'status':int(res.status),'message':res.message,'time':time.time()-t0,'edges':len(edges)}
    if res.x is not None:
        S=[i+1 for i,v in enumerate(res.x) if v>0.5]
        out['obj']=len(S); out['set']=S
    print('RESULT',json.dumps(out),flush=True)
    json.dump(out,open(f'result_{N}.json','w'),indent=1)
    return out
if __name__=='__main__':
    for N in map(int,sys.argv[1:]): solve(N)
