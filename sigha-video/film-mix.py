import wave,numpy as np,glob
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;D='/tmp/claude-0/s/220384000771/scratchpad/';T=36.0;N=int(T*SR);o=np.zeros((N+SR*4,2));OFF=1.45
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels())/32768
def add(n,t,db=0,rate=1,end=False,v=True):
    x=rd(glob.glob(f'{D}sfx/*/{n:03d}-*.wav')[0])
    if rate!=1:
        i=np.arange(0,len(x)-1,rate);x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    t=t+(OFF if v else 0);x=x/np.abs(x).max()*10**(db/20);s=max(int((t-(len(x)/SR if end else 0))*SR),0);o[s:s+len(x)]+=x
A=lambda *a,**k:add(*a,v=False,**k)
# opening
A(33,0,-9);A(28,.1,-13);A(108,.3,-14);A(41,.5,-18);A(3,1.0,-6);A(46,1.25,-12);A(30,1.27,-8);A(29,1.55,-11)
for i in range(7):A(13,1.62+i*.05,-19,1+.05*i)
add(1,1.14,-7);add(13,1.3,-6,.8);add(50,1.98,-9,1,True);add(90,2.0,-3);add(104,2.0,-9);add(98,2.0,-10);add(94,2.06,-9);add(96,2.15,-11);add(90,2.62,-6,.82);add(40,2.7,-14);add(39,2.95,-16,.7)
# frog
add(31,3.28,-9);add(86,3.82,-9);add(87,4.06,-7);add(38,4.15,-12);add(89,4.8,-3);add(92,4.82,-7);add(104,4.82,-13);add(91,4.52,-11)
# bust
add(30,5.36,-9);add(94,5.6,-13);add(47,6.0,-15);add(90,6.23,-5,1.2);add(104,6.23,-7);add(16,6.3,-11);add(16,6.4,-14,1.2);add(65,6.5,-13);add(91,6.76,-10)
# clock
add(42,7.32,-9);
for i in range(12):add(71,7.55+1.25*(1-(1-i/12)**1.7),-19,1.1)
add(72,8.74,-10);add(73,8.8,-14);add(91,9.22,-9)
# files pile up
add(31,9.7,-9);add(66,9.94,-13)
for i in range(6):add(92,10.02+i*.24,-10+i*.6,.9+.07*i);add(45,11.34,-13) if i==5 else None
# quiet, by hand
add(106,11.6,-9);add(8,11.86,-8);add(27,12.5,-19);add(84,13.32,-20)
add(30,14.22,-9)
for k in [14.7,14.9,15.05,15.3,15.5,15.9]:add(2,k,-13);add(95,k,-19,1.3)
add(95,15.95,-9);add(86,16.05,-12);add(90,16.22,-5);add(107,16.25,-12)
# sigha
add(37,16.92,-10);add(48,17.2,-15);add(99,17.26,-11);add(108,17.62,-9);add(35,18.24,-13);add(91,18.68,-9)
for i in range(9):add(29,18.45+i*.08,-24,1.5+.1*(i%3))
add(32,19.12,-11);add(94,19.38,-7);add(94,20.02,-7,1.08);add(94,20.74,-8,1.15);add(94,20.88,-11,1.2);add(94,21.0,-11,1.25);add(94,21.14,-11,1.3)
add(49,21.68,-12)
for i in range(6):add(24,21.98+i*.035,-9-i*.6,1+.06*i)
add(60,22.22,-9);add(90,22.3,-13,1.3)
add(43,22.84,-10);add(14,23.55,-3);add(16,23.56,-10,.8);add(38,23.7,-17);add(103,24.1,-13);add(91,24.6,-10);add(23,24.76,-9)
add(36,25.25,-13);add(89,25.75,-11);add(92,26.15,-5);add(61,26.2,-15);add(92,26.75,-5,1.1);add(61,26.8,-15,1.12);add(103,27.42,-12);add(90,27.5,-9,1.2)
add(41,28.52,-11);add(3,29.44,-7);add(28,29.68,-13);add(28,30.22,-13,1.1);add(28,30.6,-14,1.2);add(59,30.95,-10);add(91,30.46,-9)
add(52,31.02,-15);add(99,31.3,-10);add(90,31.68,-9,1.1);add(83,32.34,-9);add(1,33.03,-3);add(2,33.12,-5);add(108,33.2,-7)
o=o[:N]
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
h,q1,q2,e1=OFF+2.0,OFF+11.8,OFF+17.2,35.4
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
m*=np.clip((36-t)/.8,0,1);d=int(.011*SR);mus=np.stack([m,np.r_[np.zeros(d),m[:-d]]*.35+m*.65],1)
# voice: clean lows, light presence, gentle compression
v=rd(D+'v/vo.wav')[:,0];v=sosfilt(butter(2,85,'hp',fs=SR,output='sos'),v);v=v+.22*sosfilt(butter(2,[2800,7500],'bp',fs=SR,output='sos'),v)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR)))+1e-6;ref=np.percentile(env,92);v=v*np.minimum(1,(env/ref)**-.35*1.0)*np.where(env>ref*.02,1,.6);v=v/np.abs(v).max()*.86
V=np.zeros(N);i=int(OFF*SR);V[i:i+len(v)]=v[:N-i]
ve=uniform_filter1d(maximum_filter1d(np.abs(V),int(.12*SR)),int(.15*SR));du=1-.52*np.clip(ve/.35,0,1)
x=V[:,None]+o*(.62*(1-.32*np.clip(ve/.35,0,1)))[:,None]+mus*(.42*du)[:,None]
x=np.tanh(x*1.05)/np.tanh(1.05)*.92
w=wave.open(D+'v/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32767).astype(np.int16).tobytes())
r=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);print('voice',r(V),'sfx',r(o*.62),'music',r(mus*.42*du[:,None]))
