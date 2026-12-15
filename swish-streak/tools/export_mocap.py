import json,sys,numpy as np
sys.path.insert(0,'tools');from bvh import parse,fk
J,D,ft=parse('mocap/124_05.bvh');names=[j['name'] for j in J];ix={n:i for i,n in enumerate(names)}
S=.056444;P=fk(J,D[300:481:2])*S
h=P[:,ix['Hips']];d=h[-1]-h[0];f=np.array([d[0],0,d[2]]);f/=np.linalg.norm(f);u=np.array([0,1,0.]);r=np.cross(f,u);r/=np.linalg.norm(r)
keep=[n for n in names if not n.endswith('_end') or n=='Head_end']
out=[]
for k in range(len(P)):
  row=[]
  for n in keep:
    p=P[k,ix[n]]-P[k,ix['Hips']];row+= [round(float(p@r),4),round(float(p@u),4),round(float(p@f),4)]
  out.append(row)
old=json.load(open('mocap/shot.json'))
print(keep)
oi=old['names'].index('RightHand');ni=keep.index('RightHand');print(old['f'][40][oi*3:oi*3+3],out[40][ni*3:ni*3+3])
json.dump({'fps':60,'start':300,'names':keep,'f':out},open('mocap/shot2.json','w'),separators=(',',':'))
