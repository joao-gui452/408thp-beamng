"""Monta o Peugeot 408 (facelift 2016-2019) no Blender a partir das pecas de p408_src/panels.py.

1) python tools/p408_src/panels.py build/pan
2) blender -b --factory-startup --python tools/build_p408.py -- build/pan [--no-export] [--donor donor.blend] [--save arq.blend]
Metros; +X esquerda, -Y frente, +Z cima.
"""
import bpy,sys,json,math
import numpy as np
from pathlib import Path
from math import sin,cos,pi,radians
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools/p408_src'))
import surface as sf, panels as pn
arg=sys.argv[sys.argv.index('--')+1:];PAN=Path(arg[0]);opt=lambda n:arg[arg.index(n)+1] if n in arg else None
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
CAR=bpy.data.collections.new('408 | Exterior exportavel');PRE=bpy.data.collections.new('Apresentacao (rodas/interior)')
for c in(CAR,PRE):scene.collection.children.link(c)

# --- materiais: nome -> cor, metal, rugosidade, alfa, emissao
M=dict(paint=((.50,.52,.54),.82,.30,1,0),chrome=((.78,.80,.82),1,.09,1,0),black=((.024,.0245,.026),0,.48,1,0),gloss=((.006,.006,.007),.1,.12,1,0),
 vao=((.002,.002,.002),0,1.,1,0),
 rubber=((.018,.018,.0185),0,.72,1,0),trim=((.035,.036,.04),0,.8,1,0),glass=((.008,.012,.012),0,.0,.70,0),glassd=((.008,.010,.012),.1,.05,1,0),glass_damaged=((.2,.23,.25),.05,.7,.8,0),
 headlight_lens=((.10,.11,.12),0,.02,.08,0),reflector=((.16,.165,.175),.80,.30,1,0),bulb=((.9,.93,.96),.1,.05,1,0),red=((.34,.003,.006),.1,.05,1,0),redd=((.035,.001,.002),.2,.12,1,0),
 refletor=((.86,.875,.89),1,.07,1,0),mascara=((.006,.006,.007),.1,.12,1,0),lowbeam=((.86,.875,.89),1,.07,1,0),highbeam=((.86,.875,.89),1,.07,1,0),drl=((.92,.95,1.),.1,.15,1,.6),fog=((.62,.64,.66),.92,.16,1,0),chmsl=((.42,.004,.008),.05,.07,1,0),brake=((.42,.004,.008),.05,.07,1,.05),reverse=((.50,.52,.54),.3,.12,1,0),
 lente=((.20,.002,.004),.05,.06,1,0),lente2=((.30,.003,.006),.05,.07,1,0),taild=((.40,.006,.008),.05,.10,1,.6),tail=((.60,.012,.012),0,.16,1,1.6),box=((.022,.003,.003),.3,.10,1,0),seta_L=((.045,.030,.018),.4,.10,1,0),seta_R=((.045,.030,.018),.4,.10,1,0),
 signal_L=((.90,.36,.02),.1,.15,1,0),signal_R=((.90,.36,.02),.1,.15,1,0),mirror=((.8,.82,.84),1,.02,1,0),plate=((.55,.56,.57),.2,.45,1,0),plate_text=((.015,.015,.015),0,.6,1,0),alloy=((.86,.87,.88),.9,.30,1,0),alloy_side=((.24,.245,.255),.70,.36,1,0),disc=((.42,.41,.40),1,.32,1,0),capa=((.085,.087,.09),.6,.35,1,0),badge=((.80,.81,.83),.85,.22,1,0),caliper=((.10,.10,.10),.5,.5,1,0),alloy_dark=((.10,.10,.11),.7,.35,1,0),
 soft=((.105,.108,.115),0,.62,1,0),leather=((.100,.102,.107),0,.46,1,0),perf=((.105,.107,.112),0,.52,1,0),stitch=((.42,.42,.41),0,.8,1,0),satin=((.62,.63,.65),1,.28,1,0),headliner=((.66,.65,.62),0,.95,1,0),tecido=((.085,.085,.09),0,.95,1,0),
 carpet=((.062,.062,.065),0,1.,1,0),mat=((.055,.055,.058),0,1.,1,0),belt=((.018,.018,.019),0,.55,1,0),dial=((.80,.80,.79),.05,.55,1,0),dialb=((.006,.005,.005),0,.12,1,0),ink=((.010,.010,.012),0,.5,1,0),red_n=((.55,.010,.008),0,.5,1,0),
 needle=((.75,.030,.010),0,.35,1,.6),print=((.62,.63,.64),0,.5,1,0),digit=((1.,.05,.015),0,.4,1,2.),amber=((1.,.42,.02),0,.4,1,1.5),redbtn=((.50,.020,.012),0,.38,1,0),quadro=((.09,.02,.012),0,.12,1,.3),lcd=((.05,.006,.004),0,.12,1,0),nav=((.05,.09,.13),0,.10,1,.4))
ALIAS={'lens':'headlight_lens'};mats={};specs={}
for n,(c,me,ro,al,em) in M.items():
    m=bpy.data.materials.new('p408_'+n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];m.diffuse_color=(*c,al)
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me;b.inputs['Roughness'].default_value=ro;b.inputs['Alpha'].default_value=al
    if n=='paint':b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.015
    if n in('black','rubber','trim','alloy_side'): # grao fino do plastico/borracha
        nt=m.node_tree;no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=900 if n!='rubber' else 500;tc=nt.nodes.new('ShaderNodeTexCoord');bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.18 if n!='alloy_side' else .05;bp.inputs['Distance'].default_value=.0006
        nt.links.new(tc.outputs['Object'],no.inputs['Vector']);nt.links.new(no.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
    if al<1:m.surface_render_method='BLENDED'
    mats[n]=m;specs['p408_'+n]=dict(color=[*c,al],metal=me,rough=ro,emission=em)

# --- acumulador de geometria
parts={}
def add(part,mat,V,N,F):
    parts.setdefault(part,[]).append((ALIAS.get(mat,mat),np.asarray(V,float),np.asarray(N,float),np.asarray(F,int)))
def mir(m):V,N,F=m;k=np.array([-1,1,1]);return V*k,N*k,F[:,::-1]
def both(part,mat,m,sig=False):
    """part com {} vira L/R"""
    for sd,q in(('L',m),('R',mir(m))):add(part.format(sd),mat+('_'+sd if sig else ''),*q)
def flat(V,F):
    """normais por face (vertices duplicados)"""
    V=np.asarray(V,float);VV=[];NN=[];FF=[]
    for f in F:
        p=V[list(f)];n=np.zeros(3)
        for i in range(len(p)):n+=np.cross(p[i]-p[0],p[(i+1)%len(p)]-p[0])
        n/=max(np.linalg.norm(n),1e-12);k=len(VV);VV+=list(p);NN+=[n]*len(p);FF+=[(k,k+i,k+i+1) for i in range(1,len(p)-1)]
    return np.array(VV),np.array(NN),np.array(FF)
def gridmesh(P,closeu=False,closev=False,out=None):
    """P[nu,nv,3] -> malha lisa; out: ponto interno p/ orientar"""
    nu,nv=P.shape[:2];V=P.reshape(-1,3);F=[]
    for i in range(nu if closeu else nu-1):
        for j in range(nv if closev else nv-1):
            a,b,c,d=i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv;F+=[(a,b,c),(a,c,d)]
    F=np.array(F);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for k in range(3):np.add.at(N,F[:,k],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-14)[:,None]
    if out is not None:
        c=np.asarray(out,float)
        if ((V-c)*N).sum()<0:N=-N;F=F[:,::-1]
    return V,N,F
def tube(pts,r,n=8,ry=None,up=(0,0,1),cap=True):
    pts=np.asarray(pts,float);t=np.gradient(pts,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];a=np.cross(t,up);a/=np.maximum(np.linalg.norm(a,axis=1),1e-9)[:,None];b=np.cross(a,t)
    ry=ry or r;th=np.arange(n)*2*pi/n;P=pts[:,None]+r*np.cos(th)[None,:,None]*a[:,None]+ry*np.sin(th)[None,:,None]*b[:,None]
    V,N,F=gridmesh(P,closev=True);w=((V-np.repeat(pts,n,0))*N).sum()
    if w<0:N=-N;F=F[:,::-1]
    if cap:
        for e,s in((0,-1),(len(pts)-1,1)):
            k=len(V);V=np.concatenate([V,P[e]]);N=np.concatenate([N,np.repeat(t[e][None]*s,n,0)]);f=np.array([(k,k+i,k+i+1) for i in range(1,n-1)])
            if np.dot(np.cross(P[e][1]-P[e][0],P[e][2]-P[e][0]),t[e]*s)<0:f=f[:,::-1]
            F=np.concatenate([F,f])
    return V,N,F
def frame(ax):
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax);u=np.cross([0,0,1.],ax);u=u/np.linalg.norm(u) if np.linalg.norm(u)>1e-6 else np.array([1.,0,0]);return u,np.cross(ax,u),ax
def lathe(c,ax,prof,n=32,shade=None):
    """prof: [(raio, altura ao longo de ax)...]; normais com vinco entre segmentos"""
    u,v,w=frame(ax);c=np.asarray(c,float);th=np.arange(n)*2*pi/n;R=np.cos(th)[:,None]*u+np.sin(th)[:,None]*v;Vs=[];Ns=[];Fs=[];k=0
    for (r0,h0),(r1,h1) in zip(prof,prof[1:]):
        d=np.array([r1-r0,h1-h0]);L=np.hypot(*d)
        if L<1e-9:continue
        nr,nh=-d[1]/L,d[0]/L;nr,nh=-nr,-nh
        V=np.concatenate([c+R*r0+w*h0,c+R*r1+w*h1]);N=np.tile(R*nr+w*nh,(2,1));i=np.arange(n);j=(i+1)%n
        F=np.concatenate([np.stack([i,j,j+n],1),np.stack([i,j+n,i+n],1)]);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);bad=(fn*N[F[:,0]]).sum(1)<0;F[bad]=F[bad][:,::-1]
        Vs.append(V);Ns.append(N);Fs.append(F+k);k+=2*n
    return np.concatenate(Vs),np.concatenate(Ns),np.concatenate(Fs)
def dome(c,ax,r,h,n=20,m=6):
    u,v,w=frame(ax);a=np.linspace(0,pi/2,m)[:,None];th=np.arange(n)*2*pi/n
    P=np.asarray(c)+(np.cos(a)*r)[...,None]*(np.cos(th)[None,:,None]*u+np.sin(th)[None,:,None]*v)+(np.sin(a)*h)[...,None]*w
    return gridmesh(P,closev=True,out=np.asarray(c)-w*r*3)
def curve_mesh(kind,data,size,ext,bev=.0004,sx=1.,off=0.):
    """texto ou poligono 2D -> malha extrudada no plano XY (Z = frente)"""
    if kind=='text':
        cu=bpy.data.curves.new('t','FONT');cu.body=data;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=3
        fp=Path('C:/Windows/Fonts/arialbd.ttf')
        if fp.exists():cu.font=bpy.data.fonts.load(str(fp),check_existing=True)
    else:
        cu=bpy.data.curves.new('p','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';sp=cu.splines.new('POLY');sp.points.add(len(data)-1)
        for q,p in zip(sp.points,data):q.co=(*p,0,1)
        sp.use_cyclic_u=True
    cu.extrude=ext/2;cu.bevel_depth=bev;cu.bevel_resolution=0;cu.offset=off;ob=bpy.data.objects.new('t',cu);scene.collection.objects.link(ob);dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));V=np.array([v.co for v in me.vertices]);F=[tuple(p.vertices) for p in me.polygons];bpy.data.objects.remove(ob);V[:,0]*=sx;V[:,2]+=ext/2;return flat(V,F)
def place(m,o,x,z):
    """leva malha do plano XY p/ origem o, eixo x (direita vista de fora) e normal z"""
    z=np.asarray(z,float);z=z/np.linalg.norm(z);x=np.asarray(x,float);x=x-z*np.dot(x,z);x/=np.linalg.norm(x);y=np.cross(z,x);B=np.stack([x,y,z]);return m[0]@B+np.asarray(o),m[1]@B,m[2]
def on(c,*px):
    p=pn.tr([(c,*q) for q in px]);return p,sf.grad(p)
def front_at(x,z):p=sf.cast(np.array([[x,0,z]]),np.array([[0,1.,0]]),-2.6,-1.2);return p[0],sf.grad(p)[0]
def rear_at(x,z):p=sf.cast(np.array([[x,0,z]]),np.array([[0,1.,0]]),2.7,1.4);return p[0],sf.grad(p)[0]
def top_at(x,y):p=sf.cast(np.array([[x,y,0]]),np.array([[0,0,1.]]),1.8,.4);return p[0],sf.grad(p)[0]
def fsurf(q):
    """coordenadas fr (metros) -> ponto na superficie"""
    q=np.atleast_2d(q)/.95;o,d,r=pn.rays('fr',q[:,0],q[:,1]);p=sf.cast(o,d,*r);return p,sf.grad(p)

# --- pecas recortadas
DEST=dict(fender='fender_F{}',quarter='quarterpanel_{}',quarterin='quarterpanel_{}',rocker='sideskirt_{}',sail='body',doorF='door_F{}',doorR='door_R{}',trimF='door_F{}',trimR='door_R{}',dinnerF='door_F{}',dinnerR='door_R{}',
 glassF='doorglass_F{}',glassR='doorglass_R{}',hood='hood',ws_frit='windshield',ws='windshield',roof='roof',sun='sunroof',rw_frit='body',rw='rearwindow',trunk='trunklid',bumpF='bumper_F',gril_bg='bumper_F',gril_frame='bumper_F',
 intk='bumper_F',gcen='bumper_F',chrm='bumper_F',drl='drl_{}',fogp='bumper_F',head_glass='headlight_{}',head_rim='headlight_{}',head_mask1='headlight_{}',head_mask2='headlight_{}',tlO='taillight_{}',tlI='trunklid',tl_brake='brakelight_{}',tl_dark='taillight_{}',
 tl_rev='reverse_{}',tl_sig='signal_R{}',tlI_rev='trunklid',tlI_brake='trunklid',tlO_l='taillight_{}',tlI_l='trunklid',tl_guia='taillight_{}',tl_lat='taillight_{}',tl_lat2='taillight_{}',tlI_guia='trunklid',tlI_mid='trunklid',tlI_cel='trunklid',bumpR='bumper_R',plr='bumper_R',diff='bumper_R',exO='bumper_R',exI='bumper_R',rrf='bumper_R',rfog='bumper_R',inner='roof_int',ws_fin='roof_int',rw_fin='roof_int',jambin='roof_int',latin='roof_int',hoodin='hood',trunkin='trunklid',**{'dp'+d+k:'doorpanel_'+d+'{}' for d in 'FR' for k in('up','in','lo')})
for f in sorted(PAN.glob('*.npz')):
    d=np.load(f);n=f.stem;mt=str(d['mat']);m=(d['V'],d['N'],d['F']);dst='p408_'+DEST.get(n,'body')
    if n in('fuel','quarterR'):add('p408_quarterpanel_R',mt,*mir(m));continue
    if n=='quarter':add('p408_quarterpanel_L',mt,*m);continue
    if bool(d['mirror']):both(dst,mt,m,sig=mt in('signal','seta'))
    else:add(dst,mt,*m)

# --- grade: filetes, barra PEUGEOT, leao
R=pn.regions();P=R['gril'].P;vmin,vmax=P[:,1].min(),P[:,1].max()
def slat(v,rx,rz,off,mat,m0=.020,x0=-1):
    u=np.linspace(-.60,.60,121);q=np.stack([u,np.full_like(u,v)],1);sd=pn.sdpoly(np.abs(q)*[1,0]+q*[0,1],P);u=u[sd<-m0]
    if x0>0:u=np.concatenate([u[u<-x0],[np.nan],u[u>x0]])
    for seg in np.split(u,np.where(np.isnan(u))[0]):
        seg=seg[~np.isnan(seg)]
        if len(seg)>3:p,n=fsurf(np.stack([seg,np.full_like(seg,v)],1));add('p408_bumper_F',mat,*tube(p+n*off,rz,6,rx))
for i,f in enumerate((.12,.30,.48,.66,.84)):
    v=vmin+(vmax-vmin)*f
    slat(v,.0035,.0035,-.010,'chrome',.018,.048 if .2<f<.75 else -1);slat(v-.002,.007,.013,-.026,'black',.010)
for f in(.21,.39,.57,.75):slat(vmin+(vmax-vmin)*f,.004,.010,-.034,'black',.008)
p,n=fsurf([[0,vmax-.016]]);
u=np.linspace(-.115,.115,25);q,nq=fsurf(np.stack([u,np.full_like(u,vmax-.0165)],1));add('p408_bumper_F','chrome',*tube(q+nq*-.004,.006,8,.0085))
add('p408_bumper_F','black',*place(curve_mesh('text','PEUGEOT',.013,.0016,0,1.7),p[0]+n[0]*.0025,(1,0,0),n[0]))
# leao em pe (patas na horizontal), desenhado a mao: corpo, cauda e tufo
def _cat(P,it=2):
    P=np.array(P,float)
    for _ in range(it):Q=np.roll(P,-1,0);P=np.stack([P*.8+Q*.2,P*.2+Q*.8],1).reshape(-1,2)
    return P
def _fita(P,w):
    P=np.array(P,float);u=np.arange(len(P));t=np.linspace(0,len(P)-1,26);P=np.stack([pn.s.Spl(np.stack([u,P[:,k]],1))(t) for k in(0,1)],1);w=np.interp(t,u,w);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.stack([-d[:,1],d[:,0]],1)*w[:,None]/2;return np.concatenate([P+n,(P-n)[::-1]])
_corpo=[(276,170),(300,140),(345,115),(402,107),(452,117),(492,146),(522,186),(545,220),(570,262),(578,288),(545,314),(488,322),(492,350),(512,390),(548,432),(590,484),(622,545),(645,610),(672,658),(652,686),(508,686),(503,660),(530,634),(572,622),(560,598),(515,568),(472,534),(440,506),(402,545),(356,596),(338,640),(338,684),(174,684),(176,656),(208,630),(258,614),(272,580),(296,524),(340,464),(368,432),(338,398),(296,382),(226,386),(126,386),(122,358),(150,334),(200,318),(238,311),(220,290),(180,274),(138,264),(136,236),(166,214),(214,218),(268,246),(318,276),(352,292),(350,268),(330,246),(356,236),(364,214),(340,205),(318,206),(326,188),(300,184)]
LIONS=[(np.array(q)-[400,397])/578*[1,-1] for q in(_cat(_corpo),_fita([(572,470),(607,432),(616,388),(603,340),(583,292),(567,240),(566,196),(588,166),(616,166)],[26,24,21,18,16,15,17,20,24]),_cat([(604,154),(634,162),(662,196),(690,252),(664,250),(636,226),(616,186)]))] # altura total = 1
def lion_mesh(h,ext,bev):
    """emblema cromado com bordas chanfradas largas; h = altura"""
    o=[curve_mesh('poly',(L_*h)*1.,0,ext,bev,off=-bev*.8) for L_ in LIONS];return cat(o)
def cat(ms):
    V=np.concatenate([m[0] for m in ms]);N=np.concatenate([m[1] for m in ms]);k=np.cumsum([0]+[len(m[0]) for m in ms]);return V,N,np.concatenate([m[2]+a for m,a in zip(ms,k)])
def lion(part,c,n,h):add(part,'badge',*place(lion_mesh(h,.0035,h*.014),c+n*.003,np.cross([0,0,1],n),n))
p,n=fsurf([[0,vmin+(vmax-vmin)*.49]]);lion('p408_bumper_F',p[0]+n[0]*-.004,n[0],.112)
# entrada inferior: laminas
Q=R['gcen'].P;a,b=Q[:,1].min(),Q[:,1].max()
for f in(.2,.42,.64,.86):
    v=a+(b-a)*f;u=np.linspace(-.75,.75,101);sd=pn.sdpoly(np.stack([np.abs(u),np.full_like(u,v)],1),Q);u=u[sd<.004];p,n=fsurf(np.stack([u,np.full_like(u,v)],1));add('p408_bumper_F','black',*tube(p-n*.022,.012,6,.0045))
for x in np.linspace(-.5,.5,9):
    p,n=fsurf(np.stack([np.full(5,x),np.linspace(a,b,5)],1));add('p408_bumper_F','black',*tube(p-n*.034,.003,6,up=(1,0,0)))
# neblina
p,n=on('f',pn.B(585,935)[1:]);c=p[0]-n[0]*.024;ax=np.array([.42,-1,0])
both('p408_bumper_F','black',lathe(c,ax,[(.052,-.005),(.046,.014),(.040,.012),(.040,.004)]));both('p408_bumper_F','fog',lathe(c,ax,[(.041,.006),(.036,-.006),(.022,-.018),(.004,-.022)]));both('p408_bumper_F','bulb',dome(c-ax*.020,ax,.009,.014,14));both('p408_bumper_F','headlight_lens',dome(c+ax*.007,ax,.041,.008))
# faróis: refletores
LAMPS={}
def lamp(boca,ax,prof,part,mat,sig,bulbo):
    """refletor parabolico que nasce no recorte da mascara, profundo; o miolo e' a malha que acende"""
    q=R[boca].P;p,n=fsurf(q);Q=p-n*.024;ax=np.asarray(ax,float)/np.linalg.norm(ax);c=Q.mean(0);LAMPS[mat]=[float(v) for v in c]
    k=np.linspace(0,1,len(Q)+1);t=np.linspace(0,1,81)[:-1];Q=np.stack([np.interp(t,k,np.r_[Q[:,i],Q[:1,i]]) for i in range(3)],1)
    A=c-ax*prof;h=(Q-A)@ax;l=Q-A-np.outer(h,ax);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(u,ax)
    def anel(S):
        return A+l[:,None]*S[None,:,None]+ax*(h[:,None]*S[None,:]**2)[...,None] # os frisos sao relevo de textura (p408_frisos)
    olho=c+ax*.5
    both('p408_headlight_{}','refletor',vira(gridmesh(anel(np.linspace(.76,1,7)),closeu=True),olho))
    m_=vira(gridmesh(anel(np.linspace(.16,.76,13)),closeu=True),olho)
    if sig:both('p408_headlight_{}','refletor',m_)
    else:both(part,mat,m_)
    both('p408_headlight_{}','chrome',tube(np.concatenate([Q,Q[:2]])+ax*.0012,.0015,8,cap=False)) # aro da boca
    r=np.linalg.norm(l,axis=1).mean()*.16+.002;b=A+ax*(h.mean()*.16**2)
    both('p408_headlight_{}','black',lathe(b,ax,[(r*1.05,-.002),(r*1.05,.004),(r*.72,.006),(r*.68,-.004),(.001,-.004)],28))
    if sig:both(part,mat,lathe(b,ax,[(bulbo,.0),(bulbo,.018)],24),sig=True);both(part,mat,dome(b+ax*.018,ax,bulbo,bulbo*1.05,24,7),sig=True)
    else:
        both('p408_headlight_{}','bulb',lathe(b,ax,[(bulbo,.0),(bulbo,.030)],20));both('p408_headlight_{}','chrome',lathe(b,ax,[(bulbo*1.32,.026),(bulbo*1.32,.040),(bulbo*1.05,.045),(.0006,.047)],24))
def vira(m,olho):
    V,N,F=m;return (V,-N,F[:,::-1]) if ((olho-V)*N).sum()<0 else m
lamp('hlA',(.30,-1,.04),.092,'p408_lowbeam_{}','lowbeam',False,.0075)
lamp('hlB',(.25,-1,.04),.080,'p408_highbeam_{}','highbeam',False,.0070)
lamp('hlC',(.62,-.78,.10),.050,'p408_signal_F{}','signal',True,.0102)
LAMPS['tail']=[float(v) for v in pn.tr([pn.E(430,400)])[0]]
# filete cromado no degrau da mascara
def grad2(f,q,e=4e-4):return np.stack([f(q+[e,0])-f(q-[e,0]),f(q+[0,e])-f(q-[0,e])],1)/(2*e)
_h=lambda q:pn.sdpoly(q,R['head'].P);_q=R['head'].P;_d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.concatenate([_q,_q[:1]]),axis=0),axis=1))];_t=np.linspace(0,_d[-1],421)[:-1];_c=np.concatenate([_q,_q[:1]]);w=np.stack([np.interp(_t,_d,_c[:,i]) for i in(0,1)],1)
w=w+(w.mean(0)-w)*1e-3
for _ in range(40):g=grad2(_h,w);w=w-g/np.maximum(np.linalg.norm(g,axis=1),1e-6)[:,None]*np.clip(_h(w)+.0150,-.002,.002)[:,None]
w=w[np.r_[True,np.linalg.norm(np.diff(w,axis=0),axis=1)>2e-4]];p,n=fsurf(np.concatenate([w,w[:2]]));both('p408_headlight_{}','chrome',tube(p-n*.0062,.0013,8,cap=False))
# placas
def plate(part,c,n,txt):
    X=np.cross([0,0,1],n);X/=np.linalg.norm(X);w,h=.200,.065;r=.008;t=np.linspace(0,2*pi,33)[:-1]
    pts=np.stack([np.sign(np.cos(t))*(w-r)+r*np.cos(t),np.sign(np.sin(t))*(h-r)+r*np.sin(t)],1)
    add(part,'black',*place(curve_mesh('poly',pts*[1.02,1.05],0,.008,0),c,X,n));c=c+n*.0082;add(part,'plate',*place(curve_mesh('poly',pts,0,.0012,.0004),c,X,n))
    U=np.cross(n,X);add(part,'plate_text',*place(curve_mesh('text',txt,.088,.0008,0,.98),c+n*.0016-U*.012,X,n));add(part,'plate_text',*place(curve_mesh('text','RJ - PORTO REAL',.019,.0008,0,1.1),c+n*.0016+U*.043,X,n))
p,n=front_at(0,.495);plate('p408_bumper_F',p+np.array([0,-.004,0]),np.array([0,-1.,.02]),'THP-0408')
p,n=rear_at(0,.527);plate('p408_bumper_R',p+np.array([0,-.022,0]),np.array([0,1.,.06]),'THP-0408')
# sensores de estacionamento
for px,part in((pn.B(540,698),'p408_bumper_F'),(pn.E(428,857),'p408_bumper_R'),(pn.E(983,845),'p408_bumper_R')):
    p,n=on(px[0],px[1:]);both(part,'black',lathe(p[0],n[0],[(.0115,-.002),(.0115,.0004),(.0100,.0006)],20));both(part,'paint',lathe(p[0],n[0],[(.0100,.0004),(.0001,.0008)],20))
# emblemas traseiros
p,n=on('r',(962.8,356.5));p[0][0]=0;p=rear_at(0,p[0][2]);lion('p408_trunklid',p[0],p[1],.083)
q,_n=on('r',(968,390));q,nq=rear_at(0,q[0][2]);add('p408_trunklid','chrome',*place(curve_mesh('text','PEUGEOT',.021,.003,.0003,1.75),q,(-1,0,0),nq))
q,_n=on('r',pn.G(910,283)[1:]);q,nq=rear_at(-abs(q[0][0]),q[0][2]);add('p408_trunklid','chrome',*place(curve_mesh('text','408',.036,.003,.0004,1.35),q,np.cross([0,0,1],nq),nq))
q,_n=on('r',pn.E(832,567)[1:]);q,nq=rear_at(abs(q[0][0]),q[0][2]);add('p408_trunklid','chrome',*place(curve_mesh('text','THP',.022,.0025,.0003,1.5),q,np.cross([0,0,1],nq),nq))
# macanetas
for a,b,part in((pn.S(1265,396),pn.S(1390,386),'p408_door_F{}'),(pn.T(584,351),pn.T(702,346),'p408_door_R{}')):
    p,_n=on('s',a[1:],b[1:]);t=np.linspace(0,1,15);L=p[0]+(p[1]-p[0])*t[:,None];Ls=sf.cast(L*[0,1,1],np.array([[1.,0,0]]),1.2,.4);n=sf.grad(Ls)
    prof=np.clip(np.sin(pi*np.clip(t,.0,1)),0,1)**.35;base=Ls+n*(.004+.030*prof)[:,None];P=[]
    for k in range(15):
        up=np.cross(n[k],[0,1,0]);up/=np.linalg.norm(up);w=.0125*(.55+.45*prof[k]);th=np.arange(12)*2*pi/12;P.append(base[k]+np.outer(np.sign(np.cos(th))*np.abs(np.cos(th))**.7*w,up)+np.outer(np.sin(th)*.0065,n[k]))
    V,N,F=gridmesh(np.array(P),closev=True);cc=np.repeat(base,12,0)
    if ((V-cc)*N).sum()<0:N,F=-N,F[:,::-1]
    both(part,'paint',(V,N,F))
    c=Ls[7]*1.;u_=np.array([0,1.,0]);v_=np.cross(n[7],u_);rr=np.linspace(0,1,6);th=np.arange(28)*2*pi/28 # concha escura sob a macaneta
    pp=(c+(rr[:,None]*np.cos(th))[...,None]*u_*.046+(rr[:,None]*np.sin(th))[...,None]*v_*.027).reshape(-1,3);pp=sf.cast(pp*[0,1,1],np.array([[1.,0,0]]),1.2,.4);nn=sf.grad(pp);both(part,'trim',gridmesh((pp+nn*.0007).reshape(6,28,3),closev=True,out=(0,0,.5)))
# friso cromado na base dos vidros
for pts,part in(([pn.Z(292,532),pn.Z(400,523),pn.Z(540,511),pn.Z(800,489),pn.Z(1037,472)],'p408_door_F{}'),([pn.Z(1050,471),pn.Z(1200,458),pn.Z(1350,448),pn.Z(1560,438),pn.Z(1660,433),pn.Z(1705,419),pn.Z(1735,387),pn.Z(1746,350)],'p408_door_R{}')):
    p=pn.tr(pts);q=pn.smooth(p[:,1:],(),False,.02);q=sf.cast(np.column_stack([0*q[:,0],q]),np.array([[1.,0,0]]),1.2,.3);n=sf.grad(q);both(part,'chrome',tube(q+n*.001,.0035,8,.0055))
# divisoria do quebra-vento
for a,b,part in((pn.S(1048,190),pn.S(1012,349),'p408_door_F{}'),(pn.T(592,131),pn.T(592,288),'p408_door_R{}')):
    p=pn.tr([a,b]);q=p[0]+(p[1]-p[0])*np.linspace(0,1,9)[:,None];q=sf.cast(q*[0,1,1],np.array([[1.,0,0]]),1.2,.3);n=sf.grad(q);both(part,'gloss',tube(q-n*.003,.008,6,.004,up=(1,0,0)))
# retrovisores
def shell(cx,cy,cz):
    U=[];nu,nv=26,28
    for i in range(nu):
        a=(i/(nu-1))*pi*.5 # 0: borda do espelho; pi/2: nariz (frente)
        s_,d=cos(a)**.75,sin(a);ring=[]
        for j in range(nv):
            t=2*pi*j/nv;c_,q_=cos(t),sin(t);ex=np.sign(c_)*abs(c_)**.62;ez=np.sign(q_)*abs(q_)**.72
            w=.110;h=.066*(1-.27*ex) # mais fino na ponta externa
            ring.append((cx+w*ex*s_-.018*d,cy-.125*d+.030*ex*(1-d)*-1-.0*q_,cz+h*ez*s_-.012*d+.010*ex))
        U.append(ring)
    return np.array(U)
c=np.array([.978,-.585,1.010]);G=shell(*c);V,N,F=gridmesh(G,closev=True,out=c+[0,-.05,0])
def corta(V,N,F,h):
    '''divide a malha exatamente no plano z=h'''
    V,N=list(V),list(N);A=[[],[]]
    for f in F:
        s_=[V[i][2]-h for i in f];up=[q>=0 for q in s_]
        if all(up) or not any(up):A[int(not up[0])].append(tuple(f));continue
        k=next(i for i in range(3) if up[i]!=up[(i+1)%3] and up[i]!=up[(i+2)%3]);a,b,d=f[k],f[(k+1)%3],f[(k+2)%3];n_=[]
        for o_ in(b,d):t_=(h-V[a][2])/(V[o_][2]-V[a][2]);V.append(V[a]+(V[o_]-V[a])*t_);N.append(N[a]+(N[o_]-N[a])*t_);n_.append(len(V)-1)
        A[int(not up[k])].append((a,n_[0],n_[1]));A[int(up[k])]+=[(n_[0],b,d),(n_[0],d,n_[1])]
    V,N=np.array(V),np.array(N);N/=np.linalg.norm(N,axis=1)[:,None];return V,N,np.array(A[0]),np.array(A[1])
V,N,Fa,Fb=corta(V,N,F,c[2]-.024);both('p408_mirror_{}','paint',(V,N,Fa));both('p408_mirror_{}','gloss',(V,N,Fb))
rim=G[0];cen=rim.mean(0);inn=cen+(rim-cen)*.90;ins=inn+[0,-.008,0]
both('p408_mirror_{}','gloss',gridmesh(np.array([rim,rim+(inn-rim)*.5+[0,.004,0],inn,ins]),closev=True,out=cen+[0,-.3,0]))
nv=len(ins);both('p408_mirror_glass_{}','mirror',(lambda V,F:(V,np.tile([[.0,1.,0]],(len(V),1)),F))(np.concatenate([ins,[ins.mean(0)]]),np.array([(j,(j+1)%nv,nv) if np.cross(ins[(j+1)%nv]-ins[j],ins.mean(0)-ins[j])[1]>0 else ((j+1)%nv,j,nv) for j in range(nv)])))
base,_n=on('s',pn.Z(452,552)[1:]);t=np.linspace(-.18,1,11)[:,None];stk=base[0]*(1-t)+(c+[-.055,-.045,-.052])*t+[.012,0,0]*np.sin(pi*t);both('p408_mirror_{}','paint',tube(stk,.0165,16,.050,up=(0,1,0)));both('p408_mirror_{}','black',tube(stk[:4]+[0,.006,-.004],.0215,16,.058,up=(0,1,0)))
sg_=stk[4:7]+[.0130,-.006,0];both('p408_mirror_signal_{}','signal',tube(sg_,.0045,8,.010,up=(0,1,0)),sig=True)
# limpadores, esguichos, antena, luz de freio alta
no=lambda x,y:sf.cast(np.column_stack([np.atleast_1d(x),np.atleast_1d(y),0*np.atleast_1d(x)]),np.array([[0,0,1.]]),1.7,.6)
for xp,x0,x1 in((.50,.40,-.24),(-.06,-.17,-.62)): # pivo na grelha; palhetas deitadas junto a base do vidro
    xs=np.linspace(x0,x1,26);p=no(xs,pn.ybase(xs)+.034+.016*np.linspace(0,1,26));n=sf.grad(p)
    add('p408_body','rubber',*tube(p+n*.003,.0022,6,.0045));add('p408_body','black',*tube(p+n*.0105,.0042,8,.0050))
    b0=no(xp,pn.ybase(xp)-.022)[0];nb=sf.grad(b0[None])[0];m_=p[12]+n[12]*.0165;t=np.linspace(0,1,14)[:,None]
    arm=(b0+nb*.012)*(1-t)+m_*t+np.array([0,0,1])*.006*np.sin(pi*t);arm[:,2]=np.maximum(arm[:,2],no(arm[:,0],arm[:,1])[:,2]+.010)
    add('p408_body','black',*tube(arm,.0075,8,.0045));add('p408_body','black',*lathe(b0-nb*.008,nb,[(.017,0),(.0165,.022),(.012,.027),(.0004,.028)],20))
for x in(-.33,.33):p,n=top_at(x,-1.47);add('p408_hood','black',*lathe(p,n,[(.016,-.002),(.013,.007),(.0005,.009)],16))
p,n=top_at(0,1.07);add('p408_body','black',*lathe(p,n,[(.030,-.002),(.022,.012),(.008,.022),(.0005,.023)],20));add('p408_body','black',*tube(p+np.array([[0,.0,.016],[0,.08,.075],[0,.17,.145],[0,.255,.205]]),.0028,8))
xs=np.linspace(-.12,.12,13);p=sf.cast(np.stack([xs,1.235+0*xs,0*xs],1),np.array([[0,0,1.]]),1.7,.6);n=sf.grad(p);add('p408_chmsl','chmsl',*tube(p-n*.014,.007,6,.012))
# caixas de roda e fundo (topo 128 mm acima do pneu: cabe o curso inteiro da suspensao)
for wy in(sf.WF,sf.WR):
    th=np.linspace(-.06,pi+.06,33);x=np.array([.44,.62,.80,.862]);P=np.stack([np.stack([np.full_like(th,xx),wy+.395*np.cos(th),.33+.39*np.sin(th)+.05*np.maximum(np.sin(th),0)**2],1) for xx in x],1);V,N,F=gridmesh(P,out=(.6,wy,1.8));both('p408_body','rubber',(V,-N,F[:,::-1]));both('p408_body','rubber',(V+N*-.006,N,F)) if 0 else None
    k=len(th);W0=P[:,0];cc=np.array([[.44,wy,.30]]);V=np.concatenate([W0,cc]);F=np.array([(i,i+1,k) for i in range(k-1)]);both('p408_body','rubber',(V,np.tile([[1.,0,0]],(k+1,1)),F))

# --- roda 12 raios, 17" (centro na origem, face para +X) e pneu 225/45 R17
def hard(sections,want):
    """liga secoes P[i,j] com normais vivas entre faixas j"""
    out=[]
    for j in range(sections.shape[1]-1):
        V,N,F=gridmesh(sections[:,j:j+2])
        if (N*want[:,j][:,None].repeat(2,1).reshape(-1,3)).sum()<0:N,F=-N,F[:,::-1]
        out.append((V,N,F))
    return out
# contornos tirados da foto de frente da roda original (px; centro 578,1524; raio 1476)
W_FACE=[(105,205),(112,180),(135,160),(240,120),(400,87),(470,80),(510,88),(535,110),(556,155),(600,340),(640,590),(676,825),(690,846),(706,836),(734,792),(738,765),(735,600),(738,300),(742,150),(748,120),(765,95),(795,84),(900,100),(1060,145),(1200,200),(1260,235),(1281,265),(1270,303),(1200,420),(1040,650),(900,840),(800,975),(700,1085),(650,1130),(590,1160),(530,1168),(480,1160),(445,1135),(400,1060),(330,900),(240,650),(160,400),(110,240)]
W_HOLE=[[(222,455),(260,455),(340,435),(395,405),(430,400),(455,415),(470,470),(480,600),(488,740),(485,900),(478,950),(455,985),(420,978),(390,950),(330,800),(245,575)],[(780,402),(800,412),(880,435),(1000,475),(1060,488),(1000,580),(900,710),(830,820),(810,848),(795,845),(778,815),(776,600)]]
RL=.234
def wheel():
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    out=[];L=lambda m,p,n=96:out.append((m,lathe((0,0,0),(1,0,0),p,n)));k_=RL/1476
    px=lambda P:(np.array(P,float)-[578,1524])*[k_,-k_]
    def loop(P,step,it=2):
        for _ in range(it): # Chaikin: cantos arredondados como no fundido
            Q=np.roll(P,-1,0);P=np.stack([P*.8+Q*.2,P*.2+Q*.8],1).reshape(-1,2)
        d=np.linalg.norm(np.roll(P,-1,0)-P,axis=1);c=np.r_[0,np.cumsum(d)];n=int(c[-1]/step);t=np.arange(n)*c[-1]/n;PP=np.concatenate([P,P[:1]]);return np.stack([np.interp(t,c,PP[:,0]),np.interp(t,c,PP[:,1])],1)
    rot=lambda P,a:P@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
    f0=loop(px(W_FACE),.0036);h0=[loop(px(q),.0045) for q in W_HOLE];sg=[(rot(f0,k*pi/3),[rot(h,k*pi/3) for h in h0]) for k in range(6)]
    lug=[np.array([cos(a),sin(a)])*.054 for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)];circ=lambda c,r,n:np.array(c)+r*np.stack([np.cos(np.arange(n)*2*pi/n),np.sin(np.arange(n)*2*pi/n)],1)
    RLUG,RCAP=.0178,.0282
    def bev(P,e):T=np.roll(P,-1,0)-np.roll(P,1,0);T/=np.linalg.norm(T,axis=1)[:,None];Q=np.stack([-T[:,1],T[:,0]],1);A=P+Q*e;return A if pn.sdpoly(A,P).mean()<0 else P-Q*e
    loops=[circ((0,0),RL-.0022,144),circ((0,0),RCAP,40)]+[circ(c,RLUG,28) for c in lug]
    for f,hs in sg:loops+=[f,bev(f,.0014)]+hs
    g=np.arange(-RL,RL,.0062);G=np.stack(np.meshgrid(g,g*.0+g),-1).reshape(-1,2);G[:,0]+=(np.arange(len(G))//len(g)%2)*.0031;G=G[np.hypot(*G.T)<RL-.006]
    dF=lambda q:np.minimum.reduce([pn.sdpoly(q,f) for f,_ in sg]);dH=lambda q:np.minimum.reduce([pn.sdpoly(q,h) for _,hs in sg for h in hs])
    a,b_=dF(G),dH(G);dl=np.min([np.hypot(*(G-c).T) for c in lug],0);G=G[(np.abs(a)>.003)&(b_>.002)&(dl>RLUG+.002)&(np.hypot(*G.T)>RCAP+.002)]
    P=np.concatenate(loops+[G]);E=[];k=0
    for l in loops:n=len(l);E+=[(k+i,k+(i+1)%n) for i in range(n)];k+=n
    v,_,f,*_=delaunay_2d_cdt([Vector(q) for q in P],E,[],0,1e-7);Q=np.array([tuple(q) for q in v]);T=np.array([t for t in f if len(t)==3]);c=Q[T].mean(1);r=np.hypot(*c.T)
    keep=(dH(c)>0)&(r<RL-.0022)&(r>RCAP)&(np.min([np.hypot(*(c-l).T) for l in lug],0)>RLUG*.995);T=T[keep]
    ar=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]);T[ar<0]=T[ar<0][:,::-1];T=T[np.abs(ar)>1e-10]
    top=lambda q:(lambda r:.0905-.013*(lambda t:t*t*(3-2*t))(np.clip((.128-r)/.062,0,1))-.0025*np.clip((r-.2)/.034,0,1)**2)(np.hypot(*q.T))
    def height(q):
        d=np.maximum(-dF(q),0);e=np.maximum(dH(q),0);b=.0014;t=np.clip((d-b)/np.maximum(d-b+e,1e-6),0,1);r=np.hypot(*q.T)
        return top(q)-np.minimum(d,b)*.8-(.044*np.clip((r-.045)/.05,.35,1))*(np.sin(t*pi/2)*.75+.25*t)
    X=height(Q);V3=np.column_stack([X,Q]);dc=dF(Q[T].mean(1));tm=np.where(dc>0,0,np.where(dc>-.0013,1,2))
    for m_,s_ in(('alloy',0),('alloy',1),('alloy_side',2)):
        t=T[tm==s_];u=np.unique(t);mp=np.zeros(len(Q),int);mp[u]=np.arange(len(u));t=mp[t];V=V3[u];fn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);N=np.zeros_like(V)
        for j in range(3):np.add.at(N,t[:,j],fn)
        N/=np.linalg.norm(N,axis=1)[:,None]
        if s_==0:
            e=1e-3;rr=np.hypot(*Q[u].T);dr=(top(np.stack([rr+e,0*rr],1))-top(np.stack([rr-e,0*rr],1)))/(2*e);N=np.column_stack([np.ones(len(u)),-dr[:,None]*Q[u]/rr[:,None]]);N/=np.linalg.norm(N,axis=1)[:,None]
        out.append((m_,(V,N,t)))
    for _,hs in sg: # espessura dos raios atras dos furos
        for h in hs:
            hx=height(h);S=np.stack([np.column_stack([hx,h]),np.column_stack([hx-.016,h])],1);V,N,F=gridmesh(S,closeu=True);cc=h.mean(0)
            if ((V[:,1:]-cc)*N[:,1:]).sum()>0:N,F=-N,F[:,::-1]
            out.append(('alloy_side',(V,N,F)))
    for c in lug:
        o=(0,*c);x0=float(top(c[None])[0]);out.append(('black',(lambda m:(m[0],-m[1],m[2][:,::-1]))(lathe(o,(1,0,0),[(RLUG,x0),(RLUG*.93,x0-.002),(.0128,x0-.022),(.0125,x0-.034)],28))));out.append(('alloy_dark',lathe(o,(1,0,0),[(.0126,x0-.034),(.0002,x0-.034)],20)))
        out.append(('chrome',lathe(o,(1,0,0),[(.0095,x0-.034),(.0095,x0-.0165),(.0078,x0-.0140),(.0003,x0-.0135)],6)))
    xc=float(top(np.array([[RCAP,0.]]))[0]);L('black',[(RCAP,xc-.004),(RCAP*.975,xc-.001)],48);L('capa',[(RCAP*.975,xc-.0005),(RCAP*.95,xc+.0012),(.0003,xc+.0022)],48)
    V,N,F=lion_mesh(.040,.0011,.0005);out.append(('badge',(np.column_stack([V[:,2]+xc+.0014,V[:,0],V[:,1]]),np.column_stack([N[:,2],N[:,0],N[:,1]]),F)))
    L('alloy',[(RL,.078),(RL,.0865),(RL-.0008,.0878),(RL-.0022,.0880)],144)
    L('alloy_side',[(RL,.078),(.2300,.070)],144)
    barrel=lathe((0,0,0),(1,0,0),[(.2130,.060),(.2060,.035),(.2030,.015),(.2030,-.060),(.2090,-.075),(.2160,-.098)],72);out.append(('alloy_side',barrel))
    L('disc',[(.141,.006),(.141,.028),(.139,.030),(.078,.030),(.076,.034),(.045,.036)],64);out.append(('caliper',flat(*box_((.020,.105,.075),(.045,.050,.110)))))
    return out
def box_(c,h):
    V=[(c[0]+sx*h[0]/2,c[1]+sy*h[1]/2,c[2]+sz*h[2]/2) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)];return V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def tyre():
    out=[];R0=.3175
    side=[(.2343,.0780),(.2350,.0900),(.2362,.0985),(.2385,.1065),(.2415,.1105),(.2445,.1095),(.2520,.1118),(.2680,.1130),(.2850,.1115),(.2960,.1085)]
    for sg in(1,-1):
        P=np.array([[(sg*x,r*cos(t),r*sin(t)) for r,x in side] for t in np.arange(96)*2*pi/96]);V,N,F=gridmesh(P,closeu=True)
        if (N[:,0]*sg).sum()<0:N,F=-N,F[:,::-1]
        out.append((V,N,F))
        # ombro com blocos
        n=64;th=[];dp=[]
        for k in range(n):
            a=2*pi*k/n;b=2*pi/n;th+=[a,a+b*.80,a+b*.801,a+b*.999];dp+=[0,0,1,1]
        sh=[(.2960,.1085,0),(.3040,.1065,.5),(.3120,.1010,1),(.3165,.0930,1),(R0-.0005,.0700,1)]
        P=np.array([[(sg*(x-.002*d*w),(r-.0055*d*w)*cos(t),(r-.0055*d*w)*sin(t)) for r,x,w in sh] for t,d in zip(th,dp)]);V,N,F=gridmesh(P,closeu=True)
        f=V[F];V2=f.reshape(-1,3);fn=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None];c=V2*[1,.8,.8]
        if ((f.mean(1)-f.mean(1)*[0,.8,.8])*fn).sum()<0:fn=-fn;F2=np.arange(len(V2)).reshape(-1,3)[:,::-1]
        else:F2=np.arange(len(V2)).reshape(-1,3)
        out.append((V2,np.repeat(fn,3,0),F2))
        for txt,r,a0 in(('225/45 R17  94W',.262,90),('TOURING  THP',.262,270)):
            for i,ch in enumerate(txt):
                if ch==' ':continue
                a=(a0-(i-(len(txt)-1)/2)*4.6)*pi/180;V,N,F=curve_mesh('text',ch,.020,.0012,0,1.15);ur=np.array([0,cos(a),sin(a)]);ut=np.array([0,sin(a),-cos(a)])*1.
                X=ut if sg>0 else -ut;nx=np.array([sg,0,0.]);X=np.cross(ur,nx);out.append((V[:,:1]*X+V[:,1:2]*ur+V[:,2:]*nx+ur*r+nx*.1118,N[:,:1]*X+N[:,1:2]*ur+N[:,2:]*nx,F))
    z=[-.070,-.055,-.0545,-.0465,-.046,-.016,-.0155,-.0065,-.006,.006,.0065,.0155,.016,.046,.0465,.0545,.055,.070];d=[0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0]
    out.append(lathe((0,0,0),(1,0,0),[(R0-.0065*q,x) for x,q in zip(z,d)],96));out.append(lathe((0,0,0),(1,0,0),[(.2185,.088),(.2185,-.088)],48))
    return out

# nervuras das lanternas
def filete(part,mat,a,b,w,h,o,**k):
    p=pn.tr([a,b]);q=p[0]+(p[1]-p[0])*np.linspace(0,1,7)[:,None];both(part,mat,tube(q+sf.grad(q)*o,w,6,h),**k)
for a,b in((pn.E(330,357),pn.E(347,432)),(pn.E(392,357),pn.E(413,429)),(pn.E(453,360),pn.E(480,430))):filete('p408_taillight_{}','taild',a,b,.0050,.0020,.0024)
for k_ in range(8):t_=k_/7;filete('p408_signal_R{}','signal',pn.E(310+334*t_,484),pn.E(321+333*t_,503),.0011,.0012,.0028,sig=True) # divisorias ambar das celulas da seta
for k_ in range(5):t_=(k_+.5)/5;filete('p408_trunklid','taild',pn.E(695+128*t_,483),pn.E(700+136*t_,503),.0016,.0014,.0028)
# --- interior
if '--sem-interior' not in arg:exec(compile((ROOT/'tools/p408_src/interior.py').read_text(encoding='utf-8'),'interior.py','exec'),globals())
# --- cria objetos
UVS=dict(refletor=14.,lowbeam=14.,highbeam=14.,mascara=12.,lente=25.,lente2=25.,taild=25.,tail=25.,box=25.,seta_L=25.,seta_R=25.,black=11.,trim=11.,rubber=4.,alloy_side=6.,red=25.,brake=25.,chmsl=25.,redd=25.,reverse=25.,signal_L=25.,signal_R=25.,drl=25.,plate=1.,soft=13.,leather=11.,perf=11.,satin=8.,headliner=12.,tecido=12.,carpet=5.,mat=5.,belt=20.,chrome=2.,gloss=2.,badge=4.,alloy_dark=6.,caliper=6.,paint=1.) # repeticoes por metro (texturas em integrate)
def build(name,geo,coll):
    V=np.concatenate([g[1] for g in geo]);N=np.concatenate([g[2] for g in geo]);k=np.cumsum([0]+[len(g[1]) for g in geo[:-1]]);F=np.concatenate([g[3]+o for g,o in zip(geo,k)]);names=list(dict.fromkeys(g[0] for g in geo));mi=np.concatenate([np.full(len(g[3]),names.index(g[0])) for g in geo])
    V=p_=np.round(V,5);ok=np.linalg.norm(np.cross(p_[F[:,1]]-p_[F[:,0]],p_[F[:,2]]-p_[F[:,0]]),axis=1)>4e-8;F=F[ok];mi=mi[ok] # sem lascas
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32))
    for m in names:me.materials.append(mats[m])
    me.polygons.foreach_set('material_index',mi.astype(np.int32));me.update(calc_edges=True);uv=me.uv_layers.new(name='UVMap');v=V[F.ravel()];a=np.abs(N[F.ravel()]);ax=a.argmax(1);ax[np.repeat(np.isin(mi,[i for i,n in enumerate(names) if n in('refletor','lowbeam','highbeam','mascara')]),3)]=1;q=np.where((ax==0)[:,None],v[:,[1,2]],np.where((ax==1)[:,None],v[:,[0,2]],v[:,[0,1]]));uv.data.foreach_set('uv',(q*np.repeat(np.array([UVS.get(n,.2) for n in names])[mi],3)[:,None]+.5).astype(np.float32).ravel())
    for i_,n_ in enumerate(names):
        if n_ in('alloy','disc') and name.startswith(('p408_wheel','roda')): # torneado: u=raio, v=angulo
            s_=np.repeat(mi==i_,3);q_=v-np.array([0,0,0]);buf=np.empty(len(v)*2,np.float32);uv.data.foreach_get('uv',buf);buf=buf.reshape(-1,2);buf[s_]=np.column_stack([np.hypot(q_[s_,1],q_[s_,2])*6.,np.arctan2(q_[s_,2],q_[s_,1])*.5]);uv.data.foreach_set('uv',buf.ravel())
        if n_ in globals().get('SC_UV',{}):
            if isinstance(SC_UV[n_],list): # varios pedacos: cada face usa o centro mais proximo
                s_=np.repeat(mi==i_,3);buf=np.empty(len(v)*2,np.float32);uv.data.foreach_get('uv',buf);buf=buf.reshape(-1,2);O_=np.array([q[0] for q in SC_UV[n_]]);rr_=np.array([max(q[2],q[3]) for q in SC_UV[n_]]);c_=v.reshape(-1,3,3).mean(1);k_=np.repeat((np.linalg.norm(c_[:,None]-O_[None],axis=2)/rr_).argmin(1),3)
                for j_,(o_,B_,w_,h_,u_,v_) in enumerate(SC_UV[n_]):s2=s_&(k_==j_);q_=(v[s2]-o_)@B_.T;buf[s2]=np.column_stack([u_[0]+(u_[1]-u_[0])*(q_[:,0]/w_+.5),v_[0]+(v_[1]-v_[0])*(q_[:,1]/h_+.5)])
                uv.data.foreach_set('uv',buf.ravel());continue
            o_,B_,w_,h_,u_,v_=SC_UV[n_];q_=(v-o_)@B_.T;s_=np.repeat(mi==i_,3);buf=np.empty(len(v)*2,np.float32);uv.data.foreach_get('uv',buf);buf=buf.reshape(-1,2);buf[s_]=np.column_stack([u_[0]+(u_[1]-u_[0])*(q_[s_,0]/w_+.5),v_[0]+(v_[1]-v_[0])*(q_[s_,1]/h_+.5)]);uv.data.foreach_set('uv',buf.ravel())
    me.validate(clean_customdata=False);me.shade_smooth();me.normals_split_custom_set_from_vertices(N.astype(np.float32)/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]);ob=bpy.data.objects.new(name,me);coll.objects.link(ob);return ob
info={n:build(n,g,CAR) for n,g in sorted(parts.items())}
wh=wheel();ty=tyre();info['p408_wheel']=build('p408_wheel',[(m,V+np.array([.0125,0,0]),N,F) for m,(V,N,F) in wh if m not in('disc','caliper')],CAR)
for i,(sx,wy) in enumerate(((1,sf.WF),(-1,sf.WF),(1,sf.WR),(-1,sf.WR))):
    geo=[(m,*q) for m,q in wh]+[('rubber',*q) for q in ty]
    if sx<0:geo=[(g[0],g[1]*[-1,-1,1],g[2]*[-1,-1,1],g[3]) for g in geo]
    o=build(f'roda_{i}',geo,PRE);o.location=(sx*.762,wy,.3175)
if opt('--donor'): # pecas do doador que continuam em uso no jogo
    want=['vivace_underbody','vivace_pedal_gas','vivace_pedal_brake_A','vavace_signalstalk','vivace_wiperstalk']
    with bpy.data.libraries.load(opt('--donor')) as (s_,d_):d_.objects=[x for x in s_.objects if x in want]
    for o in d_.objects:
        PRE.objects.link(o)
        for sl in o.material_slots:sl.material=mats['black']
LOC={'p408_steering_wheel':((.368,-.452,.851),(0,.9395,.3425))} # so na apresentacao: volante e ponteiros no lugar
def show(n,o,z,a=0.):
    from mathutils import Matrix
    z=np.asarray(z,float);z/=np.linalg.norm(z);x=np.array([-1.,0,0]);y=np.cross(z,x);x,y=x*cos(a)-y*sin(a),x*sin(a)+y*cos(a);ob=bpy.data.objects.new('ver_'+n,info[n].data);PRE.objects.link(ob);ob.matrix_world=Matrix(np.vstack([np.column_stack([-x,-y,z,o]),[0,0,0,1]]).tolist());info[n].hide_render=True;info[n].hide_set(True) if '--no-export' in arg else None
if 'p408_steering_wheel' in info:
    show('p408_steering_wheel',*LOC['p408_steering_wheel'])
    for k_,d_ in DIAL.items():show('p408_needle_small' if d_['r']<.03 else 'p408_needle_big',d_['pos'],CLN,radians(d_['a0']))
info['p408_wheel'].hide_render=True;info['p408_wheel'].hide_set(True) if '--no-export' in arg else None
tri={n:len(o.data.polygons) for n,o in info.items()};print('P408',len(tri),'malhas',sum(tri.values()),'triangulos')
SEMAO=('refletor','lowbeam','highbeam','glass','glassd','glass_damaged','headlight_lens','lens','mirror','nav','lcd','quadro','digit','amber','drl','bulb')
def oclusao():
    '''oclusao de ambiente (Cycles, 30 cm) gravada na cor dos vertices das pecas exportadas'''
    scene.render.engine='CYCLES';cy=scene.cycles;cy.samples=64;cy.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=max(2,(__import__('os').cpu_count() or 4)-2)
    w=bpy.data.worlds.new('ao');scene.world=w;w.light_settings.distance=.30;scene.render.bake.target='VERTEX_COLORS';scene.render.bake.margin=0
    obs=[]
    for n,o in info.items():
        o.data.color_attributes.new('Col','BYTE_COLOR','CORNER');o.data.color_attributes.active_color_index=0;o.data.attributes.active_color=o.data.color_attributes['Col'];k=o.data.color_attributes['Col'];k.data.foreach_set('color',np.ones(len(k.data)*4,np.float32))
        vidro=all(m.name[5:] in SEMAO for m in o.data.materials);o.hide_render=vidro;o.hide_set(vidro)
        if not vidro:obs.append(o)
    for o in PRE.objects:o.hide_render=o.name.startswith('ver_')
    for n in('p408_needle_big','p408_needle_small'):info[n].hide_render=True;obs.remove(info[n])
    info['p408_wheel'].location=(0,12,0);sw=info['p408_steering_wheel'];sw.matrix_world=bpy.data.objects['ver_p408_steering_wheel'].matrix_world.copy();bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.bake(type='AO')
    from mathutils import Matrix
    info['p408_wheel'].location=(0,0,0);sw.matrix_world=Matrix.Identity(4)
    for o in obs: # media por vertice (sem degraus) e piso: nunca preto total
        me=o.data;k=me.color_attributes['Col'];c=np.empty(len(k.data)*4,np.float32);k.data.foreach_get('color',c);c=c.reshape(-1,4);vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi);s=np.zeros(len(me.vertices));q=np.zeros(len(me.vertices));np.add.at(s,vi,c[:,0]);np.add.at(q,vi,1);s=s/np.maximum(q,1);_,wd=np.unique(np.round(np.array([v.co for v in me.vertices]),4),axis=0,return_inverse=True);wd=wd.ravel()
        T3=wd[vi].reshape(-1,3);u=np.zeros(wd.max()+1);c0=u.copy();np.add.at(u,wd,s);np.add.at(c0,wd,1);u/=np.maximum(c0,1)
        for _ in range(3): # suaviza o ruido da amostragem
            m3=u[T3].mean(1);r=np.zeros_like(u);k0=np.zeros_like(u)
            for j in range(3):np.add.at(r,T3[:,j],m3);np.add.at(k0,T3[:,j],1)
            u=np.where(k0>0,r/np.maximum(k0,1),u)
        a=np.clip(u[wd[vi]],0,1)
        mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi);nm=[m.name[5:] for m in me.materials];piso=np.array([1. if n in SEMAO else .80 if n in('paint','headliner') else .55 if n in('chrome','satin','dial','ink','stitch','print') else .48 for n in nm])[np.repeat(mi,3)]
        c[:,:3]=np.minimum(1,piso+(1-piso)*np.minimum(1,a*1.12)**1.15)[:,None];c[:,3]=1;k.data.foreach_set('color',c.ravel())
    for o in info.values():o.hide_render=False;o.hide_set(False)
    print('P408 AO',len(obs),'pecas')
MD=ROOT/'modelos_3d'
if '--no-export' not in arg:
    oclusao()
    OUT=ROOT/'vehicles/vivace/p408';bpy.ops.object.select_all(action='DESELECT')
    for o in info.values():o.select_set(True)
    bpy.context.view_layer.objects.active=info['p408_body']
    bpy.ops.wm.collada_export(filepath=str(OUT/'p408.dae'),selected=True,apply_modifiers=True,triangulate=True,use_texture_copies=False,include_children=False,include_armatures=False,export_mesh_type=0)
    import compactar;print('P408 DAE',round(compactar.compactar(OUT/'p408.dae')/1e6),'MB')
    (MD/'material_specs.json').write_text(json.dumps(specs,indent=1));(MD/'mesh_manifest.json').write_text(json.dumps({'reference':'Peugeot 408 THP sedan brasileiro 2017 (facelift)','units':'metres','front':'-Y','lamps':LAMPS,'dials':globals().get('DIAL',{}),'total_triangles':sum(tri.values()),'parts':{n:{'triangles':t,'materials':[m.name for m in info[n].data.materials]} for n,t in tri.items()}},indent=1))
if opt('--save'):bpy.ops.wm.save_as_mainfile(filepath=opt('--save'))
