from validate import *
# Reverse integration of a reference and comparison rays, with divided differences.

def run(i):
    y,z=(R(t).mid() for t in seeds[i%2][:2])
    if i==2: y,z=R(8),R(1)
    x=col([R('.5'),y+R(0,'1e-12'),z+R(0,'1e-12')])
    e=gain+R(0,'4e-16')
    d=col([0,-1,2])
    h=R(1)/4096
    for k in range(4096):
        def both(a,b):
            w=a+b*R(0,'.00001')
            X,Y,Z=w.entries()
            need(0<X<1 and 0<Y<10 and Z>0)
            J=jet(w,e,1,True)[1][0]
            return -field(a,e),-J*b
        ax=x+col([R(0,'.001')]*3)
        ad=d+col([R(0,'.04')]*3)
        f,g=both(ax,ad)
        need(all(abs(q*h)<R('.001') for q in f.entries()))
        need(all(abs(q*h)<R('.04') for q in g.entries()))
        x=x+h*f
        d=d+h*g
        if d[0,0]<-1 and d[1,0]>R('.01') and d[2,0]>1:
            print(i,k+1,[str(q.upper()) if j==0 else str(q.lower()) for j,q in enumerate(d.entries())])
            return
    raise ArithmeticError(d)
for i in range(3): run(i)
print('STRIP_PASS')
