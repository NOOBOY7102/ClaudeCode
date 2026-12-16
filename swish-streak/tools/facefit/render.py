import pickle,numpy as np
from PIL import Image
D=pickle.load(open('/tmp/claude-0/s/133810009277/scratchpad/fit/dump.pkl','rb'))
V,faces,VT,fg,tex=D['V'],D['faces'],D['VT'],D['fgroup'],D['img']
eL,eR=D['eyeL'],D['eyeR'];eY=eL[1]
SC=2200.;X0,X1=-.11,.11;Y0,Y1=eY-.17,eY+.11
W=int((X1-X0)*SC);H=int((Y1-Y0)*SC)
def tris():
    T=[];TT=[];G=[]
    for fi,(fv,ft) in enumerate(faces):
        g=fg[fi]
        if g not in('body','helper-l-eye','helper-r-eye'):continue
        P=V[fv]
        if P[:,1].mean()<Y0-.02 or P[:,2].mean()<-.02:continue
        for i in range(1,len(fv)-1):T.append((fv[0],fv[i],fv[i+1]));TT.append((ft[0],ft[i],ft[i+1]));G.append(g)
    return np.array(T),np.array(TT),G
def render(Vx,T,TT,G,yaw=0.):
    if yaw:
        C=Vx[[a for t in T for a in t]].mean(0);c,s_=np.cos(yaw),np.sin(yaw);Q=Vx-C;Vx=np.stack([c*Q[:,0]+s_*Q[:,2],Q[:,1],-s_*Q[:,0]+c*Q[:,2]],1)+C
    zb=np.full((H,W),-1e9);fid=np.full((H,W),-1);bary=np.zeros((H,W,3))
    P=np.stack([(Vx[:,0]-X0)*SC,(Y1-Vx[:,1])*SC,Vx[:,2]],1)
    for k,(a,b,c) in enumerate(T):
        A,B,C=P[a],P[b],P[c]
        x0=max(int(min(A[0],B[0],C[0])),0);x1=min(int(max(A[0],B[0],C[0]))+1,W-1);y0=max(int(min(A[1],B[1],C[1])),0);y1=min(int(max(A[1],B[1],C[1]))+1,H-1)
        if x0>x1 or y0>y1:continue
        xs,ys=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(d)<1e-9:continue
        l1=((B[1]-C[1])*(xs-C[0])+(C[0]-B[0])*(ys-C[1]))/d;l2=((C[1]-A[1])*(xs-C[0])+(A[0]-C[0])*(ys-C[1]))/d;l3=1-l1-l2
        m=(l1>=0)&(l2>=0)&(l3>=0);z=l1*A[2]+l2*B[2]+l3*C[2]
        sub=zb[y0:y1+1,x0:x1+1];upd=m&(z>sub)
        sub[upd]=z[upd];fid[y0:y1+1,x0:x1+1][upd]=k;bary[y0:y1+1,x0:x1+1][upd]=np.stack([l1,l2,l3],-1)[upd]
    img=np.zeros((H,W,3))+np.array([40,46,60])
    L=np.array([.25,.35,1.]);L/=np.linalg.norm(L);S=tex.shape[0]
    ys,xs=np.nonzero(fid>=0)
    for y,x in zip(ys,xs):
        k=fid[y,x];a,b,c=T[k];w=bary[y,x];n=np.cross(Vx[b]-Vx[a],Vx[c]-Vx[a]);n/=np.linalg.norm(n)+1e-12
        if n[2]<0:n=-n
        sh=.3+.7*max(0,n@L)
        if G[k]=='body':
            uv=w@VT[list(TT[k])];col=tex[min(S-1,int((1-uv[1])*S)),min(S-1,int(uv[0]*S))].astype(float)
        else:
            p=w@Vx[[a,b,c]];e=eL if G[k]=='helper-l-eye' else eR;r=np.hypot(p[0]-e[0],p[1]-e[1])
            col=np.array([20,14,10.]) if r<.0028 else (np.array([70,45,30.]) if r<.0062 else np.array([225,220,215.]));sh=.6+.4*sh
        img[y,x]=col*sh
    return img.clip(0,255).astype(np.uint8),fid,bary
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        T,TT,G=tris();img,_,_=render(np.load(sys.argv[1]),T,TT,G,float(sys.argv[3]) if len(sys.argv)>3 else 0.);Image.fromarray(img).save(sys.argv[2]);sys.exit()
    T,TT,G=tris();img,fid,bary=render(V,T,TT,G)
    Image.fromarray(img).save('/tmp/claude-0/s/133810009277/scratchpad/fit/model_front.png')
    np.savez('/tmp/claude-0/s/133810009277/scratchpad/fit/model_map.npz',fid=fid,bary=bary,T=T)
    print(W,H,len(T))
