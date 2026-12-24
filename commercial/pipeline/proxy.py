import glob,os,subprocess,re,shutil
S="/tmp/claude-0/s/795763152201/scratchpad/";O="/home/user/awesome-design-md/commercial/public/plates/"
LEN=dict(A=150,B=150,C=150,E=135,F=240,G=120,H=120,I=120,J=60,K=90)
for n,l in LEN.items():
    av={int(re.findall(r"(\d+)\.",p)[-1]):p for p in glob.glob(S+f"test/{n}_*.jpg")+glob.glob(S+f"frames/{n}/*.png")}
    if not av:print("none",n);continue
    d=S+"px/"+n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d);txt=""
    full=len(glob.glob(S+f"frames/{n}/*.png"))==l
    if full: a=["-framerate","30","-i",S+f"frames/{n}/%04d.png","-vf","scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,format=yuv420p","-crf","9"]
    else:
        for f in range(l):
            k=min(av,key=lambda q:abs(q-f));subprocess.run(["cp",av[k],d+f"/{f:04d}.x"]) if 0 else None
        ks=sorted(av);
        with open(d+"/l.txt","w") as F:
            for i,k in enumerate(ks):
                nx=ks[i+1] if i+1<len(ks) else l;st=0 if i==0 else k;F.write(f"file '{av[k]}'\nduration {(nx-st)/30}\n")
            F.write(f"file '{av[ks[-1]]}'\n")
        # normalise to one format
        a=["-f","concat","-safe","0","-i",d+"/l.txt","-vf","scale=1080:1920,fps=30,format=yuv420p","-frames:v",str(l),"-crf","20"]
    r=subprocess.run(["ffmpeg","-v","error","-y",*a,"-c:v","libx264","-preset","veryfast","-g","15","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",O+n+".mp4"],capture_output=True,text=True);print(n,"FULL" if full else "proxy",len(av),r.stderr[-200:])
