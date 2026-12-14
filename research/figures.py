"""Run from repository root. Illustrations only; no certificate inputs are modified."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
root=Path(__file__).parent
plt.rcParams.update({'svg.fonttype':'path','svg.hashsalt':'softwall','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#96a5af','text.color':'#17384a','axes.labelcolor':'#17384a'})
def save(name):
    plt.savefig(root/(name+'.svg'),metadata={'Date':None},bbox_inches='tight',pad_inches=.05)
    plt.close()
def rhs(t,u):
    x,y,z=u
    h=(x*(10-y)-np.tanh(y/.43))/2
    return [z*(1-x)-x,h,5.292434*np.tanh(z/.43)*h+1-z]
fig,(a,b)=plt.subplots(1,2,figsize=(8,2.65),layout='constrained')
orange,teal='#ae481a','#006d76'
for y,z,T,c,label in [(7.982533514469817,1.007543091344972,16.023373545604,orange,'A · saddle'),(7.953733874128374,1.019916836346748,16.046853228080,teal,'B · attracting')]:
    t=np.linspace(0,T,501)
    x,H,I=solve_ivp(rhs,(0,T),[.5,y,z],method='DOP853',rtol=1e-12,atol=1e-14,t_eval=t).y
    a.plot(x,H,color=c,lw=1.7,label=label)
    a.scatter(.5,y,color=c,zorder=4,s=20)
    b.plot(t,I,color=c,lw=1.7)
a.axvline(.5,color='#899ba4',ls=':',zorder=0)
a.scatter(.5,8,marker='D',color='#17384a',s=18,label='Sink',zorder=5)
a.set(xlabel='x',ylabel='y',title='State projection')
a.legend(frameon=False,fontsize=7,loc='upper left')
b.axhline(1,color='#899ba4',ls=':',zorder=0)
b.set(xlabel='Time from upward crossing',ylabel='z',title='One return')
save('orbits')
fig,a=plt.subplots(figsize=(8,1.65))
a.axvline(0,color='#254254',ls='--')
for i,u,v,c in [(1,16.5,.0231,orange),(0,-106.7,.00761,teal)]:
    a.hlines(i,0,u,color=c,lw=2)
    a.errorbar(u,i,xerr=v,fmt='o',color=c,capsize=4)
    a.text(u,i+.19,f'{u:+.2f} ± {v:g}',ha='center',color=c)
a.set(yticks=[0,1],yticklabels=['B · attracting','A · saddle'],ylim=(-.5,1.65),xlim=(-135,40),xlabel='Larger multiplier minus one, in millionths')
save('margins')
