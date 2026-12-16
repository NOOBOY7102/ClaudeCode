import wave,numpy as np,json,base64
SR=32000
def load(p):
    w=wave.open(p);x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768;sr=w.getframerate()
    n=int(len(x)*SR/sr);return np.interp(np.arange(n)*sr/SR,np.arange(len(x)),x)
def hp(x,fc=40):
    a=np.exp(-2*np.pi*fc/SR);y=np.zeros_like(x);p=0;q=0
    for i,v in enumerate(x):p=a*(p+v-q);q=v;y[i]=p
    return y
def cut(x,t,L,pre=.004,fade=.06,search=.03):
    i0=int((t-search)*SR);seg=np.abs(x[max(0,i0):i0+int(.08*SR)]);m=seg.max()
    on=max(0,i0)+np.argmax(seg>m*.2);a=on-int(pre*SR);y=x[a:a+int(L*SR)].copy()
    r=int(.002*SR);y[:r]*=np.linspace(0,1,r);f=int(fade*SR);y[-f:]*=np.linspace(1,0,f)**2
    return y
def norm(y,db=-1):return y/np.abs(y).max()*10**(db/20)
SRC={k:load(f'wav/{k}.wav') for k in ['461118_9589340','262507_3719168','262506_3719168','244348_4468535','324247_4157407','518048_3663300','88502_357009','sfx100v2_footstep_wood_01','sfx100v2_footstep_wood_02','sfx100v2_footstep_wood_03']}
for k in SRC:SRC[k]=hp(SRC[k])
B={}
B['floor']=[norm(cut(SRC['461118_9589340'],t,.55)) for t in [.170,.888,1.541,2.185,3.013,3.682]]
B['dribble']=[norm(cut(SRC['262507_3719168'],t,.16,fade=.03)) for t in [6.316,7.912,9.409,11.010,14.223]]
B['rim']=[norm(cut(SRC['244348_4468535'],t,.8,fade=.25)) for t in [.175,1.726,3.213,4.565,5.941]]
B['board']=[norm(cut(SRC['262506_3719168'],1.33,.75,fade=.3)),norm(cut(SRC['324247_4157407'],.035,.55,fade=.2))]
B['swish']=[norm(cut(SRC['262506_3719168'],t,L,fade=.15,search=.05)) for t,L in [(6.08,.62),(17.28,.62),(27.7,.6)]]
B['net']=[norm(cut(SRC['518048_3663300'],t,.33,fade=.1)) for t in [.220,1.636,2.784,3.512]]
B['squeak']=[norm(cut(SRC['88502_357009'],t,.32,fade=.1)) for t in [4.654,5.782,6.974,7.722,8.675,9.234]]
B['land']=[norm(cut(SRC[f'sfx100v2_footstep_wood_0{i}'],.03,.22,fade=.08,search=.03)) for i in [1,2,3]]
# room tone: quiet stretch of the gym recording, looped with crossfade
r=SRC['262507_3719168'];best=None
for s in np.arange(0,len(r)/SR-3,.25):
    e=np.abs(r[int(s*SR):int((s+2.6)*SR)]).max()
    if best is None or e<best[0]:best=(e,s)
print('room at',best)
seg=r[int(best[1]*SR):int((best[1]+2.6)*SR)].copy();xf=int(.3*SR);seg[:xf]=seg[:xf]*np.linspace(0,1,xf)+seg[-xf:]*np.linspace(1,0,xf);seg=seg[:-xf]
B['room']=[seg/np.abs(seg).max()*.5]
out={'hz':SR,'s':{}}
for k,v in B.items():
    out['s'][k]=[base64.b64encode((np.clip(y,-1,1)*32767).astype('<i2').tobytes()).decode() for y in v]
    print(k,len(v),['%.2f'%(len(y)/SR) for y in v])
s=json.dumps(out,separators=(',',':'));open('bank.json','w').write(s);print('KB',len(s)//1024)
# preview wav of every take in sequence
seq=np.concatenate([np.concatenate([y,np.zeros(int(.15*SR))]) for k,v in B.items() if k!='room' for y in v])
w=wave.open('bank_preview.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((seq*.8*32767).astype('<i2').tobytes())
