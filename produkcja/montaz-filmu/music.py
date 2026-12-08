# podkład 29,5 s: 112 BPM, akordy (pad), bas, stopa, hi-hat, „whoosh” na zmianach scen – syntezowany, bez licencji
import numpy as np, wave, sys
SR=48000; DUR=29.5; N=int(SR*DUR); t=np.arange(N)/SR; bpm=112; bt=60/bpm
out=np.zeros(N)
def env(n,a=.01,r=.3):
    e=np.ones(n); na=int(a*SR); e[:na]=np.linspace(0,1,na); e*=np.exp(-np.arange(n)/SR/r); return e
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
f=lambda m:440*2**((m-69)/12)
bar=4*bt
for k in range(int(DUR/bar)+1):
    s=int(k*bar*SR); n=min(int(bar*SR),N-s)
    if n<=0: break
    tt=np.arange(n)/SR; ch=chords[k%4]; e=np.minimum(1,tt/.4)*np.minimum(1,(bar-tt)/.3)
    pad=sum(np.sin(2*np.pi*f(m)*tt)+.4*np.sin(2*np.pi*f(m)*2.003*tt) for m in ch)/6
    out[s:s+n]+=pad*e*.35
    for b in range(4):  # bas
        sb=s+int(b*bt*SR); nb=min(int(bt*SR*.9),N-sb)
        if nb>0: out[sb:sb+nb]+=np.sin(2*np.pi*f(ch[0]-24)*np.arange(nb)/SR)*env(nb,.005,.25)*.45
beats=int(DUR/bt)
for b in range(beats):
    s=int(b*bt*SR)
    if b>=8:  # stopa od 2. taktu
        n=min(int(.35*SR),N-s); tt=np.arange(n)/SR; fr=50+90*np.exp(-tt*30)
        out[s:s+n]+=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-tt*9)*.9
    for h in (0.5,):
        sh=s+int(h*bt*SR); n=min(int(.06*SR),N-sh)
        if n>0 and b>=4: out[sh:sh+n]+=np.random.randn(n)*np.exp(-np.arange(n)/SR*60)*.12
for sc in [5,9.5,14.5,20,25]:  # whoosh
    s=int((sc-.35)*SR); n=int(.6*SR); tt=np.arange(n)/SR
    nz=np.random.randn(n); nz=np.convolve(nz,np.ones(8)/8,'same'); out[s:s+n]+=nz*np.sin(np.pi*tt/.6)**2*.25
fo=int(1.2*SR); out[-fo:]*=np.linspace(1,0,fo); out[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))
out=out/np.max(np.abs(out))*.85
d=(out*32767).astype(np.int16); st=np.stack([d,d],1)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
