import bpy,sys,math,json,random,re,os
from mathutils import Vector,Euler,Quaternion
D="/tmp/claude-0/s/795763152201/scratchpad/"
L=json.load(open(D+"work/logos.json"))
RED=(.74,.003,.010);YEL=(.89,.84,.013);CHAR=(.053,.054,.058)
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)
def eo(a,b,x,p=3): x=min(1,max(0,(x-a)/(b-a)));return 1-(1-x)**p
def ei(a,b,x,p=3): x=min(1,max(0,(x-a)/(b-a)));return x**p
def lerp(a,b,t): return a+(b-a)*t
def vl(a,b,t): return Vector(a).lerp(Vector(b),t)
def init(world=0,wcol=(1,1,1),look='AgX - Medium High Contrast',exposure=0):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    try:c.denoising_quality=os.environ.get('DQ','FAST')
    except Exception as e:print(e)
    c.max_bounces=4;c.diffuse_bounces=1;c.glossy_bounces=3;c.transmission_bounces=2;c.caustics_reflective=False;c.caustics_refractive=False
    c.use_adaptive_sampling=True;c.adaptive_threshold=.06;c.adaptive_min_samples=6;c.sample_clamp_indirect=4
    S.render.use_persistent_data=True;S.render.fps=30;S.render.film_transparent=False
    w=bpy.data.worlds.new("w");S.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(*wcol,1);b.inputs[1].default_value=world
    std=look=='STD'
    S.view_settings.view_transform='Standard' if std else 'AgX'
    if std:look='None'
    try:S.view_settings.look=look
    except Exception as e:print("look",e)
    S.view_settings.exposure=exposure
    return S
def link(o): bpy.context.scene.collection.objects.link(o);return o
def aim(o,t,roll=0):
    q=(Vector(t)-o.location).to_track_quat('-Z','Y');o.rotation_mode='QUATERNION';o.rotation_quaternion=q@Quaternion((0,0,1),roll)
def area(loc,t,sx,sy,e,col=(1,1,1),vis=True):
    l=bpy.data.lights.new("a","AREA");l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=col;o=link(bpy.data.objects.new("a",l));o.location=loc;aim(o,t);o.visible_camera=False;o.visible_glossy=vis;return o
def cam(lens=50,f=None):
    c=bpy.data.cameras.new("c");c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_start=.005;o=link(bpy.data.objects.new("c",c));bpy.context.scene.camera=o
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f
    return o
def mat(name,col,rough=.4,metal=0,coat=0,emit=None,es=0,sheen=0,spec=.5):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*col,1);b.inputs["Roughness"].default_value=rough;b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat;b.inputs["Coat Roughness"].default_value=.04;b.inputs["Sheen Weight"].default_value=sheen;b.inputs["Specular IOR Level"].default_value=spec
    if emit:b.inputs["Emission Color"].default_value=(*emit,1);b.inputs["Emission Strength"].default_value=es
    return m
def faceonly(m,side):
    # light the front face only: extruded sides stay dark so neighbouring letters separate
    n=m.node_tree;N=n.nodes;lk=n.links.new;b=N["Principled BSDF"];tc=N.new("ShaderNodeTexCoord");sx=N.new("ShaderNodeSeparateXYZ");r=N.new("ShaderNodeMapRange");r.inputs[1].default_value=.75;r.inputs[2].default_value=.95
    lk(tc.outputs["Normal"],sx.inputs[0]);lk(sx.outputs[2],r.inputs[0])
    for k,c0 in(("Base Color",side),("Emission Color",(0,0,0))):
        x=N.new("ShaderNodeMix");x.data_type='RGBA';x.inputs[6].default_value=(*c0,1);x.inputs[7].default_value=b.inputs[k].default_value[:];lk(r.outputs[0],x.inputs[0]);lk(x.outputs[2],b.inputs[k])
    return m
def P(m): return m.node_tree.nodes["Principled BSDF"].inputs
def floor(col=(.006,.006,.007),rough=.12,wet=True,size=60):
    bpy.ops.mesh.primitive_plane_add(size=size);f=bpy.context.object;m=mat("floor",col,rough);f.data.materials.append(m)
    n=m.node_tree;N=n.nodes;lk=n.links.new
    if wet:
        g=N.new("ShaderNodeNewGeometry");no=N.new("ShaderNodeTexNoise");no.inputs["Scale"].default_value=1.7;no.inputs["Detail"].default_value=4;lk(g.outputs["Position"],no.inputs["Vector"])
        r=N.new("ShaderNodeMapRange");r.inputs[1].default_value=.42;r.inputs[2].default_value=.62;r.inputs[3].default_value=.03;r.inputs[4].default_value=rough*2.2;lk(no.outputs[0],r.inputs[0]);lk(r.outputs[0],n.nodes["Principled BSDF"].inputs["Roughness"])
    return f,m
def shoe(tex="tex_4.png",tex2=None):
    bpy.ops.import_scene.gltf(filepath=D+"dl/gltf/MaterialsVariantsShoe.glb")
    o=[x for x in bpy.context.scene.objects if x.type=='MESH' and 'hoe' in x.name][0]
    o.parent=None;o.rotation_mode='XYZ';me=o.data
    from mathutils import Matrix
    me.transform(o.matrix_world if o.matrix_world!=Matrix.Identity(4) else Matrix.Identity(4));o.matrix_world=Matrix.Identity(4)
    vs=[v.co for v in me.vertices];mn=[min(v[i] for v in vs) for i in range(3)];mx=[max(v[i] for v in vs) for i in range(3)]
    s=1/max(mx[i]-mn[i] for i in range(3));me.transform(Matrix.Scale(s,4)@Matrix.Translation(-Vector(((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]))))
    m=o.material_slots[0].material;nt=m.node_tree;pb=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    im=nt.nodes.new("ShaderNodeTexImage");im.image=bpy.data.images.load(D+"work/"+tex);out=im.outputs[0];mix=None
    if tex2:
        i2=nt.nodes.new("ShaderNodeTexImage");i2.image=bpy.data.images.load(D+"work/"+tex2);mix=nt.nodes.new("ShaderNodeMix");mix.data_type='RGBA';mix.inputs[0].default_value=0;nt.links.new(im.outputs[0],mix.inputs[6]);nt.links.new(i2.outputs[0],mix.inputs[7]);out=mix.outputs[2]
    hs=nt.nodes.new("ShaderNodeBrightContrast");hs.inputs[1].default_value=0;hs.inputs[2].default_value=0
    nt.links.new(out,pb.inputs["Base Color"]);pb.inputs["Sheen Weight"].default_value=.25
    return o,mix
def curve(paths,sc,org,ext,bev,m,name="cv",z=0):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=2;c.resolution_u=8
    f=lambda x,y:((x-org[0])*sc,-(y-org[1])*sc)
    for d in paths:
        for sub in re.findall(r"M[^M]*",d):
            t=re.findall(r"[MLHVQCZz]|-?[\d.]+(?:e-?\d+)?",sub);i=0;pts=[];cur=(0,0);cmd=None
            while i<len(t):
                if t[i].isalpha():cmd=t[i];i+=1
                if cmd in 'Zz':break
                k={'M':2,'L':2,'H':1,'V':1,'Q':4,'C':6}[cmd];a=[float(v) for v in t[i:i+k]];i+=k
                if cmd=='M':cur=tuple(a);pts.append(cur);cmd='L'
                elif cmd=='L':cur=tuple(a);pts.append(cur)
                elif cmd=='H':cur=(a[0],cur[1]);pts.append(cur)
                elif cmd=='V':cur=(cur[0],a[0]);pts.append(cur)
                elif cmd=='Q':
                    p=cur
                    for j in range(1,9):
                        u=j/8;pts.append(((1-u)**2*p[0]+2*u*(1-u)*a[0]+u*u*a[2],(1-u)**2*p[1]+2*u*(1-u)*a[1]+u*u*a[3]))
                    cur=(a[2],a[3])
                else:
                    p=cur
                    for j in range(1,11):
                        u=j/10;pts.append(tuple((1-u)**3*p[q]+3*u*(1-u)**2*a[q]+3*u*u*(1-u)*a[2+q]+u**3*a[4+q] for q in(0,1)))
                    cur=(a[4],a[5])
            cl=[pts[0]]
            for q in pts[1:]:
                if abs(q[0]-cl[-1][0])+abs(q[1]-cl[-1][1])>.02:cl.append(q)
            if abs(cl[0][0]-cl[-1][0])+abs(cl[0][1]-cl[-1][1])<.02:cl.pop()
            s=c.splines.new('POLY');s.points.add(len(cl)-1);s.use_cyclic_u=True
            for q,pt in enumerate(cl):x,y=f(*pt);s.points[q].co=(x,y,0,1)
    o=link(bpy.data.objects.new(name,c));c.materials.append(m);o.location.z=z;return o
def text(s,font,size,ext,bev,ms,space=1):
    c=bpy.data.curves.new(s,'FONT');c.body=s;c.font=bpy.data.fonts.load(D+f"fonts/{font}.ttf",check_existing=True);c.size=size;c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=2;c.align_x='CENTER';c.space_character=space
    o=link(bpy.data.objects.new(s,c));c.materials.append(ms);return o
SH={}
def shot(n):
    def d(f): SH[n]=f;return f
    return d
# A 150f stillness: macro glide, single light travelling
@shot("A")
def A():
    S=init();o,_=shoe();floor(rough=.1);C=cam(95,2.0)
    k=area((0,.9,.9),(0,0,.2),.12,1.6,0,(1,.97,.93));r=area((-1.2,1.2,.35),(0,0,.15),.25,1.6,0,RED2);t=area((0,-.2,2.2),(0,0,0),2.4,.5,0,(.85,.92,1))
    def u(f):
        x=f/150;a=lerp(-.62,.42,ss(-.15,1.15,x))
        C.location=(a*1.0+.1,-1.75+.12*x,.33-.06*x);tg=Vector((a*.62,0,.17));aim(C,tg,.02);C.data.dof.focus_distance=(tg-C.location).length-.16
        k.location=(lerp(-1.3,1.3,ss(0,1,x)),.75,.8);aim(k,(k.location.x*.4,0,.12));k.data.energy=62*(1+.7*math.exp(-(f/9)**2));r.data.energy=60*ss(.25,1,x)+30;t.data.energy=34+12*x
    return S,u
RED2=(1,.02,.02)
# B 150f fall, impact at f90
@shot("B")
def B():
    S=init();o,_=shoe();fl,fm=floor(rough=.09);C=cam(50,4)
    n=fm.node_tree;N=n.nodes;lk=n.links.new;g=N.new("ShaderNodeNewGeometry");ln=N.new("ShaderNodeVectorMath");ln.operation='LENGTH';lk(g.outputs["Position"],ln.inputs[0])
    def M(op,a,b=None):
        q=N.new("ShaderNodeMath");q.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:lk(v,q.inputs[i])
        return q
    front=M('SUBTRACT',ln.outputs["Value"],0.);env=M('EXPONENT',M('MULTIPLY',M('MULTIPLY',front.outputs[0],front.outputs[0]).outputs[0],-9.).outputs[0]);wv=M('MULTIPLY',M('SINE',M('MULTIPLY',front.outputs[0],26.).outputs[0]).outputs[0],env.outputs[0]);amp=M('MULTIPLY',wv.outputs[0],0.)
    bp=N.new("ShaderNodeBump");bp.inputs["Distance"].default_value=.05;bp.inputs["Strength"].default_value=1;lk(amp.outputs[0],bp.inputs["Height"]);lk(bp.outputs[0],n.nodes["Principled BSDF"].inputs["Normal"])
    random.seed(4);dm=mat("drop",(.9,.9,.92),.04,1);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);b0=bpy.context.object;b0.data.materials.append(dm)
    for p in b0.data.polygons:p.use_smooth=True
    dr=[]
    for i in range(170):
        q=b0 if i==0 else link(bpy.data.objects.new("d",b0.data));a=random.uniform(0,2*math.pi);v=random.uniform(.35,1.7);e=random.uniform(.35,1.25);dr.append((q,a,v*math.cos(e),v*math.sin(e)*1.9,random.uniform(.0025,.011),random.uniform(.05,.42)))
    ks=area((-1.6,1.4,1.3),(0,0,.3),.5,2.4,40,(1,.98,.95));kr=area((1.8,1.5,.8),(0,0,.2),.5,2.2,0,RED2);kl=area((-2.0,.4,.5),(0,0,.2),.4,2.,0,RED2);t=area((0,-.4,2.6),(0,0,.2),1.6,.5,16);bk=area((0,3.2,.9),(0,0,.2),4.5,.35,0,RED2)
    def u(f):
        x=f/90.;h=2.2*(1-ss(0,1,x*.62)) if False else 0
        z=lerp(1.75,1.05,min(1,f/72.)) if f<72 else max(0,1.05*(1-((f-72)/18.)**2.2))
        s=max(0,f-90)
        o.location=(0,0,z+(.035*math.sin(min(1,s/9)*math.pi) if s else 0));r=1-min(1,f/90.);r2=ss(0,1,r)
        o.rotation_euler=(r2*.5,-.55*r2-(.05*math.sin(min(1,s/9)*math.pi) if s else 0),.55+2.3*r2)
        sh=.03*math.exp(-s/7.)*(1 if s else 0)
        cz=lerp(z+.18,.42,ss(66,92,f));C.location=(.15+sh*math.sin(s*2.9),-2.75-.25*eo(90,150,f)+.15*x*(f<90)+(0.15 if f>=90 else 0),cz+sh*math.cos(s*3.7));aim(C,(0,0,lerp(z+.2,.24,ss(66,92,f))),.0);C.data.dof.focus_distance=2.6
        ks.data.energy=70*(1 if f<90 else .55);t.data.energy=22;ks.location.x=lerp(-1.9,1.2,ss(0,90,f));aim(ks,(0,0,z+.2))
        b=(math.exp(-s/22.)*.75+.25) if s else 0
        kr.data.energy=230*b;kl.data.energy=150*b;bk.data.energy=330*b
        front.inputs[1].default_value=s*.055;amp.inputs[1].default_value=(1.3*math.exp(-s/26.) if s else 0)
        for q,a,vh,vv,rad,r0 in dr:
            tm=s/30*.85;zz=.02+vv*tm-2.1*tm*tm
            ok=s>0 and zz>0;q.hide_render=not ok
            if ok:d=r0+vh*tm*1.6;q.location=(math.cos(a)*d,math.sin(a)*d*.8,zz);q.scale=(rad,rad,rad*(1+.8*abs(vv-4.2*tm)))
    return S,u
# C 150f G logo, lock at f60
@shot("C")
def Cc():
    S=init(look='STD');floor(rough=.1);C=cam(48)
    m=mat("red",RED,.22,.55,1,RED2,.12);w=faceonly(mat("wh",(.8,.8,.8),.3,0,.5,(1,1,1),0),(.02,.02,.022))
    sc=1/235.;org=(243,181);ps=[curve([p],sc,org,.045,.008,m) for p in L["gRed"]]
    tx=[curve([p],sc*1.0,(223.5,323),.018,.004,w) for p in L["gText"]]
    root=Vector((0,0,1.02))
    a1=area((-2.5,-1.5,2.2),root,.35,3,90);a2=area((2.6,-.8,1.6),root,.3,3,60,(1,.85,.8));bk=area((0,2.4,1.3),root,3.5,.5,0,RED2,False);sw=area((-3,-2.4,1.2),root,.18,2.6,0);tp=area((0,0,3.4),root,3,.5,30)
    st=[(-2.6,-1.4,.9,3.6,-1.6),(1.9,2.2,-1.2,-3.1,2.1),(2.6,-1.8,1.4,4.2,1.2)]
    def u(f):
        e=eo(0,60,f,3.2);im=max(0,f-60)
        for p,(x,y,z,rz,ry) in zip(ps,st):
            k=1-e;p.rotation_euler=(math.pi/2+ry*k*.6,ry*k,rz*k);p.location=(x*k,y*k,root.z+z*k)
        for i,t in enumerate(tx):
            a=eo(60+i*.9,76+i*.9,f,3);t.rotation_euler=(math.pi/2+(1-a)*1.4,0,0);t.location=(0,-.06-(1-a)*.3,.27-(1-a)*.02);t.hide_render=a<=0
        P(w)["Emission Strength"].default_value=.55*ss(66,100,f)
        bk.data.energy=20+260*math.exp(-im/16.)*(im>0)+60*(im>0);sw.location.x=lerp(-3.4,3.4,ss(66,140,f));aim(sw,root);sw.data.energy=120*(im>0)
        P(m)["Emission Strength"].default_value=.10+1.6*math.exp(-im/9.)*(im>0)
        an=lerp(-.55,.0,eo(0,80,f,2.4))+.1*ss(80,150,f);dist=lerp(3.2,4.5,eo(0,70,f,2.5))-.25*ss(70,150,f);q=.03*math.exp(-im/6.)*(im>0)
        C.location=(math.sin(an)*dist+q*math.sin(im*3),-math.cos(an)*dist,.86+q*math.cos(im*4));aim(C,(0,0,.86),lerp(.25,0,eo(0,64,f)))
    return S,u
# E 135f running tunnel (cut at 75)
@shot("E")
def E():
    S=init();o,_=shoe();floor(rough=.08);C=cam(40,5)
    em=mat("tube",(1,1,1),.5,0,0,(1,1,1),9);er=mat("tuber",(1,0,0),.5,0,0,RED2,26);tb=[];random.seed(11)
    for i in range(46):
        bpy.ops.mesh.primitive_cube_add(size=1);q=bpy.context.object;q.data.materials.append(er if i%2 else em);tb.append((q,random.uniform(0,16),random.choice((-1,1)),random.uniform(1.1,3.4),random.uniform(.03,2.5),random.uniform(.8,2.8),random.uniform(.006,.016),random.uniform(.75,1.3)))
    a1=area((-1.5,-.8,1.6),(0,0,.4),.5,1.8,45);a2=area((1.7,.9,.9),(0,0,.4),.4,1.8,75,RED2,False);a3=area((0,.5,2.2),(0,0,.4),.8,1.6,40)
    def u(f):
        c2=f>=75;g=f-75 if c2 else f;v=.20 if not c2 else .27
        for q,p0,sx,dp,z,ln,th,sp in tb:
            y=((p0-f*v*1.5*sp)%16)-8
            if c2:q.location=(sx*(.45+dp*.5),-y,z);q.scale=(th,ln,th)
            else:q.location=(y,dp,z);q.scale=(ln,th,th)
        ph=f*.105;o.location=(0,0,.34+.05*math.sin(ph*2))
        if not c2:
            o.rotation_euler=(.05*math.sin(ph),.30+.20*math.sin(ph),.05*math.sin(ph*.7))
            an=lerp(-.55,.25,ss(-10,80,g));C.location=(math.sin(an)*2.35,-math.cos(an)*2.35,.34);aim(C,(0,0,.52),.12-.16*g/75);C.data.dof.focus_distance=2.2
        else:
            o.rotation_euler=(0,-.10+.14*math.sin(ph),-math.pi/2+.62-.35*g/60)
            C.location=(lerp(.35,.05,g/60),-1.95+.22*g/60,.32+.12*g/60);aim(C,(0,0,.52),-.12+.10*g/60);C.data.dof.focus_distance=1.6
    return S,u
# F 240f four walls of type, 60f each
@shot("F")
def F():
    S=init(look='STD');C=cam(38);W=[]
    for i,(s,hero) in enumerate(zip(["SKECHERS","ASICS","HOKA","ADIDAS"],[(.9,.9,.9),RED,(.9,.9,.9),RED])):
        mh=faceonly(mat("h"+s,hero,.2,.1,1,(1,1,1) if i%2==0 else RED2,0),(.05,.05,.055) if i%2==0 else (.10,.002,.004));md=mat("d"+s,(.012,.012,.013),.16,.6,1)
        rows=[];g=None
        for r in range(*((-8,9) if i==0 else (-6,7))):
            if g is None:
                t=text(s,"ArchivoX-Black",1,.10,.014,mh if r==0 else md);bpy.context.view_layer.update();k=1.9/t.dimensions.x;h=t.dimensions.y*k*1.12;g=1
            else:t=text(s,"ArchivoX-Black",1,.10,.014,mh if r==0 else md)
            t.scale=(k,k*1.12,k*1.6);t.rotation_euler=(math.pi/2,0,0);rows.append((t,r,h))
        W.append((rows,mh,h))
    k=area((-2.4,-2.6,1.8),(0,0,0),.5,3,0);r=area((2.6,-1.4,-.6),(0,0,0),.4,3,0,RED2);t=area((0,-.9,3.4),(0,0,0),2.6,.4,0);sw=area((0,-1.3,0),(0,0,0),.16,3.4,0)
    def u(f):
        i=min(3,f//60);g=f-60*i;rows=W[i][0];h=W[i][2]
        for j,(rw,mh,_) in enumerate(W):
            for (q,rr,_) in rw:q.hide_render=j!=i
        e=eo(0,22,g,3.4);im=math.exp(-g/8.)
        for (q,rr,_) in rows:
            d=1 if rr%2 else -1;sl=d*(1-e)*2.6+d*.0016*g*(rr!=0)*3
            q.location=(0 if rr==0 else sl,(-.16*eo(4,20,g,3) if rr==0 else .0),(rr-.36)*h*1.24)
        P(W[i][1])["Emission Strength"].default_value=.12+1.3*im*(g>=0)
        k.data.energy=60+150*im;r.data.energy=95+120*im;t.data.energy=42;x=lerp(-2.2,2.2,ss(8,58,g));sw.location=(x,-1.5,.1);aim(sw,(x*.5,0,0));sw.data.energy=38
        a=[(-.62,-.42,.14),(.60,.35,-.12),(-.15,.62,.10),(.50,-.30,-.16)][i];x0=lerp(a[0],a[0]*.35,eo(0,60,g,1.6));z0=lerp(a[1],a[1]*.3,eo(0,60,g,1.6));dd=lerp(3.75,4.25,eo(0,16,g,2))-.22*g/60+.0
        q=.035*math.exp(-g/5.);C.location=(math.sin(x0)*dd+q*math.sin(g*3),-math.cos(x0)*dd,z0*2.6+q*math.cos(g*4));aim(C,(0,0,0),a[2]*(1-.45*eo(0,60,g)))
    return S,u
# G 120f red->gold turntable
@shot("G")
def G():
    S=init();o,mx=shoe("tex_4.png","tex_gold.png");fl,fm=floor(rough=.1);C=cam(58,4)
    r1=area((-1.7,1.2,.8),(0,0,.2),.5,2,120,RED2);r2=area((1.7,1.2,.8),(0,0,.2),.5,2,120,RED2);k=area((-1.3,-1.6,1.6),(0,0,.2),1,1.4,18);t=area((0,.3,2.2),(0,0,.1),1.8,.5,28);bk=area((0,3,1.),(0,0,.2),5,.6,60,RED2);W=S.world.node_tree.nodes["Background"]
    def u(f):
        x=ss(40,92,f);o.rotation_euler=(0,0,.35+2*math.pi*(.18*f/120+.62*ss(20,100,f)));mx.inputs[0].default_value=ss(52,74,f)
        c=(1,lerp(.02,.80,x),lerp(.02,.28,x))
        for l in(r1,r2,bk):l.data.color=c
        k.data.energy=16+60*x;t.data.energy=26+30*x;fl_=ei(92,116,f,2.0);W.inputs[0].default_value=(1,.97,.90,1);W.inputs[1].default_value=3.4*fl_;v=lerp(.006,.75,fl_);P(fm)["Base Color"].default_value=(v,v,v*.97,1)
        C.location=(0,-3.05+.55*ss(0,120,f),.55+.25*ss(0,120,f));aim(C,(0,0,.22));C.data.dof.focus_distance=2.6
    return S,u
def cloth(nx,ny,sx,sy,m):
    me=bpy.data.meshes.new("cl");V=[((i/nx-.5)*sx,(j/ny-.5)*sy,0) for j in range(ny+1) for i in range(nx+1)];F_=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me.from_pydata(V,[],F_);me.polygons.foreach_set("use_smooth",[True]*len(F_));uv=me.uv_layers.new();import numpy as np
    vi=np.zeros(len(me.loops),int);me.loops.foreach_get("vertex_index",vi);A=np.array(V);uv.data.foreach_set("uv",(A[vi][:,:2]).ravel());o=link(bpy.data.objects.new("cl",me));me.materials.append(m);return o,A
def fold(A,t,amp=1):
    import numpy as np
    x,y=A[:,0],A[:,1];w=x*.9+y*.45+.25*np.sin(y*1.3+t*.8)
    r=lambda s:1-np.abs(np.sin(s))**.75
    z=.34*r(w*1.5+t*1.1)+.17*r(w*3.1-t*.9+.7*np.sin(y*.9+t*.5))+.10*np.sin(x*2.2-y*1.7+t*1.6)+.035*np.sin(w*9+t*2.2)
    B=A.copy();B[:,2]=z*amp;B[:,0]+=.12*np.sin(w*3+t);return B
def weave(m,scale,strength):
    n=m.node_tree;N=n.nodes;lk=n.links.new;uv=N.new("ShaderNodeTexCoord");h=[]
    for r in(0,math.pi/2):
        mp=N.new("ShaderNodeMapping");mp.inputs["Rotation"].default_value=(0,0,r+.785);lk(uv.outputs["UV"],mp.inputs[0]);w=N.new("ShaderNodeTexWave");w.inputs["Scale"].default_value=scale;w.inputs["Distortion"].default_value=.0;lk(mp.outputs[0],w.inputs[0]);h.append(w.outputs[1])
    a=N.new("ShaderNodeMath");a.operation='MULTIPLY';lk(h[0],a.inputs[0]);lk(h[1],a.inputs[1]);b=N.new("ShaderNodeBump");b.inputs["Strength"].default_value=strength;b.inputs["Distance"].default_value=.01;lk(a.outputs[0],b.inputs["Height"]);lk(b.outputs[0],P(m)["Normal"])
    P(m)["Anisotropic"].default_value=.5
# H 120f: 0-59 charcoal/yellow sweep, 60-119 gold weave macro
@shot("H")
def H():
    S=init(.12,(1,.98,.94),look='STD');m1=mat("ch",CHAR,.33,.15,0,sheen=.7);m2=mat("go",(.88,.60,.012),.34,.2,0,sheen=.25);weave(m1,26,.25);weave(m2,34,1.0)
    a,A1=cloth(300,360,7,8.4,m1);b,A2=cloth(300,360,7,8.4,m2);C=cam(50,2.8)
    k=area((-3.6,1,2.0),(0,0,0),.7,5,300,(1,.95,.85));r=area((3.8,-1,1.3),(0,0,0),.4,5,90,(1,1,1));import numpy as np
    def u(f):
        c2=f>=60;g=f-60 if c2 else f;t=f/30*1.15
        a.hide_render=c2
        if not c2:
            B=fold(A1,t);e=ei(0,50,g,1.7);B[:,2]+=.75-.0*g;d=(A1[:,0]*.5+A1[:,1])+6.6*e*1.25-1.2;up=np.clip(d,0,None);B[:,2]+=up**1.5*1.1;B[:,0]-=up*.25;a.data.vertices.foreach_set("co",B.ravel());a.data.update()
        B=fold(A2,t+2,1.0);b.data.vertices.foreach_set("co",B.ravel());b.data.update()
        if not c2:C.location=(.2,-1.1+.3*g/60,5.0-.35*g/60);aim(C,(0,0,.2),.35);C.data.dof.focus_distance=4.4;C.data.dof.aperture_fstop=4;C.data.lens=42
        else:C.location=(-.45+.7*g/60,-1.25+.1*g/60,1.75);aim(C,(-.2+.6*g/60,.0,.2),-.5);C.data.dof.focus_distance=1.95;C.data.dof.aperture_fstop=4.5;C.data.lens=62
    return S,u
# I 120f DO logo, lock f30
@shot("I")
def I_():
    S=init(.80,(1,.99,.965),look='STD');fl,fm=floor((.86,.855,.84),.2,False,300);C=cam(50)
    my=mat("y",(.90,.80,.008),.18,.0,1);md=mat("d",CHAR,.3,.75,.6);mw=mat("w",(.9,.9,.9),.3,0,.4,(1,1,1),.35)
    sc=1/430.;org=(601,482);oo=curve(L["dO"],sc,(735.1,483.87),.05,.006,my);dd=curve(L["dD"],sc,(402,482),.05,.006,md);pl=curve(L["dPill"],sc,(402,482),.057,.003,mw)
    x0,y0,x1,y1=L["dLabel"];lb=curve([f"M{x0} {y0}L{x1} {y0}L{x1} {y1}L{x0} {y1}Z"],sc,(601,871),.035,.006,md);tx=curve(L["dText"],sc,(601,871),.038,.001,mw)
    cz=1.0;k=area((-2.4,-2.2,3.4),(0,0,.8),1.6,1.6,75,(1,.97,.9));r=area((2.8,-.6,1.8),(0,0,.9),.3,2.8,70);sw=area((-3,-2.2,1.2),(0,0,1),.25,2.8,0)
    dx=(402-601)*sc;ox=(735.1-601)*sc
    def u(f):
        e=eo(0,30,f,2.6);im=max(0,f-30);k1=1-e
        R=277.5*sc;oo.rotation_euler=(math.pi/2,0,0);oo.rotation_euler=Euler((math.pi/2,-k1*5.2,-k1*1.0));oo.location=(ox+k1*3.0,.06+k1*-1.2,cz+0);dd.rotation_euler=(math.pi/2,0,k1*2.6);dd.location=(dx-k1*2.4,-.055-k1*.8,cz);pl.rotation_euler=dd.rotation_euler;pl.location=dd.location
        a=eo(34,54,f,3);lb.rotation_euler=(math.pi/2-(1-a)*1.5,0,0);lb.location=(0,-.12,.143);tx.rotation_euler=lb.rotation_euler;tx.location=(0,-.128,.143);lb.hide_render=tx.hide_render=a<=0
        sw.data.energy=60*ss(40,60,f)*(1-ss(100,118,f));sw.location.x=lerp(-3.2,3.2,ss(42,116,f));aim(sw,(0,0,1))
        an=lerp(.5,-.0,eo(0,44,f,2.4))-.12*ss(44,120,f);d=lerp(4.2,5.7,eo(0,40,f,2.4))-.35*ss(40,120,f);C.location=(math.sin(an)*d,-math.cos(an)*d,.98);aim(C,(0,0,.86),-.12*k1)
    return S,u
# J 60f watch macro
@shot("J")
def J():
    S=init(.3,(1,.98,.95));bpy.ops.import_scene.gltf(filepath=D+"dl/gltf/ChronographWatch.glb");obs=[o for o in S.objects if o.parent is None]
    e=link(bpy.data.objects.new("e",None))
    for o in obs:o.parent=e
    e.scale=(.2,)*3;e.location=(0,0,.62);h=S.objects["Hand Seconds"]
    for o in S.objects:
        if o.name.startswith(("Backplate Kh","Clasp")):o.hide_render=True
    floor((.75,.74,.72),.2,False);C=cam(85,2.0);k=area((-1.8,-1.8,2.2),(0,0,.6),.5,2,60);r=area((1.6,-.6,1.2),(0,0,.6),.25,2,45,(1,.86,.35));sw=area((0,-2.4,1.6),(0,0,.6),.5,1.6,40,vis=False);h.rotation_mode='XYZ';r0=h.rotation_euler.copy()
    def u(f):
        x=f/60;e.rotation_euler=(-.12,.10,.75-.55*ss(-.1,1.1,x));C.location=(0.1-.1*x,-2.0-.35*eo(0,1,x),.80-.05*x);aim(C,(.0,0,.62),.10-.1*x);C.data.dof.focus_distance=C.location.length-.28+.02;C.data.dof.focus_distance=(C.location-Vector((0,-.16,.62))).length
        sw.location.x=lerp(-1.4,1.4,x);aim(sw,(0,0,.62));h.rotation_euler=(r0.x,r0.y-math.radians(6)*int(f/8),r0.z)
    return S,u
# K 90f gyroscope: red and yellow orbits align around the product at f60
@shot("K")
def K():
    S=init(look='STD');floor(rough=.09);C=cam(50);o,_=shoe("tex_split.png");o.scale=(1.3,)*3
    m1=mat("r",RED,.18,.4,1,RED2,.35);m2=mat("y",(.90,.80,.008),.18,.0,1,(1,.85,.05),.16);R=[]
    for m,rr in((m1,.80),(m2,.95)):
        bpy.ops.mesh.primitive_torus_add(major_radius=rr,minor_radius=.034,major_segments=180,minor_segments=24);q=bpy.context.object
        for p in q.data.polygons:p.use_smooth=True
        q.data.materials.append(m);R.append(q)
    area((-2.6,-1.6,2.6),(0,0,1),.4,3,110);area((2.6,-1.6,2.6),(0,0,1),.4,3,110);bl=area((-2.6,1.8,1.2),(0,0,1.1),.6,2.6,150,RED2,False);br=area((2.6,1.8,1.2),(0,0,1.1),.6,2.6,150,(1,.8,.1),False);area((0,-.5,3.6),(0,0,1),1.6,.6,45);fl=area((0,-3.2,2.6),(0,0,1.1),2,1,0,vis=False)
    def u(f):
        e=eo(0,60,f,1.9);k1=1-e;im=max(0,f-60);z=1.18
        for q in R:q.location=(0,0,z)
        R[0].rotation_euler=(math.pi/2+k1*7.0,k1*2.2,k1*3.4);R[1].rotation_euler=(math.pi/2-k1*6.0,-k1*2.6,-k1*2.7)
        o.location=(0,0,z-.27+.02*math.sin(f*.1));o.rotation_euler=(0,.30,-.35+k1*-3.6+.18*im/30)
        fl.data.energy=420*math.exp(-im/7.)*(im>0);d=lerp(6.4,5.0,ss(0,66,f))-.35*im/30;q=.03*math.exp(-im/6.)*(im>0);C.location=(q*math.sin(im*3),-d,1.08+q*math.cos(im*3.7));aim(C,(0,0,1.08),lerp(.35,0,e))
    return S,u
LEN=dict(A=150,B=150,C=150,E=135,F=240,G=120,H=120,I=120,J=60,K=90)
if __name__=="__main__":
    n=sys.argv[1];fr=sys.argv[2];w=int(sys.argv[3]);sp=int(sys.argv[4]);S,u=SH[n]();S.render.resolution_x=w;S.render.resolution_y=w*16//9;S.cycles.samples=sp
    out=D+f"frames/{n}/";os.makedirs(out,exist_ok=True);test=len(sys.argv)>5;import time
    if test:out=D+"test/"+n+"_"
    fs=[int(x) for x in fr.split(",")] if "," in fr else (list(range(LEN[n])) if fr=="all" else [int(fr)])
    S.render.image_settings.file_format='JPEG' if test else 'PNG';ext=".jpg" if test else ".png"
    for f in fs:
        p=out+f"{f:04d}"+ext
        if os.path.exists(p) and not test:continue
        t=time.time();S.cycles.seed=f;S.frame_set(f);u(f);S.render.filepath=p;bpy.ops.render.render(write_still=True);print("@@",n,f,round(time.time()-t,2),flush=True)
