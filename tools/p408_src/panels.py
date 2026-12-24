"""Recorta as pecas do 408 da superficie matematica e grava malhas (npz). Roda sem Blender.

uso: python panels.py saida_dir [peca ...]   (sem pecas = todas, em paralelo)
"""
import sys,os,time
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import surface as s
# pixels das ampliacoes das fotos -> pixel da foto
A=lambda x,y:('f',50+x/3,350+y/3); B=lambda x,y:('f',550+x/3,300+y/3); C=lambda x,y:('g',50+x/3,440+y/3); D=lambda x,y:('g',300+x/2,260+y/2)
E=lambda x,y:('r',500+x/3,230+y/3); G=lambda x,y:('r',850+x/3,230+y/3); S=lambda x,y:('s',x/2,230+y/2); T=lambda x,y:('s',630+x/2,230+y/2)
Z=lambda x,y:('s',300+x/2.5,200+y/2.5) # ampliacao da lateral
def tr(pts):
    """tracado em fotos (ou xyz ja prontos) -> pontos 3D na carroceria, lado esquerdo"""
    out=np.zeros((len(pts),3))
    for c in 'fgsr':
        i=[k for k,p in enumerate(pts) if isinstance(p[0],str) and p[0]==c]
        if i:out[i]=s.unproject(c,[pts[k][1:] for k in i])
    for i,p in enumerate(pts):
        if not isinstance(p[0],str):out[i]=p
    assert not np.isnan(out).any(),('fora da carroceria',[p for p,o in zip(pts,out) if np.isnan(o).any()])
    out[:,0]=np.abs(out[:,0]);return out
def smooth(q,corner=(),closed=True,step=.008):
    """Catmull-Rom centripeta; indices em corner continuam vivos."""
    q=np.asarray(q,float);n=len(q);corner=set(c%n for c in corner);out=[]
    for i in range(n if closed else n-1):
        a,b=q[i],q[(i+1)%n];p=q[i-1] if (closed or i>0) and i not in corner else 2*a-b;c=q[(i+2)%n] if (closed or i<n-2) and (i+1)%n not in corner else 2*b-a
        t=[0];[t.append(t[-1]+max(np.linalg.norm(v-u),1e-6)**.5) for u,v in ((p,a),(a,b),(b,c))]
        k=max(1,int(np.linalg.norm(b-a)/step));u=(t[1]+(t[2]-t[1])*np.arange(k)/k)[:,None]
        A1=(t[1]-u)/(t[1]-t[0])*p+(u-t[0])/(t[1]-t[0])*a;A2=(t[2]-u)/(t[2]-t[1])*a+(u-t[1])/(t[2]-t[1])*b;A3=(t[3]-u)/(t[3]-t[2])*b+(u-t[2])/(t[3]-t[2])*c
        B1=(t[2]-u)/(t[2]-t[0])*A1+(u-t[0])/(t[2]-t[0])*A2;B2=(t[3]-u)/(t[3]-t[1])*A2+(u-t[1])/(t[3]-t[1])*A3
        out.append((t[2]-u)/(t[2]-t[1])*B1+(u-t[1])/(t[2]-t[1])*B2)
    if not closed:out.append(q[-1:])
    return np.concatenate(out)
def sdpoly(q,P):
    """distancia com sinal (<0 dentro) ao poligono P"""
    r=np.empty(len(q));a=P;b=np.roll(P,-1,0);e=b-a;ee=np.maximum((e*e).sum(1),1e-14)
    for k in range(0,len(q),4000):
        w=q[k:k+4000,None]-a[None];h=np.clip((w*e).sum(2)/ee,0,1);d2=((w-e*h[...,None])**2).sum(2).min(1)
        y=q[k:k+4000,1][:,None];c1=(a[:,1]>y)!=(b[:,1]>y)
        with np.errstate(divide='ignore',invalid='ignore'):xi=a[:,0]+(y-a[:,1])*e[:,0]/e[:,1]
        ins=((c1&(q[k:k+4000,0][:,None]<xi)).sum(1)%2)==1;r[k:k+4000]=np.where(ins,-1,1)*np.sqrt(d2)
    return r
# espacos 2D onde os contornos vivem (aprox. em metros)
yz=lambda p:p[:,[1,2]]
xy=lambda p:np.stack([np.abs(p[:,0]),p[:,1]],1)
OF,OR=np.array([0,-1.35,.50]),np.array([0,1.35,.65])
def fr(p):d=p-OF;return np.stack([.95*np.arctan2(np.abs(d[:,0]),-d[:,1]),.95*np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]))],1)
def re(p):d=p-OR;return np.stack([.98*np.arctan2(np.abs(d[:,0]),d[:,1]),.98*np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]))],1)
TO=np.array([1.70,.80])
def tk(p):return np.stack([np.abs(p[:,0]),.6*np.arctan2(p[:,2]-TO[1],p[:,1]-TO[0])],1)
def slim(P,tol=8e-5):
    """Douglas-Peucker: tira pontos que nao mudam o contorno"""
    n=len(P)
    if n<8:return P
    k=int(np.argmax(((P-P[0])**2).sum(1)));Q=np.concatenate([P,P[:1]]);keep=np.zeros(n+1,bool);keep[[0,k,n]]=1;st=[(0,k),(k,n)]
    while st:
        a,b=st.pop()
        if b-a<2:continue
        d=Q[b]-Q[a];L=np.hypot(*d);w=Q[a+1:b]-Q[a];e=np.abs(w[:,0]*d[1]-w[:,1]*d[0])/L if L>1e-12 else np.hypot(*w.T);i=int(e.argmax())
        if e[i]>tol:i+=a+1;keep[i]=1;st+=[(a,i),(i,b)]
    return Q[:n][keep[:n]]
class Reg:
    def __init__(r,space,pts,corner=(),extra=()):
        q=space(tr(pts)) if len(pts) else np.zeros((0,2));r.sp=space;r.P=slim(smooth(np.concatenate([q,np.array(extra,float).reshape(-1,2)]),corner))
    def __call__(r,p):return sdpoly(r.sp(p),r.P)
R={}
CACHE=Path(__file__).parent/'__pycache__'/'contornos.pkl'
def regions():
    """contornos; o resultado fica em cache enquanto surface.py/panels.py/cameras.json nao mudarem"""
    if R:return R
    import hashlib,pickle
    h=hashlib.md5(b''.join((Path(__file__).parent/n).read_bytes() for n in('surface.py','panels.py','cameras.json'))).hexdigest()
    if CACHE.exists():
        k,d=pickle.loads(CACHE.read_bytes())
        if k==h:
            for n,(sp,P) in d.items():
                R[n]=P if sp is None else Reg.__new__(Reg)
                if sp:R[n].sp,R[n].P=globals()[sp],P
            return R
    _regions();fendcut(np.array([[.8,-1.,.8]]))
    names={id(v):k for k,v in globals().items() if k in('yz','xy','fr','re','tk')}
    CACHE.parent.mkdir(exist_ok=True);CACHE.write_bytes(pickle.dumps((h,{n:(None,r) if isinstance(r,np.ndarray) else (names[id(r.sp)],r.P) for n,r in R.items()})));return R
# base do para-brisa, borda traseira e borda da frente do capo: arcos unicos, sem quinas
ybase=lambda x:-1.378+.46*np.asarray(x,float)**2
ycapo=lambda x:ybase(x)-.050*(1-np.clip(np.abs(x)/.74,0,1)**4)
yfrente=lambda x:-2.050+.195*np.asarray(x,float)**2
def cowlR(p): # grelha preta entre o capo e o vidro (<0 dentro)
    ax=np.abs(p[:,0]);return I(ycapo(ax)-p[:,1],p[:,1]-ybase(ax),ax-.738,.85-p[:,2])
def _regions():
    q_=yz(tr([S(872,722),T(500,684)]));dl=lambda y:q_[0,1]+(q_[1,1]-q_[0,1])*(y-q_[0,0])/(q_[1,0]-q_[0,0])
    door=[S(812,305),S(803,340),S(803,420),S(815,520),S(840,625),S(872,722),(0,.039,dl(.039))]
    split=[T(152,520),T(160,420),T(175,315),T(190,200),T(213,95),T(215,72)]
    # topo das portas: linha de sombra do teto (inclinacao constante da lataria), sem escorregar para dentro do teto
    def ombro(ys,nz=.80):
        xg=np.linspace(.50,.80,121);o=[]
        for y in ys:
            q=s.cast(np.column_stack([xg,0*xg+y,0*xg]),np.array([[0,0,1.]]),1.7,.9);g=s.grad(q)[:,2];i=int(np.argmax(g<nz));u=(g[i-1]-nz)/(g[i-1]-g[i]);o.append(tuple(q[i-1]*(1-u)+q[i]*u))
        return o
    tF=ombro(np.linspace(.17,-.62,9));tR=ombro(np.linspace(.36,.80,5))+ombro([.92],.77)+ombro([1.03],.72)+ombro([1.13],.655)+ombro([1.215],.57);sp=ombro([.2562])
    R['doorF']=Reg(yz,door+split[:-1]+sp+tF+[S(900,218),S(830,268)],(5,6,12))
    R['doorR']=Reg(yz,sp+tR+[Z(1797,322),Z(1803,350),T(755,330),T(715,400),T(640,520),T(570,620),T(530,670),T(500,684),(0,.039,dl(.039))]+split[:-1],(0,1+len(tR)+8))
    # vidros: a linha de baixo e' uma so', continua, do retrovisor a ponta traseira
    R['dloF']=Reg(yz,[Z(234,541),Z(236,474),Z(318,437),Z(400,387),Z(560,305),Z(700,250),Z(830,214),Z(960,197),Z(1130,190),Z(1090,467),Z(1040,472),Z(920,481),Z(800,489),Z(670,499),Z(540,511),Z(400,524)],(0,1,8,9))
    R['dloR']=Reg(yz,[Z(1050,192),Z(1150,192),Z(1300,199),Z(1450,213),Z(1560,234),Z(1640,260),Z(1700,289),Z(1734,317),Z(1747,347),Z(1735,387),Z(1705,419),Z(1660,433),Z(1560,438),Z(1450,443),Z(1350,448),Z(1200,458),Z(1090,467),Z(1000,475)],(0,17))
    R['glF']=Reg(yz,[Z(306,522),Z(320,444),Z(402,393),Z(560,311),Z(701,256),Z(831,220),Z(960,203),Z(1023,199),Z(1000,330),Z(972,464),Z(800,480),Z(540,502),Z(400,514)],(0,1,7,9))
    R['glR']=Reg(yz,[Z(1155,203),Z(1300,210),Z(1450,224),Z(1560,245),Z(1635,270),Z(1692,299),Z(1723,325),Z(1734,348),Z(1723,381),Z(1696,409),Z(1655,423),Z(1560,428),Z(1450,433),Z(1350,438),Z(1200,448),Z(1120,453),Z(1138,330)],(0,15))
    R['sail']=Reg(yz,[S(738,375),S(775,342),S(812,308),S(803,340),S(804,372)],(0,2,4))
    R['archF']=Reg(yz,[S(357,740),S(362,700),S(385,610),S(440,540),S(520,495),S(590,483),S(660,495),S(730,545),S(780,620),S(800,700),S(806,745)],(0,10,11,12),[(-1.0,-.2),(-1.68,-.2)])
    R['archR']=Reg(yz,[T(631,690),T(650,610),T(700,530),T(770,490),T(830,483),T(900,500),T(960,560),T(990,640),T(998,690)],(0,8,9,10),[(1.73,-.2),(.96,-.2)])
    R['rock']=Reg(yz,[],(0,1,2,3),[(-1.2,dl(-1.2)),(1.2,dl(1.2)),(1.2,0),(-1.2,0)]);
    # capo: linha da frente, contorno do farol, linha do para-lama e base do para-brisa
    xs_=np.array([0,.1,.2,.3,.4,.5,.574]);hf=[(x,float(yfrente(x))) for x in xs_];xr=np.array([.738,.70,.65,.60,.52,.44,.35,.25,.15,.05,-.05,-.15,-.3]);b_=xy(tr([B(600,240),B(750,196),B(920,166),D(500,395),D(620,362)]))
    la=s.cast(np.column_stack([b_[[2,4]],[0,0]]),np.array([[0,0,1.]]),1.7,.4);tl=np.linspace(0,1,9)[:,None];la=la[0]*(1-tl)+la[1]*tl+np.array([0,0,.007])*4*tl*(1-tl) # borda lateral: linha limpa vista de lado
    la=s.cast(la*[0,1,1],np.array([[1.,0,0]]),1.2,.3)[1:-1,:2]
    R['hood']=Reg(xy,[],(6,8,9,17,18,30),hf+[tuple(q) for q in b_[:3]]+[tuple(q) for q in la]+[tuple(b_[4])]+[(x,float(ycapo(x))) for x in xr]+[(-.3,float(yfrente(.3)))])
    lat=[(.722,None),(.700,-.90),(.678,-.75),(.655,-.60),(.633,-.45),(.614,-.31),(.602,-.222)] # lateral do vidro: coluna A fina, ~5 cm ate a porta
    bw=[(x,float(ybase(x))) for x in(-.3,-.15,0,.15,.30,.45,.60,.722)]
    R['ws']=Reg(xy,[],(6,7,9),[bw[-1]]+lat[1:]+[(.40,-.250),(.2,-.264),(-.2,-.264)]+bw[:-1])
    R['wsin']=Reg(xy,[],(6,7,9),[(.706,-1.095),(.689,-.90),(.667,-.75),(.644,-.60),(.622,-.45),(.603,-.31),(.588,-.262),(.40,-.288),(.2,-.302),(-.2,-.302)]+[(x,float(ybase(x))+.042) for x in(-.3,-.15,0,.15,.30,.45,.60)])
    R['roof']=Reg(xy,[],(0,8,9,12),[(.602,-.222),(.612,0),(.617,.35),(.612,.75),(.598,1.05),(.587,1.145),(.40,1.163),(.2,1.172),(-.2,1.172),(-.2,-.264),(.2,-.264),(.40,-.25)])
    R['rw']=Reg(xy,[],(0,4,7,8),[(.587,1.145),(.40,1.163),(.2,1.172),(-.2,1.172),(-.4,1.76),(0,1.775),(.35,1.755),(.640,1.700),(.622,1.40)])
    R['rwin']=Reg(xy,[],(0,3,4,7),[(.560,1.192),(.38,1.208),(.2,1.215),(-.2,1.215),(-.4,1.725),(0,1.738),(.35,1.718),(.608,1.665),(.592,1.40)])
    R['sun']=Reg(xy,[],(),[(.36,-.10),(.395,-.06),(.40,.10),(.40,.38),(.365,.415),(-.36,.415),(-.40,.3),(-.40,-.06),(-.36,-.10)])
    # farol: ponta de baixo seca e borda interna reta (foto de frente do 408 2017); as bocas dos refletores vem da mesma foto
    R['head']=Reg(fr,[B(163,528),B(197,470),B(238,402),B(290,354),B(420,302),B(600,235),B(750,190),B(920,157),B(958,166),B(945,225),B(900,318),B(830,408),B(740,455),B(572,490),B(558,458),B(510,450),B(450,470),B(395,515),B(340,535),B(250,545),B(174,547)],(8,13,14))
    a_=np.array([(1455,692,1),(95,100,1),(820,610,1)],float);k_=np.linalg.solve(a_,fr(tr([B(156,543),B(958,166),B(572,490)])));t_=np.linspace(0,2*np.pi,49)[:-1]
    for n_,(cx_,cy_,r_) in dict(hlA=(662,415,172),hlB=(1125,520,140),hlC=(322,262,84)).items():
        c_=np.array([cx_,cy_,1.])@k_;e_=(np.array([cx_+r_,cy_,1.])@k_-c_);R[n_]=Reg(fr,[],tuple(range(48)),[tuple(c_+np.hypot(*e_)*np.array([np.cos(q),np.sin(q)])) for q in t_])
        for _i in range(40): # mantem a boca dentro da moldura
            d_=sdpoly(R[n_].P,R['head'].P)+.0165
            if d_.max()<=0:break
            R[n_].P=np.where((d_>0)[:,None],R[n_].P+(c_-R[n_].P)*np.minimum(1,(d_[:,None]+3e-4)/np.linalg.norm(c_-R[n_].P,axis=1)[:,None]),R[n_].P)
    fx=np.array([0,.1,.2,.3,.4,.5,.574]);ft=[tuple(q) for q in s.cast(np.column_stack([fx,yfrente(fx)+.045,0*fx]),np.array([[0,0,1.]]),1.7,.4)]
    R['bumpF']=Reg(fr,[*ft,B(600,300),B(760,380),B(830,412),B(930,500),B(1022,622)],(6,7,8,9,12,13,14,15),[(1.42,-.02),(1.42,-.5),(-.2,-.5),(-.2,fr(np.array([ft[0]]))[0,1])])
    R['gril']=Reg(fr,[A(1200,224),A(1610,237),A(1633,250),A(1622,300),A(1562,398),A(1440,492),A(1330,540),A(1250,552),A(1100,552)],(9,10),[(-.05,fr(tr([A(1100,552)]))[0,1]),(-.05,fr(tr([A(1200,224)]))[0,1]+.002)])
    R['intk']=Reg(fr,[A(1300,746),A(1500,742),B(0,898),B(245,875),B(300,835),B(370,795),B(590,742),B(800,703),B(835,708),B(868,742),B(855,860),B(822,985),B(765,1030),B(620,1062),B(450,1085),B(200,1125),B(0,1152),A(1500,1003),A(1300,997)],(19,20),[(-.05,fr(tr([A(1300,997)]))[0,1]),(-.05,fr(tr([A(1300,746)]))[0,1])])
    R['gcen']=Reg(fr,[A(1300,770),A(1500,765),B(0,925),B(180,915),B(120,1010),B(30,1105),B(0,1125),A(1500,985),A(1300,975)],(3,9,10),[(-.05,fr(tr([A(1300,975)]))[0,1]),(-.05,fr(tr([A(1300,770)]))[0,1])])
    R['chrm']=Reg(fr,[B(205,1038),B(250,975),B(320,888),B(400,832),B(480,797),B(760,739),B(806,748),B(813,770),B(785,785),B(480,848),B(405,872),B(360,935),B(318,1005),B(322,1030),B(372,1066),B(560,1040),B(740,998),B(752,1012),B(640,1046),B(450,1080),B(300,1096),B(235,1072)],(0,8,16,17))
    R['fogp']=Reg(fr,[B(318,1005),B(360,935),B(405,872),B(480,848),B(785,788),B(825,800),B(828,850),B(805,930),B(745,995),B(560,1038),B(372,1062),B(325,1030)])
    R['drl']=Reg(fr,[B(476,803),B(620,770),B(762,743),B(795,760),B(770,779),B(620,808),B(480,836)],(0,2,3,4,6))
    R['tlO']=Reg(re,[E(65,382),E(78,355),E(150,320),E(250,293),E(350,285),E(450,290),E(565,302),E(625,410),E(679,521),E(440,522),E(200,522),E(145,492),E(95,440)],(6,8))
    R['tlI']=Reg(re,[E(566,302),E(680,324),E(760,358),E(815,420),E(865,492),E(866,512),E(845,521),E(690,521),E(679,521),E(625,410)],(0,8))
    TB=tr([E(745,599),E(800,606),E(1000,606),E(1200,606)]);zc=TB[-1,2];TB=np.concatenate([TB,[[0,s.RPR(zc),zc]]])
    R['trunk']=Reg(tk,[E(462,142),E(500,195),E(566,302),E(625,410),E(679,521),E(705,570)]+[tuple(q) for q in TB],(0,11,12,13,14),[(-.2,tk(TB)[-1,1]),(-.2,1.55),(.62,1.55),(.648,1.15)])
    R['bumpR']=Reg(re,[tuple(q) for q in TB[::-1]]+[E(705,570),E(679,521),E(560,470),E(200,440),E(92,448),T(1000,452),T(930,502)],(6,7,8,9,12,13,14,15),[(1.6,-.12),(1.6,-.6),(-.2,-.6),(-.2,re(TB)[-1,1])])
    bt=re(tr([E(1200,1084)]))[0,1]
    R['diff']=Reg(re,[E(1100,1084),E(910,1084),E(850,1056),E(700,1045),E(410,1040),E(350,1065),E(312,1120),E(302,1165),E(306,1205),E(330,1248)],(1,10,11,12),[(.62,-.7),(-.2,-.7),(-.2,bt)])
    R['exO']=Reg(re,[E(338,1158),E(385,1108),E(430,1070),E(600,1068),E(626,1085),E(628,1150),E(610,1157)],(0,))
    R['exI']=Reg(re,[E(385,1144),E(440,1086),E(590,1083),E(604,1095),E(608,1139)],(0,1,4))
    R['rrf']=Reg(re,[E(645,1096),E(735,1090),E(780,1110),E(768,1131),E(658,1131)],(0,))
    fc=re(tr([E(1240,1108),E(1290,1152)]))
    R['rfog']=Reg(re,[],(),[(-.155,fc[0,1]),(.150,fc[0,1]),(.158,fc[0,1]-.006),(.11,fc[1,1]),(-.11,fc[1,1])])
    pr=re(tr([E(1072,850),E(1120,817),E(1118,1050),E(1086,826)]))
    R['plr']=Reg(re,[],(4,5),[(pr[0,0],pr[0,1]),(pr[3,0],pr[3,1]),(pr[1,0],pr[1,1]),(-.05,pr[1,1]),(-.05,pr[2,1]-.002),(pr[2,0]-.03,pr[2,1]-.002),(pr[2,0],pr[2,1]+.008)])
    R['tb']=Reg(re,[E(284,313),E(420,305),E(560,316),E(605,396),E(645,472),E(480,471),E(300,473),E(290,400)],(0,2,4,6)) # guia de luz em C, aberta para a lateral
    R['tbi']=Reg(re,[E(270,350),E(420,352),E(498,361),E(535,434),E(420,433),E(280,437)],(0,2,3,5))
    R['tr']=Reg(re,[E(93,405),E(285,390),E(294,428),E(130,452)],(0,1,2,3))
    R['ts']=Reg(re,[E(306,482),E(480,481),E(646,481),E(657,505),E(480,506),E(318,506)],(0,2,3,5))
    R['tls']=Reg(re,[E(98,382),E(160,341),E(272,314),E(279,362),E(200,376),E(120,396)],(0,2,3,5));R['tli']=Reg(re,[E(142,462),E(292,440),E(300,478),E(292,504),E(205,504)],(0,1,3,4))
    R['tce']=Reg(re,[E(692,480),E(760,479),E(826,480),E(840,505),E(760,506),E(696,506)],(0,2,3,5))
    R['tri']=Reg(re,[E(646,392),E(715,402),E(742,440),E(664,440)],(0,1,2,3))
    R['tbj']=Reg(re,[E(590,317),E(690,338),E(770,381),E(830,452),E(846,503),E(832,505),E(690,505)],(0,4,5,6))
    R['fuel']=Reg(yz,[],(),[(1.60+.085*np.cos(t),.86+.080*np.sin(t)) for t in np.linspace(0,2*np.pi,20,endpoint=False)])
    return R
def reg(n):
    f=regions()[n];return f
def U(*a):return np.minimum.reduce(a)
def I(*a):return np.maximum.reduce(a)
# --- malhador ----------------------------------------------------------------------
def rays(kind,u,v):
    o=np.zeros((len(u),3));d=np.zeros_like(o)
    if kind=='side':o[:,1],o[:,2]=u,v;d[:,0]=1;r=(1.15,.2)
    elif kind=='top':o[:,0],o[:,1]=u,v;d[:,2]=1;r=(1.7,.4)
    elif kind=='cyl':o[:,1]=u;o[:,2]=.62;d[:,0]=np.cos(v);d[:,2]=np.sin(v);r=(1.35,.15)
    elif kind=='tk':o[:,0]=u;o[:,1:]=TO;d[:,1]=np.cos(v);d[:,2]=np.sin(v);r=(1.0,.05)
    elif kind in('fr','re'):
        o[:]=OF if kind=='fr' else OR;sg=-1 if kind=='fr' else 1;d[:,0]=np.sin(u)*np.cos(v);d[:,1]=sg*np.cos(u)*np.cos(v);d[:,2]=np.sin(v);r=(1.5,.2)
    return o,d,r
def panel(kind,ur,vr,h,region,off=0.,depth=.006,refine=1,sym=False,wall=None,band=False,curv=0):
    """off: desloc. ao longo da normal (escalar ou f(sd,p)); depth: aba interna da borda."""
    nu,nv=max(2,int(round((ur[1]-ur[0])/h[0]))),max(2,int(round((vr[1]-vr[0])/h[1])))
    gu,gv=np.meshgrid(np.linspace(*ur,nu+1),np.linspace(*vr,nv+1),indexing='ij');uv=np.stack([gu.ravel(),gv.ravel()],1)
    def ev(q):
        o,d,r=rays(kind,q[:,0],q[:,1]);p=s.cast(o,d,*r);f=np.full(len(q),9.);ok=~np.isnan(p[:,0]);f[ok]=region(p[ok]);return p,f
    P,F=ev(uv);i=np.arange(nu)[:,None]*(nv+1)+np.arange(nv)[None];i=i.ravel();j=(np.arange(nu*nv).reshape(nu,nv)+np.arange(nu)[:,None]).ravel()%2
    q=np.stack([i,i+nv+1,i+nv+2,i+1],1)
    tri=np.concatenate([np.where(j[:,None]==0,q[:,[0,1,2]],q[:,[0,1,3]]),np.where(j[:,None]==0,q[:,[0,2,3]],q[:,[1,2,3]])])
    good=lambda t:(np.nan_to_num(np.abs(P[t]),nan=99).max((1,2))<50)&(F[t].min(1)<.0)
    NG=None
    for lev in range(refine+curv):
        near=lambda t:(np.sign(F[t]).min(1)!=np.sign(F[t]).max(1))|(band&(np.abs(F[t]).min(1)<max(h)/2**lev))
        t=tri;ed=np.zeros((0,2),int)
        if lev<refine:m=near(t);ed=np.sort(np.concatenate([t[m][:,[0,1]],t[m][:,[1,2]],t[m][:,[2,0]]]),1)
        if curv: # malha mais fina onde a superficie dobra (vincos)
            g_=np.zeros_like(P);ok_=(F<.03)&~np.isnan(P[:,0])
            if NG is not None:g_[:len(NG)]=NG;ok_[:len(NG)]=False
            if ok_.any():g_[ok_]=s.grad(P[ok_])
            NG=g_;tm=t[F[t].min(1)<0];e2=np.unique(np.sort(np.concatenate([tm[:,[0,1]],tm[:,[1,2]],tm[:,[2,0]]]),1),axis=0)
            dn=(NG[e2[:,0]]*NG[e2[:,1]]).sum(1);dl=np.linalg.norm(P[e2[:,0]]-P[e2[:,1]],axis=1);v_=(np.abs(NG[e2]).sum(2)>0).all(1)
            ed=np.concatenate([ed,e2[v_&(dn<np.cos(np.radians(7)))&(dl>.006)]])
        if not len(ed):break
        ed=np.unique(ed,axis=0);n0=len(uv);key=ed[:,0]*n0+ed[:,1];nuv=(uv[ed[:,0]]+uv[ed[:,1]])/2
        p2,f2=ev(nuv);uv=np.concatenate([uv,nuv]);P=np.concatenate([P,p2]);F=np.concatenate([F,f2])
        def mid(a,b):
            k=np.minimum(a,b)*n0+np.maximum(a,b);x=np.searchsorted(key,k);x=np.minimum(x,len(key)-1);return np.where(key[x]==k,n0+x,-1)
        M=np.stack([mid(t[:,0],t[:,1]),mid(t[:,1],t[:,2]),mid(t[:,2],t[:,0])],1);c=(M>=0).sum(1);out=[t[c==0]]
        w=c==3;a,b,cc=t[w].T;x,y,z=M[w].T;out+=[np.stack(k,1) for k in((a,x,z),(x,b,y),(z,y,cc),(x,y,z))]
        for r in range(3):
            tt=np.roll(t,-r,1);MM=np.roll(M,-r,1)
            w=(c==1)&(MM[:,0]>=0);a,b,cc=tt[w].T;x=MM[w][:,0];out+=[np.stack((a,x,cc),1),np.stack((x,b,cc),1)]
            w=(c==2)&(MM[:,2]<0);a,b,cc=tt[w].T;x,y=MM[w][:,0],MM[w][:,1];out+=[np.stack((a,x,cc),1),np.stack((x,y,cc),1),np.stack((x,b,y),1)]
        tri=np.concatenate(out)
    tri=tri[good(tri)]
    # encosta no contorno os vertices muito proximos (evita lascas) e corta
    F=np.where(np.abs(F)<2e-4,-1e-9,F)
    ins=F[tri]<0;c=ins.sum(1);full=tri[c==3];cut={};nuv=[];n0=len(uv)
    def cp(a,b): # a dentro, b fora
        k=(a,b)
        if k not in cut:
            cut[k]=n0+len(nuv);nuv.append((a,b))
        return cut[k]
    extra=[];edges=[]
    for t,m in zip(tri[(c>0)&(c<3)],ins[(c>0)&(c<3)]):
        t=t.tolist()
        if m.sum()==1:
            r=int(np.argmax(m));a,b,d=t[r],t[(r+1)%3],t[(r+2)%3];x,y=cp(a,b),cp(a,d);extra.append((a,x,y));edges.append((x,y))
        else:
            r=int(np.argmin(m));a,b,d=t[r],t[(r+1)%3],t[(r+2)%3];x,y=cp(b,a),cp(d,a);extra+=[(b,d,y),(b,y,x)];edges.append((y,x))
    if nuv:
        ab=np.array(nuv);ua,ub=uv[ab[:,0]].copy(),uv[ab[:,1]].copy();fa,fb=F[ab[:,0]].copy(),F[ab[:,1]].copy()
        for _k in range(7): # posicao falsa com salvaguarda: o contorno fica exato mesmo em quinas
            t=np.clip(fa/np.minimum(fa-fb,-1e-12),.08,.92)[:,None] if _k%2==0 else .5
            um=ua+(ub-ua)*t;_p,fm=ev(um);i_=fm<0;ua[i_],fa[i_]=um[i_],fm[i_];ub[~i_],fb[~i_]=um[~i_],fm[~i_]
        nuv=ua;p2,_=ev(nuv);bad=np.isnan(p2[:,0]);uv=np.concatenate([uv,nuv]);P=np.concatenate([P,p2])
        # contornos: um passo de correcao p/ ficar exatamente na linha
    tri=np.concatenate([full,np.array(extra,int).reshape(-1,3)])
    tri=tri[~np.isnan(P[tri]).any((1,2))]
    # solda pontos coincidentes
    use=np.unique(tri);mp=np.full(len(P),-1);mp[use]=np.arange(len(use));tri=mp[tri];E=[(mp[a],mp[b]) for a,b in edges if mp[a]>=0 and mp[b]>=0];P=P[use]
    _,ix,inv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();P=P[ix];tri=inv[tri];tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,2]!=tri[:,0])]
    E=[(inv[a],inv[b]) for a,b in E if inv[a]!=inv[b]]
    N=s.grad(P);fn=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]);ar=np.linalg.norm(fn,axis=1);fl=(fn*N[tri].sum(1)).sum(1)<0;tri[fl]=tri[fl][:,::-1];tri=tri[ar>1e-10]
    if depth: # abas em toda a borda real da malha que fica no contorno (sem falhas)
        e_=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);u_,ix_,ct_=np.unique(np.sort(e_,1),axis=0,return_index=True,return_counts=True);e_=e_[ix_[ct_==1]];rv_=np.abs(region(P))<6e-4;E=[tuple(q) for q in e_[rv_[e_].all(1)]]
    o=off
    if callable(off):o=off(region(P),P)[:,None]
    V=P+N*o
    N0=N
    if callable(off) and not band: # cavidades: normal media das faces (sem degraus)
        fn=np.cross(V[tri[:,1]]-V[tri[:,0]],V[tri[:,2]]-V[tri[:,0]]);n=np.zeros_like(V)
        for k in range(3):np.add.at(n,tri[:,k],fn)
        N=n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
    elif callable(off): # normal exata do relevo: tira a inclinacao do deslocamento
        t1=np.cross(N,[.31,.2,.93]);t1/=np.linalg.norm(t1,axis=1)[:,None];t2=np.cross(N,t1);e_=6e-4;n=N.copy()
        for t_ in(t1,t2):n=n-t_*((off(region(P+t_*e_),P)-off(region(P-t_*e_),P))/(2*e_))[:,None]
        N=n/np.linalg.norm(n,axis=1)[:,None]
    if depth and E:
        E=np.array(E);a,b=E.T;t=V[b]-V[a];out=np.cross(t,N[a]);out/=np.maximum(np.linalg.norm(out,axis=1),1e-9)[:,None]
        cen=np.zeros_like(V);cnt=np.zeros(len(V))  # sentido: para fora da peca
        for k in range(3):np.add.at(cen,tri[:,k],V[tri].mean(1));np.add.at(cnt,tri[:,k],1)
        inw=(cen/np.maximum(cnt,1)[:,None])[a]-V[a]
        nk=len(V);te=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);tc=np.concatenate([tri[:,2],tri[:,0],tri[:,1]]);te.sort(1);tk_=te[:,0]*nk+te[:,1];od=np.argsort(tk_);ek=np.minimum(a,b)*nk+np.maximum(a,b);x_=np.minimum(np.searchsorted(tk_[od],ek),len(od)-1);ow=od[x_];h_=tk_[ow]==ek
        inw[h_]=V[tc[ow[h_]]]-(V[a[h_]]+V[b[h_]])/2 # lado do triangulo dono da aresta: parede nunca vira ao contrario
        sg=np.where((out*inw).sum(1)>0,-1,1);out*=sg[:,None]
        vn=np.zeros_like(V);np.add.at(vn,a,out);np.add.at(vn,b,out);vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-9)[:,None]
        bi=np.unique(E);m=np.full(len(V),-1);m[bi]=np.arange(len(bi));k=len(V);nb=len(bi)
        V=np.concatenate([V,V[bi],V[bi]-N0[bi]*depth]);N=np.concatenate([N,vn[bi],vn[bi]])
        A1,B1=k+m[a],k+m[b];q=np.concatenate([np.stack([A1,B1,B1+nb],1),np.stack([A1,B1+nb,A1+nb],1)])
        fn=np.cross(V[q[:,1]]-V[q[:,0]],V[q[:,2]]-V[q[:,0]]);fl=(fn*N[q[:,0]]).sum(1)<0;q[fl]=q[fl][:,::-1];tri=np.concatenate([tri,q])
    return V,N,tri
def flip(m):return m[0],-m[1],m[2][:,::-1]
# --- lista de pecas: nome -> (material, funcao) ---------------------------------------
G2=.0027
HS=(.024,.024)
def _(n):return reg(n)
def wheels(p):return U(_('archF')(p),_('archR')(p))
def bodyside(p):
    return I(G2-U(_('doorF')(p),_('doorR')(p)),-_('sail')(p),G2-_('hood')(p),G2-_('ws')(p),.0015-cowlR(p),.0015-_('roof')(p),G2-_('rw')(p),np.where(p[:,1]>1.60,G2-np.maximum(_('trunk')(p),1.692-p[:,1]),-1),G2-_('tlO')(np.where(p[:,1:2]>1.4,p,[[9,1.3,0]])) if 0 else np.where(p[:,1]>1.4,.0015-_('tlO')(p),-1),np.where(p[:,1]<-1.3,.0015-_('head')(p),-1),
        np.where(p[:,1]<-1.2,G2-_('bumpF')(p),-1),np.where(p[:,1]>1.4,G2-_('bumpR')(p),-1),-wheels(p),.0015-_('rock')(p))
cowl=lambda p:p[:,1]
def L():
    J={}
    def add(n,mat,*a,**k):J[n]=(mat,a,k)
    fend=lambda p:I(bodyside(p),p[:,1]+.62,(p[:,2]-1.0)-(p[:,1]+1.15)*.0 if 0 else fendcut(p))
    add('fender',  'paint','cyl',(-2.0,-.80),(-.42,.95),(.022,.026),lambda p:I(bodyside(p),fendcut(p),p[:,1]+.80),curv=1)
    add('quarter', 'paint','cyl',(-1.30,2.30),(-.42,1.10),(.024,.016),lambda p:I(bodyside(p),.0015-fendcut(p)),curv=1)
    add('quarterR','paint','cyl',(-1.30,2.30),(-.42,1.10),(.024,.016),lambda p:I(bodyside(p),.0015-fendcut(p),np.where(p[:,1]>1.4,.001-_('fuel')(p),-1)),curv=1)
    add('fuel',    'paint','side',(1.48,1.72),(.75,.97),(.02,.02),lambda p:_('fuel')(p)+.0012)
    add('rocker',  'paint','side',(-1.05,1.05),(.17,.38),(.03,.018),lambda p:I(_('rock')(p)+.0015,-wheels(p),-(p[:,2]-.212)))
    add('sail',    'trim','side',(-1.16,-.94),(.82,1.06),(.010,.010),lambda p:_('sail')(p)+.0012,off=-.0015,depth=.010,refine=2)
    for d,a,b in(('F',(-1.06,.29),(.26,1.52)),('R',(-.02,1.42),(.28,1.52))):
        add('door'+d,'paint','cyl',a,(-.46,1.06),(.024,.028),lambda p,d=d:I(_('door'+d)(p)+G2,-_('dlo'+d)(p),-wheels(p)),refine=2,curv=1)
        add('trim'+d,'gloss','side',a,(.84,1.46),(.016,.016),lambda p,d=d:I(_('dlo'+d)(p),_('door'+d)(p)+G2,-_('gl'+d)(p)),off=-.0015,depth=.032,band=True,refine=3)
        add('glass'+d,'glass','side',a,(.84,1.46),(.03,.03),lambda p,d=d:_('gl'+d)(p)-.004,off=-.006,depth=0,refine=1)
        add('dinner'+d,'black','cyl',a,(.25,1.06),(.03,.03),lambda p,d=d:I(_('door'+d)(p)-.007,-_('gl'+d)(p)-.004,belt(p)-.012-p[:,2]),off=-.033,depth=0,refine=1)
        for n_,m_,f_ in(('up','soft',lambda p,d=d:I(zsplit(p)-.007-p[:,2],p[:,2]-belt(p)-.030,-_('gl'+d)(p)-.006)),('in','leather',lambda p:I(p[:,2]-zsplit(p)-.032,zarm(p)-.045-p[:,2])),('lo','black',lambda p:p[:,2]-zarm(p)+.045)):
            add('dp'+d+n_,m_,'side',a,(.30,1.10),(.012,.0095),lambda p,d=d,f_=f_:I(_('door'+d)(p)+.012,-wheels(p)+.02,f_(p)),off=lambda q,p,d=d,n_=n_:-dpanel(p,d,n_=='up'),depth=0,refine=2)
    add('hood','paint','top',(-.90,.90),(-2.16,-1.10),(.024,.024),lambda p:I(_('hood')(p)+G2,np.where(p[:,1]<-1.3,.0018-_('head')(p),-1)),curv=1)
    add('cowl','black','top',(-.76,.76),(-1.46,-1.08),(.02,.012),lambda p:cowlR(p)+.001,off=-.007,depth=.004)
    add('ws_frit','gloss','top',(-.76,.76),(-1.46,-.18),(.02,.02),lambda p:I(_('ws')(p)+.003,-_('wsin')(p)),off=-.003,depth=.022,band=True,refine=2)
    add('ws','glass','top',(-.76,.76),(-1.46,-.18),(.045,.045),lambda p:_('wsin')(p)-.003,off=-.0045,depth=0,refine=1)
    add('roof','paint','top',(-.66,.66),(-.30,1.22),(.035,.04),lambda p:I(_('roof')(p)+.0035,.002-_('sun')(p)))
    add('sun','glassd','top',(-.45,.45),(-.15,.45),(.04,.04),lambda p:_('sun')(p)+.001,off=-.001)
    add('rw_frit','gloss','top',(-.70,.70),(1.10,1.82),(.02,.02),lambda p:I(_('rw')(p)+.003,-_('rwin')(p)),off=-.003,depth=.026,band=True,refine=2)
    add('rw','glass','top',(-.70,.70),(1.10,1.82),(.045,.045),lambda p:_('rwin')(p)-.003,off=-.0045,depth=0,refine=1)
    add('trunk','paint','tk',(-.74,.74),(-.16,2.7),(.024,.034),lambda p:I(_('trunk')(p)+G2,1.692-p[:,1]+G2,.0015-_('tlI')(p),G2-_('rw')(p)),curv=1)
    fV=(-.36,.62)
    nose=lambda p:I(_('bumpF')(p)+G2,G2-_('hood')(p),.0018-_('head')(p),.0-_('gril')(p),-_('intk')(p),-_('archF')(p))
    add('bumpF','paint','fr',(-1.48,1.48),fV,(.024,.022),nose,refine=2,curv=1)
    add('gril_bg','black','fr',(-.62,.62),(-.02,.40),(.03,.03),lambda p:_('gril')(p)-.004,off=-.045,depth=0,refine=1)
    add('gril_frame','chrome','fr',(-.62,.62),(-.02,.40),(.013,.013),lambda p:I(_('gril')(p)+.0006,-.012-_('gril')(p)),band=True,refine=2,off=lambda d,p:.0015+.0035*np.clip(-d/.008,0,1),depth=.03)
    add('intk','black','fr',(-1.15,1.15),(-.30,.14),(.02,.018),lambda p:I(_('intk')(p)+.0006,-_('gcen')(p),-_('chrm')(p),-_('fogp')(p)),off=lambda d,p:-.004-.006*np.clip(-d/.02,0,1),depth=.02)
    add('gcen','black','fr',(-.75,.75),(-.30,.12),(.03,.03),lambda p:_('gcen')(p)-.004,off=-.05,depth=0,refine=1)
    add('chrm','chrome','fr',(.3,1.05),(-.28,.12),(.008,.008),lambda p:I(_('chrm')(p),-_('drl')(p)),off=lambda d,p:.001+.0055*np.sin(np.pi/2*np.clip(-d/.010,0,1)),depth=.02,band=True,refine=2)
    add('drl','drl','fr',(.3,1.05),(-.28,.12),(.012,.012),lambda p:_('drl')(p)+.0004,off=.0035,depth=.012,refine=2)
    add('fogp','black','fr',(.3,1.05),(-.28,.12),(.012,.012),lambda p:_('fogp')(p)-.001,off=lambda d,p:-.004-.040*np.clip((.0-d)/.045,0,1)**1.0,depth=0)
    add('head_glass','lens','fr',(.4,1.35),(-.02,.62),(.022,.022),lambda p:_('head')(p)+.0012,off=.0005,depth=0)
    add('head_rim','gloss','fr',(.4,1.35),(-.02,.62),(.012,.012),lambda p:I(_('head')(p)+.0012,-.0060-_('head')(p)),off=.0010,depth=.03,band=True,refine=2)
    bocas=lambda p:np.minimum(np.minimum(_('hlA')(p),_('hlB')(p)),_('hlC')(p))
    add('head_mask1','gloss','fr',(.4,1.35),(-.02,.62),(.012,.012),lambda p:I(_('head')(p)+.002,-.0155-_('head')(p)),off=-.007,depth=.018,refine=2)
    add('head_mask2','mascara','fr',(.4,1.35),(-.02,.62),(.012,.012),lambda p:I(_('head')(p)+.0148,-bocas(p)),off=-.0235,depth=.004,refine=2)
    add('tlO','redd','re',(.5,1.35),(-.02,.50),(.02,.02),lambda p:_('tlO')(p)+.0012,off=.001,depth=.012)
    add('tlI','redd','re',(.2,.9),(-.02,.45),(.016,.016),lambda p:_('tlI')(p)+.0012,off=.001,depth=.012)
    pt=lambda n,m,f,o=.0022:add(n,m,'re',(.2,1.35),(-.02,.45),(.012,.012),f,off=o,depth=.003)
    pt('tlO_l','lente',lambda p:_('tlO')(p)+.007,.0016);pt('tlI_l','lente',lambda p:_('tlI')(p)+.006,.0016) # lente vermelha dentro da moldura escura
    C_=lambda p:I(_('tb')(p),-_('tbi')(p));pt('tl_guia','taild',C_,.0024);pt('tl_brake','tail',lambda p:C_(p)+.0060,.0034) # guia difusa + miolo mais forte
    pt('tl_dark','box',lambda p:I(_('tbi')(p),_('tb')(p))+.001,.0021);pt('tl_lat','taild',_('tls'),.0024);pt('tl_lat2','lente2',_('tli'),.0024)
    pt('tl_rev','reverse',_('tr'));pt('tl_sig','seta',_('ts'),.0024);pt('tlI_rev','reverse',_('tri'));pt('tlI_guia','taild',lambda p:I(_('tbj')(p),-_('tbj')(p)-.020,-_('tce')(p)+.003),.0024);pt('tlI_brake','tail',lambda p:I(_('tbj')(p)+.005,-_('tbj')(p)-.014,-_('tce')(p)+.003,_('tlI')(p)+.012),.0034);pt('tlI_mid','lente2',lambda p:I(_('tbj')(p)+.021,.002-_('tri')(p),.002-_('tce')(p)),.0022);pt('tlI_cel','box',_('tce'),.0024)
    add('roofgap','vao','top',(-.67,.67),(-.32,1.24),(.02,.03),lambda p:np.abs(_('roof')(p))-.010,off=-.004,depth=0,refine=1)
    add('bumpR','paint','re',(-1.55,1.55),(-.62,.34),(.024,.022),lambda p:I(_('bumpR')(p)+G2,.0015-_('tlO')(p),-_('diff')(p),-_('archR')(p),-_('plr')(p)),curv=1)
    add('plr','paint','re',(-.32,.32),(-.30,.10),(.013,.013),lambda p:_('plr')(p)-.0005,off=lambda d,p:-.026*np.clip(-d/.028,0,1),depth=0)
    add('diff','black','re',(-1.0,1.0),(-.62,-.08),(.022,.018),lambda p:I(_('diff')(p)+.0008,-_('exO')(p),-_('rrf')(p),-_('rfog')(p)),off=lambda d,p:-.010*np.clip(-d/.02,0,1),depth=.02)
    add('exO','chrome','re',(.45,1.0),(-.45,-.10),(.008,.008),lambda p:I(_('exO')(p),-_('exI')(p)),off=lambda d,p:-.002+.008*np.sin(np.pi/2*np.clip(-d/.007,0,1)),depth=.012,band=True,refine=2)
    add('exI','black','re',(.45,1.0),(-.45,-.10),(.010,.010),lambda p:_('exI')(p)-.002,off=lambda d,p:-.004-.045*np.clip(-(d-.0)/.007,0,1),depth=0,refine=2)
    add('rrf','red','re',(.35,.85),(-.45,-.10),(.014,.014),lambda p:_('rrf')(p)+.0005,off=-.004,depth=.01)
    add('rfog','red','re',(-.25,.25),(-.45,-.10),(.014,.014),lambda p:_('rfog')(p)+.0005,off=-.002,depth=.01)
    # contra-porta / batentes escuros por tras das folgas
    gap=lambda p:U(np.abs(_('doorF')(p)),np.abs(_('doorR')(p)))-.030
    add('jamb','vao','cyl',(-1.10,1.36),(-.42,1.10),(.03,.03),lambda p:I(gap(p),.004-_('glF')(p),.004-_('glR')(p),-wheels(p),.004-_('ws')(p),.004-_('rw')(p)),off=-.017,depth=0,refine=1)
    add('gapF','vao','fr',(-1.2,1.2),(-.36,.75),(.03,.03),lambda p:I(U(np.abs(_('bumpF')(p)),np.abs(_('hood')(p)))-.03,-_('archF')(p),.01-_('gril')(p),.0-_('head')(p),p[:,1]+1.2),off=-.018,depth=0,refine=1)
    add('gapR','vao','re',(-1.35,1.35),(-.40,.60),(.03,.03),lambda p:I(U(np.abs(_('bumpR')(p)),np.abs(_('trunk')(p)))-.03,-_('archR')(p),-(p[:,1]-1.5)),off=-.018,depth=0,refine=1)
    add('hoodgap','vao','top',(-.95,.95),(-1.9,-1.05),(.03,.03),lambda p:np.abs(_('hood')(p))-.03,off=-.018,depth=0,refine=1)
    add('trunkgap','vao','top',(-.80,.80),(1.62,2.20),(.03,.03),lambda p:U(np.abs(_('trunk')(p)),np.abs(_('rw')(p)))-.03,off=-.018,depth=0,refine=1)
    add('inner','headliner','cyl',(-1.30,1.80),(.40,np.pi/2),(.030,.028),lambda p:I(-.022-U(_('doorF')(p),_('doorR')(p)),-_('wsin')(p),-_('rwin')(p),.90-p[:,2],p[:,1]-1.78,-(p[:,1]+1.28)),off=-.026,depth=0,refine=1)
    add('jambin','black','cyl',(-1.16,1.40),(-.42,1.10),(.03,.03),lambda p:I(U(np.abs(_('doorF')(p)),np.abs(_('doorR')(p)))-.055,.004-_('glF')(p),.004-_('glR')(p),-wheels(p),.0-_('ws')(p),.0-_('rw')(p)),off=-.021,depth=0,refine=1)
    add('quarterin','black','cyl',(.70,2.30),(-.42,1.10),(.03,.026),lambda p:I(bodyside(p)-.008,.0015-fendcut(p)),off=-.012,depth=0,refine=1) # face interna da lateral: sem ela se ve a rua
    add('latin','soft','cyl',(.80,1.78),(-.10,.55),(.03,.03),lambda p:I(-.030-_('doorR')(p),-.004-_('archR')(p),p[:,2]-.93,p[:,1]-1.76),off=-.027,depth=0,refine=1)
    add('hoodin','black','top',(-.90,.90),(-2.16,-1.10),(.035,.035),lambda p:_('hood')(p)+.012,off=lambda d,p:-.010-.012*np.clip(-d/.05,0,1)-.010*np.clip(np.sin(p[:,0]*18)*np.sin(p[:,1]*16)*3,0,1)*np.clip(-d/.10-.4,0,1),depth=0)
    add('trunkin','carpet','tk',(-.74,.74),(-.16,2.7),(.035,.045),lambda p:I(_('trunk')(p)+.012,1.704-p[:,1],.012-_('rw')(p)),off=lambda d,p:-.010-.016*np.clip(-d/.04,0,1),depth=0)
    add('ws_fin','black','top',(-.76,.76),(-1.46,-.18),(.04,.04),lambda p:I(_('ws')(p)+.003,-_('wsin')(p)),off=-.012,depth=0)
    add('rw_fin','black','top',(-.70,.70),(1.10,1.82),(.04,.04),lambda p:I(_('rw')(p)+.003,-_('rwin')(p)),off=-.012,depth=0)
    return J
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def belt(p):
    if 'belt' not in R:q=yz(tr([Z(264,539),Z(400,524),Z(540,511),Z(800,489),Z(1040,472),Z(1200,458),Z(1350,448),Z(1560,438),Z(1660,433),Z(1705,419)]));R['belt']=q[np.argsort(q[:,0])]
    return np.interp(p[:,1],R['belt'][:,0],R['belt'][:,1])
def zsplit(p):return .786+.022*ss(-.65,.1,p[:,1])+.030*ss(.2,1.0,p[:,1])
def zarm(p):return .655+.040*ss(.1,1.0,p[:,1])
def dpanel(p,d,aba=False): # aba: parte de cima passa por fora da de baixo, sem fresta
    '''espessura do forro da porta (m) para dentro do carro'''
    y,z=p[:,1],p[:,2];o=-_('door'+d)(p);b=belt(p)-z;za=zarm(p);y0,y1=(-.42,.15) if d=='F' else(.36,.88)
    T_=.030+.046*ss(0,.045,b);T_=T_-(0 if aba else .016*ss(-.045,-.037,zsplit(p)-z))
    arm=ss(y0-.05,y0+.05,y)*(1-ss(y1-.03,y1+.05,y));T_=T_+.060*arm*ss(za-.095,za-.030,z)*(1-ss(za-.004,za+.018,z))
    pk=ss(y0-.12,y0-.02,y)*(1-ss(y1,y1+.06,y));T_=T_+.034*pk*(1-ss(.505,.520,z))*ss(.36,.40,z)
    return .022+(T_-.022)*ss(.004,.055,o)
def fendcut(p):
    """<0: para-lama (abaixo/a frente do corte com a coluna A)"""
    if 'fc' not in R:
        c=yz(tr([D(620,362),S(738,375)]));R['fc']=np.concatenate([[[-1.6,c[0,1]+.02]],c,yz(tr([S(804,372)])),[[-.7,c[-1,1]],[-.7,-1],[-2.6,-1],[-2.6,c[0,1]+.05]]])
    return sdpoly(yz(p),R['fc'])
MIR={'fender','quarter','rocker','sail','doorF','doorR','trimF','trimR','glassF','glassR','dinnerF','dinnerR','chrm','drl','fogp','head_glass','head_rim','head_mask1','head_mask2','tlO','tlI','exO','exI','rrf','jamb','inner','jambin','latin','quarterin','dpFup','dpFin','dpFlo','dpRup','dpRin','dpRlo','fuel','tl_brake','tl_dark','tl_rev','tl_sig','tlI_rev','tlI_brake','tlO_l','tlI_l','tl_guia','tl_lat','tl_lat2','tlI_guia','tlI_mid','tlI_cel'}
def work(a):
    n,out=a;t=time.time();mat,ar,k=L()[n]
    try:V,N,F=panel(*ar,**k)
    except Exception as e:
        import traceback;traceback.print_exc();print('ERRO',n,e,flush=True);return n,0
    if n in('dinnerF','dinnerR','inner','jambin','latin','quarterin','hoodin','trunkin','ws_fin','rw_fin') or n[:2]=='dp':V,N,F=flip((V,N,F))
    np.savez(Path(out)/(n+'.npz'),V=V,N=N,F=F,mat=mat,mirror=n in MIR)
    print(f'{n}: {len(F)} tri {time.time()-t:.1f}s',flush=True);return n,len(F)
if __name__=='__main__':
    from multiprocessing import Pool
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);names=sys.argv[2:] or list(L())
    t=time.time();regions();print('contornos',round(time.time()-t,1),'s')
    with Pool(9) as p:r=p.map(work,[(n,str(out)) for n in names],chunksize=1)
    print('TOTAL',sum(x[1]*(2 if x[0] in MIR else 1) for x in r),'tri',round(time.time()-t),'s','FALHAS',[x[0] for x in r if not x[1]])
