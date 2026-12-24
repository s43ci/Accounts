import wave,numpy as np,glob
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;D='/tmp/claude-0/s/220384000771/scratchpad/';T=36.6;N=int(T*SR);o=np.zeros((N+SR*4,2));OFF=2.05;SFX=.052
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels())/32768
from scipy.signal import sosfiltfilt
# (clip, start, end, align) align: 'on' = onset, 'pk' = loudest moment sits on the cue, 'end' = cue is the end
C=dict(shuffle=(1,.09,1.10,'on'),roll=(1,1.60,2.86,'on'),soft=(1,3.02,4.22,'on'),rise=(1,4.44,5.38,'end'),air=(1,5.60,7.02,'pk'),burst=(1,7.22,8.02,'on'),boom=(1,8.17,10.50,'on'),
 data=(2,.36,1.42,'pk'),warp=(2,2.38,3.05,'pk'),ding=(2,4.57,6.70,'on'),readout=(2,7.90,9.80,'on'),glitch=(2,10.60,12.42,'on'),stutter=(2,16.50,17.45,'on'),
 taps=(3,.20,.96,'on'),tumble=(3,2.40,3.10,'on'),bell=(3,3.30,4.35,'on'),swish=(3,4.42,5.25,'pk'),clock=(3,6.58,7.66,'on'),type=(3,8.02,9.16,'on'),click=(3,9.25,9.40,'on'),
 bass=(5,.62,1.20,'on'),chrono=(5,5.66,6.36,'on'),shift=(5,8.56,9.70,'pk'),riser=(5,13.12,14.36,'pk'))
src={i:rd(f'{D}new/{i}.wav') for i in(1,2,3,5)};B={}
for n,(c,a,b,al) in C.items():
    x=src[c][int(a*SR):int(b*SR)].copy();hp={1:35,2:130,3:90,5:40}[c]
    x=sosfiltfilt(butter(2,hp,'hp',fs=SR,output='sos'),x,axis=0);x=sosfilt(butter(1,9000,'lp',fs=SR,output='sos'),x,axis=0)
    e=uniform_filter1d((x**2).mean(1),int(.1*SR),mode='constant');x/=np.sqrt(e.max())          # equal loudness, not equal peak
    k=int(.004*SR);x[:k]*=np.linspace(0,1,k)[:,None];k=int(min(.12,(b-a)*.3)*SR);x[-k:]*=(np.linspace(1,0,k)**1.5)[:,None]
    B[n]=(x,{'on':0,'pk':int(e.argmax()),'end':len(x)}[al])
    q=x/np.abs(x).max();w=wave.open(f'{D}cuts/{n}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((q*30000).astype(np.int16).tobytes());w.close()
def add(n,t,db=0,rate=1,cut=None,v=True):
    x,al=B[n]
    if cut:x=x[:int(cut*SR)].copy();k=int(min(.06,cut*.4)*SR);x[-k:]*=np.linspace(1,0,k)[:,None]
    if rate!=1:
        i=np.arange(0,len(x)-1,rate);x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1);al=al/rate
    s=int((t+(OFF if v else 0))*SR-al);z=max(-s,0);s=max(s,0);x=x[z:][:len(o)-s];o[s:s+len(x)]+=x*10**(db/20)
A=lambda *a,**k:add(*a,v=False,**k)
# levels are dB of momentary loudness; 0 = soft accent, negative = texture
A('swish',.2,-6);A('swish',1.36,-6,1.15);A('click',1.6,0);A('data',1.96,-5);A('taps',2.22,-6,cut=.35)
add('click',1.14,-2);add('stutter',1.3,-5,cut=.3);add('rise',1.98,-5);add('boom',2.0,3);add('tumble',2.06,-3);add('shuffle',2.62,-1)
add('air',3.42,-3);add('swish',4.12,-1,1.1);add('bass',4.8,-1);add('soft',4.86,-6,cut=.5)
add('warp',5.5,-3);add('shuffle',6.23,0);add('roll',6.5,-7,1.1,cut=.7);add('click',6.74,-3)
add('data',7.46,-6);add('clock',7.62,-5);add('bell',8.80,-1);add('click',9.22,-4)
add('swish',9.82,-3)
for i in range(6):add('taps',9.98+i*.24,-6+i*.5,.95+.04*i,cut=.14)
add('air',11.76,-5);add('boom',11.9,-4,.9)
add('data',14.36,-6);add('stutter',14.72,-7);add('soft',15.4,-7,cut=.7);add('swish',16.02,-4);add('bass',16.24,0)
add('warp',17.06,-3);add('ding',17.66,-1);add('swish',18.36,-4,1.15);add('type',18.46,-6,cut=.75)
add('air',19.28,-4,1.1)
for i,t in enumerate((19.42,20.04,20.78)):add('burst',t,-4,1+.06*i,cut=.3)
add('roll',21.72,-6,1.2,cut=.6);add('tumble',22.2,-3,1.1);add('bell',22.3,-4,1.12)
add('data',22.98,-6);add('ding',23.55,-2,1.25,cut=1.2);add('click',24.6,-4);add('click',24.76,-5,1.1)
add('swish',25.46,-3);add('bass',26.15,-4,1.15);add('bass',26.75,-4,1.25);add('shuffle',27.44,-3)
add('air',28.7,-4);add('click',29.44,-1);add('swish',29.8,-6);add('swish',30.35,-6,1.1);add('bell',30.95,-4)
add('riser',31.2,-6);add('boom',31.6,-1);add('burst',32.34,-6,cut=.3);add('click',33.05,1);add('ding',33.12,-3)
o=o[:N]
# keep every accent soft: gentle limiter on the whole effects bus
lv=np.sqrt(np.maximum(uniform_filter1d((o**2).mean(1),int(.05*SR)),0))+1e-9;o*=np.minimum(1,(1.25/lv)**.7)[:,None];pk=maximum_filter1d(np.abs(o).max(1),int(.006*SR));o*=uniform_filter1d(np.minimum(1,(3.2/(pk+1e-9))**.8),int(.004*SR))[:,None];o*=SFX
# original quiet music bed: tense pulse, silence, then warm major resolve
t=np.arange(N)/SR;m=np.zeros(N);BPM=112;bt=60/BPM;hz=lambda k:440*2**((k-69)/12)
def note(f,s,d,a,kind):
    i=int(s*SR);n=min(int(d*SR),N-i)
    if n<=0 or i<0:return
    x=np.arange(n)/SR
    if kind=='kick':y=np.sin(2*np.pi*(48*x+22*(1-np.exp(-28*x))/2.2))*np.exp(-9*x)
    elif kind=='bass':y=(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)+.15*np.sin(6*np.pi*f*x))*np.exp(-4*x)
    elif kind=='pl':y=(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)*np.exp(-6*x))*np.exp(-5*x)
    elif kind=='hat':y=np.diff(np.random.default_rng(int(s*999)).normal(size=n+1))*np.exp(-60*x)*.4
    else:
        e=np.minimum(1,np.minimum(x/.5,(d-x)/.5));y=sum(np.sin(2*np.pi*f*q*x+q) for q in(.997,1,1.004))/3*e
    m[i:i+n]+=a*y*np.minimum(1,x/.003)
h,q1,q2,e1=OFF+2.0,OFF+11.8,OFF+17.2,36.0
for f in(45,52,57):note(hz(f),0,h+.4,.05,'pad')
mi=[(45,[57,60,64]),(41,[57,60,65]),(38,[57,62,65]),(40,[56,59,64])];ma=[(41,[60,65,69]),(43,[59,62,67]),(45,[60,64,69]),(48,[60,64,67])]
def sec(a,b,ch,bright):
    k=0
    while a+k*bt/2<b:
        s=a+k*bt/2;c=ch[(k//8)%4]
        if k%2==0:note(0,s,.4,.5 if k%4==0 or bright else .25,'kick')
        note(hz(c[0]-0),s,.35,.17,'bass')
        if k%2==1:note(0,s,.1,.05 if bright else .03,'hat')
        note(hz(c[1][k%3]+12),s,.6,.10 if bright else .055,'pl')
        if k%8==0:
            for f in c[1]:note(hz(f),s,min(bt*4,b-s)+.3,.055,'pad')
        k+=1
sec(h,q1,mi,False);[note(hz(f),q1,q2-q1+.2,.05,'pad') for f in(45,52,60)];sec(q2,e1,ma,True)
m*=np.clip((T-t)/.8,0,1);d=int(.011*SR);mus=np.stack([m,np.r_[np.zeros(d),m[:-d]]*.35+m*.65],1)
# voice: clean lows, light presence, gentle compression
v=np.zeros(N)
for p,at in(('v/vo0.wav',.08),('v/vo.wav',OFF)):y=rd(D+p)[:,0];i=int(at*SR);v[i:i+len(y)]+=y[:N-i]
v=sosfilt(butter(2,85,'hp',fs=SR,output='sos'),v);v=v+.22*sosfilt(butter(2,[2800,7500],'bp',fs=SR,output='sos'),v)
env=np.sqrt(np.maximum(uniform_filter1d(v**2,int(.03*SR)),0))+1e-6;ref=np.percentile(env,92);v=v*np.minimum(1,(env/ref)**-.35*1.0)*np.where(env>ref*.02,1,.6);v=v/np.abs(v).max()*.86
V=v
ve=uniform_filter1d(maximum_filter1d(np.abs(V),int(.12*SR)),int(.15*SR));du=1-.52*np.clip(ve/.35,0,1)
sf=o*(1-.35*np.clip(ve/.35,0,1))[:,None];x=V[:,None]+sf+mus*(.42*du)[:,None]
x=np.tanh(x*1.05)/np.tanh(1.05)*.92
w=wave.open(D+'v/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32767).astype(np.int16).tobytes())
r=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
mm=lambda z:20*np.log10(np.sqrt(uniform_filter1d((z**2).mean(1) if z.ndim>1 else z**2,int(.1*SR)).max())+1e-9)
print('rms  voice %.1f sfx %.1f music %.1f'%(r(V),r(sf),r(mus*.42*du[:,None])));print('loudest 100ms  voice %.1f sfx %.1f'%(mm(V),mm(sf)))
wv=lambda z,f:(lambda w:(w.setnchannels(2),w.setsampwidth(2),w.setframerate(SR),w.writeframes((z.clip(-1,1)*32767).astype(np.int16).tobytes()),w.close()))(wave.open(f,'wb'))
wv(sf*8,D+'v/sfx_only.wav')
# masking check: how far effects sit under the voice whenever the voice is speaking
e1=np.maximum(uniform_filter1d(V**2,int(.1*SR)),0);e2=np.maximum(uniform_filter1d((sf**2).mean(1),int(.1*SR)),1e-12);on=e1>10**(-3)*.1
g=10*np.log10(e1[on]/e2[on]);print('voice above sfx while speaking: median %.0f dB, worst 1%% %.0f dB'%(np.median(g),np.percentile(g,1)))

print('sfx sample peak %.1f dB, voice %.1f'%(20*np.log10(np.abs(sf).max()),20*np.log10(np.abs(V).max())))
