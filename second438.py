# Independent formulation: pair edges + for each square s, the pairs (a,s-a)
# partition {a in [1,N]: s-a in [1,N]}, so sum over that set <= ceil(k/2)
# (k = size of set; middle a=s/2 if present is forbidden outright).
import sys,json,time,math
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy import sparse
def solve(N,tl=600):
    sq=[s*s for s in range(2,int(math.sqrt(2*N))+2)]
    sqset=set(sq); rows=[];cols=[];data=[];ubs=[];r=0
    ub=np.ones(N)
    for a in range(1,N+1):
        if 2*a in sqset: ub[a-1]=0
    for a in range(1,N+1):
        for b in range(a+1,N+1):
            if a+b in sqset:
                rows+=[r,r];cols+=[a-1,b-1];data+=[1,1];ubs.append(1);r+=1
    nedge=r
    for s in sq:
        members=[a for a in range(1,N+1) if 1<=s-a<=N]
        if len(members)<4: continue
        for a in members:
            rows.append(r);cols.append(a-1);data.append(1)
        ubs.append((len(members)+1)//2);r+=1
    A=sparse.csr_matrix((data,(rows,cols)),shape=(r,N))
    t0=time.time()
    res=milp(-np.ones(N),integrality=np.ones(N),bounds=Bounds(np.zeros(N),ub),
             constraints=LinearConstraint(A,-np.inf*np.ones(r),np.array(ubs,dtype=float)),
             options={'time_limit':tl,'mip_rel_gap':0,'disp':True})
    out={'N':N,'status':int(res.status),'message':res.message,'time':round(time.time()-t0,2),'edges':nedge,'rows':r}
    if res.x is not None:
        S=[i+1 for i,v in enumerate(res.x) if v>0.5];out['obj']=len(S);out['set']=S
    print('RESULT2',json.dumps(out),flush=True)
    json.dump(out,open(f'second_result_{N}.json','w'),indent=1)
for N in map(int,sys.argv[1:]): solve(N)
