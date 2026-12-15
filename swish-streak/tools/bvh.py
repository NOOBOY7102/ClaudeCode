import numpy as np, sys, re
def parse(path):
    txt=open(path).read().split('MOTION')
    hier=txt[0].split(); i=0; joints=[]; stack=[]; 
    while i<len(hier):
        t=hier[i]
        if t in('ROOT','JOINT'):
            joints.append({'name':hier[i+1],'parent':stack[-1] if stack else -1,'offset':None,'ch':[]}); cur=len(joints)-1; i+=2
        elif t=='End':
            joints.append({'name':joints[stack[-1]]['name']+'_end','parent':stack[-1],'offset':None,'ch':[]}); cur=len(joints)-1; i+=2
        elif t=='{': stack.append(cur); i+=1
        elif t=='}': stack.pop(); i+=1
        elif t=='OFFSET': joints[cur]['offset']=np.array(list(map(float,hier[i+1:i+4]))); i+=4
        elif t=='CHANNELS': n=int(hier[i+1]); joints[cur]['ch']=hier[i+2:i+2+n]; i+=2+n
        else: i+=1
    m=txt[1].split('\n'); nf=int(m[1].split()[1]); ft=float(m[2].split()[2])
    data=np.array([list(map(float,l.split())) for l in m[3:3+nf] if l.strip()])
    return joints,data,ft
def rot(axis,a):
    a=np.radians(a); c,s=np.cos(a),np.sin(a)
    if axis=='X': return np.array([[1,0,0],[0,c,-s],[0,s,c]])
    if axis=='Y': return np.array([[c,0,s],[0,1,0],[-s,0,c]])
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def fk(joints,data):
    nf=len(data); nj=len(joints); P=np.zeros((nf,nj,3)); 
    for f in range(nf):
        k=0; Rs=[None]*nj
        for j,J in enumerate(joints):
            R=np.eye(3); t=J['offset'].copy()
            for c in J['ch']:
                v=data[f,k]; k+=1
                if c.endswith('position'): t[{'X':0,'Y':1,'Z':2}[c[0]]]=v if J['parent']<0 else t[{'X':0,'Y':1,'Z':2}[c[0]]]
                else: R=R@rot(c[0],v)
            if J['parent']<0: Rs[j]=R; P[f,j]=t
            else:
                p=J['parent']; P[f,j]=P[f,p]+Rs[p]@J['offset']; Rs[j]=Rs[p]@R
    return P
if __name__=='__main__':
    for path in sys.argv[1:]:
        J,D,ft=parse(path); names=[j['name'] for j in J]
        P=fk(J,D[::4])
        ix={n:i for i,n in enumerate(names)}
        hy=P[:,ix['Hips'],1]; rh=P[:,ix['RightHand'],1]; hd=P[:,ix['Head'],1]; lfoot=P[:,ix['LeftFoot'],1]
        above=(rh-hd); 
        print(path.split('/')[-1], 'frames',len(D),'ft',ft,'hipY %.1f..%.1f'%(hy.min(),hy.max()),'max hand-head %.1f'%above.max(),'frames hand>head',int((above>3).sum()),'max foot %.1f min %.1f'%(lfoot.max(),lfoot.min()))
