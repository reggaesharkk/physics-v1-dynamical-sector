from validate import *
from fold import v
import fold
def check(i,rad,width):
    y,z,t=seeds[i]
    Y=col([R('.5'),R(y),R(z)]).mid()
    T=R(t).mid()
    r=R(rad).mid()
    er=R(0,width)
    fold.gain=gain
    v.bound=[]
    X,U,K=fold.flow(Y,T,r,er,True)

    print('seed',i,'gain offset',er,'section',Y,'time',T,'crossings',K,flush=True)
    pos=[k for k,b in K if b]
    need(pos==list(range(max(k for k in pos if k<160)+1))+list(range(min(k for k in pos if k>=160),320)))
    need(pos[0]==0 and pos[-1]==319 and any(not b for k,b in K))
    B=col([0,R(0,r),R(0,r)])
    Z=X+U*B
    dt=65*r
    tube=Z+col([R(0,dt)]*3)
    f=field(tube,gain+er)
    need(all(abs(v)<1 for v in f.entries()) and f[0,0]>0)
    need(0<tube[0,0]<1 and 0<tube[1,0]<10 and tube[2,0]>0)
    need(all(sum(abs(v) for v in row)<12 for row in jet(tube,gain+er,1,True)[1][0].tolist()))
    tau=(Y[0,0]-Z[0,0])/f[0,0]
    need(abs(tau)<dt)
    V=(Id+M([[R(0,(12*dt).exp()-1)]*3]*3))*U
    D=M([[V[a,b]-f[a,0]*V[0,b]/f[0,0] for b in (1,2)] for a in (1,2)])
    # Use the same ratio enclosure for all center return corrections.
    ratios=col([q/f[0,0] for q in f.entries()])
    I=M([[1,0],[0,1]])
    J=D-I
    C=J.mid().inv()
    L=I-C*J
    box=col([R(0,r)]*2)
    # Bound center gain dependence via the inhomogeneous variational equation.
    tail=Id
    gain_col=col([0,0,0])
    for tube0,A,h in reversed(v.bound):
        w=tube0[2,0]
        force=(w/E).tanh()*field(tube0,gain)[1,0]
        J0=jet(tube0,gain+er,1,True)[1][0]
        m=max(sum(abs(v) for v in row).upper() for row in J0.tolist())
        last=col([0,0,force])
        term=last
        for k in range(1,9):
            term=J0*term*(h/(k+1))
            last+=term
        last+=col([R(0,abs(force)*(m*h).exp()*(m*h)**9/3628800)]*3)
        gain_col+=P*tail*Q*last*h
        tail=tail*A
    path=col([gain_col[j,0]-ratios[j,0]*gain_col[0,0] for j in [1,2]])
    X0,_,_=flow(Y,T,0,0,True)
    Y0=X0-Y-ratios*(X0[0,0]-Y[0,0])
    image=-C*col(Y0.entries()[1:])-(C*path)*er+L*box
    print('time',T+tau,'speed',f[0,0],'return displacement from center',Z-Y+f*tau,'DP',D,'Krawczyk',image,flush=True)
    need(all(abs(v)<r for v in image.entries()) and all(sum(abs(v) for v in row)<1 for row in L.tolist()))
    tr=D[0,0]+D[1,1]
    large=(tr+(tr*tr-4*D.det()).sqrt())/2
    print('large',large,'small positive by Liouville; upper bound',(-T-tau).exp())
    need(large>1 if i==0 else 0<large<1)
    need((-T-tau).exp()<R('0.00000012'))
    need(16<T+tau<17 and (T+tau<R('16.03') if i==0 else T+tau>R('16.04')))
    print('PASS',flush=True)


for i in range(2):
    check(i,'1e-11','4e-16')
