import pickle,glob,re,json,numpy as np
from scipy.optimize import lsq_linear
F='/tmp/claude-0/s/133810009277/scratchpad/fit/';TD='/tmp/claude-0/s/133810009277/scratchpad/mhrepo/makehuman/data/targets/'
D=pickle.load(open(F+'dump.pkl','rb'));V=D['V'];eY=D['eyeL'][1]
M=np.load(F+'model_map.npz');fid,bary,T=M['fid'],M['bary'],M['T']
SC=2200.;X0=-.11;Y1=eY+.11
Lm=np.load(F+'model_front_lm.npy')
idx=[];B=[];keep=[]
for j,(x,y,_) in enumerate(Lm):
    xi,yi=int(x),int(y)
    if 0<=yi<fid.shape[0] and 0<=xi<fid.shape[1] and fid[yi,xi]>=0:idx.append(T[fid[yi,xi]]);B.append(bary[yi,xi]);keep.append(j)
idx=np.array(idx);B=np.array(B);keep=np.array(keep)
C0=V[idx].mean((0,1))
def pts(Vx):return (Vx[idx]*B[:,:,None]).sum(1)
def nrm(Vx):n=np.cross(Vx[idx[:,1]]-Vx[idx[:,0]],Vx[idx[:,2]]-Vx[idx[:,0]]);return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def proj(P,yaw):c,s=np.cos(yaw),np.sin(yaw);Q=P-C0;x=c*Q[:,0]+s*Q[:,2];return np.stack([x,-Q[:,1]],1)
VIEWS=[('ref_front',0.,1.),('ref_q',np.radians(-40),1.2),('ref_side',np.radians(-85),1.)]
REF={n:np.load(F+n+'_lm.npy')[keep,:2] for n,_,_ in VIEWS}
def align(P,R,w):
    pm=(P*w[:,None]).sum(0)/w.sum();rm=(R*w[:,None]).sum(0)/w.sum();A=P-pm;Bq=R-rm
    H=(A*w[:,None]).T@Bq;U,S,Vt=np.linalg.svd(H);Rm=(U@Vt).T
    if np.linalg.det(Rm)<0:Vt[-1]*=-1;Rm=(U@Vt).T
    s=(S.sum())/((A**2)*w[:,None]).sum();return s,Rm,pm,rm
def vis(Vx,yaw):n=nrm(Vx);c,s=np.cos(yaw),np.sin(yaw);return (-s*n[:,0]+c*n[:,2])  # view dir +z after rotation
def err(Vx,yaw,R):
    P=proj(pts(Vx),yaw);w=(vis(Vx,yaw)>.15).astype(float);s,Rm,pm,rm=align(P,R,w)
    Q=(P-pm)@Rm.T*s+rm;return np.sqrt((((Q-R)**2).sum(1)*w).sum()/w.sum()),w,s,Rm,pm,rm
yaws={}
for n,y0,_ in VIEWS:
    if y0 is not None:yaws[n]=y0;continue
    best=min(((err(V,y,REF[n])[0],y) for y in np.radians(np.arange(-95,96,2.5))),key=lambda t:t[0]);yaws[n]=best[1];print(n,'yaw',round(np.degrees(best[1]),1),'err',round(best[0],2))
def load(p):
    d={}
    for l in open(p):
        if l[0]=='#' or not l.strip():continue
        a=l.split();d[int(a[0])]=np.array([float(a[1]),float(a[2]),float(a[3])])*.1
    return d
names={}
for p in sorted(glob.glob(TD+'*/*.target')):
    rel=p[len(TD):-7];base=re.sub(r'/(l|r)-',r'/S-',rel);names.setdefault(base,[]).append(rel)
PAIR=[('-incr','-decr'),('-up','-down'),('-in','-out'),('-forward','-backward'),('-convex','-concave')]
used=set(np.unique(idx));vars_=[];cols=[];done=set()
def tgt(rels):
    Dv=np.zeros_like(V)
    for r in rels:
        for i,dv in load(TD+r+'.target').items():Dv[i]+=dv
    return Dv
for base,rels in names.items():
    if base in done or base.startswith(('neck/','head/head-trans','head/head-angle','head/head-age','head/head-scale')):continue
    neg=None;isneg=False
    for a_,b_ in PAIR:
        if base.endswith(a_) and base[:-len(a_)]+b_ in names:neg=base[:-len(a_)]+b_
        if base.endswith(b_) and base[:-len(b_)]+a_ in names:isneg=True
    if isneg:continue
    Dp=tgt(rels)
    if not any(np.abs(Dp[list(used)]).sum(1)>1e-6):continue
    Dn=tgt(names[neg]) if neg else None
    vars_.append((base,rels,neg,names[neg] if neg else None));cols.append(Dp if Dn is None else .5*(Dp-Dn))
print('vars',len(vars_))
x=np.zeros(len(vars_));lam=6.
for it in range(5):
    Vx=V+sum(c*xx for c,xx in zip(cols,x) if xx)
    for n,y0,_ in VIEWS:
        if y0 is None:yaws[n]=min(((err(Vx,y,REF[n])[0],y) for y in yaws[n]+np.radians(np.arange(-10,10.1,2.5))),key=lambda t:t[0])[1]
    print('yaws',{k:round(np.degrees(v),1) for k,v in yaws.items()})
    As=[];bs=[];tot=[]
    for n,_,wv in VIEWS:
        yaw=yaws[n];e,w,s,Rm,pm,rm=err(Vx,yaw,REF[n]);tot.append(round(e,2))
        P0=proj(pts(V),yaw)
        J=np.stack([((proj(pts(V+c),yaw)-P0)@Rm.T*s).ravel() for c in cols],1)
        tgtv=((REF[n]-rm) - ((P0-pm)@Rm.T*s)).ravel()
        ww=np.repeat(w,2)*wv/np.sqrt(w.sum()/100)
        As.append(J*ww[:,None]);bs.append(tgtv*ww)
    print(it,'err per view',tot)
    A=np.vstack(As+[np.sqrt(lam)*np.eye(len(x))*12]);b=np.concatenate(bs+[np.zeros(len(x))])
    lo=np.array([-.8 if v[2] else 0 for v in vars_]);x=lsq_linear(A,b,bounds=(lo,.8)).x
Vx=V+sum(c*xx for c,xx in zip(cols,x));print('final',[round(err(Vx,yaws[n],REF[n])[0],2) for n,_,_ in VIEWS])
np.save(F+'Vfit.npy',Vx)
out={}
for (base,rels,neg,nrels),xx in zip(vars_,x):
    if abs(xx)>.03:
        for r in (rels if xx>0 else nrels):out[r]=round(float(abs(xx)),3)
json.dump(out,open(F+'facefit.json','w'),indent=0);print(len(out),sorted(out.items(),key=lambda t:-t[1])[:20])
