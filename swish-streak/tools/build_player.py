# Build a skinned basketball player from the CC0 MakeHuman base mesh + targets + the CMU-MB rig of MPFB2.
import json, base64, io, math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HF=float(sys.argv[1]) if len(sys.argv)>1 else .3
H='/tmp/claude-0/s/133810009277/scratchpad/'
MH=H+'mh/'; MP=H+'mpfb2/src/mpfb/data/'; MR=H+'mhrepo/makehuman/data/'
rng=np.random.default_rng(7)

# ---------- base mesh ----------
vs=[];vts=[];faces=[];fgroup=[];g=None
for l in open(MH+'3dobjs/base.obj'):
    if l.startswith('v '):vs.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '):vts.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '):g=l.split()[1].strip()
    elif l.startswith('f '):
        fv=[];ft=[]
        for t in l.split()[1:]:
            a=t.split('/');fv.append(int(a[0])-1);ft.append(int(a[1])-1 if len(a)>1 and a[1] else -1)
        faces.append((fv,ft));fgroup.append(g)
V=np.array(vs);VT=np.array(vts)
print('verts',len(V),'faces',len(faces),'groups',sorted(set(fgroup))[:8])

def target(path,w):
    if w==0:return
    for l in open(path):
        if l[0]=='#' or not l.strip():continue
        a=l.split();V[int(a[0])]+=w*np.array([float(a[1]),float(a[2]),float(a[3])])
T=MH+'targets/macrodetails/'
mus={'averagemuscle':.2,'maxmuscle':.8};wt={'averageweight':.8,'minweight':.2}
for m,a in mus.items():
    for w,b in wt.items():
        target(T+f'universal-male-young-{m}-{w}.target',a*b)
        target(T+f'height/male-young-{m}-{w}-maxheight.target',a*b*HF)
        target(T+f'proportions/male-young-{m}-{w}-idealproportions.target',a*b*1.0)
import os as _os
STYLE=_os.environ.get('STYLE','jp')
RACE={'african':.55,'caucasian':.25,'asian':.2} if STYLE!='jp' else {'asian':.68,'caucasian':.32,'african':0}
for r,w in RACE.items():target(T+f'{r}-male-young.target',w)
if STYLE=='jp':
    FT=MR+'targets/'
    for f,w in [('head/head-oval',.45),('head/head-scale-horiz-decr',.28),('chin/chin-width-decr',.4),('chin/chin-prognathism-decr',.2),('chin/chin-bones-decr',.35),
                ('cheek/l-cheek-bones-incr',.3),('cheek/r-cheek-bones-incr',.3),('cheek/l-cheek-volume-decr',.6),('cheek/r-cheek-volume-decr',.6),
                ('nose/nose-scale-horiz-decr',.3),('nose/nose-scale-depth-incr',.3),('nose/nose-hump-decr',.3),('mouth/mouth-trans-backward',.35),('eyes/l-eye-trans-out',.2),('eyes/r-eye-trans-out',.2),('nose/nose-flaring-decr',.35),('nose/nose-point-width-decr',.3),('mouth/mouth-lowerlip-volume-decr',.25),('mouth/mouth-upperlip-volume-decr',.15),
                ('eyebrows/eyebrows-trans-down',.3),('head/head-fat-decr',.6),('head/head-invertedtriangular',.25),('forehead/forehead-temple-decr',.3),('eyes/l-eye-scale-incr',.2),('eyes/r-eye-scale-incr',.2),('eyes/l-eye-height2-incr',.25),('eyes/r-eye-height2-incr',.25),('eyes/l-eye-epicanthus-out',.25),('eyes/r-eye-epicanthus-out',.25),('eyes/l-eye-corner1-down',.15),('eyes/r-eye-corner1-down',.15),('eyes/l-eye-bag-decr',.4),('eyes/r-eye-bag-decr',.4),('eyebrows/eyebrows-angle-up',.2),('neck/neck-scale-horiz-incr',.25)]:
        try:target(FT+f+'.target',w)
        except FileNotFoundError:print('missing',f)
    import json as _j
    for f,w in _j.loads(_os.environ.get('FACEFIT','{}')).items():target(FT+f+'.target',w)
BT=MR+'targets/'
BODY={'torso/torso-muscle-dorsi-incr':.35,'torso/torso-muscle-pectoral-incr':.35,
 'measure/measure-waist-circ-decr':.35,'stomach/stomach-tone-incr':.4 if False else 0,'measure/measure-hips-circ-decr':.25,
 'armslegs/l-upperarm-muscle-incr':.6,'armslegs/r-upperarm-muscle-incr':.6,'armslegs/l-upperarm-shoulder-muscle-incr':.3,'armslegs/r-upperarm-shoulder-muscle-incr':.3,
 'armslegs/l-lowerarm-muscle-incr':.5,'armslegs/r-lowerarm-muscle-incr':.5,'armslegs/l-lowerleg-muscle-incr':.6,'armslegs/r-lowerleg-muscle-incr':.6,
 'armslegs/l-upperleg-muscle-incr':.4,'armslegs/r-upperleg-muscle-incr':.4,'armslegs/upperlegs-height-incr':.25,'armslegs/lowerlegs-height-incr':.15,
 'head/head-scale-vert-decr':.2,'neck/neck-scale-vert-incr':0,'measure/measure-neck-height-incr':.1,'neck/neck-scale-horiz-incr':.2,'torso/torso-vshape-incr':.45,'measure/measure-shoulder-dist-incr':.7,'head/head-scale-horiz-decr':.12,'head/head-scale-depth-decr':.15}
BODY.update(json.loads(_os.environ.get('BODY','{}')))
for f,w in BODY.items():
    if w:
        try:target(BT+f+'.target',w)
        except FileNotFoundError:print('missing',f)
V*=.1  # decimeters -> meters
VG=json.load(open(MP+'mesh_metadata/basemesh_vertex_groups.json'))
def grp(n):
    out=[]
    for a,b in VG[n]:out+=range(a,b+1)
    return out
def cube(n):return V[grp(n)].mean(0)
ground=cube('joint-ground')[1]
V[:,1]-=ground
print('height %.3f m'%V[:13380,1].max())

# ---------- rig ----------
rig=json.load(open(MP+'rigs/standard/rig.cmu_mb.json'))
def jpos(s):
    if s['strategy']=='CUBE':return cube(s['cube_name'])
    if s['strategy']=='MEAN':return V[s['vertex_indices']].mean(0)
    if s['strategy']=='VERTEX':return V[s['vertex_index']]
    raise Exception(s)
order=[];
def visit(n):
    order.append(n)
    for k,b in rig.items():
        if b['parent']==n:visit(k)
visit('Hips')
BI={n:i for i,n in enumerate(order)}
bones=[{'n':n,'p':BI.get(rig[n]['parent'],-1),'h':jpos(rig[n]['head']).round(5).tolist(),'t':jpos(rig[n]['tail']).round(5).tolist()} for n in order]
W=json.load(open(MP+'rigs/standard/weights.cmu_mb.json'))['weights']
vw=[dict() for _ in range(len(V))]
for b,lst in W.items():
    for v,w in lst:vw[v][BI[b]]=vw[v].get(BI[b],0)+w
def top4(v):
    it=sorted(vw[v].items(),key=lambda x:-x[1])[:4];s=sum(w for _,w in it) or 1
    it=[(b,w/s) for b,w in it]+[(0,0)]*(4-len(it));return it
def bw(v,names):return sum(vw[v].get(BI[n],0) for n in names)

# ---------- proportion correction (per-bone scale, skinned blend) ----------
import os
PR=json.loads(os.environ.get('PROP','{}'))
ARMLEN=PR.get('upper',.95);FORE=PR.get('fore',.88);HAND=PR.get('hand',.9);FING=PR.get('fing',.86);FTHK=PR.get('fthk',.0022)
SC={}
for s_ in 'LR':
    S_='Left' if s_=='L' else 'Right'
    SC[S_+'Arm']=(ARMLEN,1.03);SC[S_+'ForeArm']=(FORE,1.06);SC[S_+'Hand']=(HAND,1.04);SC[S_+'FingerBase']=(HAND,1.04)
    SC[S_+'HandFinger1']=(FING,1.0);SC[s_+'Thumb']=(FING,1.0)
oldH={b['n']:np.array(b['h']) for b in bones};oldT={b['n']:np.array(b['t']) for b in bones}
def measure(tag):
    B={b['n']:b for b in bones}
    wr=np.array(B['RightHand']['h']);el=np.array(B['RightForeArm']['h']);sh=np.array(B['RightArm']['h'])
    fv=[v for v in range(13380) if bw(v,['RightHandFinger1','RightFingerBase','RightHand','RThumb'])>.5]
    tip=max(np.linalg.norm(V[v]-wr) for v in fv)
    print(tag,'H %.3f upper %.3f fore %.3f hand(wrist-tip) %.3f  shoulder-tip %.3f  ratios fore/upper %.2f hand/H %.3f'%(V[:13380,1].max(),np.linalg.norm(el-sh),np.linalg.norm(wr-el),tip,np.linalg.norm(el-sh)+np.linalg.norm(wr-el)+tip,np.linalg.norm(wr-el)/np.linalg.norm(el-sh),tip/V[:13380,1].max()))
measure('before')
if SC:
    M={}
    for b in bones:
        n=b['n'];p_=bones[b['p']]['n'] if b['p']>=0 else None
        nh=oldH[n] if p_ is None else M[p_](oldH[n])
        ax=oldT[n]-oldH[n];ax=ax/(np.linalg.norm(ax)+1e-12);sl,sr_=SC.get(n,(1,1))
        A=sr_*np.eye(3)+(sl-sr_)*np.outer(ax,ax)
        M[n]=(lambda nh,A,oh:(lambda x:nh+(x-oh)@A.T))(nh,A,oldH[n])
    NV=np.zeros_like(V)
    for v in range(len(V)):
        ws=vw[v];tot=sum(ws.values())
        if tot<=0:NV[v]=V[v];continue
        acc=np.zeros(3)
        for bi_,w in ws.items():acc+=w*M[order[bi_]](V[v])
        NV[v]=acc/tot
    # thicker fingers: inflate along the vertex normal where the finger bones dominate
    Nn=np.zeros_like(V)
    for fi in range(len(faces)):
        fv,_=faces[fi]
        for i in range(1,len(fv)-1):
            a,b_,c=NV[fv[0]],NV[fv[i]],NV[fv[i+1]];nn=np.cross(b_-a,c-a);Nn[fv[0]]+=nn;Nn[fv[i]]+=nn;Nn[fv[i+1]]+=nn
    Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-12
    for v in range(len(V)):
        f=bw(v,['LeftHandFinger1','RightHandFinger1','LThumb','RThumb'])
        if f>0:NV[v]+=Nn[v]*FTHK*min(1,f*1.3)
    V[:]=NV
    bones=[{'n':n,'p':BI.get(rig[n]['parent'],-1),'h':jpos(rig[n]['head']).round(5).tolist(),'t':jpos(rig[n]['tail']).round(5).tolist()} for n in order]
    measure('after ')
if os.environ.get('MEASURE'):sys.exit()

# ---------- sub-mesh helper ----------
def build(face_ids,offset=None,uvmode='obj',subdiv=0):
    """unique (v,vt) verts, triangulated; normals from welded positions; optional midpoint subdivision"""
    P=V.copy();N=np.zeros_like(V)
    for fi in face_ids:
        fv,_=faces[fi]
        for i in range(1,len(fv)-1):
            a,b,c=P[fv[0]],P[fv[i]],P[fv[i+1]];n=np.cross(b-a,c-a);N[fv[0]]+=n;N[fv[i]]+=n;N[fv[i+1]]+=n
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    # virtual vertices: frozenset of ((v,t),w)
    polys=[[(((v,t),1.0),) for v,t in zip(*faces[fi])] for fi in face_ids]
    def mix(*vs):
        d={}
        for vv in vs:
            for k,w in vv:d[k]=d.get(k,0)+w/len(vs)
        return tuple(sorted(d.items()))
    for _ in range(subdiv):
        out=[]
        for q in polys:
            n=len(q);c=mix(*q);mids=[mix(q[i],q[(i+1)%n]) for i in range(n)]
            for i in range(n):out.append([q[i],mids[i],c,mids[i-1]])
        polys=out
    key={};vl=[];tris=[]
    for q in polys:
        ids=[]
        for vv in q:
            if vv not in key:key[vv]=len(vl);vl.append(vv)
            ids.append(key[vv])
        for i in range(1,len(ids)-1):tris.append((ids[0],ids[i],ids[i+1]))
    pos=np.array([sum(w*P[v] for (v,t),w in vv) for vv in vl]);nrm=np.array([sum(w*N[v] for (v,t),w in vv) for vv in vl]);nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-12
    uv=np.array([sum(w*(VT[t] if t>=0 else np.zeros(2)) for (v,t),w in vv) for vv in vl])
    src=np.array([max(vv,key=lambda x:x[1])[0][0] for vv in vl]);wts=[[(v,w) for (v,t),w in vv] for vv in vl]
    if offset is not None:pos=pos+nrm*offset(src,pos)[:,None]
    return {'src':src,'pos':pos,'nrm':nrm,'uv':uv,'tri':np.array(tris),'wts':wts}

def _cc_step(polys,keepbnd):
    # weld positions by combo key
    def key(c):return tuple(sorted((k,round(w,9)) for k,w in c.items()))
    pid={};pc=[]
    fidx=[]
    for q in polys:
        ids=[]
        for c,_uv in q:
            k=key(c)
            if k not in pid:pid[k]=len(pc);pc.append(c)
            ids.append(pid[k])
        fidx.append(ids)
    def add(d,c,w):
        for k,x in c.items():d[k]=d.get(k,0)+x*w
    fp=[]
    for ids in fidx:
        d={};[add(d,pc[i],1/len(ids)) for i in ids];fp.append(d)
    edges={}
    for f,ids in enumerate(fidx):
        n=len(ids)
        for i in range(n):
            e=tuple(sorted((ids[i],ids[(i+1)%n])));edges.setdefault(e,[]).append(f)
    ep={}
    vf=[[] for _ in pc];ve=[[] for _ in pc]
    for e,fs in edges.items():
        d={}
        if len(fs)==2:
            add(d,pc[e[0]],.25);add(d,pc[e[1]],.25);add(d,fp[fs[0]],.25);add(d,fp[fs[1]],.25)
        else:
            add(d,pc[e[0]],.5);add(d,pc[e[1]],.5)
        ep[e]=d;ve[e[0]].append(e);ve[e[1]].append(e)
    for f,ids in enumerate(fidx):
        for i in ids:vf[i].append(f)
    vp=[]
    for i in range(len(pc)):
        bnd=[e for e in ve[i] if len(edges[e])<2]
        d={}
        if bnd and keepbnd:
            add(d,pc[i],1.)
        elif bnd:
            add(d,pc[i],.75)
            for e in bnd[:2]:
                o=e[1] if e[0]==i else e[0];add(d,pc[o],.125)
        else:
            n=len(ve[i])
            for f in vf[i]:add(d,fp[f],1/n/len(vf[i]))
            for e in ve[i]:add(d,pc[e[0]],1/n/len(ve[i]));add(d,pc[e[1]],1/n/len(ve[i]))
            add(d,pc[i],(n-3)/n)
        vp.append(d)
    out=[]
    for f,(q,ids) in enumerate(zip(polys,fidx)):
        n=len(q);cuv=np.mean([u for _,u in q],0)
        for i in range(n):
            a=ids[i];b=ids[(i+1)%n];z=ids[i-1]
            e1=tuple(sorted((a,b)));e0=tuple(sorted((z,a)))
            out.append([(vp[a],q[i][1]),(ep[e1],(q[i][1]+q[(i+1)%n][1])/2),(fp[f],cuv),(ep[e0],(q[i][1]+q[i-1][1])/2)])
    return [[({k:w for k,w in c.items() if abs(w)>1e-7},u) for c,u in qq] for qq in out]
def build_cc(face_ids,levels=1,fine=None):
    """Catmull-Clark subdivision (positions + skin weights as linear combos of base verts), UVs linear.
    fine(p)->bool: polygons whose centre passes get one more level (boundary of that patch kept fixed: no cracks)."""
    polys=[[({v:1.0},VT[t] if t>=0 else np.zeros(2)) for v,t in zip(*faces[fi])] for fi in face_ids]
    for _ in range(levels):polys=_cc_step(polys,False)
    if fine is not None:
        cen=lambda q:np.mean([sum(w*V[k] for k,w in c.items()) for c,_u in q],0)
        sel=[q for q in polys if fine(cen(q))];rest=[q for q in polys if not fine(cen(q))]
        polys=rest+_cc_step(sel,True)
    # final vertices: unique (pos combo, uv)
    vk={};vl=[];tris=[];P=V
    for q in polys:
        ids=[]
        for c,u in q:
            k=(tuple(sorted((k_,round(w,8)) for k_,w in c.items())),round(float(u[0]),6),round(float(u[1]),6))
            if k not in vk:vk[k]=len(vl);vl.append((c,u))
            ids.append(vk[k])
        tris.append((ids[0],ids[1],ids[2]));tris.append((ids[0],ids[2],ids[3]))
    pos=np.array([sum(w*P[v] for v,w in c.items()) for c,u in vl]);uv=np.array([u for c,u in vl])
    # normals welded by position
    wk={};wid=np.zeros(len(vl),int)
    for i,p_ in enumerate(pos):
        k=tuple(np.round(p_,6));wid[i]=wk.setdefault(k,len(wk))
    N=np.zeros((len(wk),3))
    for a,b,c in tris:
        nn=np.cross(pos[b]-pos[a],pos[c]-pos[a]);N[wid[a]]+=nn;N[wid[b]]+=nn;N[wid[c]]+=nn
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    nrm=N[wid]
    src=np.array([max(c.items(),key=lambda x:x[1])[0] for c,u in vl]);wts=[[(v,w) for v,w in c.items() if w>0] for c,u in vl]
    print('cc verts',len(vl),'tris',len(tris))
    return {'src':src,'pos':pos,'nrm':nrm,'uv':uv,'tri':np.array(tris),'wts':wts}
def pack(m,color=None):
    sk=np.zeros((len(m['src']),4),np.uint8);sw=np.zeros((len(m['src']),4),np.uint8)
    for i,v in enumerate(m['src']):
        if 'wts' in m and len(m['wts'][i])>1:
            d={}
            for vv,ww in m['wts'][i]:
                for b_,x in vw[vv].items():d[b_]=d.get(b_,0)+x*ww
            it=sorted(d.items(),key=lambda x:-x[1])[:4];ss=sum(x for _,x in it) or 1;t=[(b_,x/ss) for b_,x in it]+[(0,0)]*(4-len(it))
        else:t=top4(int(v))
        t=t;w=np.array([x[1] for x in t]);q=np.round(w*255).astype(int);q[0]+=255-q.sum()
        sk[i]=[x[0] for x in t];sw[i]=q
    b64=lambda a:base64.b64encode(a.tobytes()).decode()
    out={'pos':b64(m['pos'].astype(np.float32)),'nrm':b64(np.clip(np.round(m['nrm']*127),-127,127).astype(np.int8)),
         'uv':b64(np.clip(np.round(m['uv']*65535),0,65535).astype(np.uint16)),'idx':b64(m['tri'].astype(np.uint32 if len(m['src'])>65535 else np.uint16).ravel()),'i32':int(len(m['src'])>65535),'sk':b64(sk),'sw':b64(sw),'n':len(m['src'])}
    if color is not None:out['col']=b64(color.astype(np.uint8));out['cn']=int(color.shape[1])
    return out

body_f=[i for i,g in enumerate(fgroup) if g=='body']
tights_f=[i for i,g in enumerate(fgroup) if g=='helper-tights']
hair_f=[i for i,g in enumerate(fgroup) if g=='helper-hair']
J={k:cube(k) for k in ['joint-pelvis','joint-l-knee','joint-r-knee','joint-l-ankle','joint-r-ankle','joint-neck','joint-l-shoulder','joint-r-shoulder','joint-l-eye','joint-r-eye','joint-head','joint-l-upper-leg','joint-spine-1','joint-l-clavicle','joint-r-clavicle']}
for k,v in J.items():print(k,v.round(3))
kneeY=(J['joint-l-knee'][1]+J['joint-r-knee'][1])/2;ankY=(J['joint-l-ankle'][1]+J['joint-r-ankle'][1])/2;pelY=J['joint-pelvis'][1];neckY=J['joint-neck'][1]
shX=abs(J['joint-l-shoulder'][0])
ARM=['LeftArm','LeftForeArm','LeftHand','LeftFingerBase','LeftHandFinger1','LThumb','RightArm','RightForeArm','RightHand','RightFingerBase','RightHandFinger1','RThumb']
TORSO=['LowerBack','Spine','Spine1','Neck','LeftShoulder','RightShoulder','Hips']
def fy(fi):return V[faces[fi][0]][:,1].mean()
def fx(fi):return np.abs(V[faces[fi][0]][:,0]).mean()
def farm(fi):return np.mean([bw(v,ARM) for v in faces[fi][0]])

def drape(m,iters=25,ymin=-1e9,cz=0.0,ymax=1e9):
    """fill concavities (spine hollow, gluteal cleft): cloth hangs across, it does not follow the skin"""
    P=m['pos'];wk={};wid=np.array([wk.setdefault(tuple(np.round(q,5)),len(wk)) for q in P])
    nb=[set() for _ in range(len(wk))]
    for t in m['tri']:
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            a,b=wid[a],wid[b]
            if a!=b:nb[a].add(b);nb[b].add(a)
    U=np.zeros((len(wk),3))
    for i,w in enumerate(wid):U[w]=P[i]
    r=np.hypot(U[:,0],U[:,2]-cz);th=np.arctan2(U[:,2]-cz,U[:,0]);act=(U[:,1]>ymin)&(U[:,1]<ymax)
    for _ in range(iters):
        nr=r.copy()
        for i in range(len(r)):
            if act[i] and nb[i]:nr[i]=max(r[i],.5*r[i]+.5*np.mean(r[list(nb[i])]))
        r=nr
    U[:,0]=r*np.cos(th);U[:,2]=cz+r*np.sin(th)
    m['pos']=U[wid]
    return m

def hang(m,y0,flare=.05,nb=72,cz=0.0,ymin=-9):
    """below y0 the cloth falls straight from the widest ring above (no waist hugging)"""
    P=m['pos'].copy();th=np.arctan2(P[:,2]-cz,P[:,0]);r=np.hypot(P[:,0],P[:,2]-cz);bi=((th+np.pi)/(2*np.pi)*nb).astype(int)%nb
    ring=np.zeros(nb);sel=(P[:,1]>y0-.03)&(P[:,1]<y0+.03)
    for b_ in range(nb):
        q=r[sel&(bi==b_)]
        ring[b_]=q.max() if len(q) else 0
    for _ in range(3):ring=np.maximum(ring,.5*(np.roll(ring,1)+np.roll(ring,-1)))
    lo=P[:,1]<y0;tt=np.clip((y0-P[:,1])/.35,0,1)
    want=ring[bi]*(.97+flare*tt)
    r2=np.where(lo,np.maximum(r,want*(1-np.exp(-tt*8))+r*np.exp(-tt*8)),r)
    r2=r+(r2-r)*np.clip((P[:,1]-ymin)/.16,0,1)
    P[:,0]=r2*np.cos(th);P[:,2]=cz+r2*np.sin(th);m['pos']=P;return m
# jersey (tank top): torso of the tights helper, arm holes cut by arm weight and distance from the body axis
chestY=J['joint-spine-1'][1]
jersey_f=[f for f in tights_f if fy(f)>pelY-.05 and fy(f)<neckY+.02 and farm(f)<.35]
shY=J['joint-l-shoulder'][1]
def jersey_keep(p):
    x,y,z=abs(p[0]),p[1],p[2]
    t=np.clip((shY+.03-y)/.2,0,1);xa=shX*(.5+.62*t**2)
    d_arm=(xa-x) if y>shY-.19 else 1
    front=np.clip((z-.0)/.08,0,1)
    yc=neckY-.035-.075*front*np.exp(-(x/.075)**2)-.02*(x/.09)**2*0
    d_neck=(yc-y)+ .6*max(0,x-.085)
    return np.clip(.5+12*min(d_arm,d_neck),0,1)
# shorts: hips down to above the knee
hemY=kneeY+.11
shorts_f=[f for f in tights_f if fy(f)<pelY+.11 and fy(f)>hemY and farm(f)<.05]
print('jersey faces',len(jersey_f),'shorts faces',len(shorts_f),'hair',len(hair_f))
jer=build(jersey_f,subdiv=1,offset=lambda s,p:.014+.04*np.clip((chestY+.05-p[:,1])/(chestY-pelY),0,1)**1.1*np.clip((p[:,1]-pelY-.03)/.1,0,1))
jer_a=np.array([jersey_keep(sum(w*V[v] for v,w in ww)) for ww in jer['wts']])
keep_t=[t for t in jer['tri'] if jer_a[t].max()>=.05];used=sorted({int(v) for t in keep_t for v in t});remap={v:i for i,v in enumerate(used)}
jer={'src':jer['src'][used],'pos':jer['pos'][used],'nrm':jer['nrm'][used],'uv':jer['uv'][used],'wts':[jer['wts'][i] for i in used],'tri':np.array([[remap[int(v)] for v in t] for t in keep_t])};jer_a=jer_a[used]
jer=drape(jer,iters=25,ymax=chestY+.02)
jer=hang(jer,chestY-.02,flare=.0,ymin=pelY+.05)
sho=drape(build(shorts_f,lambda s,p:.016+.045*np.clip((pelY-.03-p[:,1])/(pelY-hemY),0,1)**1.1,subdiv=1),iters=20,ymin=pelY-.12)
# keep the jersey hem over the shorts: tuck nothing, just let it hang; shorts waistband sits above
# short hair: a thin shell over the scalp of the body mesh (the helper hair is long hair)
eY=J['joint-l-eye'][1];eZ=J['joint-l-eye'][2];hc=J['joint-head']
HZC=eZ-.085
_TH=np.array([0,.55,.95,1.05,1.18,1.35,1.75,2.3,np.pi])
_YH=np.array([.054,.064,.024,-.022,-.018,.036,.032,-.03,-.072])-np.array([.012,.012,.008,.004,.004,.006,.006,.006,.006])
def hdens(P):
    """smooth analytic hairline: density 0..1 for points on the head"""
    P=np.atleast_2d(P);th=np.abs(np.arctan2(P[:,0],P[:,2]-HZC))
    yh=eY+np.interp(th,_TH,_YH)
    t=np.clip((P[:,1]-yh+.004)/.014,0,1);return t*t*(3-2*t)
def scalp(fi):
    P=V[faces[fi][0]]
    return P[:,1].min()>eY-.13 and hdens(P).max()>.01
hair_f=[f for f in body_f if V[faces[f][0]][:,1].min()>1.4 and scalp(f)]
hair=build(hair_f,lambda s,p:np.full(len(p),.0028),subdiv=1)

# ---------- hair: strand cards grown over the scalp (medium layered cut, fringe to the brows) ----------
def make_hair_cards(N=5200,seed=3):
    """natural medium cut: volume on top, fringe falling to the brows, sides over the ear tops, nape covered"""
    import trimesh
    R=np.random.default_rng(seed)
    headF=[f for f in body_f if V[faces[f][0]][:,1].min()>eY-.2]
    tris=[]
    for f in headF:
        fv=faces[f][0]
        for i in range(1,len(fv)-1):tris.append((fv[0],fv[i],fv[i+1]))
    head=trimesh.Trimesh(V,np.array(tris),process=False)
    sc=[]
    for f in hair_f:
        fv=faces[f][0]
        for i in range(1,len(fv)-1):sc.append((fv[0],fv[i],fv[i+1]))
    scalpM=trimesh.Trimesh(V,np.array(sc),process=False)
    roots,fi=trimesh.sample.sample_surface_even(scalpM,N*4,seed=seed);ok=(hdens(roots)>.8);roots=roots[ok][:N];fi=fi[ok][:N];rn=scalpM.face_normals[fi];N=len(roots)
    PQ=trimesh.proximity.ProximityQuery(head)
    partX=.035
    crown=np.array([0,eY+.115,eZ-.1])
    pos=[];uv=[];tri=[];nrm=[];base=0;cols=[]
    G=np.array([0,-1.,0])
    for k in range(N):
        p=roots[k].copy();n=rn[k]
        front=p[2]>eZ-.05 and p[1]>eY+.02;top=p[1]>eY+.07 and not front;back=p[2]<eZ-.095
        sideburn=abs(p[0])>.058 and p[1]<eY+.03 and not back
        sx=1. if p[0]>partX else -1.
        if sideburn:continue
        if front:
            d=np.array([.55 if p[0]>partX else -.25,-.15,1.0])
        elif top:
            d=np.array([sx*.75,.1,.35 if p[2]>eZ-.09 else -.55])
        else:
            d=p-crown;d[1]=-abs(d[1])*.6
        d=d-n*np.dot(d,n)*.7;d/=np.linalg.norm(d)+1e-9
        rr=0.85+0.3*R.random()
        if front:L=.085*rr
        elif top:L=.105*rr
        elif sideburn:L=.035*rr
        elif back:L=.085*rr
        else:L=.075*rr
        lay=(.011+.006*R.random()) if top else (.007+.004*R.random()) if front else (.0045+.0025*R.random())
        segs=8;pts=[p+n*.001];dirv=d.copy()
        for i in range(segs):
            t=(i+1)/segs
            dirv=dirv+G*(.04+.4*t)*(.25 if (top or front) else .45);dirv/=np.linalg.norm(dirv)
            q=pts[-1]+dirv*L/segs
            cp,_,tid=PQ.on_surface([q]);cp=cp[0];nn=head.face_normals[tid[0]]
            sd=np.dot(q-cp,nn);want=lay*(.35+.65*min(1,t*2.2))
            q=q+nn*(want-sd)
            if q[2]>eZ-.035 and q[1]<eY+.034:q[1]=eY+.034+(q[1]-eY-.034)*.0;q[2]+=.002
            pts.append(q)
        pts=np.array(pts)
        w0=.008+.005*R.random();br_=.88+.18*R.random()
        for i,q in enumerate(pts):
            t=i/segs;tg=pts[min(i+1,segs)]-pts[max(i-1,0)];tg/=np.linalg.norm(tg)+1e-9
            cp,_,tid=PQ.on_surface([q]);nn=head.face_normals[tid[0]]
            side=np.cross(tg,nn);side/=np.linalg.norm(side)+1e-9
            w=w0*(1-.55*t)
            for sgn in(-1,1):
                pos.append(q+side*w*sgn);uv.append([(sgn+1)/2*.25+(k%4)*.25,t]);nrm.append(nn);cols.append(br_*(.7+.3*t))
        for i in range(segs):
            a=base+2*i;tri+=[(a,a+1,a+2),(a+1,a+3,a+2)]
        base+=2*(segs+1)
    nrm=np.array(nrm);nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)
    print('hair cards',N,'tris',len(tri))
    return {'src':np.zeros(len(pos),int),'pos':np.array(pos),'nrm':nrm,'uv':np.array(uv),'tri':np.array(tri),'col':np.array(cols)}
hairc=None
# shoes: the foot below the ankle, inflated, with a flat sole
foot_f=[f for f in body_f if V[faces[f][0]][:,1].max()<ankY+.045]
SOLE=.022
def shoe_off(s,p):return np.full(len(p),.011)
# shoes: a closed hull sized from each foot (slices heel->toe), weighted from the nearest foot vertex
def make_shoe(side):
    fvs=np.array(sorted({v for f in foot_f for v in faces[f][0] if np.sign(V[v][0])==side}))
    P=V[fvs];z0,z1=P[:,2].min()-.012,P[:,2].max()+.016;NS,NR=26,28
    rings=[];
    for i in range(NS):
        t=i/(NS-1);z=z0+(z1-z0)*t
        sel=P[np.abs(P[:,2]-z)<.02]
        if len(sel)<3:sel=P[np.argsort(np.abs(P[:,2]-z))[:8]]
        xm=(sel[:,0].min()+sel[:,0].max())/2;hw=(sel[:,0].max()-sel[:,0].min())/2+.012
        top=min(sel[:,1].max()+.014,ankY+.05)
        if t<.42:top=max(top,ankY+.05-.02*t)   # collar around the ankle
        # round the toe and heel
        k=min(t/.07,(1-t)/.16,1);k=math.sqrt(max(0,1-(1-k)**2))
        hw*=.35+.65*k;h=(top+SOLE)*(.45+.55*k)
        ring=[]
        for j in range(NR):
            a=2*math.pi*j/NR;c,s_=math.cos(a),math.sin(a)
            px=xm+hw*np.sign(c)*abs(c)**.55;py=-SOLE+h*(.5+.5*np.sign(s_)*abs(s_)**(.5 if s_<0 else .9))
            ring.append([px,py,z])
        rings.append(ring)
    R=np.array(rings).reshape(-1,3)
    tri=[]
    for i in range(NS-1):
        for j in range(NR):
            a_=i*NR+j;b_=i*NR+(j+1)%NR;c_=(i+1)*NR+j;d_=(i+1)*NR+(j+1)%NR;tri+=[(a_,c_,b_),(b_,c_,d_)] if side>0 else [(a_,b_,c_),(b_,d_,c_)]
    ca=len(R);cb=ca+1;R=np.vstack([R,R[:NR].mean(0),R[-NR:].mean(0)])
    for j in range(NR):
        a_=j;b_=(j+1)%NR;tri.append((ca,b_,a_) if side>0 else (ca,a_,b_));a_=(NS-1)*NR+j;b_=(NS-1)*NR+(j+1)%NR;tri.append((cb,a_,b_) if side>0 else (cb,b_,a_))
    # nearest foot vertex for skin weights
    src=np.array([fvs[np.argmin(((P-q)**2).sum(1))] for q in R])
    tri=np.array(tri);N=np.zeros_like(R)
    for t in tri:
        n=np.cross(R[t[1]]-R[t[0]],R[t[2]]-R[t[0]]);N[t]+=n
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    if np.mean(np.sum(N*(R-R.mean(0)),1))<0:N=-N;tri=tri[:,::-1]
    return R,N,src,tri
parts=[make_shoe(1),make_shoe(-1)];off=0;Rs=[];Ns=[];Ss=[];Ts=[]
for R_,N_,S_,T_ in parts:Rs.append(R_);Ns.append(N_);Ss.append(S_);Ts.append(T_+off);off+=len(R_)
shoe={'pos':np.vstack(Rs),'nrm':np.vstack(Ns),'src':np.concatenate(Ss),'uv':np.zeros((off,2)),'tri':np.vstack(Ts)}
pp=shoe['pos']
yl=pp[:,1]
col=np.where((yl<-SOLE+.014)[:,None],[[55,55,58]],np.where((yl<-SOLE+.03)[:,None],[[250,250,248]],[[236,236,232]]))
print('shoe verts',len(pp))
body=build_cc(body_f,1,fine=lambda p:p[1]>J['joint-neck'][1]+.01)


# ---------- ambient occlusion, baked per vertex (rest pose) ----------
import trimesh
def tm(m):return trimesh.Trimesh(m['pos'],m['tri'],process=False)
occ=trimesh.util.concatenate([tm(body),tm(jer),tm(sho),tm({'pos':shoe['pos'],'tri':shoe['tri']})])
from trimesh.ray.ray_pyembree import RayMeshIntersector
RI=RayMeshIntersector(occ)
def bake(m,nr=40,dist=.22,k=1.0):
    P=m['pos'];N=m['nrm'];n=len(P)
    # cosine-weighted directions in a fixed tangent frame per vertex
    u=rng.random((nr,2));r=np.sqrt(u[:,0]);ph=2*np.pi*u[:,1];loc=np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-u[:,0])],1)
    a=np.where(np.abs(N[:,0:1])<.9,np.array([[1,0,0]]),np.array([[0,1,0]]));T=np.cross(N,a);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;Bt=np.cross(N,T)
    occl=np.zeros(n)
    for j in range(nr):
        d=T*loc[j,0]+Bt*loc[j,1]+N*loc[j,2]
        o=P+N*.0015
        hit=RI.intersects_first(o,d)
        hitm=hit>=0
        if hitm.any():
            loc_,idx_ray,_=RI.intersects_location(o[hitm],d[hitm],multiple_hits=False)
            dd=np.full(hitm.sum(),np.inf);dd[idx_ray]=np.linalg.norm(loc_-o[hitm][idx_ray],axis=1)
            w=np.clip(1-dd/dist,0,1)**.7;occl[np.where(hitm)[0]]+=w
    ao=1-k*occl/nr
    return np.clip(ao,0,1)
import time;t0=time.time()
def bake2(m,nr):
    a=bake(m,nr);b=bake({'pos':m['pos'],'nrm':-m['nrm']},nr);return np.maximum(a,b)
def msmooth(m,a,it=6):
    P=m['pos'];wk={};wid=np.array([wk.setdefault(tuple(np.round(q,5)),len(wk)) for q in P])
    A=np.zeros(len(wk));C=np.zeros(len(wk));np.add.at(A,wid,a);np.add.at(C,wid,1);A/=C
    e=np.concatenate([m['tri'][:,[0,1]],m['tri'][:,[1,2]],m['tri'][:,[2,0]]]);e=wid[e];e=e[e[:,0]!=e[:,1]]
    for _ in range(it):
        S=np.zeros(len(wk));K=np.zeros(len(wk));np.add.at(S,e[:,0],A[e[:,1]]);np.add.at(K,e[:,0],1);np.add.at(S,e[:,1],A[e[:,0]]);np.add.at(K,e[:,1],1)
        A=.4*A+.6*S/np.maximum(K,1)
    return A[wid]
AO={'body':.3+.7*msmooth(body,bake(body)),'jer':bake2(jer,24),'sho':np.where(sho['pos'][:,1]>pelY-.06,np.maximum(bake2(sho,24),.8),bake2(sho,24)),'hair':bake(hair,16),'shoe':bake({'pos':shoe['pos'],'nrm':shoe['nrm']},24)}
print('ao bake s',round(time.time()-t0,1),{k:(round(v.min(),2),round(v.mean(),2)) for k,v in AO.items()})
def aocol(a,gamma=1.0):v=np.round(255*np.clip(a,0,1)**gamma).astype(np.uint8);return np.stack([v,v,v],1)

# ---------- eyes (MakeHuman low-poly eye proxy, fitted with its mhclo) ----------
def mhclo(path):
    L=[l.split() for l in open(path) if l.strip() and l[0]!='#'];refs=[];sc={};
    i=0
    while i<len(L):
        a=L[i]
        if a[0] in('x_scale','y_scale','z_scale'):sc[a[0][0]]=(int(a[1]),int(a[2]),float(a[3]))
        if a[0]=='obj_file':obj=a[1]
        if a[0]=='verts':
            i+=1
            while i<len(L):
                if L[i][0][0].isdigit() and len(L[i]) in(1,9):refs.append(L[i])
                elif L[i][0] in('material','name','tag'):pass
                else:break
                i+=1
            continue
        i+=1
    return obj,refs,sc
obj,refs,sc=mhclo(MR+'eyes/low-poly/low-poly.mhclo')
scale=[abs(V[sc[a][0]][k]-V[sc[a][1]][k])/(sc[a][2]*.1) for k,a in enumerate('xyz')]
ep=[];
for r in refs:
    if len(r)==1:ep.append(V[int(r[0])])
    else:
        i3=[int(x) for x in r[:3]];w3=[float(x) for x in r[3:6]];o=np.array([float(x) for x in r[6:9]])*.1*np.array(scale)
        ep.append(sum(w*V[i] for i,w in zip(i3,w3))+o)
ep=np.array(ep)
ev=[];evt=[];ef=[]
for l in open(MR+'eyes/low-poly/'+obj):
    if l.startswith('vt '):evt.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('f '):ef.append([tuple(int(y)-1 for y in t.split('/')[:2]) for t in l.split()[1:]])
key={};pos=[];uv=[];tri=[]
for f in ef:
    ids=[]
    for v,t in f:
        if (v,t) not in key:key[(v,t)]=len(pos);pos.append(ep[v]);uv.append(evt[t])
        ids.append(key[(v,t)])
    for i in range(1,len(ids)-1):tri.append((ids[0],ids[i],ids[i+1]))
pos=np.array(pos);
# normals: radial from each eyeball centre
cen=np.where((pos[:,0]>0)[:,None],pos[pos[:,0]>0].mean(0),pos[pos[:,0]<=0].mean(0));nrm=pos-cen;nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)
eyes={'src':np.full(len(pos),int(grp('helper-l-eye')[0])),'pos':pos,'nrm':nrm,'uv':np.array(uv),'tri':np.array(tri)}
# eye vertices follow the head only
headI=BI['Head']
def pack_rigid(m,bone,color=None):
    o=pack(m,color);del o['sk'];del o['sw'];o['rigid']=int(bone);return o

# ---------- skin texture, painted in UV space ----------
S=2048
def uvpoly(fi,img_draw,fill):
    fv,ft=faces[fi];pts=[(VT[t][0]*S,(1-VT[t][1])*S) for t in ft];img_draw.polygon(pts,fill=fill)
base=np.array([112,72,50],float) if STYLE!='jp' else np.array([204,160,132],float)
noise=rng.normal(0,1,(S//8,S//8));noise=np.array(Image.fromarray(((noise*20)+128).clip(0,255).astype(np.uint8)).resize((S,S),Image.BICUBIC),float)/128-1
fine=rng.normal(0,1,(S,S))*.5
tex=np.ones((S,S,3))*base;tex*=(1+.05*noise[...,None]+.015*fine[...,None])
def mask(n):return np.array(Image.open(MP+'textures/mpfb_'+n+'.jpg').convert('L').resize((S,S),Image.BILINEAR),float)/255
lips=mask('lips');tex=tex*(1-lips[...,None]*.3)+lips[...,None]*(np.array([75,40,36]) if STYLE!='jp' else np.array([160,92,86]))*.3
eyel=mask('eyelids');tex*=1-eyel[...,None]*.12
nails=np.maximum(mask('fingernails'),mask('toenails'));tex=tex*(1-nails[...,None]*.55)+nails[...,None]*np.array([190,150,135])*.55
# eyebrows: an analytic tapered, arched band evaluated on the 3D surface and splatted into UV space
brA=np.zeros((S,S))
def brow_d(p,e,sx):
    d=p-e;out=d[:,0]*sx;t=np.clip((out+.013)/.047,0,1)
    yc=.0145+.0035*np.sin(np.pi*np.clip(t*1.1,0,1))-.003*t*t
    th=.0068*(1-.45*t)+.001
    v=np.clip(1-np.abs(d[:,1]-yc)/th,0,1)**.8
    v*=np.clip((out+.015)/.006,0,1)*np.clip((.035-out)/.006,0,1)*(d[:,2]>-.014)
    return v*(1-.35*t)
G=np.array([(i/14,j/14) for i in range(15) for j in range(15) if i+j<=14])
for side in('l','r'):
    e=J[f'joint-{side}-eye'];sx=np.sign(e[0])
    for fi in body_f:
        fv,ft=faces[fi];P=V[fv]
        if np.linalg.norm(P.mean(0)-e-np.array([0,.015,0]))>.06:continue
        for k in range(1,len(fv)-1):
            ii=[0,k,k+1];A=P[ii];T=np.array([VT[ft[q]] for q in ii])
            w=np.stack([1-G[:,0]-G[:,1],G[:,0],G[:,1]],1);p=w@A;uv=w@T
            v=brow_d(p,e,sx)
            px=np.clip((uv[:,0]*S).astype(int),0,S-1);py=np.clip(((1-uv[:,1])*S).astype(int),0,S-1)
            np.maximum.at(brA,(py,px),v)
# upper lash line: a dark band along the upper lid margin
for side in('l','r'):
    e=J[f'joint-{side}-eye'];sx=np.sign(e[0])
    for fi in body_f:
        fv,ft=faces[fi];P=V[fv]
        if np.linalg.norm(P.mean(0)-e)>.03:continue
        for k in range(1,len(fv)-1):
            ii=[0,k,k+1];A=P[ii];T_=np.array([VT[ft[q]] for q in ii])
            w=np.stack([1-G[:,0]-G[:,1],G[:,0],G[:,1]],1);p=w@A;uv=w@T_
            d=p-e;ox=d[:,0]*sx;r=np.sqrt((ox/.0155)**2+((d[:,1]+.0005)/.0085)**2)
            v=np.clip(1-np.abs(r-1.08)/.12,0,1)*(d[:,1]>-.001)*(d[:,2]>0)*np.clip((ox+.016)/.008,0,1)
            px=np.clip((uv[:,0]*S).astype(int),0,S-1);py=np.clip(((1-uv[:,1])*S).astype(int),0,S-1)
            np.maximum.at(brA,(py,px),v*.9)
br=np.array(Image.fromarray((brA*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.6)),float)/255
hs=np.array(Image.fromarray((rng.random((S,S))*255).astype(np.uint8)).resize((S,S//6)).resize((S,S),Image.BICUBIC),float)/255
streak=np.array(Image.fromarray((rng.random((S,S))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)),float)/255
bm=np.clip(br*(.85+.3*hs),0,1);tex=tex*(1-bm[...,None]*.96)+bm[...,None]*np.array([18,14,12])*.96
# stubble under the hair shell so the hairline and fade read as real hair
hm=Image.new('L',(S,S),0);hd=ImageDraw.Draw(hm)
for fi in hair_f:uvpoly(fi,hd,int(255*hdens(V[faces[fi][0]]).mean()))
hm=np.array(hm.filter(ImageFilter.GaussianBlur(2.5)),float)/255*(.75+.25*streak)
tex=tex*(1-hm[...,None]*.7)+hm[...,None]*np.array([24,18,15])*.7
# socks: lower leg band painted white over the skin
sk=Image.new('L',(S,S),0);sd=ImageDraw.Draw(sk)
for fi in body_f:
    y=fy(fi)
    if ankY-.02<y<ankY+.12:uvpoly(fi,sd,255)
sk=np.array(sk.filter(ImageFilter.GaussianBlur(.8)),float)/255
knit=(np.sin(np.arange(S)[None,:]*1.9)*.5+.5)*.06
tex=tex*(1-sk[...,None])+sk[...,None]*(np.array([236,234,229])*(1-knit[...,None]))
img=Image.fromarray(tex.clip(0,255).astype(np.uint8));
def uri(im,q=82):
    b=io.BytesIO();im.save(b,'JPEG',quality=q);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
eyeimg=Image.open(MR+'eyes/materials/brown_eye.png').convert('RGB').resize((256,256),Image.LANCZOS)
_e=np.array(eyeimg,float);_m=(_e[...,0]-_e[...,2])>22;_e[_m]*=np.array([.4,.42,.47]);eyeimg=Image.fromarray(_e.clip(0,255).astype(np.uint8))
img.save(H+'mh/skin_preview.png')
if os.environ.get('DUMP'):
    import pickle;pickle.dump({'V':V,'faces':faces,'VT':VT,'fgroup':fgroup,'img':np.array(img),'eyeL':J['joint-l-eye'],'eyeR':J['joint-r-eye']},open(H+'fit/dump.pkl','wb'));print('dumped');sys.exit(0)
# fabric texture for jersey/shorts (mesh knit), grey so the material colour tints it
fab=np.array(Image.fromarray((rng.random((256,256))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)),float)
yy,xx=np.mgrid[0:256,0:256];fab=200+((fab-128)*.25)-18*((np.sin(xx*1.6)*np.sin(yy*1.6))>.4)
fabimg=Image.fromarray(fab.clip(0,255).astype(np.uint8)).convert('RGB')

# hair shell alpha: the analytic hairline density
dens=hdens(hair['pos'])
hcol=np.concatenate([aocol(AO['hair']),np.round(255*np.clip(dens,0,1)).astype(np.uint8)[:,None]],1)
scol=(col*AO['shoe'][:,None]**1.2).round().astype(np.uint8)
# ---------- hair: MakeHuman CC0 hair proxies (mesh + alpha texture), fitted with their mhclo ----------
HA=H+'mhassets/sim/characters/visuals/make_human/items/hair/'
def fit_proxy(dirn,name):
    obj,refs,sc=mhclo(dirn+name+'.mhclo')
    scale=[abs(V[sc[a_][0]][k]-V[sc[a_][1]][k])/(sc[a_][2]*.1) if a_ in sc else None for k,a_ in enumerate('xyz')];_m=np.mean([x for x in scale if x]);scale=[x or _m for x in scale]
    ep=[]
    for r in refs:
        if len(r)==1:ep.append(V[int(r[0])])
        else:
            i3=[int(x) for x in r[:3]];w3=[float(x) for x in r[3:6]];o=np.array([float(x) for x in r[6:9]])*.1*np.array(scale)
            ep.append(sum(w*V[i] for i,w in zip(i3,w3))+o)
    ep=np.array(ep);evt=[];ef=[]
    if os.environ.get('FRINGE','1')=='1':
        import trimesh
        eZ_=J['joint-l-eye'][2]
        hf=[f for f in body_f if V[faces[f][0]][:,1].min()>eY-.25]
        tr=[]
        for f in hf:
            fv=faces[f][0]
            for i in range(1,len(fv)-1):tr.append((fv[0],fv[i],fv[i+1]))
        hm_=trimesh.Trimesh(V,np.array(tr),process=False)
        cpt=np.array([0,eY+.03,eZ_-.09])
        # volume: push everything a little away from the head centre
        dv=ep-cpt;vk=np.clip((ep[:,1]-(eY+.05))/.06,0,1)-.5*np.clip((eY+.04-ep[:,1])/.05,0,1)*(np.abs(ep[:,0])>.06);ep=ep+dv/np.linalg.norm(dv,axis=1,keepdims=True)*float(os.environ.get('HVOL','.012'))*vk[:,None]
        # fringe: front strands fall to the brows
        fz=np.clip((ep[:,2]-(eZ_-.07))/.05,0,1);fy=np.clip((eY+.17-ep[:,1])/.08,0,1)
        xs=ep[:,0];jag=.45+.55*np.abs(np.sin(xs*190+.7))**.7*(0.85+.15*np.sin(xs*411))
        drop=float(os.environ.get('HDROP','.042'))*fz*fy**1.3*jag*(1-.45*np.clip(np.abs(xs)/.075,0,1))
        ep[:,1]-=drop;ep[:,2]+=drop*.3
        lo=eY+.02+.01*np.clip(np.abs(xs)/.05,0,1);m_=ep[:,2]>eZ_-.03;ep[m_,1]=np.maximum(ep[m_,1],lo[m_]-.004*np.abs(np.sin(xs[m_]*140)))
        cp,dd,tid=trimesh.proximity.closest_point(hm_,ep);nn=hm_.face_normals[tid];sd=np.einsum('ij,ij->i',ep-cp,nn)
        ep=ep+nn*np.clip(.004-sd,0,None)[:,None]
    for l in open(dirn+obj):
        if l.startswith('vt '):evt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):ef.append([tuple(int(y)-1 for y in t.split('/')[:2]) for t in l.split()[1:]])
    key={};pos=[];uv=[];tri=[]
    for f in ef:
        ids=[]
        for v,t in f:
            if (v,t) not in key:key[(v,t)]=len(pos);pos.append(ep[v]);uv.append(evt[t])
            ids.append(key[(v,t)])
        for i in range(1,len(ids)-1):tri.append((ids[0],ids[i],ids[i+1]))
    pos=np.array(pos);tri=np.array(tri)
    import trimesh
    tmh=trimesh.Trimesh(pos,tri,process=False);nrm=np.array(tmh.vertex_normals)
    # point normals away from the head centre (cards are double sided)
    hcn=np.array([0,eY+.04,eZ-.09]);flip=np.sum(nrm*(pos-hcn),1)<0;nrm[flip]*=-1
    headF=[f for f in body_f if V[faces[f][0]][:,1].min()>eY-.25]
    tr=[]
    for f in headF:
        fv=faces[f][0]
        for i in range(1,len(fv)-1):tr.append((fv[0],fv[i],fv[i+1]))
    hm=trimesh.Trimesh(V,np.array(tr),process=False)
    _,d,_=trimesh.proximity.closest_point(hm,pos)
    m={'src':np.zeros(len(pos),int),'pos':pos,'nrm':nrm,'uv':np.array(uv),'tri':tri}
    sh=np.clip(d/.025,0,1);c=np.round(255*(.55+.45*sh)).astype(np.uint8)
    pk=pack_rigid(m,headI,np.stack([c,c,c],1))
    pk['hw']=base64.b64encode(np.round(255*np.clip((d-.004)/.06,0,1)).astype(np.uint8).tobytes()).decode()
    im=Image.open(dirn+name+'_diffuse.png').convert('RGBA').resize((1024,1024),Image.LANCZOS)
    ar=np.array(im,float);al=ar[...,3:]/255.
    # bleed: fill the colour of transparent texels with the surrounding hair colour (no light fringes when blended)
    from PIL import ImageFilter as _IF
    num=np.array(Image.fromarray((ar[...,:3]*al).astype(np.uint8)).filter(_IF.GaussianBlur(6)),float);den=np.array(Image.fromarray((al[...,0]*255).astype(np.uint8)).filter(_IF.GaussianBlur(6)),float)[...,None]/255.
    fill=num/np.maximum(den,1e-3);med=np.median(ar[...,:3][al[...,0]>.8],0)
    fill=np.where(den>.02,fill,med);ar[...,:3]=ar[...,:3]*al+fill*(1-al)
    im=Image.fromarray(ar.clip(0,255).astype(np.uint8),'RGBA')
    b=io.BytesIO();im.save(b,'WEBP',quality=88);pk['tex']='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
    print('hair proxy',name,len(pos),'verts',len(tri),'tris','tex KB',len(b.getvalue())//1024)
    return pk
HAIRS=[h for h in os.environ.get('HAIRS','short02').split(',') if h]
hprox={'hp_'+h:fit_proxy(HA+h+'/',h) for h in HAIRS}
out={'bones':bones,'meshes':{'body':pack(body,aocol(AO['body'])),'jersey':pack(jer,aocol(AO['jer'])),'shorts':pack(sho,aocol(AO['sho'])),'hair':pack(hair,hcol),'shoes':pack(shoe,scol),'eyes':pack_rigid(eyes,headI),**hprox},
     'tex':{'skin':uri(img,80),'eye':uri(eyeimg,80),'fab':uri(fabimg,70)},
     'info':{'hemY':float(hemY),'chestY':float(chestY),'eY':float(eY),'shX':float(shX),'shY':float(shY),'neckY':float(neckY),'pelY':float(pelY),'ankY':float(ankY),'sole':SOLE}}
s=json.dumps(out,separators=(',',':'))
open(H+'mh/human.json','w').write(s);print('json KB',len(s)//1024)
