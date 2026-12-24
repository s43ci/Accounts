import wave,numpy as np,glob,sys
SR=48000;D='/tmp/claude-0/s/220384000771/scratchpad/';T=6.8;o=np.zeros((int(T*SR)+SR*3,2))
def L(n):
    w=wave.open(glob.glob(f'{D}sfx/*/{n:03d}-*.wav')[0]);return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)/32768
def add(n,t,db=0,rate=1,end=False):
    x=L(n)
    if rate!=1:
        i=np.arange(0,len(x)-1,rate);x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    pk=np.abs(x).max();x=x/pk*10**(db/20);s=int((t-(len(x)/SR if end else 0))*SR);s=max(s,0);o[s:s+len(x)]+=x
add(33,0,-9);add(28,.42,-12);add(108,.82,-13);add(27,.95,-20)        # pull-back, words
add(41,1.02,-18);add(3,1.62,-6);add(46,1.98,-11);add(30,2.0,-8)         # cursor arc, select, whip
add(29,2.3,-9)
for i in range(8): add(13,2.36+i*.05,-17,1+.05*i)                         # ruler ticks
add(91,2.42,-8);add(28,2.75,-14)
add(1,3.04,-5);add(13,3.21,-4,.8);add(67,3.3,-14)                       # press, 1mm, caution
add(50,3.78,-6,1,True);add(86,3.32,-15)                                # riser into the hit
add(90,3.8,-1);add(104,3.8,-7);add(94,3.86,-6);add(96,3.95,-8);add(98,3.8,-8)
add(40,4.05,-11);add(90,4.24,-3,.82);add(92,4.3,-8);add(94,4.5,-14,.8);add(28,4.7,-13);add(39,4.55,-13,.7);add(106,6.05,-7)
o=o[:int(T*SR)];f=int(.12*SR);o[-f:]*=np.linspace(1,0,f)[:,None]
o=np.tanh(o*1.1)*.9
w=wave.open('sfx.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype(np.int16).tobytes())
