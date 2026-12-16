import pickle,glob,os,re,json,numpy as np
from scipy.optimize import lsq_linear
F='/tmp/claude-0/s/133810009277/scratchpad/fit/';TD='/tmp/claude-0/s/133810009277/scratchpad/mhrepo/makehuman/data/targets/'
D=pickle.load(open(F+'dump.pkl','rb'));V=D['V'];eY=D['eyeL'][1]
M=np.load(F+'model_map.npz');fid,bary,T=M['fid'],M['bary'],M['T']
SC=2200.;X0=-.11;Y1=eY+.11
Lm=np.load(F+'model_front_lm.npy');Lr=np.load(F+'ref_front_lm.npy')
# landmark -> (3 verts, bary)
idx=[];B=[];keep=[]
for j,(x,y,_) in enumerate(Lm):
    xi,yi=int(x),int(y)
    if 0<=yi<fid.shape[0] and 0<=xi<fid.shape[1] and fid[yi,xi]>=0:idx.append(T[fid[yi,xi]]);B.append(bary[yi,xi]);keep.append(j)
idx=np.array(idx);B=np.array(B);keep=np.array(keep);Lr=Lr[keep,:2]
def proj(Vx):P=(Vx[idx]*B[:,:,None]).sum(1);return np.stack([(P[:,0]-X0)*SC,(Y1-P[:,1])*SC],1)
# targets: symmetric l/r merged
def load(p):
    d={}
    for l in open(p):
        if l[0]=='#' or not l.strip():continue
        a=l.split();d[int(a[0])]=np.array([float(a[1]),float(a[2]),float(a[3])])*.1
    return d
names={}
for p in sorted(glob.glob(TD+'*/*.target')):
    rel=p[len(TD):-7];base=re.sub(r'/(l|r)-',r'/S-',rel);names.setdefault(base,[]).append(rel)
vars_=[];cols=[]
used=set(np.unique(idx))
PAIR=[('-incr','-decr'),('-up','-down'),('-in','-out'),('-forward','-backward'),('-convex','-concave')]
done=set()
def tgt(rels):
    Dv=np.zeros_like(V)
    for r in rels:
        for i,dv in load(TD+r+'.target').items():Dv[i]+=dv
    return Dv
for base,rels in names.items():
    if base in done:continue
    if base.startswith(('neck/','head/head-trans','head/head-angle','head/head-age','head/head-scale')):continue
    neg=None
    for a_,b_ in PAIR:
        if base.endswith(a_) and base[:-len(a_)]+b_ in names:neg=base[:-len(a_)]+b_
        if base.endswith(b_) and base[:-len(b_)]+a_ in names:neg=None;base0=base[:-len(b_)]+a_
    if neg is None and any(base.endswith(b_) and base[:-len(b_)]+a_ in names for a_,b_ in PAIR):continue
    Dp=tgt(rels)
    if not any(np.abs(Dp[list(used)]).sum(1)>1e-6):continue
    Dn=tgt(names[neg]) if neg else None
    if neg:done.add(neg)
    vars_.append((base,rels,neg,names[neg] if neg else None));cols.append(Dp if Dn is None else .5*(Dp-Dn))
print('vars',len(vars_),'landmarks',len(keep))
# weights: emphasise eyes, brows, nose, lips, jaw contour
w=np.ones(len(keep))
JAW=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
for j,k in enumerate(keep):
    if k in JAW:w[j]=2.
x=np.zeros(len(vars_))
for it in range(6):
    Vx=V+sum(c*xx for c,xx in zip(cols,x) if xx)
    P=proj(Vx);pm,rm=P.mean(0),Lr.mean(0);s=np.sqrt(((Lr-rm)**2).sum()/((P-pm)**2).sum())
    # linear system: s*(P(x)-pm)+rm ~ Lr ; P(x)=P0+J x
    P0=proj(V)
    J=np.stack([(proj(V+c)-P0).ravel() for c in cols],1)
    A=(s*J)*np.repeat(w,2)[:,None];b=((Lr-rm)/s*s+ s*pm - s*P0).ravel()*np.repeat(w,2)
    lam=10.
    A2=np.vstack([A,np.sqrt(lam)*np.eye(len(x))*s]);b2=np.concatenate([b,np.zeros(len(x))])
    lo=np.array([-.8 if v[2] else 0 for v in vars_]);r=lsq_linear(A2,b2,bounds=(lo,.8));x=r.x
    err=np.sqrt((((s*(proj(V+sum(c*xx for c,xx in zip(cols,x)))-pm)+rm-Lr)**2).sum(1)).mean())
    print(it,'rms px',round(err,2),'scale',round(s,3))
err0=np.sqrt((((s*(P0-P0.mean(0))+rm-Lr)**2).sum(1)).mean());print('before',round(err0,2))
out={}
for (base,rels,neg,nrels),xx in zip(vars_,x):
    if abs(xx)>.03:
        for r in (rels if xx>0 else nrels):out[r]=round(float(abs(xx)),3)
json.dump(out,open(F+'facefit.json','w'),indent=0);print(len(out),sorted(out.items(),key=lambda t:-t[1])[:25])
