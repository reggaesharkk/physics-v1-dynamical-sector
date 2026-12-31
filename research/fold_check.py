from fold import *
X=col(list(map(R,['7.96543831600854272845017731923724','1.01489760628111536503803122813057','16.0351264198235705086133587105914','5.29242459657590115242906477118647']))).mid()
v.N=40
F=residual(X,True)
print(F,v.cross)
for i,(tube,S,dt) in enumerate(v.bound):
    for j,radius in enumerate(['.02','.05','.08']):
        need(abs(tube[j,0]-[R('.5'),8,1][j])<R(radius))
    padded=tube+col([R(0,'1e-20')]*3)
    if 0 in padded[0,0]-R('.5'):
        speed=field(padded,X[3,0]+R(0,'1e-20'))[0,0]
        need(speed>0 if i<4 or i>=317 else speed<0)
    U=Q
    for _,step,_ in v.bound[i:]:
        U=step*U
        need(all(sum(abs(x) for x in row)<4 for row in (P*U).tolist()))
print('all grid transitions below 4',flush=True)
h=R('1e-24')
rows=[]
for i in range(4):
    b=col([h*int(i==j) for j in range(4)])
    rows.append(((residual(X+b,True)-residual(X-b,True))/(2*h)).entries())
    print(rows[-1],flush=True)
J=M(rows).transpose()
C=J.mid().inv()
r=R('1e-28')
D=J+M([[R(0,'1e-8')]*4]*4)
L=M([[int(i==j) for j in range(4)] for i in range(4)])-C*D
K=-C*F+L*col([R(0,r)]*4)
print('image',K,'det',D.det())
need(all(abs(x)<r for x in K.entries()))
need(all(sum(abs(x) for x in row)<1 for row in L.tolist()))
minor=M([[D[i,j] for j in [1,2,3]] for i in range(3)])
print('minor',minor.det(),'curvature',D.det()/minor.det()**2)
need(0 not in minor.det())
need(D.det()/minor.det()**2>R('.105') and D.det()/minor.det()**2<R('.107'))
need(all(abs(J[i,2])<R('.035') for i in range(3)))
print('PASS')

# Uniform graph over a section-y interval. Freeze y, solve for z,T,gain.
B=minor.mid().inv()
axis=col([D[i,0] for i in range(3)])
block=col([R(0,r)]*3)
err=Id-B*minor
image=-B*col(F.entries()[:3])-(B*axis)*R(0,'5e-29')+err*block
need(all(abs(q)<r for q in image.entries()))
need(all(sum(abs(q) for q in row)<1 for row in err.tolist()))
slope=-minor.solve(axis)
detprime=sum(D[3,j]*q for j,q in enumerate([1]+slope.entries()))
need(minor.det()>0 and detprime < R('-0.10')*minor.det())
print('uniform graph',image,'det derivative',detprime)
print('GRAPH_PASS')
