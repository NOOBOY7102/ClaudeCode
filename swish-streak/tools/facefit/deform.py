import pickle,numpy as np,sys
F='/tmp/claude-0/s/133810009277/scratchpad/fit/'
D=pickle.load(open(F+'dump.pkl','rb'));V=D['V'];eY=D['eyeL'][1];fg=D['fgroup'];faces=D['faces']
M=np.load(F+'model_map.npz');fid,bary,T=M['fid'],M['bary'],M['T']
Lm=np.load(F+'model_front_lm.npy');R=np.load(F+'ref_front_lm.npy')
idx=[];B=[];keep=[]
for j,(x,y,_) in enumerate(Lm):
    xi,yi=int(x),int(y)
    if 0<=yi<fid.shape[0] and 0<=xi<fid.shape[1] and fid[yi,xi]>=0:idx.append(T[fid[yi,xi]]);B.append(bary[yi,xi]);keep.append(j)
idx=np.array(idx);B=np.array(B);keep=np.array(keep)
P=(V[idx]*B[:,:,None]).sum(1)                      # model landmark points (m, y up, z forward)
Q=R[keep].copy();Q=np.stack([Q[:,0],-Q[:,1],-Q[:,2]],1)   # ref: image px -> y up, z toward camera
# robust similarity alignment ref -> model (trimmed), with a separate depth scale
ok=np.ones(len(P),bool)
for it in range(6):
    pm,qm=P[ok].mean(0),Q[ok].mean(0);A=Q-qm;Bm=P-pm;U,S,Vt=np.linalg.svd(A[ok].T@Bm[ok]);Rm=U@Vt
    if np.linalg.det(Rm)<0:U[:,-1]*=-1;Rm=U@Vt
    s=np.trace((A[ok]@Rm).T@Bm[ok])/(A[ok]**2).sum();Qa=(A@Rm)*s
    sz=((Qa[ok,2])*(Bm[ok,2])).sum()/(Qa[ok,2]**2).sum();Qa[:,2]*=sz;Qa+=pm
    e=np.linalg.norm(Qa-P,axis=1);ok=e<max(.006,2.5*np.median(e[ok]))
print('depth scale',round(sz,3),'inliers',ok.sum(),'/',len(ok))
P=P[ok];d=(Qa-P[:0].sum(0) if False else Qa[ok]-P)
print('landmark disp mm: mean',round(np.linalg.norm(d,axis=1).mean()*1000,1),'max',round(np.linalg.norm(d,axis=1).max()*1000,1))
k=float(sys.argv[1]) if len(sys.argv)>1 else .85
# smooth the displacement field among landmarks (mediapipe noise), then RBF interpolation
sig=.025
def K(a,b):return np.exp(-((a[:,None,:]-b[None,:,:])**2).sum(-1)/(2*sig*sig))
W=np.linalg.solve(K(P,P)+.15*np.eye(len(P)),d*k)
head=np.array([i for i in range(len(V))]);
# only vertices of the head/face region; weight falls off below the jaw and toward the back of the head
w=np.clip((V[:,1]-(eY-.14))/.04,0,1)*np.clip((V[:,2]-(D['eyeL'][2]-.13))/.05,0,1)
dV=np.zeros_like(V);sel=np.nonzero(w>0)[0]
for i0 in range(0,len(sel),4000):
    ii=sel[i0:i0+4000];dV[ii]=(K(V[ii],P)@W)*w[ii,None]
np.save(F+'Vdef.npy',V+dV);np.save(F+'facedelta.npy',dV.astype(np.float32));print('max vert disp mm',round(np.abs(dV).max()*1000,1))
