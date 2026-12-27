import numpy as np, scipy.signal as sg, scipy.io.wavfile as wf
SR=44100; DUR=23.0; N=int(DUR*SR)
def nf(m): return 440*2**((m-69)/12)
def lp(x,f,o=2): return sg.lfilter(*sg.butter(o,f/(SR/2)),x)
def adsr(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def rhodes(f,n):
    t=np.arange(n)/SR; mod=np.sin(2*np.pi*f*t)*1.2*np.exp(-t*3)
    return np.sin(2*np.pi*f*t+mod)*adsr(n,0.01,1.4)
def pad(f,n):
    t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*d*t) for d in (1,1.003,0.997,2.001))/4
    a=np.minimum(1,t/1.2)*np.minimum(1,(n/SR-t)/0.8+0.0); return x*np.clip(a,0,1)
def piano(f,n):
    t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.5+k))/k for k in (1,2,3,4)); return x*adsr(n,0.004,2.0)
def bell(f,n):
    t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t+2*np.sin(2*np.pi*f*3.5*t)*np.exp(-t*4)))*adsr(n,0.002,0.9)
def ks(f,n,rng):
    p=int(SR/f); buf=rng.uniform(-1,1,p); out=np.zeros(n)
    for i in range(n):
        out[i]=buf[i%p]; buf[i%p]=0.996*0.5*(buf[i%p]+buf[(i+1)%p])
    return out
def softkick(n):
    t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(45+40*np.exp(-t*30))/SR)*np.exp(-t*9)
def shaker(n,rng):
    t=np.arange(n)/SR; return sg.lfilter(*sg.butter(2,6000/(SR/2),'high'),rng.standard_normal(n))*np.exp(-t*40)
CH={"maj7":[0,4,7,11],"m7":[0,3,7,10],"add9":[0,4,7,14],"m9":[0,3,7,14]}
def make(bpm,root,prog,lead,drums,seed,out):
    rng=np.random.default_rng(seed); b=int(60/bpm*SR); bar=4*b; mix=np.zeros(N+8*bar+4*SR)
    for j in range(N//bar+1):
        deg,q=prog[j%len(prog)]; s=j*bar; notes=[root+deg+i for i in CH[q]]
        for m in notes: mix[s:s+bar+SR]+=0.05*pad(nf(m),bar+SR)
        mix[s:s+bar]+=0.10*np.sin(2*np.pi*nf(root+deg-24)*np.arange(bar)/SR)*np.minimum(1,np.arange(bar)/(0.1*SR))*np.exp(-np.arange(bar)/SR*0.6)
        if lead=="rhodes":
            for k in (0,2):
                for m in notes: mix[s+k*b:s+k*b+2*SR]+=0.06*rhodes(nf(m+12),2*SR)
        elif lead=="piano":
            for k,i in enumerate([0,2,1,3]):
                mix[s+k*b:s+k*b+3*SR]+=0.12*piano(nf(notes[i]+12),3*SR)
        elif lead=="bell":
            mel=[notes[2]+12,notes[1]+12,notes[3]+12,notes[0]+24]
            for k,m in enumerate(mel): mix[s+k*b:s+k*b+SR]+=0.07*bell(nf(m),SR)
        elif lead=="guitar":
            arp=[0,1,2,3,2,1,2,3]
            for k,i in enumerate(arp):
                n=int(1.2*SR); mix[s+k*b//2:s+k*b//2+n]+=0.12*lp(ks(nf(notes[i]+12),n,rng),3500)
        if drums:
            for k in range(4):
                if k in (0,2): mix[s+k*b:s+k*b+b]+=0.35*softkick(b)
                for h in range(2): mix[s+k*b+h*b//2:s+k*b+h*b//2+b//2]+=0.04*shaker(b//2,rng)
    mix=mix[:N]; mix+=0.004*lp(rng.standard_normal(N),2500)  # warm vinyl hiss
    mix=lp(mix,7000); mix=np.tanh(mix*1.1)
    f=int(2*SR); mix[-f:]*=np.linspace(1,0,f); mix[:int(.6*SR)]*=np.linspace(0,1,int(.6*SR))
    mix=mix/np.max(np.abs(mix))*0.8
    # simple reverb
    ir=rng.standard_normal(int(1.8*SR))*np.exp(-np.arange(int(1.8*SR))/SR*3); wet=sg.fftconvolve(mix,ir)[:N]; wet=wet/np.max(np.abs(wet))
    L=0.8*mix+0.25*wet; R=0.8*mix+0.25*np.roll(wet,int(.017*SR))
    st=np.stack([L,R],1); st=st/np.max(np.abs(st))*0.85
    wf.write(out,SR,(st*32767).astype(np.int16))
cfg={
 "01-aus-nz-preview":(84,60,[(0,"maj7"),(9,"m7"),(5,"maj7"),(7,"add9")],"rhodes",True,1),
 "02-nz-drought":(70,57,[(0,"m9"),(8,"maj7"),(3,"maj7"),(10,"add9")],"piano",False,2),
 "03-mulder-history":(88,62,[(0,"add9"),(7,"add9"),(9,"m7"),(5,"maj7")],"rhodes",True,3),
 "04-litton-record":(80,55,[(0,"add9"),(5,"maj7"),(9,"m7"),(7,"add9")],"guitar",False,4),
 "05-december-calendar":(90,64,[(0,"maj7"),(5,"maj7"),(2,"m7"),(7,"add9")],"bell",True,5)}
if __name__=="__main__":
  for k,(bpm,root,prog,lead,dr,seed) in cfg.items(): make(bpm,root,prog,lead,dr,seed,f"calm-{k}.wav")
