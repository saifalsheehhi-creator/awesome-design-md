import numpy as np, soundfile as sf, subprocess, sys
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly,sosfiltfilt
SR=48000;N=60*SR;rng=np.random.default_rng(3)
m,_=sf.read("music.wav",always_2d=True);m=m[:N]
subprocess.run(["ffmpeg","-v","error","-y","-i",sys.argv[1],"-ar","48000","-ac","1","vo48.wav"],check=True)
v,_=sf.read("vo48.wav")
f=lambda x,w,t,o=2:sosfilt(butter(o,w,t,fs=SR,output="sos"),x,axis=0)
C=[(0,3.26,1.0),(3.46,5.88,5.35),(6.14,7.30,12.35),(7.72,8.88,15.6),(9.47,10.41,17.8),(10.97,12.19,20.2),(12.46,13.19,22.3),(13.6,14.27,24.3),(14.65,15.09,26.3),(15.53,16.26,28.3),(16.62,19.16,30.7),(19.46,20.52,37.3),(20.85,21.49,40.3),(21.98,22.76,42.3),(23.2,24.64,44.3),(24.94,25.79,46.25),(26.16,27.34,48.05),(27.59,28.39,49.25),(28.89,29.61,50.55),(29.87,32.36,52.5),(32.88,33.86,55.4),(34.19,35.15,56.6),(35.51,36.6,58.0)]
vo=np.zeros(N)
for a,b,t in C:
    a=max(0,a-.07);x=v[int(a*SR):int((b+.10)*SR)].copy();n=int(.02*SR);x[:n]*=np.linspace(0,1,n);n=int(.07*SR);x[-n:]*=np.linspace(1,0,n)
    r=np.sqrt((x[np.abs(x)>.03]**2).mean());x*=min(2.2,.17/r) # even out phrase loudness
    i=int((t-.07)*SR);vo[i:i+len(x)]+=x
vo=f(vo,75,"hp");vo=vo-.18*f(f(vo,250,"hp",1),450,"lp",1);vo=vo+.28*f(vo,3000,"hp",1)+.12*f(vo,140,"lp",1)
e=np.sqrt(f(vo**2,14,"lp",1).clip(1e-9));vo*=np.minimum(1,(.13/e)**.55);vo/=np.abs(vo).max()
ir=rng.standard_normal((int(1.9*SR),2))*np.exp(-np.arange(int(1.9*SR))/SR/.38)[:,None];ir=f(f(ir,300,"hp"),5200,"lp");ir/=np.sqrt((ir**2).sum(0))
pre=int(.028*SR);wet=np.stack([fftconvolve(np.r_[np.zeros(pre),vo],ir[:,c])[:N] for c in(0,1)],1)
act=(np.sqrt(f(vo**2,6,"lp",1).clip(0))>.02).astype(float);act=sosfiltfilt(butter(1,2.2,"lp",fs=SR,output="sos"),act).clip(0,1)[:,None]
mid=f(f(m,350,"hp",1),4500,"lp",1)
VG=float(sys.argv[2]) if len(sys.argv)>2 else .66
m=m-.5*act*mid
D=np.zeros(N);R=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9)
for a,b,t in C:
    q=slice(int(t*SR),int((t+b-a)*SR));T=9.5 if t>=52 else 8 if 22<=t<30 else 6;need=np.clip(T-(R(vo[q]*VG)-R(m[q]*.8)),2.5,12.5);D[int((t-.10)*SR):int((t+b-a+.05)*SR)]=need
D=sosfiltfilt(butter(1,2.2,"lp",fs=SR,output="sos"),D).clip(0);m=m*10**(-D/20)[:,None]
sf.write("vo_stem.wav",vo*VG,SR);sf.write("mus_stem.wav",m*.8,SR)
x=m*.8+vo[:,None]*VG+wet*VG*.13
sf.write("premaster.wav",x*.6,SR,subtype="FLOAT")
rms=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9)
for a,b,t in C:
    s=slice(int(t*SR),int((t+b-a)*SR));print(f"{t:5.1f} vo-music {rms(vo[s]*VG)-rms(m[s]*.8):5.1f} dB")
import re
def L(p,af=""):
    o=subprocess.run(["ffmpeg","-hide_banner","-i",p,"-af",af+"ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr;o=o[o.rindex("Summary"):]
    return [float(re.search(k+r":\s+(-?[\d.]+)",o)[1]) for k in("I","LRA","Peak")]
i,_,_=L("premaster.wav");g=-14-i
for _ in range(3):
    ch=f"volume={g}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000"
    subprocess.run(["ffmpeg","-v","error","-y","-i","premaster.wav","-af",ch,"-c:a","pcm_s24le","-t","60","master.wav"],check=True);r=L("master.wav");g+=-14-r[0]
print("master I,LRA,TP",r)
