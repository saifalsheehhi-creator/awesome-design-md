import numpy as np, soundfile as sf, glob, re, os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;N=60*SR+SR*2;V="../dl/vsco/";rng=np.random.default_rng(7)
def load(p):
    x,r=sf.read(p,dtype="float32",always_2d=True)
    if x.shape[1]==1:x=np.repeat(x,2,1)
    if r!=SR:x=resample_poly(x,SR//np.gcd(SR,r),r//np.gcd(SR,r),axis=0)
    e=np.abs(x).max(1);i=np.argmax(e>e.max()*.02);return x[max(0,i-60):]
def rs(x,ratio):
    n=int(len(x)/ratio);t=np.arange(n)*ratio;i=np.minimum(t.astype(int),len(x)-2);f=(t-i)[:,None];return (x[i]*(1-f)+x[i+1]*f).astype(np.float32)
def filt(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,"hp",fs=SR,output="sos"),x,axis=0)
    if hi:x=sosfilt(butter(o,hi,"lp",fs=SR,output="sos"),x,axis=0)
    return x
NM={"C":0,"C#":1,"D":2,"D#":3,"E":4,"F":5,"F#":6,"G":7,"G#":8,"A":9,"A#":10,"B":11}
def f0(x):
    s=x[4000:4000+24000].mean(1);s=s-s.mean();S=np.fft.irfft(np.abs(np.fft.rfft(s,65536))**2);lo,hi=int(SR/1400),int(SR/35);k=lo+np.argmax(S[lo:hi]);
    # prefer first strong peak
    for j in range(lo,k):
        if S[j]>.9*S[k] and S[j]>=S[j-1] and S[j]>=S[j+1]:k=j;break
    return SR/k
class Inst:
    def __init__(s,pat,pref=None):
        s.m={};fs=[p for p in sorted(glob.glob(V+pat))]
        for p in fs:
            g=re.search(r"_([A-G]#?)(-?\d)_",os.path.basename(p))
            if not g:continue
            n=NM[g[1]]+12*(int(g[2])+1);s.m.setdefault(n,[]).append(p)
        s.c={};k=sorted(s.m)[len(s.m)//2];x=s.get(k,0);m=69+12*np.log2(f0(x)/440);s.off=12*round((m-k)/12);print(pat,"notes",len(s.m),"offset",s.off,"err",round(m-k-s.off,2))
    def get(s,k,r):
        L=s.m[k];p=L[r%len(L)] if r>=0 else L[-1]
        if p not in s.c:s.c[p]=load(p)
        return s.c[p]
    def __call__(s,note,r=-1):
        n=note-s.off;k=min(s.m,key=lambda q:abs(q-n));return rs(s.get(k,r),2**((n-k)/12))
B={k:np.zeros((N,2),np.float32) for k in("perc","str","brass","syn","key","fx","sub")}
def put(b,t,x,g=1,pan=0,dur=None,rel=.15,att=0):
    x=x.copy()
    if dur:
        n=min(len(x),int((dur+rel)*SR));x=x[:n];r=min(n,int(rel*SR));x[-r:]*=np.linspace(1,0,r)[:,None]**1.5
    if att:a=min(len(x),int(att*SR));x[:a]*=np.linspace(0,1,a)[:,None]
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n<=0:return
    B[b][i:i+n]+=x[:n]*g*np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.414
P=lambda f:V+f
def pick(pat):
    pat=pat if pat.endswith(".wav") else pat+".wav"
    L=sorted(glob.glob(V+pat));assert L,pat;return L
st=lambda x:np.repeat(np.asarray(x,np.float32)[:,None],2,1)
# instruments
vs=Inst("Strings/Violin Section/Spic/*v2*");cs=Inst("Strings/Cello Section/spic/*v2*");bs=Inst("Strings/Solo Contrabass/Spic/*")
vl=Inst("Strings/Violin Section/susVib/*v2*");va=Inst("Strings/Viola Section/susvib/*v2*");ce=Inst("Strings/Cello Section/susvib/*v3*")
hn=Inst("Brass/F Horn/sus/*v2*");tb=Inst("Brass/Tenor Trombone/sus/*v3*");tu=Inst("Brass/Tuba/sus/*v3*");pn=Inst("Keys/Upright Nr1/*mf*")
bd=[load(p) for p in pick("Percussion/BDrumNewhit_v7*")];bdm=[load(p) for p in pick("Percussion/BDrumNewhit_v4*")]
eth=[load(p) for p in pick("VSCO 1 Percussion/drums/other/ethnic/giant/sticks/*fff*")+pick("VSCO 1 Percussion/drums/other/ethnic/giant/mallet/*")]
ten=[load(p) for p in pick("VSCO 1 Percussion/drums/tenor/tenor_lower/*ff*")];tenh=[load(p) for p in pick("VSCO 1 Percussion/drums/tenor/tenor_higher/*ff*")]
anv=[load(p) for p in pick("Percussion/Anvil*v3*")+pick("Percussion/BrakeDrum*v3*")]
cym=[load(p) for p in pick("VSCO 1 Percussion/varMetal/Cymbals/clash/*")];sus=[load(p) for p in pick("VSCO 1 Percussion/varMetal/Cymbals/susp/*ff*")];gong=[load(p) for p in pick("VSCO 1 Percussion/varMetal/Gong/gong_hit_f*")]
nz=lambda d:rng.standard_normal((int(d*SR),2)).astype(np.float32)
def boom(d=2.6,f1=95,f2=34,k=.07):
    t=np.arange(int(d*SR))/SR;f=f2+(f1-f2)*np.exp(-t/k);return st(np.tanh(1.7*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/(d*.32))))
def sweep_noise(d,f_a,f_b,q=1.2,shape=lambda x:np.sin(np.pi*x)**2):
    n=int(d*SR);x=nz(d);out=np.zeros_like(x);H=2048;w=np.hanning(H)[:,None];fr=np.fft.rfftfreq(H,1/SR)
    for i in range(0,n-H,H//2):
        u=i/n;fc=f_a*(f_b/f_a)**u;g=np.exp(-(np.log2((fr+1)/fc)/q)**2)[:,None];out[i:i+H]+=np.fft.irfft(np.fft.rfft(x[i:i+H]*w,axis=0)*g,axis=0).astype(np.float32)
    e=shape(np.arange(n)/n)[:,None];out*=e;return out/(np.abs(out).max()+1e-9)
def riser(d):return sweep_noise(d,250,9000,.9,lambda x:x**2.6)
def whoosh(d=.7,a=300,b=3500):return sweep_noise(d,a,b,1.0,lambda x:np.where(x<.6,(x/.6)**2,((1-x)/.4)**1.5))
def rev(x,d):x=x[:int(d*SR)][::-1].copy();return x
def braam(n,d=2.2):
    t=np.arange(int(d*SR))/SR;o=np.zeros(len(t))
    for dt in(-.09,-.03,.04,.1):
        for m,g in((n,1),(n+7,.35),(n+12,.5),(n-12,.8)):
            f=440*2**((m+dt-69)/12);ph=(f*t+rng.random())%1;o+=g*(2*ph-1)
    e=np.minimum(1,t/.03)*np.exp(-t/(d*.42));y=st(o*e);w=filt(y,None,900);w2=filt(y,None,2600)*np.exp(-t/.35)[:,None];return np.tanh((w+w2*.6)*.28)
def saw_bass(n,d):
    t=np.arange(int(d*SR))/SR;f=440*2**((n-69)/12);o=(2*((f*t)%1)-1)+(2*((f*1.006*t)%1)-1)+1.2*np.sin(2*np.pi*f/2*t);e=np.minimum(1,t/.004)*np.exp(-t/(d*.55));return filt(st(o*e),None,520)*.4
def pad(ns,d):
    t=np.arange(int(d*SR))/SR;L=np.zeros(len(t));R=np.zeros(len(t))
    for n in ns:
        for dt in(-.08,.0,.07):
            f=440*2**((n+dt-69)/12);L+=np.sin(2*np.pi*f*t+rng.random()*6)+.35*np.sin(4*np.pi*f*t+rng.random()*6);R+=np.sin(2*np.pi*f*t+rng.random()*6)+.35*np.sin(4*np.pi*f*t+rng.random()*6)
    e=np.minimum(1,t/(d*.3))*np.minimum(1,(d-t)/(d*.3));return (np.stack([L,R],1)*e[:,None]/len(ns)/4).astype(np.float32)
def hit(t,g=1,big=False):
    put("perc",t,bd[0],.9*g);put("perc",t,bd[1],.5*g,.3);put("perc",t,eth[0],.7*g,-.3);put("sub",t,boom(3.2 if big else 1.6),.85*g)
    if big:put("perc",t,cym[-1],.45*g);put("perc",t,gong[0],.45*g);put("perc",t,anv[0],.28*g,.2);put("fx",t,filt(nz(1.6)*np.exp(-np.arange(int(1.6*SR))/SR/.28)[:,None],None,5000),.10*g)
# ---- 0-8 stillness
put("sub",0,boom(4,70,40,.15),.7);put("fx",0,pad([38,50,57],9),.55);put("fx",.0,pad([74,81],5.5),.10)
for t in(0,1,2,3,4,5):
    put("perc",t,filt(bdm[0],None,220),.55);put("perc",t+.24,filt(bdm[1],None,180),.33)
for t,n in((.5,74),(2.0,69),(3.0,77),(4.5,76)):put("key",t,pn(n),.30,.15)
put("str",3,ce(38),.30,-.2,4.6,.3,2.5);put("str",4,vl(74),.16,.3,3.6,.2,2.5)
put("fx",5.2,riser(2.6),.30);put("perc",7.9-1.7,rev(sus[0],1.7),.42);put("fx",5,whoosh(1.4,200,1200),.16)
# ---- 8 impact
hit(8,1.15,True);put("brass",8.03,braam(26,3),.62)
def splash():
    y=nz(1.5)*np.exp(-np.arange(int(1.5*SR))/SR/.22)[:,None];y=filt(y,900,8000)*.5
    for _ in range(70):
        t=.08+rng.random()**1.6*1.25;d=.03+rng.random()*.03;n=int(d*SR);tt=np.arange(n)/SR;f=700+rng.random()*2600;s=np.sin(2*np.pi*(f*tt+f*6*tt*tt))*np.exp(-tt/.010);i=int(t*SR);k=min(n,len(y)-i)
        if k>0:y[i:i+k]+=s[:k,None]*rng.uniform(.05,.35)*np.array([rng.random(),rng.random()])
    return y
put("fx",8.02,splash(),.42)
# ---- ostinato engine
def ost(t0,t1,roots,g=1,full=True,sub16=False):
    t=t0;i=0;pat=[0,0,12,0,7,0,12,3]
    while t<t1-.01:
        r=roots[int((t-t0)//2)%len(roots)];third=4 if r%12 in(10,5,0) else 3;p=pat[i%8];p=third+12 if p==3 else p;acc=1 if i%4==0 else .62
        put("str",t,cs(r+12+p,i),.52*g*acc,-.25,.3);put("str",t,vs(r+24+p,i),.40*g*acc,.3,.3)
        if full and i%2==0:put("str",t,bs(r+p%12*(p==7),i),.7*g*acc,0,.35)
        t+=.25;i+=1
def drums(t0,t1,g=1):
    t=t0
    while t<t1-.01:
        for d,x,a,p in((0,bd[0],.75,0),(.75,ten[0],.40,-.4),(1.0,eth[1%len(eth)],.62,.2),(1.5,bd[1],.5,0),(1.75,ten[-1],.42,.4)):
            if t+d<t1:put("perc",t+d,x,a*g,p)
        for k in range(16):
            if t+k*.125<t1:put("perc",t+k*.125,tenh[k%len(tenh)],(.13 if k%4 else .22)*g,.5*np.sin(k),.12)
        for b in range(4):
            if t+b*.5<t1:put("sub",t+b*.5,boom(.42,120,44,.03),.42*g)
        t+=2
D,Bb,F_,C_=38,34,41,36
ost(9,10,[D],.45,False);ost(10,12,[D],.7);put("fx",10,riser(2),.26);put("perc",12-1.4,rev(cym[-1],1.4),.4)
for i,t in enumerate((10,10.75,11.25,11.625)):put("fx",t,whoosh(.5,300,2500+600*i),.22,(-.6,.6,-.3,0)[i]);put("perc",t,ten[0],.35)
hit(12,1.1,True);put("brass",12.02,braam(26,2.8),.6)
ost(12,22,[D,D,Bb,F_,C_],1);drums(13,22,.85)
prog=[(12,D),(14,D),(16,Bb),(18,F_),(20,C_)]
for t,r in prog:
    put("brass",t,tb(r+12),.34,-.2,1.85,.25,.03);put("brass",t,tu(r),.34,0,1.85,.25,.03);put("brass",t,hn(r+19 if r!=D else r+19),.30,.3,1.85,.25,.05)
    for k in range(8):put("syn",t+k*.25,saw_bass(r,.24),.34 if k%2 else .2)
for t,n in((14,69),(15,72),(16,74),(17.5,72),(18,69),(19.5,67),(20,64),(21,67)):put("brass",t,hn(n-12 if n>70 else n-12),.42,.25,1.1,.3,.04);put("str",t,vl(n+5 if 0 else n),.20,.2,1.2,.3,.06)
# sign power-on 15.0
def buzz(d):t=np.arange(int(d*SR))/SR;return filt(st(np.sign(np.sin(2*np.pi*100*t))*np.exp(-t/(d*.4))),300,5000)
for t in(15.0,15.13,15.3):put("fx",t,buzz(.10),.12);put("perc",t,filt(anv[-1],1500),.10,.3,.08)
put("fx",15.4,buzz(.8),.09);hit(15.5,.55)
for t in(17.5,20):put("fx",t-.35,whoosh(.7,250,4500),.34);hit(t,.5)
for k,t in enumerate(np.arange(17.5,22,.5)):put("perc",t,filt(bdm[0],60,900),.30,(-.3,.3)[k%2]);put("fx",t,filt(nz(.09)*np.exp(-np.arange(int(.09*SR))/SR/.018)[:,None],1200,6000),.12,(-.3,.3)[k%2])
put("fx",20.6,riser(1.4),.28);put("perc",22-1.3,rev(cym[-1],1.3),.36)
# ---- brands 22-30
for i,(t,r) in enumerate(((22,D),(24,Bb),(26,F_),(28,C_))):
    hit(t,1.0,True);put("brass",t+.01,braam(r-12 if r>38 else r-12 if 0 else r,1.7),.46);put("perc",t,anv[i%len(anv)],.30,.3)
    ost(t+.0,t+2,[r],.72);put("fx",t-.3,whoosh(.55,300,5200),.36,(-.5,.5)[i%2])
    for d,g in((.75,.5),(1.0,.62),(1.5,.45),(1.625,.4),(1.75,.5),(1.875,.55)):put("perc",t+d,(ten+eth)[int(d*8)%len(ten+eth)],g*.8,.4*np.sin(d*9))
    for k in range(4):put("sub",t+k*.5,boom(.4,120,44,.03),.34);put("syn",t+k*.5+.25,saw_bass(r,.24),.36)
# ---- 30 breakdown
put("sub",30,boom(3,80,36,.1),.6);put("fx",30,pad([38,45,53,57],4.6),.62)
for t,n in((30,62),(30,69),(31,65),(31.5,67),(32,69),(33,72),(33.5,74)):put("key",t,pn(n),.42,.1);put("key",t,pn(n+12),.13,.3)
put("str",30.5,vl(69),.20,.2,3.3,.3,1.4);put("str",30.5,ce(38),.3,-.2,3.3,.3,1.2);put("fx",32.4,riser(1.6),.22);put("perc",34-1.5,rev(sus[0],1.5),.34)
# ---- 34-46 designer outlet: elegant, half-time, major colour
pr=[(34,Bb,(58,62,65,69)),(36,F_,(57,60,65,69)),(38,C_,(55,60,64,67)),(40,D,(57,62,65,69)),(42,Bb,(58,62,65,69)),(44,F_,(57,60,65,72))]
hit(34,.7);put("perc",34,cym[0],.22);hit(37,.85,True)
for t,r,ch in pr:
    for j,n in enumerate(ch):
        put("key",t+.012*j,pn(n),.34,-.2+.12*j);put("key",t+1.25+.01*j,pn(n),.20,-.2+.12*j)
        put("str",t,va(n),.15,-.3+.2*j,1.9,.45,.18);
    put("str",t,vl(ch[-1]+12),.20,.3,1.9,.45,.25);put("str",t,vl(ch[1]+12),.13,.1,1.9,.45,.25);put("str",t,ce(r+12),.32,-.2,1.9,.45,.12);put("str",t,bs(r),.4,0,.5)
    put("fx",t,pad([r+12,*ch],2.3),.30)
    if t>=36:
        for b in range(4):put("sub",t+b*.5,boom(.45,110,42,.03),.36)
        for b in(.5,1.5):
            put("perc",t+b,filt(nz(.2)*np.exp(-np.arange(int(.2*SR))/SR/.045)[:,None],1100,7500),.10,.05)
        for k in range(16):put("perc",t+k*.125,filt(nz(.05)*np.exp(-np.arange(int(.05*SR))/SR/.012)[:,None],7000),.05 if k%4==2 else .022,.4*np.sin(k*2))
        for k in(0,3,6,10,13):put("syn",t+k*.125,saw_bass(r,.3),.22)
for t,n in((37,77),(38,79),(39,76),(40,77),(41,74),(42,74),(43.5,77),(44,81),(45,79)):put("key",t,pn(n),.36,.25);put("key",t,pn(n+12),.12,-.2)
put("fx",34.1,whoosh(1.7,180,2200),.30,-.2);put("fx",36.3,whoosh(.9,300,3500),.22,.4);put("fx",42-.2,whoosh(1.1,250,3000),.2,.2)
for t in(40,42,44):put("perc",t,filt(bdm[0],None,700),.5);put("fx",t-.22,whoosh(.4,400,5000),.18)
for k in range(8):put("perc",44+k*.2667,filt(anv[-1],3000),.055,.2,.04)
# ---- 46-52 convergence
ost(46,52,[D,Bb,C_],.95);drums(46,51.5,.8);put("fx",46,riser(2),.26);hit(46,.6);hit(48,1.05,True);put("brass",48.01,braam(34,1.8),.5)
for t,r in((46,D),(48,Bb),(50,C_)):
    put("brass",t,tb(r+12),.36,-.2,1.8,.2,.03);put("brass",t,hn(r+19),.34,.3,1.8,.2,.03);put("str",t,vl(r+36),.22,.2,1.8,.2,.05)
for i,t in enumerate((49,49.5,50,50.5,51,51.25)):hit(t,.55);put("fx",t-.2,whoosh(.35,500,6000),.24,(-.5,.5)[i%2]);put("perc",t,anv[i%len(anv)],.16)
put("fx",49.4,riser(2.25),.36);put("perc",51.7-1.6,rev(cym[-1],1.6),.42)
gate=int(51.68*SR)
for b in B:B[b][gate:int(52*SR)]*=np.exp(-np.arange(int(52*SR)-gate)/SR/.045)[:,None]
# ---- 52 finale (D major lift)
hit(52,1.25,True);put("brass",52.01,braam(26,3.4),.6);drums(52,56,.7);ost(52,56,[D,Bb],.8)
for t,r,ch,d in((52,D,(57,62,66,69),2),(54,Bb,(58,62,65,70),2),(56,D,(57,62,66,69),3.6)):
    for j,n in enumerate(ch):put("brass",t,hn(n-12 if n>64 else n),.26,-.3+.2*j,d-.1,.5,.03);put("str",t,vl(n+12),.20,-.3+.2*j,d-.1,.6,.05);put("key",t,pn(n+12),.30,.1*j)
    put("brass",t,tb(r+12),.36,-.2,d-.1,.5,.03);put("brass",t,tu(r),.36,0,d-.1,.5,.03);put("str",t,ce(r+12),.36,-.2,d-.1,.6,.04);put("fx",t,pad([r+12,*ch],d+1),.4)
hit(54,.6);hit(56,.95,True);put("key",58,pn(74),.36);put("key",58.5,pn(78),.3);put("key",59,pn(81),.3);put("sub",58,boom(2,70,36,.1),.35)
# ---- space
def ir(d,dec,lo,hi):x=nz(d)*np.exp(-np.arange(int(d*SR))/SR/dec)[:,None];x=filt(x,lo,hi);return x/np.sqrt((x**2).sum(0))
hall=ir(3.2,.62,180,6500);send={"perc":.20,"str":.42,"brass":.36,"syn":.05,"key":.45,"fx":.32,"sub":0}
gain={"perc":1.5,"str":1.9,"brass":1.05,"syn":1.0,"key":1.9,"fx":1.15,"sub":.33}
mix=np.zeros((N,2));wet=np.zeros((N,2))
for k in B:
    x=B[k]*gain[k];print(k,"rms",round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),"pk",round(float(np.abs(x).max()),2))
    if k in("str","brass","key","fx"):x=filt(x,55)
    mix+=x;wet+=x*send[k]
mix+=np.stack([fftconvolve(wet[:,i],hall[:,i])[:N] for i in(0,1)],1)
mix=mix[:60*SR];mix[int(59.2*SR):]*=np.linspace(1,0,60*SR-int(59.2*SR))[:,None]**1.3
# section dynamics (dB) + air shelf
tt=np.arange(len(mix))/SR
K=[(0,-7),(5,-6),(7.6,-3),(7.7,-9),(7.99,-9),(8.0,1),(10,-2.5),(11.9,-1),(12,0),(21.9,-.5),(22,0.5),(29.9,0.5),(30.2,-6),(33.8,-3),(34,-3),(36.9,-3),(37,-1.5),(39,-3),(45.9,-3),(46,-2),(47.9,-.5),(48,0),(51.7,.5),(52,1.5),(56,0.5),(60,0)]
mix*=10**(np.interp(tt,[k[0] for k in K],[k[1] for k in K])/20)[:,None]
mix+=filt(mix,4000,None,1)*.62
# glue: gentle bus compression + soft clip
e=np.sqrt(sosfilt(butter(1,8,"lp",fs=SR,output="sos"),(mix**2).mean(1)).clip(1e-9));th=np.percentile(e,80);g=np.minimum(1,(th/e)**.2)[:,None];mix=mix*g;mix/=np.percentile(np.abs(mix),99.9);mix=np.tanh(mix*.9)/np.tanh(1.0)
sf.write("music.wav",(mix*.80).astype(np.float32),SR,subtype="PCM_24")
for s in range(0,60,4):print(s,round(20*np.log10(np.sqrt((mix[s*SR:(s+4)*SR]**2).mean())),1),end=" | ")
