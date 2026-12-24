"""Interior do 408 (facelift). Executado por build_p408.py, que fornece add, gridmesh, tube, lathe, place...
Metros; +X esquerda (motorista), -Y frente. Modelado a olho a partir de fotos; nenhuma foto vira textura."""
SC_UV={} # malhas com UV proprio (telas)
ss=pn.ss
def lerp(a,b,t):return a+(b-a)*t
def toward(m,c):
    """orienta a malha para o ponto c"""
    V,N,F=m
    if ((np.asarray(c,float)-V)*N).sum()<0:N,F=-N,F[:,::-1]
    return V,N,F
def xf(m,B,o):return m[0]@B+np.asarray(o,float),m[1]@B,m[2]
def poly2(P,step):
    P=np.asarray(P,float);d=np.linalg.norm(np.roll(P,-1,0)-P,axis=1);c=np.r_[0,np.cumsum(d)];n=max(6,int(c[-1]/step));t=np.arange(n)*c[-1]/n;Q=np.concatenate([P,P[:1]]);return np.stack([np.interp(t,c,Q[:,0]),np.interp(t,c,Q[:,1])],1)
def chaikin(P,it=2,k=.25):
    P=np.asarray(P,float)
    for _ in range(it):Q=np.roll(P,-1,0);P=np.stack([P*(1-k)+Q*k,P*k+Q*(1-k)],1).reshape(-1,2)
    return P
def rrect(w,h,r,n=6):
    a=np.linspace(0,pi/2,n);out=[]
    for cx,cy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):out+=[(cx*(w/2-r)+r*cos(a0+q),cy*(h/2-r)+r*sin(a0+q)) for q in a]
    return np.array(out)
def pad(P,h,r,step=.006,side=0.,fz=None,holes=()):
    """almofada: poligono 2D com borda arredondada (raio r, altura h) e saia lateral; plano XY, frente +Z"""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    P=np.asarray(P,float);P=poly2(P,step);k=max(1,int(np.ceil(r/step*1.2)));c0=P.mean(0)
    x0,y0=P.min(0);x1,y1=P.max(0);g=np.stack(np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step)),-1).reshape(-1,2);sd=pn.sdpoly(g,P)
    rings=[]
    T=np.roll(P,-1,0)-np.roll(P,1,0);T/=np.linalg.norm(T,axis=1)[:,None];Nn=np.stack([-T[:,1],T[:,0]],1)
    if pn.sdpoly(P+Nn*step*.2,P).mean()>0:Nn=-Nn
    if h:
        for a in np.linspace(.12,1,4):
            q=P+Nn*r*(1-cos(a*pi/2));q=q[pn.sdpoly(q,P)<-r*(1-cos(a*pi/2))*.9];rings.append(q)
    G=g[sd<-(r if h else 0)-step*.45]
    for H in holes:G=G[pn.sdpoly(G,H)>step*.4]
    hs=[poly2(H,step) for H in holes];Q=np.concatenate([P]+hs+rings+[G]);E=[];k0=0
    for l in [P]+hs:n=len(l);E+=[(k0+i,k0+(i+1)%n) for i in range(n)];k0+=n
    v,_,f,*_=delaunay_2d_cdt([Vector(q) for q in Q],E,[],0,1e-7);Q=np.array([tuple(q) for q in v]);t=np.array([q for q in f if len(q)==3]);c=Q[t].mean(1);keep=pn.sdpoly(c,P)<0
    for H in hs:keep&=pn.sdpoly(c,H)>0
    t=t[keep];ar=np.cross(Q[t[:,1]]-Q[t[:,0]],Q[t[:,2]]-Q[t[:,0]]);t[ar<0]=t[ar<0][:,::-1];t=t[np.abs(ar)>1e-10]
    d=np.clip(-pn.sdpoly(Q,P)/max(r,1e-6),0,1);z=h*np.sqrt(np.maximum(1-(1-d)**2,0))+(fz(Q) if fz else 0)
    V=np.column_stack([Q,z]);fn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);N=np.zeros_like(V)
    for j in range(3):np.add.at(N,t[:,j],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-14)[:,None]
    if side:
        for l in [P]+hs:
            zz=(fz(l) if fz else 0)+np.zeros(len(l));S=np.stack([np.column_stack([l,zz]),np.column_stack([l,zz-side])],1);sv,sn,sf_=gridmesh(S,closeu=True);cc=l.mean(0)
            if (((sv[:,:2]-cc)*sn[:,:2]).sum()<0)==(l is P):sn,sf_=-sn,sf_[:,::-1]
            t=np.concatenate([t,sf_+len(V)]);V=np.concatenate([V,sv]);N=np.concatenate([N,sn])
    return V,N,t
def text(s,h,ext=.0004,sx=1.):return curve_mesh('text',s,h,ext,0,sx)
def smoothcurve(P,n=60):
    """Catmull-Rom por pontos -> n amostras uniformes no comprimento"""
    P=np.asarray(P,float);Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,12,endpoint=False):
            a,b,c,d=Q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.array(o+[P[-1]]);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];t=np.linspace(0,s_[-1],n);return np.stack([np.interp(t,s_,o[:,k]) for k in range(P.shape[1])],1)
EYE=np.array([.36,.12,1.15])
D,CN,DP='p408_dash','p408_console','p408_doorpanel_'

# ---------------------------------------------------------------- painel
_xb=np.linspace(0,.70,40);_yb=np.interp(_xb,[0,.40,.60,.675,.70],[-1.372,-1.306,-1.202,-1.172,-1.150]);_pb=sf.cast(np.stack([_xb,_yb,0*_xb],1),np.array([[0,0,1.]]),1.7,.6);_zb=_pb[:,2]-.012 # encosta na base do para-brisa
def dprof(x,n=70):
    a=abs(x);e=np.clip((a-.60)/.17,0,1)**1.8;fy=-.075*e;c=np.exp(-(a/.17)**4);p=ss(.02,.30,-x)
    return smoothcurve([(np.interp(a,_xb,_yb)+.12*ss(.70,.78,a),np.interp(a,_xb,_zb)-.03*ss(.70,.78,a)),(np.interp(a,_xb,_yb)*.55-.52+.05*e,np.interp(a,_xb,_zb)*.35+1.018*.65-.015*e),(-.86,1.010-.015*e),(-.735+fy*.6,1.000-.012*e),(-.660+fy,.974+.004*c-.01*e),(-.612+fy+.010*c,.925),(-.592+fy+.014*c+.006*p,.868),(-.600+fy+.012*c+.006*p,.806),(-.632+fy+.01*c,.764)],n)
XS=np.linspace(-.775,.775,156);DS=np.array([[(x,*q) for q in dprof(x)] for x in XS])
V,N,F=toward(gridmesh(DS),(0,.3,1.6));cx=V[F].mean(1)
CLX,CLZ,CLY=.368,.918,-.672 # centro do quadro
cut=((np.abs(cx[:,0]-CLX)/.193)**2.8+(np.maximum(cx[:,2]-.862,0)/.148)**3.6<1)&(cx[:,1]>-.80)&(cx[:,2]>.868)|(np.abs(cx[:,0])<.106)&(cx[:,1]>-.80)&(cx[:,1]<-.668)&(cx[:,2]>.95)
add(D,'soft',V,N,F[~cut])
def dface(x,z):
    """ponto e normal na face do painel"""
    def y(x_,z_):q=dprof(x_,120);q=q[len(q)//3:];o=np.argsort(q[:,1]);return np.interp(z_,q[o,1],q[o,0])
    h=.006;p=np.array([x,y(x,z),z]);tx=np.array([2*h,y(x+h,z)-y(x-h,z),0]);tz=np.array([0,y(x,z+h)-y(x,z-h),2*h]);n=np.cross(tx,tz);n/=np.linalg.norm(n);return p,n if n[1]>0 else -n
# parte inferior: joelhos do motorista e porta-luvas
def low(x0,x1,n):
    P=[]
    for x in np.linspace(x0,x1,n):
        a=abs(x);fy=-.075*np.clip((a-.60)/.17,0,1)**1.8;P.append([(x,*q) for q in smoothcurve([(-.640+fy,.772),(-.622+fy,.762),(-.612+fy,.735),(-.618+fy,.680),(-.655+fy,.622),(-.74+fy*.5,.588),(-.90,.578)],34)])
    return toward(gridmesh(np.array(P)),(0,.4,.7))
add(D,'black',*low(-.775,-.105,60));add(D,'black',*low(.105,.775,60))
def on_low(x,z):q=low(x,x+.02,2)[0].reshape(2,-1,3)[0];q=q[1:20];o=np.argsort(q[:,2]);return np.array([x,np.interp(z,q[o,2],q[o,1]),z])
# contorno e macaneta do porta-luvas; tampa inferior do motorista
for pts in([(-.15,.752),(-.60,.752),(-.645,.70),(-.62,.632),(-.16,.632),(-.15,.752)],[(.60,.745),(.60,.655),(.17,.655)]):
    q=np.concatenate([np.linspace(a,b,14) for a,b in zip(np.array(pts)[:-1],np.array(pts)[1:])]);q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>1e-6]];add(D,'vao',*tube(np.array([on_low(*p) for p in q]),.0016,5))
h0=on_low(-.385,.722);add(D,'gloss',*place(pad(rrect(.095,.030,.013),.004,.004,.004),h0+[0,.002,0],(-1,0,0),(0,1,-.05)));add(D,'soft',*place(pad(rrect(.080,.013,.006),.007,.005,.003,.004),h0+[0,.006,.005],(-1,0,0),(0,1,-.05)))
h0=on_low(.49,.70);add(D,'vao',*place(pad(rrect(.13,.030,.006),0,.004,.006),h0+[0,.003,0],(-1,0,0),(0,1,.0)));add(D,'black',*place(pad(rrect(.034,.026,.004),.003,.003,.003,.003),on_low(.655,.735)+[0,.004,0],(-1,0,0),(0,1,0)))
V,N,F=gridmesh(np.array([[(x,y,.575) for y in(-1.05,-.86)] for x in np.linspace(-.78,.78,9)]));add(D,'vao',*toward((V,N,F),(0,0,0)))
# lateral do painel (fecha contra a porta)
for s_ in(1,-1):
    q=dprof(.775);q=np.concatenate([q,[(-.76,.70),(-.80,.60),(-1.0,.57)]]);c=np.array([-.98,.80]);V=np.array([(s_*.775,*p) for p in q]+[(s_*.775,*c)]);k=len(q);F=np.array([(i,i+1,k) for i in range(k-1)]);n=np.array([s_,0,0.]);N=np.tile(n,(len(V),1));fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F[(fn*n).sum(1)<0]=F[(fn*n).sum(1)<0][:,::-1];add(D,'soft',V,N,F)
# desembacadores e saidas do para-brisa
for x in(-.60,.60):
    for i in range(5):
        p=np.array([x-.045+.0225*i,-1.0,0]);q=dprof(p[0]);p[2]=np.interp(p[1],q[:30,0],q[:30,1])+.0008;add(D,'vao',*place(pad(rrect(.013,.045,.004),0,.003,.004),p,(1,.35,0),(0,0,1)))
for a,b in((-.50,-.06),(.06,.50)):
    xs=np.linspace(a,b,24);q=np.array([(x,-1.165,np.interp(-1.165,dprof(x)[:30,0],dprof(x)[:30,1])+.0006) for x in xs]);add(D,'vao',*tube(q,.006,4,.0012))
def vent(c,n,r=.0365,part=D):
    n=np.asarray(n,float)/np.linalg.norm(n);X=np.cross([0,0,1.],n);X/=np.linalg.norm(X);U=np.cross(n,X);c=np.asarray(c,float)
    add(part,'chrome',*lathe(c,n,[(r+.0055,-.006),(r+.0055,.0015),(r+.0040,.0045),(r+.0015,.0052),(r-.0008,.0035),(r-.0015,-.004)],44))
    V,N,F=lathe(c,n,[(r-.001,.001),(r-.004,-.030),(.001,-.032)],36);add(part,'vao',*toward((V,N,F),c+n*.3))
    for i in range(-2,3): # aletas
        v=i*.0125;w=np.sqrt(max((r-.0025)**2-v*v,1e-6));t=np.linspace(-w,w,7)[:,None];add(part,'black',*tube(c+X*t+U*v-n*.005,.0058,6,.0011,up=U+n*.35))
    for x in(-.0155,.0155):h_=np.sqrt((r-.003)**2-x*x);t=np.linspace(-h_,h_,5)[:,None];add(part,'black',*tube(c+X*x+U*t-n*.013,.0009,5,.006,up=n))
    add(part,'satin',*place(pad(rrect(.020,.0052,.002),.0016,.0015,.0018,.003),c+n*.0015,X,n));add(part,'black',*place(pad(rrect(.016,.006,.0025),.002,.002,.002,.004),c-U*(r-.0065)-n*.0005,X,n))
for x in(-.090,0,.090):p,n=dface(x,.913);vent(p+n*.004,n+[0,0,.05])
for s_ in(1,-1):p,n=dface(s_*.652,.913);vent(p+n*.005,n*[.55,1,1]+[0,0,.06])
add(D,'soft',*place(text('AIRBAG',.007,.0003,1.5),dface(-.50,.852)[0]+[0,.0006,0],(-1,0,0),dface(-.50,.852)[1]))
# capelas: quadro de instrumentos e visor central
def hood(cx,hw,zb,zt,y0,y1,lean,th=.011,p=.55,mat='soft',nt=41,ns=16):
    O=[]
    for s_ in np.linspace(0,1,ns):
        R_=[]
        for a in np.linspace(0,pi,nt):
            q=sin(a);f=q**p;w=hw*(1+.05*(1-s_));top=lerp(zt-.012,zt,ss(0,.7,s_));y=lerp(y0,y1-lean*f,s_);R_.append((cx+w*np.sign(cos(a))*abs(cos(a))**.72,y,lerp(zb,top,f)))
        O.append(R_)
    O=np.array(O);c=np.array([cx,(y0+y1)/2,zb-.05]);I_=(O-[cx,0,zb])*[1-th/hw,1,1-th/(zt-zb)]+[cx,0,zb]
    add(D,mat,*gridmesh(O,out=c));V,N,F=gridmesh(I_,out=c);add(D,'black',V,-N,F[:,::-1])
    m=(O[-1]+I_[-1])/2+[0,.0045,0];add(D,mat,*gridmesh(np.array([O[-1],O[-1]*.75+I_[-1]*.25+[0,.004,0],O[-1]*.25+I_[-1]*.75+[0,.004,0],I_[-1]]),out=O[-1].mean(0)+[0,-.3,0]))
hood(CLX,.196,.862,1.022,-.86,-.592,.034);hood(0,.112,.985,1.034,-.86,-.655,.012,.007,.42,'soft',31,10)
B=np.array([[-1,0,0],[0,-.34,.94],[0,.94,.34]]);add(D,'gloss',*xf(pad(rrect(.190,.055,.01),0,.01,.008),B,(0,-.755,.998)));add(D,'black',*toward(gridmesh(np.array([[(x,y,z) for y,z in((-.80,.984),(-.72,.985),(-.660,.984))] for x in(-.111,.111)])),(0,0,1.2)))

# quadro: quatro mostradores fisicos (ponteiros sao "props" no JBeam)
CLN=np.array([0,.9395,.3425]);CX=np.array([-1.,0,0]);CU=np.cross(CLN,CX);CB=np.stack([CX,CU,CLN]);CO=np.array([CLX,CLY,CLZ])
G='p408_gauges';clp=lambda u,v,w=0.:CO+CX*u+CU*v+CLN*w
P=chaikin([(-.186,-.050),(-.182,.030),(-.150,.075),(-.06,.092),(.06,.092),(.150,.075),(.182,.030),(.186,-.050),(.12,-.068),(-.12,-.068)],2);add(D,'black',*xf(pad(P,0,.01,.008),CB,clp(0,0)))
add(D,'black',*toward(gridmesh(np.array([[clp(u,-.050,-.004),clp(u,-.054,.030),dface(CLX-u,.886)[0]+[0,.004,0],dface(CLX-u,.878)[0]+[0,.0065,0],dface(CLX-u,.862)[0]+[0,.0055,0],dface(CLX-u,.858)[0]+[0,.001,0]] for u in np.linspace(-.190,.190,12)])),EYE+[0,0,.3]))
DIAL={}
SC_UV['quadro']=[]
def quadro(P,w,h,B_,o,x0,y0,dx,dy,part=None):
    '''pedaco do quadro vivo (HTML 1024x1024) sobre um contorno plano'''
    add(part or G,'quadro',*xf(pad(P,0,.01,.007),B_,o));SC_UV['quadro'].append((np.asarray(o,float),B_,w,h,(x0/1024,(x0+dx)/1024),(1-(y0+dy)/1024,1-y0/1024)))
def dial(name,u,v,r,a0,a1,lab,nmin,tl,small=False,seg=True,red=None,unit=None):
    """angulos em graus a partir de cima, sentido horario visto pelo motorista"""
    c=clp(u,v);DIAL[name]=dict(pos=[float(q) for q in clp(u,v,.0065)],a0=a0,a1=a1,r=r)
    add(D,'chrome',*lathe(c,CLN,[(r+.0065,0),(r+.0060,.010),(r+.0045,.0135),(r+.0020,.0140),(r+.0004,.0110),(r,.001)],56 if not small else 32))
    at=lambda a,q:(q*sin(radians(a)),q*cos(radians(a)));circ=np.array([at(a,r) for a in np.linspace(0,360,57)[:-1]])
    add(G,'dial',*xf(pad(circ,0,.01,.006),CB,clp(u,v,.0010)))
    if seg:add(G,'dialb',*xf(pad([at(a,r*.985) for a in np.linspace(125,235,24)],0,.01,.005),CB,clp(u,v,.0016)))
    n=len(lab);tot=(n-1)*nmin
    def bar(a,q0,q1,w,m,h_=.0014):d=np.array(at(a,1));e=np.array([d[1],-d[0]])*w/2;V=np.array([[*(d*q0-e),0],[*(d*q0+e),0],[*(d*q1+e),0],[*(d*q1-e),0]]);F=np.array([(0,1,2),(0,2,3)]);k=np.cross(V[1]-V[0],V[2]-V[0])[2];add(G,m,*xf((V,np.tile([[0,0,1.]],(4,1)),F if k>0 else F[:,::-1]),CB,clp(u,v,h_)))
    for i in range(tot+1):
        a=lerp(a0,a1,i/tot);M_=i%nmin==0;bar(a,r*(.90 if M_ else .935),r*.985,.0011 if M_ and not small else .0006,'red_n' if red and i/tot>=red else 'ink')
    for i,s_ in enumerate(lab):
        if s_:a=lerp(a0,a1,i/(n-1));q=at(a,r*(.77 if not small else .66));add(G,'red_n' if red and i/(n-1)>=red else 'ink',*xf(text(s_,.0082 if not small else .0048,.0002),CB,clp(u+q[0],v+q[1],.0012)))
    for a in np.linspace(a0,a1,41 if not small else 2)[:-1] if not small else []:bar(a+(a1-a0)/80,r*.560,r*.572,r*.56*radians((a1-a0)/40)*1.05,'ink',.0013)
    qx,qy,qr={'tacho':(240,240,240),'speedo':(752,240,240),'temp':(120,620,116),'fuel':(370,620,116)}[name];quadro(circ*.998,2*r,2*r,CB,clp(u,v,.0022),qx-qr,qy-qr,2*qr,2*qr)
    if unit:add(G,'ink',*xf(text(unit,.0048,.0002),CB,clp(u,v+r*.32,.0012)))
    add(G,'gloss',*lathe(clp(u,v),CLN,[(r*.10+.002,.001),(r*.10+.002,.0045),(r*.08,.0050)],24))
dial('tacho',-.101,-.002,.0535,-125,115,[str(i) for i in range(8)],5,0,red=.93,unit='rpm x1000')
dial('speedo',.101,-.002,.0535,-125,125,[str(i*10) if i%2 else '' for i in range(25)],2,0,unit='km/h')
dial('temp',-.026,.047,.0205,-60,60,['50','90','130'],2,0,True,False,.84);dial('fuel',.026,.047,.0205,-60,60,['0','½','1'],2,0,True,False)
def needle(name,L,w):
    P=np.array([(-w*1.6,-L*.20),(w*1.6,-L*.20),(w*.9,0),(w*.35,L),(-w*.35,L),(-w*.9,0)]);a=pad(P,.0010,.0010,.004,.0008);hub=lathe((0,0,0),(0,0,1),[(w*4.2,-.001),(w*4.2,.0016),(w*3.4,.0024),(.0002,.0026)],20);add(name,'needle',*a);add(name,'gloss',*hub)
needle('p408_needle_big',.046,.0015);needle('p408_needle_small',.0165,.0008)
def screen(part,mat,w,h,B_,o,u=(0,1),v=(0,1)):
    V=np.array([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],float);F=np.array([(0,1,2),(0,2,3)]);add(part,mat,V@B_+o,np.tile(B_[2],(4,1)),F);SC_UV[mat]=(o,B_,w,h,u,v)
add(D,'gloss',*xf(pad(rrect(.052,.066,.004),.002,.002,.004,.002),CB,clp(0,-.012,.001)));screen(G,'lcd',.044,.056,CB,clp(0,-.012,.0034));quadro(rrect(.044,.056,.0005),.044,.056,CB,clp(0,-.012,.0042),512,500,220,280);quadro(rrect(.132,.0300,.0005),.132,.0300,B,np.array([-.014,-.755,.998])+B[2]*.0022-B[1]*.007,0,784,680,154,D)

# ---------------------------------------------------------------- torre central
TN=np.array([0,.945,.327]);TX=np.array([-1.,0,0]);TU=np.cross(TN,TX);TB=np.stack([TX,TU,TN]);TO_=np.array([0,-.533,.752]);tw=lambda u,v,w=0.:TO_+TX*u+TU*v+TN*w
T0=chaikin([(-.103,-.122),(-.112,.060),(-.112,.112),(-.095,.121),(0,.128),(.095,.121),(.112,.112),(.112,.060),(.103,-.122)],2,.2)
add(D,'soft',*xf(pad(T0*[1.075,1.045],.006,.006,.008,.10),TB,tw(0,0,-.010)));add(D,'gloss',*xf(pad(T0,.0045,.004,.006,.008),TB,tw(0,0,-.001)))
def btn(P,o,mat='black',h=.0018,r=.0016,st=.003,side=.002,part=D):add(part,mat,*xf(pad(P,h,r,st,side),TB,o))
for x,t_ in((-.082,'MENU'),(-.052,'VOL-'),(-.0225-.003,'VOL+'),(.028,'TRAVA'),(.055,'ESP'),(.082,'PORTA')):
    zq=.101+.004*(1-(x/.1)**2);btn(rrect(.0255,.0105,.003),tw(x,zq,.0035));add(D,'print',*xf(text(t_,.0040,.0002,1.05),TB,tw(x,zq,.0056)))
btn(chaikin([(-.0135,-.0085),(.0135,-.0085),(0,.0135)],1,.12),tw(0,.106,.0035),'red',.0030,.002);tri_=np.array([(-.0055,-.0045),(.0055,-.0045),(0,.0055)]);add(D,'print',*xf(pad(tri_,0,.001,.002,holes=[tri_*.62]),TB,tw(0,.105,.0068)))
add(D,'black',*xf(pad(rrect(.176,.108,.007),0,.004,.006),TB,tw(0,.036,.0037)));fr_=rrect(.180,.112,.008);add(D,'gloss',*xf(pad(fr_,.0030,.0030,.004,.002,holes=[rrect(.162,.094,.004)]),TB,tw(0,.036,.0037)))
screen(D,'nav',.158,.090,TB,tw(0,.036,.0042),(.05,.95),(0,1))
add(D,'vao',*xf(pad(rrect(.206,.0012,.0004),0,.0004,.003),TB,tw(0,-.026,.0037)))
def knob(u,v,r,h_,lab):
    c=tw(u,v,.0035);add(D,'black',*lathe(c,TN,[(r*1.35,0),(r*1.32,.0014),(r*1.12,.0012)],40));V=[]
    m=40;P=np.array([[(r*(1+.022*(j%2)))*np.array([cos(j*pi/m),sin(j*pi/m)]) for j in range(2*m)] for _ in(0,1)]);S=np.stack([np.concatenate([P[0],np.zeros((2*m,1))],1),np.concatenate([P[1]*.95,np.full((2*m,1),h_)],1)],1);V,N,F=gridmesh(S,closeu=True)
    if (V[:,:2]*N[:,:2]).sum()<0:N,F=-N,F[:,::-1]
    add(D,'rubber',*xf((V,N,F),TB,c));add(D,'chrome',*lathe(c,TN,[(r*.96,h_-.001),(r*.93,h_+.0008),(r*.84,h_+.0006)],40));add(D,'black',*lathe(c,TN,[(r*.84,h_+.0006),(r*.80,h_-.0004),(.0003,h_-.0002)],40))
    if lab:add(D,'print',*xf(text(lab,r*.42,.0002),TB,c+TN*(h_+.0001)))
knob(-.076,-.082,.0145,.010,'AUTO');knob(.076,-.082,.0145,.010,'A/C');knob(0,-.074,.0235,.012,'')
c=tw(0,-.074,.0035);add(D,'gloss',*lathe(c,TN,[(.043,-.001),(.0425,.0018),(.0325,.0016)],48))
for i in range(9):a=radians(-62+15.5*i);add(D,'amber',*xf(pad(rrect(.0052,.0016,.0005),0,.0005,.002),np.stack([TX*cos(a)-TU*sin(a),TX*sin(a)+TU*cos(a),TN]),c+(TX*sin(a)+TU*cos(a))*.030+TN*.0030))
for q in(-.0075,0,.0075):add(D,'satin',*xf(pad(rrect(.022,.0008,.0003),0,.0003,.002),TB,c+TU*q+TN*.0125))
for u,t_ in((-.076,'20.0'),(.076,'22.0')):
    add(D,'chrome',*xf(pad(rrect(.041,.0245,.006),.0016,.0014,.003,.002),TB,tw(u,-.042,.0035)));add(D,'dialb',*xf(pad(rrect(.037,.0205,.004),0,.001,.004),TB,tw(u,-.042,.0052)));add(D,'digit',*xf(text(t_,.0125,.0002,.92),TB,tw(u,-.0425,.0054)))
for a in(-125,-90,90,125):q=radians(a);btn(rrect(.013,.018,.002),c+TX*sin(q)*.0375+TU*cos(q)*.036-TN*.0006,'black',.0012,.001)

# ---------------------------------------------------------------- console
def zc(y):return np.interp(y,[-.56,-.47,-.40,-.24,-.13,.02,.20,.36],[.640,.622,.606,.586,.566,.556,.556,.566])
def hwc(y):return np.interp(y,[-.56,-.44,-.30,-.16,0,.36],[.112,.114,.106,.094,.088,.086])
Ys=np.linspace(-.60,.36,60);P=[]
for y in Ys:
    z,h_=zc(y),hwc(y);r=.016;a=np.linspace(0,pi/2,6);P.append([(h_+.012,y,.34),(h_+.004,y,.46)]+[(h_-r+r*cos(q),y,z-r+r*sin(q)) for q in a]+[(h_*f,y,z) for f in(.66,.4,.13)])
P=np.array(P);P=np.concatenate([P,P[:,::-1]*[-1,1,1]],1);ex=ss(.31,.36,Ys)[:,None];P[:,:,2]-=ex*.012
V,N,F=gridmesh(P,out=(0,-.1,.35));c_=V[F].mean(1);hole=(c_[:,2]>zc(c_[:,1])-.012)&((np.hypot(c_[:,0]+.044,c_[:,1]-.085)<.034)|(np.hypot(c_[:,0]+.044,c_[:,1]-.160)<.034));add(CN,'black',V,N,F[~hole])
k=P[-1];V=np.concatenate([k,[k.mean(0)]]);n=len(k);F=np.array([(i,i+1,n) for i in range(n-1)]+[(n-1,0,n)]);fn=np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]]);add(CN,'black',V,np.tile([[0,1.,0]],(n+1,1)),F if fn[1]>0 else F[:,::-1])
for y in(.085,.160): # porta-copos
    c=np.array([-.044,y,zc(y)]);add(CN,'black',*lathe(c,(0,0,1),[(.0365,-.002),(.0365,.0018),(.034,.0028),(.0322,.0012)],36));add(CN,'rubber',*toward(lathe(c,(0,0,1),[(.0325,.0015),(.031,-.050),(.0005,-.051)],36),c+[0,0,.3]))
add(CN,'rubber',*place(pad(rrect(.052,.085,.012),0,.004,.008),(-.046,-.055,zc(-.055)+.0008),(1,0,0),(0,.06,1)));add(CN,'black',*lathe((-.050,-.098,zc(-.098)),(0,.05,1),[(.0125,0),(.0125,.009),(.011,.0105),(.0003,.0108)],28));add(CN,'chrome',*lathe((-.050,-.098,zc(-.098)),(0,.05,1),[(.0145,0),(.014,.002),(.0126,.002)],28))
# moldura preto-brilhante que desce da torre e envolve a alavanca
q=smoothcurve([(.094,-.512,.668),(.106,-.482,.640),(.110,-.41,.612),(.103,-.33,.602),(.088,-.25,.592),(.055,-.205,.588),(0,-.192,.587)],36);q=np.concatenate([q,q[::-1][1:]*[-1,1,1]]);add(CN,'satin',*tube(q,.0165,12,.0065,up=(0,0,1)))
zg=lambda Q:0*Q[:,0];GT=np.array([0,-.318,.6035]);gn=np.array([0,.105,1.]);shield=lambda k:chaikin(np.array([(-.060,.088),(.060,.088),(.074,.020),(.062,-.045),(.030,-.085),(-.030,-.085),(-.062,-.045),(-.074,.020)])*k,2)
add(CN,'black',*place(pad(shield(1.24)*[1,.99],.004,.006,.007,.02),GT-[0,0,.004],(1,0,0),gn));add(CN,'black',*place(pad(shield(1.0),.006,.006,.006,.004),GT+[0,0,.001],(1,0,0),gn))
def gate(part): # placa cromada com trilho em degraus
    slot=np.array([(-.006,.050),(.008,.050),(.008,.012),(.014,.012),(.014,-.012),(.008,-.012),(.008,-.044),(-.026,-.044),(-.026,-.010),(-.014,-.010),(-.014,-.030),(-.006,-.030)])*1.22;o=GT+np.array([0,0,.0145]) # folga: a base do console se mexe em outro grupo de nos
    add(part,'chrome',*place(pad(shield(.86),.0026,.003,.012,.002,holes=[slot]),o,(1,0,0),gn));add(part,'vao',*place(pad(shield(.82),0,.002,.01),o-[0,0,.0022],(1,0,0),gn))
    for i,l in enumerate('PRND'):add(part,'ink',*place(text(l,.0080,.0003),o+np.array([.034,-.044+.026*i,.0026-(-.044+.026*i)*.105]),(-1,0,0),gn))
    add(part,'ink',*place(text('+',.009,.0003),o+np.array([-.044,-.008,.0036]),(-1,0,0),gn));add(part,'ink',*place(text('–',.009,.0003),o+np.array([-.044,.030,-.0004]),(-1,0,0),gn))
gate('p408_shifterbase_A')
SH='p408_shifter_A';a=np.array([0,-.318,.596]);b=np.array([0,-.336,.672]);add(SH,'chrome',*tube(np.linspace(a,b,6),.0052,14));add(SH,'chrome',*lathe(b-[0,0,.004],b-a,[(.012,0),(.0135,.004),(.0125,.012),(.009,.014)],24))
def loftz(c0,c1,secs,n=24,p=.8):
    """secoes (t, rx, ry) superelipticas ao longo de c0->c1"""
    c0,c1=np.array(c0,float),np.array(c1,float);ax=(c1-c0)/np.linalg.norm(c1-c0);X=np.array([1.,0,0]);Y=np.cross(ax,X);Y/=np.linalg.norm(Y);th=np.arange(n)*2*pi/n;C,S_=np.cos(th),np.sin(th);C=np.sign(C)*abs(C)**p;S_=np.sign(S_)*abs(S_)**p
    return gridmesh(np.array([c0+(c1-c0)*t+np.outer(C*rx,X)+np.outer(S_*ry,Y) for t,rx,ry in secs]),closev=True,out=(c0+c1)/2)
def knobsh(part,o,m='leather'):
    b=np.array(o,float);e=b+[0,-.020,.092];add(part,m,*loftz(b,e,[(0,.012,.013),(.06,.0155,.017),(.3,.0185,.022),(.62,.0225,.026),(.85,.0230,.0265),(.95,.019,.022),(1,.008,.009),(1.003,.0002,.0002)],28))
    add(part,'chrome',*loftz(b,e,[(.74,.0231,.0266),(.80,.0238,.0273),(.88,.0236,.0270),(.95,.0197,.0227),(1.,.0087,.0097),(1.006,.0002,.0002)],28))
    add(part,'gloss',*loftz(b+[0,.0085,.018],b+[0,-.0045,.080],[(0,.004,.016),(.1,.009,.0165),(.7,.0125,.0195),(.95,.009,.0185),(1,.002,.012)],16))
knobsh(SH,b+[0,-.001,.006])
SM='p408_shifter_M';b=np.array([0,-.318,.672]);add(SM,'chrome',*tube(np.linspace([0,-.318,.60],b,5),.0055,14));add(SM,'leather',*loftz(b,b+[0,-.006,.060],[(0,.011,.011),(.15,.015,.015),(.5,.020,.021),(.8,.0235,.0245),(.95,.017,.018),(1,.0003,.0003)],28,1.));add(SM,'satin',*lathe(b+[0,-.0058,.0585],(0,-.1,1),[(.015,-.001),(.014,.0016),(.0003,.0022)],28));add(SM,'print',*place(text('1  3  5',.0052,.0002),b+[0,-.0090,.0610],(-1,0,0),(0,-.1,1)))
BM='p408_shifter_boot_M';R_=[]
for t in np.linspace(0,1,15):
    ring=shield(.74)*(1-t)**1.25*[1,1]+0;th=np.linspace(0,2*pi,len(ring),endpoint=False);w=lerp(1,1+.10*np.sin(t*pi*3.2),1);R_.append(np.column_stack([-ring[:,0]*w+np.cos(th)*0,GT[1]-(ring[:,1])*w-.0*t,np.full(len(ring),.612+.062*t**.75)+.0025*np.sin(th*7)*np.sin(pi*t)])+(np.column_stack([np.cos(-np.arctan2(ring[:,1],-ring[:,0]))*.0085*t,-np.sin(np.arctan2(ring[:,1],-ring[:,0]))*0,0*th])))
add(BM,'leather',*gridmesh(np.array(R_),closev=True,out=(0,GT[1],.60)));add(BM,'chrome',*place(pad(shield(.80),.003,.003,.004,.002,holes=[shield(.72)]),GT+[0,0,.0078],(1,0,0),gn))
# freio de mao
HB='p408_handbrake';p0=np.array([.026,.045,.585]);p1=np.array([.026,-.165,.632]);add(HB,'leather',*loftz(p1+(p0-p1)*.62,p1,[(0,.013,.013),(.05,.016,.017),(.5,.0165,.0185),(.92,.0145,.0165),(1,.010,.012),(1.003,.0003,.0003)],22,.85));add(HB,'black',*tube(np.linspace(p0,p1+(p0-p1)*.6,5),.0085,12,.012));add(HB,'chrome',*lathe(p1-[0,.0005,0],p1-p0,[(.0062,-.004),(.0062,.007),(.005,.009),(.0002,.0095)],18))
R_=[]
for t in np.linspace(0,1,13):
    th=np.arange(36)*2*pi/36;w=(1-t)**.8;R_.append(np.stack([.026+np.sign(np.cos(th))*abs(np.cos(th))**.7*(.016+.022*w)*(1+.05*np.sin(5*pi*t)),.015-.020*t+np.sign(np.sin(th))*abs(np.sin(th))**.7*(.020+.040*w)*(1+.04*np.sin(5*pi*t)),zc(.0)-.002+.040*t+.003*np.sin(th*6+t*4)*np.sin(pi*t)],1))
add(CN,'leather',*gridmesh(np.array(R_),closev=True,out=(.026,.01,.55)))
# apoio de braco central
def cush(hw,L,hf,dep,mat,o,B_,part,r=.03,nx=60,ny=50,mf=None,rc=.05,grooves=(),st=(),gw=.0042,gd=.0036,ends=(1,1)):
    """estofado: hw(t) meia largura, hf(x,t) relevo; bordas arredondadas (raio r) e saia dep; sulcos e costuras em (x,t)"""
    q=r*pi/2+dep-r;a=np.linspace(-1,1,nx+1);a=np.sign(a)*np.where(abs(a)>.72,lerp(.72,1,(abs(a)-.72)/.28),abs(a));tL=np.concatenate([np.linspace(0,.18,10)[:-1] if ends[0] else [],np.linspace(.18 if ends[0] else 0,.82 if ends[1] else 1,ny),np.linspace(.82,1,10)[1:] if ends[1] else []])
    def split(s_,H): # comprimento de arco -> (posicao, queda)
        e=s_-(H-r);f=np.clip(e/r,0,pi/2);return np.where(e<=0,s_,H-r+r*np.sin(f)),np.where(e<=0,0,r*(1-np.cos(f))+np.maximum(e-r*pi/2,0))
    T_=np.zeros(len(tL));dT=np.zeros(len(tL));z0,z1=(.18 if ends[0] else 0),(.82 if ends[1] else 1)
    for i,t in enumerate(tL):
        if ends[0] and t<.18:p,d=split((1-t/.18)*(r+q),r+0.);T_[i]=r-p+0.;dT[i]=d;
        elif ends[1] and t>.82:p,d=split((t-.82)/.18*(r+q),r+0.);T_[i]=L-r+p;dT[i]=d
        else:T_[i]=lerp(r if ends[0] else 0,L-r if ends[1] else L,(t-z0)/(z1-z0))
    X=np.zeros((nx+1,len(tL)));Z=X.copy();TT=np.tile(T_,(nx+1,1));dX=X.copy()
    for j,t in enumerate(T_):
        e=min(t if ends[0] else 9,L-t if ends[1] else 9);H=hw(t)-(rc-np.sqrt(max(rc*rc-max(rc-e,0)**2,0)) if e<rc else 0);A=H-r+q+r*0;s_=np.abs(a)*A
        s_=np.where(np.abs(a)<.72,np.abs(a)/.72*(H-r),H-r+(np.abs(a)-.72)/.28*q);p,d=split(s_,H);X[:,j]=np.sign(a)*p;dX[:,j]=d
    H_=hf(X,TT);gp=np.stack([X.ravel(),TT.ravel()],1)
    def pd(Q,P):
        P=np.asarray(P,float);o_=np.full(len(Q),9.)
        for i in range(0,len(P)-1):v=P[i+1]-P[i];w=Q-P[i];u=np.clip((w@v)/max(v@v,1e-12),0,1);o_=np.minimum(o_,np.hypot(*(w-u[:,None]*v).T))
        return o_
    for g in grooves:H_=H_-gd*np.exp(-(pd(gp,g)/gw)**2).reshape(X.shape)
    dd=np.minimum(dX+dT[None],dep);Z=H_*(1-np.clip((dd-r)/(dep-r),0,1))-dd;B_=np.asarray(B_,float);o=np.asarray(o,float);PW=np.stack([X,TT,Z],-1)@B_+o
    V,N,F=gridmesh(PW,out=o+np.array([0,L/2,-dep])@B_)
    OUT=np.concatenate([np.stack([X,TT],-1)[0],np.stack([X,TT],-1)[1:,-1],np.stack([X,TT],-1)[-1,::-1][1:],np.stack([X,TT],-1)[::-1,0][1:-1]]) # contorno da saia
    lx=np.stack([X,TT],-1).reshape(-1,2)[F].mean(1);m=mf(lx[:,0],lx[:,1]) if mf else np.zeros(len(F),bool);fl=np.stack([dX+dT[None]],-1).reshape(-1)[F].mean(1);m=m&(fl<.012)
    add(part,mat,V,N,F[~m])
    if m.any():add(part,'perf',V,N,F[m])
    tz=lambda q:hf(q[:,0],q[:,1]) # costura: pontos claros individuais
    for g,mi in st:
        for sgn in((1,-1) if mi else (1,)):
            c_=smoothcurve(np.asarray(g,float)*[sgn,1],max(4,int(np.linalg.norm(np.diff(np.asarray(g,float),axis=0),axis=1).sum()/.0075)));d=np.gradient(c_,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n_=np.stack([-d[:,1],d[:,0]],1);sv=[];sfc=[]
            for s0 in(.0,):
                c0,c1=c_-d*.0023,c_+d*.0023;q=np.stack([c0-n_*.0006,c1-n_*.0006,c1+n_*.0006,c0+n_*.0006],1).reshape(-1,2);hwq=np.array([hw(t) for t in np.clip(q[:,1],0,L)]);dq=split(np.minimum(np.abs(q[:,0]),hwq),hwq)[1]*0;z=tz(q)+.0009
                e=np.maximum(np.abs(q[:,0])-(hwq-r),0);z=z-(r-np.sqrt(np.maximum(r*r-np.minimum(e,r*.98)**2,0)));e=np.maximum(r-q[:,1],0) if ends[0] else 0*z;z=z-(r-np.sqrt(np.maximum(r*r-np.minimum(e,r*.98)**2,0)))
                e=np.maximum(q[:,1]-(L-r),0) if ends[1] else 0*z;z=z-(r-np.sqrt(np.maximum(r*r-np.minimum(e,r*.98)**2,0)))
                VV=np.column_stack([q,z])@B_+o;k=np.arange(len(c_))*4;FF=np.concatenate([np.stack([k,k+1,k+2],1),np.stack([k,k+2,k+3],1)]);nn=B_[2]
                if np.dot(np.cross(VV[1]-VV[0],VV[2]-VV[0]),nn)<0:FF=FF[:,::-1]
                add(part,'stitch',VV,np.tile(nn,(len(VV),1)),FF)
    return OUT
cush(lambda t:.072,.20,lambda x,t:.010*(1-(x/.08)**2),.045,'leather',(0,.155,.640),[[1,0,0],[0,1,.02],[0,-.02,1]],CN,.018,20,14,rc=.02,st=[([(.050,.02),(.050,.18)],1)])
add(CN,'black',*flat(*box_((0,.27,.585),(.060,.10,.07))))

# ---------------------------------------------------------------- volante (coordenadas locais: x direita, y cima, z motorista)
# medido na foto oficial do habitaculo: aro redondo, almofada larga em "escudo", tres raios fundidos no aro
SW='p408_steering_wheel';RA=.1715;ZA=.066
def sdvol(p):
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2];r=np.hypot(x,y);a=np.degrees(np.arctan2(y,x)) # 0 = lateral, 90 = topo
    mr=.0158+.0026*ss(-52,-30,a)*(1-ss(44,62,a)) # empunhadura mais grossa entre as emendas
    ring=np.hypot(r-RA,(z-ZA)/1.10)-mr
    def caixa(cx,cy,cz,bx,by,bz,rr):q=np.stack([np.abs(x-cx)-bx,np.abs(y-cy)-by,np.abs(z-cz)-bz],-1)+rr;return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-rr
    lat=caixa(.125,-.007+.05*(x-.125)*0,.050+.010*ss(.115,.165,x),.045,.030,.0125,.011)
    bx=.0300+.0045*ss(-.125,-.160,y);inf=caixa(0,-.137,.049+.013*ss(-.115,-.165,y),bx,.032,.0125,.011)
    return sf.smin(sf.smin(ring,lat,.022),inf,.020)
def redenet(f,lo,hi,h):
    """superficie implicita -> malha (surface nets) com vertices e normais exatos"""
    lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/h).astype(int)+1;g=np.stack(np.meshgrid(*[lo[k]+h*np.arange(n[k]) for k in range(3)],indexing='ij'),-1);S=f(g)
    c=np.zeros(n-1);w=np.zeros((*(n-1),3));sl=lambda o:tuple(slice(o[k],n[k]-1+o[k]) for k in range(3))
    for ax in range(3):
        for o in np.ndindex(2,2):
            q=list(o);q.insert(ax,0);r_=list(q);r_[ax]=1;a,b=S[sl(q)],S[sl(r_)];m=(a<0)!=(b<0);t=np.where(m,a/np.where(m,a-b,1),0)[...,None];P=g[sl(q)]*(1-t)+g[sl(r_)]*t;w+=np.where(m[...,None],P,0);c+=m
    k=c>0;V=w[k]/c[k][:,None];ID=np.full(c.shape,-1);ID[k]=np.arange(k.sum())
    def gr(p,e=3e-4):G_=np.stack([f(p+e*np.eye(3)[i])-f(p-e*np.eye(3)[i]) for i in range(3)],-1)/(2*e);return G_
    for _ in range(3):G_=gr(V);V=V-G_*(f(V)/np.maximum((G_*G_).sum(1),1e-9))[:,None]
    N=gr(V);N/=np.linalg.norm(N,axis=1)[:,None];Q=[]
    for ax in range(3):
        a=np.moveaxis(S,ax,0);m=(a[:-1]<0)!=(a[1:]<0);i0,i1,i2=np.where(m);u,v=[k for k in range(3) if k!=ax];ok=(i1>0)&(i2>0)&(i1<n[u]-1)&(i2<n[v]-1);i0,i1,i2=i0[ok],i1[ok],i2[ok]
        def at(d,e):idx=[0]*3;idx[ax]=i0;idx[u]=i1+d;idx[v]=i2+e;return ID[tuple(idx)]
        Q.append(np.stack([at(-1,-1),at(0,-1),at(0,0),at(-1,0)],1))
    Q=np.concatenate(Q);Q=Q[(Q>=0).all(1)];F=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(fn*N[F].sum(1)).sum(1)<0;F[fl]=F[fl][:,::-1];return V,N,F[np.linalg.norm(fn,axis=1)>1e-11]
V,N,F=redenet(sdvol,(-.200,-.200,.026),(.200,.200,.094),.0036);add(SW,'leather',V,N,F)
def anel(a,r_,raio,m='vao',nseg=26): # emenda do couro em volta do aro
    d=np.array([cos(a),sin(a),0]);t=np.arange(nseg+1)*2*pi/nseg;P=d*RA+np.outer(np.cos(t),d)*(r_)+np.outer(np.sin(t),[0,0,1.])*(r_*1.10)+[0,0,ZA];add(SW,m,*tube(P,raio,6))
for a in(46,-37):
    for s_ in(1,-1):anel(radians(a if s_>0 else 180-a),.0163 if a>0 else .0176,.0009)
for a0,a1 in((34,146),(202,250),(290,338)): # costura interna, so onde nao ha raio
    for a in np.arange(a0,a1,1.45):
        a=radians(a);d=np.array([cos(a),sin(a),0]);t=np.array([-d[1],d[0],0]);am=np.degrees(np.arctan2(d[1],abs(d[0])));q=.0158+.0026*float(ss(-52,-30,am)*(1-ss(44,62,am)))
        c=d*(RA-q-.0004)+np.array([0,0,ZA+.004]);e=t*.0021;z_=np.array([0,0,.0014]);w=t*.0006;V=np.array([c-e-z_-w,c-e-z_+w,c+e+z_+w,c+e+z_-w]);F=np.array([(0,1,2),(0,2,3)]);nn=-d
        if np.dot(np.cross(V[1]-V[0],V[2]-V[0]),nn)<0:F=F[:,::-1]
        add(SW,'stitch',V,np.tile(nn,(4,1)),F)
half=[(0,.0640),(.030,.0622),(.0555,.0565),(.0800,.0470),(.1030,.0340),(.1210,.0220),(.1280,.0130),(.1290,-.0040),(.1270,-.0300),(.1210,-.0375),(.0980,-.0440),(.0720,-.0580),(.0500,-.0780),(.0380,-.0990),(.0325,-.1180),(.0290,-.1225),(0,-.1230)]
hub=chaikin(np.array(half+[(-x_,y_) for x_,y_ in half[1:-1][::-1]]),2,.22)
domo=lambda q:.0105*(1-np.clip(np.abs(q[:,0])/.135,0,1)**2.2)-.010*ss(.028,.066,q[:,1]+.10*np.abs(q[:,0])**1.0*0)-.004*ss(-.06,-.125,q[:,1])
for _ in range(14): # contorno reamostrado: cantos sem serrilha
    s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.vstack([hub,hub[:1]]),axis=0),axis=1))]);t_=np.linspace(0,s_[-1],181)[:-1];hub=np.stack([np.interp(t_,s_,np.append(hub[:,k_],hub[0,k_])) for k_ in(0,1)],1);hub=hub*.5+.25*(np.roll(hub,1,0)+np.roll(hub,-1,0))
add(SW,'soft',*xf(pad(hub,.0135,.013,.0045,.030,fz=domo),np.eye(3),(0,0,.0520)));add(SW,'vao',*xf(pad(hub*[1.018,1.022],0,.002,.007,.02),np.eye(3),(0,0,.0500)))
V,N,F=lion_mesh(.0385,.0016,.0006);add(SW,'badge',V+[.001,.0065,.0753],N,F);add(SW,'soft',*xf(text('AIRBAG',.0068,.0006,1.35),np.eye(3),(0,-.0735,.0708)))
for s_ in(1,-1): # buzina: marca discreta em cada ponta
    o=np.array([s_*.108,.004,.0695]);add(SW,'black',*xf(text('◁' if s_>0 else '▷',.0060,.0002),np.eye(3),o))
add(SW,'black',*lathe((0,0,0),(0,0,1),[(.045,-.030),(.052,.0),(.080,.034),(.082,.042)],40))
WC=np.array([.368,-.4660,.8895]);WA=np.array([0,.9395,.3425]);add(D,'black',*loftz(WC-WA*.30,WC-WA*.028,[(0,.060,.050),(.45,.062,.052),(.85,.056,.048),(1,.050,.046),(1.002,.001,.001)],28,.7))

for g_ in(SW,'p408_needle_big','p408_needle_small'):parts[g_]=[(m,V*[-1,-1,1],N*[-1,-1,1],F) for m,V,N,F in parts[g_]] # o jogo monta com 180 graus
# ---------------------------------------------------------------- bancos dianteiros
def seat_front(part,cx_):
    bol=lambda x,a,b:ss(a,b,np.abs(x))
    B_=np.array([[1.,0,0],[0,.990,-.140],[0,.140,.990]]);L=.50;hw=lambda t:.262-.022*ss(.30,0,t)
    sd=[(.128,.02),(.134,.12),(.140,.30),(.146,.50)];sm=[(-.133,.115),(-.09,.140),(0,.158),(.09,.140),(.133,.115)]
    cush(hw,L,lambda x,t:.036*bol(x,.135,.205)*ss(-.02,.12,t)-.030*ss(.20,.262,np.abs(x))**2-.010*np.exp(-(x/.12)**2)*ss(.1,.3,t)+.016*np.exp(-((t-.07)/.06)**2),.150,'leather',(cx_,-.325,.532),B_,part,.034,72,64,mf=lambda x,t:(np.abs(x)>.143)&(np.abs(x)<.196)&(t>.05),
        grooves=[sd,np.array(sd)*[-1,1],sm,[(-.140,.330),(.140,.330)],[(.200,.03),(.203,.5)],[(-.200,.03),(-.203,.5)]],st=[([(.2065,.03),(.2090,.25),(.2090,.49)],1),([(-.190,.026),(-.09,.018),(0,.016),(.09,.018),(.190,.026)],0),([(.1975,.05),(.1975,.25),(.1975,.49)],1)])
    an=radians(21.5);U=np.array([0,sin(an),cos(an)]);H=np.array([0,-cos(an),sin(an)]);B2=np.array([[1.,0,0],U,H]);L=.640;hw=lambda t:.232+.036*np.exp(-((t-.30)/.17)**2)-.062*ss(.44,.64,t)
    sd=[(.120,.02),(.128,.20),(.134,.36),(.120,.50),(.095,.585)];sm=[(-.128,.440),(-.07,.470),(0,.480),(.07,.470),(.128,.440)];O=np.array([cx_,.112,.462])
    Pb=cush(hw,L,lambda x,t:(.058*np.exp(-((t-.26)/.24)**2)+.010)*bol(x,.125,.205)-.034*ss(.205,.268,np.abs(x))**2+.012*np.exp(-((t-.17)/.08)**2)*np.exp(-(x/.13)**2)-.008*np.exp(-((t-.42)/.10)**2)*np.exp(-(x/.15)**2),.105,'leather',O+H*.052,B2,part,.034,72,72,rc=.075,mf=lambda x,t:(np.abs(x)>.136)&(np.abs(x)<.196)&(t<.52)&(t>.03),
        grooves=[sd,np.array(sd)*[-1,1],sm,[(-.126,.235),(.126,.235)],[(.200,.03),(.206,.30),(.180,.54)],[(-.200,.03),(-.206,.30),(-.180,.54)]],st=[([(.2085,.04),(.2145,.30),(.187,.545)],1),([(-.115,.606),(0,.612),(.115,.606)],0)])
    # encosto: costas com porta-revistas
    BK=np.array([[-1.,0,0],U,-H]);add(part,'black',*xf(pad(Pb*[-1,1],.016,.03,.016,.012),BK,O-H*.050));add(part,'black',*xf(pad(rrect(.34,.20,.03),.010,.012,.012,.004),BK,O-H*.066+U*.20))
    # encosto de cabeca
    B3=np.array([[1.,0,0],U,H]);hh=O+U*.672+H*.018;cush(lambda t:.128-.018*ss(.08,.17,t),.165,lambda x,t:.010*np.exp(-((t-.09)/.05)**2)-.022*(x/.13)**2,.092,'leather',hh+H*.032,B3,part,.034,36,22,rc=.045,grooves=[[(-.12,.045),(.12,.045)]]);add(part,'leather',*xf(pad(rrect(.215,.135,.04),.012,.02,.012,.02),BK,hh-H*.055+U*.080))
    for x in(-.062,.062):add(part,'chrome',*tube(np.linspace(O+U*.610+[x,0,0],hh+U*.03+[x,0,0],4)-H*.012,.006,10))
    # base, trilhos e alavancas
    add(part,'black',*flat(*box_((cx_,-.055,.400),(.40,.42,.070))))
    for x in(-.17,.17):add(part,'satin',*flat(*box_((cx_+x,-.05,.345),(.030,.56,.022))))
    so=np.sign(cx_);add(part,'black',*place(pad(chaikin([(-.21,-.030),(.19,-.030),(.21,.020),(.05,.040),(-.19,.034)],2),.010,.012,.010,.02),(cx_+so*.262,-.055,.425),(0,so,0),(so,0,0)));add(part,'black',*place(pad(rrect(.115,.020,.009),.010,.007,.005,.006),(cx_+so*.274,-.10,.430),(0,so,0),(so,0,0)));add(part,'black',*lathe((cx_+so*.268,.085,.445),(so,0,0),[(.024,0),(.024,.012),(.021,.016),(.0003,.016)],24))
    # fecho do cinto
    q=np.array([cx_-so*.268,.115,.505]);add(part,'black',*loftz(q-[0,.01,.12],q,[(0,.008,.012),(.5,.010,.018),(1,.011,.020),(1.002,.001,.001)],16,.5));add(part,'redbtn',*flat(*box_(q+[0,0,.003],(.016,.028,.006))))
seat_front('p408_seat_FL',.368);seat_front('p408_seat_FR',-.368)
# ---------------------------------------------------------------- banco traseiro
RS='p408_seats_R';dv=lambda x:np.abs(np.abs(x)-.385)
B_=np.array([[1.,0,0],[0,.991,-.130],[0,.130,.991]]);cup=lambda x:-.018*np.exp(-(dv(x)/.12)**2)
cush(lambda t:.655-.02*ss(.2,0,t),.50,lambda x,t:cup(x)*ss(.05,.2,t)+.012*np.exp(-((t-.07)/.06)**2)-.012*ss(.58,.655,np.abs(x)),.120,'leather',(0,.455,.520),B_,RS,.034,112,34,rc=.05,mf=lambda x,t:(dv(x)>.142)&(dv(x)<.178)&(np.abs(x)>.2)&(t>.05),
    grooves=[[(s_*x,.03),(s_*x,.5)] for s_ in(1,-1) for x in(.205,.243,.527,.565)]+[[(s_*.243,.13),(s_*.385,.160),(s_*.527,.13)] for s_ in(1,-1)]+[[(s_*.243,.32),(s_*.527,.32)] for s_ in(1,-1)],st=[([(.212,.03),(.212,.49)],1),([(.572,.03),(.572,.49)],1),([(-.60,.022),(-.3,.014),(0,.014),(.3,.014),(.60,.022)],0)])
an=radians(25);U=np.array([0,sin(an),cos(an)]);H=np.array([0,-cos(an),sin(an)]);B2=np.array([[1.,0,0],U,H]);O=np.array([0,.915,.445])+H*.045
cush(lambda t:.655-.075*ss(.38,.62,t),.615,lambda x,t:cup(x)*np.exp(-((t-.28)/.28)**2)*1.5+.010*np.exp(-((t-.16)/.08)**2)-.014*ss(.55,.655,np.abs(x)),.110,'leather',O,B2,RS,.034,112,38,rc=.07,mf=lambda x,t:(dv(x)>.142)&(dv(x)<.178)&(np.abs(x)>.2)&(t<.5)&(t>.03),
    grooves=[[(s_*x,.02),(s_*x,.59)] for s_ in(1,-1) for x in(.205,.243)]+[[(s_*x,.02),(s_*(x-.02),.55)] for s_ in(1,-1) for x in(.527,.565)]+[[(s_*.243,.43),(s_*.385,.465),(s_*.52,.43)] for s_ in(1,-1)]+[[(s_*.243,.23),(s_*.527,.23)] for s_ in(1,-1)],st=[([(.212,.03),(.212,.585)],1),([(.572,.03),(.556,.54)],1)])
BK=np.array([[-1.,0,0],U,-H]);add(RS,'carpet',*xf(pad(rrect(1.17,.58,.04),.006,.02,.03,.02),BK,O-H*.115+U*.31))
for x in(-.385,0,.385):hh=O+U*.612+H*-.012+[x,0,0];cush(lambda t:.125-.02*ss(.05,.13,t),.125 if x else .105,lambda x_,t:-.020*(x_/.13)**2,.075,'leather',hh,B2,RS,.030,28,16,rc=.04);add(RS,'leather',*xf(pad(rrect(.20,.10,.03),.010,.02,.014,.02),BK,hh-H*.070+U*.060))
for x in(-.17,.17,.02):q=np.array([x,.875,.505]);add(RS,'black',*loftz(q-[0,-.02,.05],q,[(0,.010,.014),(1,.011,.018),(1.002,.001,.001)],12,.5));add(RS,'redbtn',*flat(*box_(q+[0,0,.003],(.016,.022,.005))))

# ---------------------------------------------------------------- assoalho, laterais, porta-malas e teto
CP='p408_carpet'
def floor(x,y):
    a=np.abs(x);z=.292+.135*(1-ss(.095,.165,a))*(1-ss(.38,.48,y))+.115*ss(.695,.765,a)+np.clip(-.70-y,0,.40)*.95;return z+.175*ss(.44,.50,y)
xs=np.linspace(-.80,.80,81);ys=np.r_[np.linspace(-1.04,.40,56),np.linspace(.42,.52,8),np.linspace(.55,1.10,8)];X,Y=np.meshgrid(xs,ys,indexing='ij');Y=np.minimum(Y,1.10-.11*ss(.58,.64,np.abs(X)));P=np.stack([X,Y,floor(X,Y)],-1);add(CP,'carpet',*gridmesh(P,out=(0,0,-3)))
for s_ in(1,-1):
    for y0,y1,w,cx_ in((-.86,-.36,.44,.415),(.06,.40,.40,.42)): # tapetes
        xs=np.linspace(-w/2,w/2,17);ys=np.linspace(y0,y1,19);X,Y=np.meshgrid(xs+s_*cx_,ys,indexing='ij');e=np.minimum(np.minimum(ss(0,.02,w/2-np.abs(X-s_*cx_)+.004),ss(0,.02,Y-y0+.004)),ss(0,.02,y1-Y+.004));add(CP,'mat',*gridmesh(np.stack([X,Y,floor(X,Y)+.010*e],-1),out=(0,0,-3)))
    P=np.array([[(s_*(.785-.0*z),y,z) for z in np.linspace(.30,.84,8)] for y in np.linspace(-1.10,-.72,8)]);add(CP,'black',*toward(gridmesh(P),(0,-.6,.6))) # lateral dos pes
    P=np.array([[(s_*(.60-.09*ss(1.0,1.35,y)),y,z) for z in np.linspace(.40,1.03,7)] for y in np.linspace(1.10,2.16,14)]);add(CP,'carpet',*toward(gridmesh(P),(0,1.6,.7))) # lateral do porta-malas
    # coluna B: revestimento inferior e cinto
    P=[]
    for z in np.linspace(.42,.96,12):
        x=float(sf.side(np.array([.17]),np.array([z]))[0]) if z<.93 else .872;P.append([(s_*(x-.030-.020*sin(pi*t)),.10+.15*t,z) for t in np.linspace(0,1,7)])
    add(CP,'black',*toward(gridmesh(np.array(P)),(0,.17,.7)))
    top=np.array([s_*.700,.205,1.300]);bl=np.linspace(top,[s_*.772,.215,.45],16);add(CP,'belt',*tube(bl,.024,6,.0011,up=(1,0,0)));add(CP,'black',*lathe(top+[0,0,.0],(-s_,0,0),[(.022,-.004),(.022,.006),(.018,.010),(.0004,.011)],22))
xs=np.linspace(-.60,.60,13);P=np.array([[(x,y,.455) for y in np.linspace(1.08,2.18,12)] for x in xs]);add(CP,'carpet',*toward(gridmesh(P),(0,1.6,.9)));P=np.array([[(x,2.175+.02*z,z) for z in np.linspace(.45,.79,6)] for x in xs]);add(CP,'black',*toward(gridmesh(P),(0,1.6,.6)))
# tampao traseiro
SF='p408_shelf';P=[]
for x in np.linspace(-.66,.66,29):
    hw_=1;P.append([(x*lerp(1.,.93,(y-1.17)/.60),y,lerp(1.000,1.082,(y-1.17)/.60)-.0*x*x) for y in np.linspace(1.17,1.775,16)])
add(SF,'tecido',*gridmesh(np.array(P),out=(0,1.5,-2)));V,N,F=gridmesh(np.array(P)-[0,0,.012],out=(0,1.5,-2));add(SF,'black',V,-N,F[:,::-1])
for s_ in(1,-1):c=np.array([s_*.40,1.42,lerp(1,1.082,.25/.60)]);add(SF,'black',*lathe(c,(0,-.13,1),[(.072,0),(.070,.006),(.062,.008),(.060,.004),(.001,.005)],36))
# teto: para-sois, console de luz, alcas, retrovisor
def roofz(x,y,d=.030):p=sf.cast(np.array([[x,y,0]]),np.array([[0,0,1.]]),1.8,.8);return p[0]-sf.grad(p)[0]*d,sf.grad(p)[0]
RI='p408_roof_int'
for s_ in(1,-1):
    p,n=roofz(s_*.30,-.155);z=-(n*[1,1.,1]);z/=np.linalg.norm(z);add(RI,'headliner',*place(pad(rrect(.36,.150,.022),.012,.010,.008,.012),p+z*.006,(-1,0,0),z));add(RI,'black',*tube(np.linspace(p+[-.17,-.072,.002],p+[.17,-.072,.002],6)+z*.012,.005,8))
    for y in(-.02,.72):
        q=[roofz(s_*.545,y+t,.034)[0] for t in np.linspace(-.095,.095,13)];q=np.array(q)+np.outer(np.sin(np.linspace(0,pi,13))**.4*.030,[-s_*.75,0,-.65]);add(RI,'headliner',*tube(q,.0065,10,.011))
p,n=roofz(0,-.215);z=-n;add(RI,'black',*place(pad(rrect(.17,.10,.02),.012,.010,.006,.012),p+z*.004,(-1,0,0),z))
for x in(-.045,.045):add(RI,'lens',*place(pad(rrect(.050,.050,.008),.003,.004,.006,.002),p+z*.016+[x,0,0],(-1,0,0),z))

# soleiras: friso no batente
for s_ in(1,-1):
    for y0,y1 in((-.72,.05),(.22,.80)):add(CP,'satin',*flat(*box_((s_*.795,(y0+y1)/2,.415),(.045,y1-y0,.004))))
# ---------------------------------------------------------------- portas: detalhes sobre o forro
def dsurf(d,y,z,s_=1):
    x=float(sf.cast(np.array([[0,y,z]]),np.array([[1.,0,0]]),1.15,.2)[0,0]);p=np.array([[x,y,z]]);n=sf.grad(p)[0];return (p[0]-n*pn.dpanel(p,d)[0]),-n
for d,yh,zh,ya,yb in(('F',-.560,.888,-.36,.10),('R',.335,.905,.40,.80)):
    p,n=dsurf(d,yh,zh);part=DP+d+'{}';X=np.array([0,-1.,0]);both(part,'black',place(pad(rrect(.122,.062,.022),.003,.004,.005,.004),p+n*.001,X,n));both(part,'vao',place(pad(rrect(.102,.044,.016),0,.004,.006),p+n*.0045,X,n));both(part,'chrome',place(pad(chaikin([(-.042,-.008),(.018,-.010),(.034,-.017),(.047,-.010),(.047,.012),(.030,.016),(.010,.007),(-.042,.006)],2),.009,.007,.003,.004),p+n*.006,X,n))
    # comandos dos vidros sobre o apoio
    zt=float(pn.zarm(np.array([[0,(ya+yb)/2,0]]))[0]);y=lerp(ya,yb,.30);q,_n=dsurf(d,y,zt-.010);c=np.array([q[0]+.030,y,zt+.004]);both(part,'gloss',place(pad(rrect(.036,.150 if d=='F' else .06,.010),.003,.004,.005,.006),c,(1,0,0),(-.12,0,1)))
    for k_ in((-.045,-.012,.022) if d=='F' else (0,)):both(part,'black',place(pad(rrect(.016,.024,.004),.004,.003,.003,.002),c+[0,k_,.003],(1,0,0),(-.12,.1,1)))
    # aplique acetinado em "J": corre pelo apoio e sobe ate a costura, como no carro; linha de uniao dos dois materiais
    zs_=lambda v:float(pn.zsplit(np.array([[0,v,0]]))[0]);za_=lambda v:float(pn.zarm(np.array([[0,v,0]]))[0]);y0=ya-.03
    J=smoothcurve([(yb-.055,za_(yb)-.013),(lerp(ya,yb,.5),za_(ya)-.014),(ya+.03,za_(ya)-.012),(y0-.035,za_(ya)+.014),(y0-.073,za_(ya)+.055),(y0-.090,za_(ya)+.098),(y0-.093,zs_(y0-.09)-.006)],44);pj=[dsurf(d,*q) for q in J]
    J3=np.array([p_+n_*.003 for p_,n_ in pj]);nj=np.mean([n_ for _,n_ in pj],0);both(part,'satin',tube(J3,.0125,12,.0075,up=nj))
    yy_=np.linspace(-.86 if d=='F' else .24,.10 if d=='F' else 1.00,60);both(part,'vao',tube(np.array([dsurf(d,v,zs_(v)-.0085)[0] for v in yy_]),.0016,5))
    # costura do apoio e alto-falante
    ys=np.arange(ya+.02,yb-.01,.0080);pts=np.array([dsurf(d,v,zt-.020)[0] for v in ys]);both(part,'stitch',tuple(np.concatenate(z) if i<2 else np.concatenate([q+4*j for j,q in enumerate(z)]) for i,z in enumerate(zip(*[(np.array([c_+[-.0006,-.0024,-.0006],c_+[-.0006,.0024,-.0006],c_+[-.0006,.0024,.0006],c_+[-.0006,-.0024,.0006]]),np.tile([[-1.,0,0]],(4,1)),np.array([(0,2,1),(0,3,2)])) for c_ in pts]))))
    ys_,zs_=((-.655,.545) if d=='F' else (.335,.53));p,n=dsurf(d,ys_,zs_);both(part,'black',lathe(p-n*.002,n,[(.074,-.004),(.073,.006),(.066,.0085),(.064,.0045),(.001,.0075)],40))
    for i in range(3,7):both(part,'vao',lathe(p-n*.002,n,[(.0095*i+.0016,.0052+.002*(1-i/7)),(.0095*i,.0060+.002*(1-i/7)),(.0095*i-.0016,.0052+.002*(1-i/7))],36))

# espelho interno do 408 (haste curta no para-brisa, corpo ovalado)
RI='p408_roof_int';mc=np.array([0,-.335,1.292]);mn=np.array([.16,.97,-.14]);mn/=np.linalg.norm(mn);mX=np.cross([0,0,1.],mn);mX/=np.linalg.norm(mX)
MP=chaikin([(-.118,-.026),(-.104,-.034),(.104,-.034),(.118,-.026),(.122,.004),(.110,.032),(-.110,.032),(-.122,.004)],2);add(RI,'black',*place(pad(MP,.004,.005,.005,.020,holes=[MP*[.945,.80]]),mc,mX,mn));add(RI,'mirror',*place(pad(MP*[.955,.83],0,.003,.010),mc+mn*.0012,mX,mn))
V,N,F=pad(MP,.022,.026,.006);add(RI,'black',*place((V,N,F),mc-mn*.019,mX*-1,-mn));q_=sf.cast(np.array([[0,-.375,0]]),np.array([[0,0,1.]]),1.7,.6)[0]-[0,0,.012]
add(RI,'black',*tube(smoothcurve([mc-mn*.036,mc-mn*.058+[0,0,.012],q_-[0,-.012,.016],q_],12),.0085,12));add(RI,'black',*lathe(q_-[0,0,.002],(0,.30,-.95),[(.026,-.004),(.025,.004),(.018,.011),(.0005,.013)],28))
