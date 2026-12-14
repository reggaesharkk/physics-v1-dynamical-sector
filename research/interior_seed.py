import validate as v
from validate import R,M,col,flow
v.gain=R(529243)/100000
v.N=18
for line in open('research/section_scan.log'):
    if not line.startswith(('0 11 ','1 11 ')): continue
    q=col(list(map(R,line.split()[2:5])))
    for _ in range(10):
        y,z,t=q.entries()
        a=col([R('.5'),y,z])
        end,U,_=flow(a,t,0,0,False)
        f=v.field(end,v.gain)
        D=M([[U[i,1]-int(i==1),U[i,2]-int(i==2),f[i,0]] for i in range(3)])
        q=(q-D.solve(end-a)).mid()
    print([t.str(40,radius=False) for t in q.entries()],flush=True)
