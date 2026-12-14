from validate import *
e=gain+R(0,'4e-16')
need(field(col([R('.5'),8,1]),e)[1,0]>0)
need(field(col([R('.5'),8+R('1e-14'),1]),e)[1,0]<0)
p=col([R('.5'),8+R(0,'1e-14'),1])
J=jet(p,e,1,True)[1][0]
A=Q*J*P
basis=[]
for i in range(3):
    for j in range(i+1):
        basis.append(M([[int((a,b) in [(i,j),(j,i)]) for b in range(3)] for a in range(3)]))
def coords(U): return [U[i,j] for i in range(3) for j in range(i+1)]
B=M([coords(A.transpose()*S+S*A) for S in basis]).transpose()
W=sum((v*S for v,S in zip(B.mid().solve(col(coords(-M([[1,0,0],[0,1,0],[0,0,900000]])))).mid().entries(),basis)),M(3,3))
def pd(U):
    for i in range(1,4):
        need(M([row[:i] for row in U.tolist()[:i]]).det()>0)
pd(W-Id*R('1e5'))
pd(Id*R('2e6')-W)
def norm(U): return max(sum(abs(t) for t in row).upper() for row in U.tolist())
r=R('4e-8')
D=Q*jet(p+col([R(0,r)]*3),e,1,True)[1][0]*P
L=D.transpose()*W+W*D
print('W',W,'L',L,flush=True)
pd(-L)
s=R('2e-10')
need(3*R('2e6')*(norm(Q)*2*s)**2 < R('1e5')*(r/norm(P))**2)
print('SINK_PASS',s)
