"""Superficie matematica da carroceria do 408 (metros; frente -Y, esquerda +X, chao Z=0).

A lataria e' a intersecao/uniao suave de campos (lateral, capo/tampa, frente, traseira, cabine).
Todas as pecas sao recortadas desta mesma superficie, por isso reflexos e encaixes sao continuos.
"""
import numpy as np, json
from pathlib import Path
WF,WR,WZ=-1.342,1.338,.318

class Spl:
    """Spline cubica C2 natural, com extrapolacao linear."""
    def __init__(s,pts):
        x,y=np.array(pts,float).T;n=len(x);h=np.diff(x);A=np.eye(n);b=np.zeros(n)
        for i in range(1,n-1):
            A[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];b[i]=6*((y[i+1]-y[i])/h[i]-(y[i]-y[i-1])/h[i-1])
        s.x,s.y,s.h,s.m=x,y,h,np.linalg.solve(A,b)
    def __call__(s,t):
        t=np.asarray(t,float);i=np.clip(np.searchsorted(s.x,t)-1,0,len(s.h)-1);c=np.clip(t,s.x[0],s.x[-1])
        h=s.h[i];a=(s.x[i+1]-c)/h;b=(c-s.x[i])/h
        v=a*s.y[i]+b*s.y[i+1]+((a**3-a)*s.m[i]+(b**3-b)*s.m[i+1])*h*h/6
        d0=(s.y[1]-s.y[0])/s.h[0]-s.h[0]*(2*s.m[0]+s.m[1])/6;d1=(s.y[-1]-s.y[-2])/s.h[-1]+s.h[-1]*(2*s.m[-1]+s.m[-2])/6
        return v+np.where(t<s.x[0],(t-s.x[0])*d0,0)+np.where(t>s.x[-1],(t-s.x[-1])*d1,0)
def sig(x):return 1/(1+np.exp(-np.clip(x,-40,40)))
def smax(a,b,k):
    h=np.clip(.5+.5*(a-b)/k,0,1);return b+(a-b)*h+k*h*(1-h)
def smin(a,b,k):return -smax(-a,-b,k)
def sabs(x,r):return np.sqrt(x*x+r*r)-r

# --- planta e secao lateral -------------------------------------------------
PLAN=Spl([(-2.45,.66),(-2.25,.745),(-2.05,.806),(-1.85,.848),(-1.6,.873),(-1.34,.884),(-.9,.892),(0,.897),(.8,.892),(1.34,.884),(1.7,.863),(1.95,.832),(2.15,.795),(2.4,.735)])
ZSH=Spl([(-2.4,.60),(-1.6,.62),(-.84,.70),(-.17,.80),(.50,.866),(1.10,.915),(1.52,.944),(1.88,.955),(2.4,.955)])
ZLO=Spl([(-2.4,.47),(-1.2,.47),(-.68,.497),(-.17,.545),(.69,.60),(1.3,.62),(2.4,.62)])
SECT=Spl([(.15,-.075),(.22,-.042),(.30,-.017),(.42,-.006),(.55,-.001),(.68,-.003),(.80,-.004),(.90,-.018),(1.0,-.050),(1.10,-.098),(1.2,-.15),(1.4,-.27)])
def side(y,z):
    x=PLAN(y)+SECT(z)
    mid=sig((y+.95)/.16)*sig((2.0-y)/.12)
    # vinco de ombro e vinco baixo das portas
    x-=.150*sabs(z-ZSH(y),.005)*mid*np.exp(-((z-ZSH(y))/.13)**2)
    doors=sig((y+.80)/.10)*sig((.75-y)/.10)
    x-=.150*sabs(z-ZLO(y),.004)*doors*np.exp(-((z-ZLO(y))/.08)**2)
    # caixas de roda saltadas
    for wy,r0 in ((WF,.468),(WR,.468)):
        d=np.hypot(y-wy,z-WZ);x+=.014*sig((r0-d)/.0085)*sig((z-.20)/.03)
    return x

# --- capo, cintura e tampa ----------------------------------------------------
DECK=Spl([(-2.40,.70),(-2.25,.765),(-2.127,.813),(-1.99,.876),(-1.86,.920),(-1.70,.968),(-1.50,1.012),(-1.30,1.045),(-1.05,1.055),(-.6,1.02),(0,1.02),(.8,1.07),(1.3,1.12),(1.6,1.160),(1.85,1.146),(2.05,1.124),(2.18,1.112),(2.4,1.09)])
CRW=Spl([(-2.3,.22),(-2.0,.21),(-1.6,.15),(-1.2,.105),(-.5,.06),(.8,.06),(1.6,.075),(2.0,.085),(2.3,.09)])
def deck(x,y):
    ax=np.abs(x);z=DECK(y)-CRW(y)*x*x
    # vincos do capo: abrem do canto da grade ate a coluna A
    xc=.40+.24*np.clip((y+2.15)/.95,0,1.2);f=sig((y+2.12)/.05)*sig((-1.05-y)/.05)
    z+=f*(.012*sig((xc-ax)/.024)+.006*np.exp(-((ax-xc-.02)/.07)**2)) # vinco largo: reflexo limpo
    return z

# --- frente e traseira --------------------------------------------------------
FPR=Spl([(.10,-2.17),(.20,-2.215),(.25,-2.262),(.29,-2.297),(.325,-2.298),(.38,-2.283),(.48,-2.283),(.56,-2.268),(.62,-2.242),(.70,-2.203),(.78,-2.157),(.86,-2.105),(1.0,-2.0)])
def front(x,z):
    ax=np.abs(x);y=FPR(z)+.11*x*x+.62*x**4
    # "queixo" central que desce da grade ate a placa
    w=.30+np.clip((z-.53)/.25,0,1.3)*.18
    y-=.013*sig((w-ax)/.005)*sig((z-.505)/.006)*sig((.80-z)/.02)
    # labio inferior
    y-=.014*sig((.335-z)/.004)
    return y
RPR=Spl([(.15,2.18),(.25,2.235),(.33,2.285),(.40,2.318),(.48,2.336),(.60,2.342),(.68,2.337),(.735,2.300),(.775,2.284),(.82,2.284),(.90,2.268),(.97,2.250),(1.05,2.236),(1.12,2.228),(1.2,2.215)])
def rear(x,z):
    y=RPR(z)-.055*x*x-.285*x**4
    y+=.010*sig((.728-z)/.004)*sig((z-.60)/.03)   # degrau do para-choque sob a tampa
    y+=.011*sig((.462-z)/.005)-.011*sig((.40-z)/.02)  # aba sobre o difusor
    return y

# --- cabine ---------------------------------------------------------------------
CAB=Spl([(-1.7,.90),(-1.40,1.050),(-1.13,1.158),(-.865,1.264),(-.66,1.338),(-.474,1.396),(-.30,1.441),(-.10,1.478),(.10,1.501),(.34,1.514),(.60,1.511),(.85,1.493),(1.06,1.461),(1.25,1.411),(1.42,1.348),(1.60,1.270),(1.76,1.192),(1.90,1.125),(2.1,1.03)])
SHF=Spl([(-1.8,.50),(-1.35,.47),(-1.0,.36),(-.6,.20),(-.30,.10),(0,.03),(.6,0),(1.2,-.04),(1.6,-.11),(1.9,-.13)])
CCR=Spl([(-1.6,.02),(-1.2,.035),(-.5,.08),(0,.105),(1.0,.105),(1.5,.08),(1.9,.05)])
GPL=Spl([(-1.45,-.090),(-1.1,-.030),(-.8,-.008),(-.4,.0),(.3,.002),(.8,-.006),(1.2,-.034),(1.5,-.066),(1.8,-.105),(2.1,-.15)])
GZ=Spl([(.8,.866),(.9,.850),(1.0,.822),(1.1,.787),(1.2,.750),(1.3,.711),(1.4,.669),(1.5,.624),(1.6,.576)])
BOT=Spl([(-2.35,.262),(-2.20,.240),(-1.95,.225),(-1.65,.212),(-1.0,.205),(1.0,.215),(1.7,.262),(2.0,.310),(2.35,.375)])
def cabtop(x,y):
    return CAB(y-SHF(y)*x*x)-CCR(y)*x*x
def glass(y,z):return GPL(y)+GZ(z)

def norm2(f,a,b,h=1e-3):
    v=f(a,b);ga=(f(a+h,b)-v)/h;gb=(f(a,b+h)-v)/h;return v,np.sqrt(1+ga*ga+gb*gb)
def field(p):
    """<0 dentro. Distancia aproximada (m)."""
    x,y,z=np.moveaxis(np.asarray(p,float),-1,0);ax=np.abs(x)
    v,g=norm2(side,y,z);S=(ax-v)/g
    v,g=norm2(deck,x,y);D=(z-v)/g
    v,g=norm2(front,x,z);F=(v-y)/g
    v,g=norm2(rear,x,z);R=(y-v)/g
    kS=.034+.040*sig((-1.0-y)/.12)+.022*sig((y-1.55)/.12)
    lo=smax(S,D,kS)
    lo=smax(lo,F,.032-.018*sig((z-.70)/.02)*sig((.46-ax)/.04));lo=smax(lo,R,.011+.075*sig((.80-z)/.04)*0+.016*sig((ax-.62)/.05))
    v,g=norm2(cabtop,x,y);H=(z-v)/g
    v,g=norm2(glass,y,z);G=(ax-v)/g
    ca=smax(G,H,.045);ca=np.maximum.reduce([ca,y-2.12,-1.62-y,.87-z]);lo=smax(lo,BOT(y)-z,.02)
    kU=.024+.022*sig((y-1.28)/.07)+.012*sig((-1.02-y)/.05)
    return smin(lo,ca,kU)
def grad(p,h=6e-4):
    p=np.asarray(p,float);g=np.empty_like(p)
    for i in range(3):
        d=np.zeros(3);d[i]=h;g[...,i]=field(p+d)-field(p-d)
    return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-12)
def cast(o,d,t0,t1,n=90,off=0.):
    """Primeiro cruzamento de fora p/ dentro ao longo do raio (t0 fora -> t1 dentro), por passos adaptativos."""
    o,d=np.broadcast_arrays(np.asarray(o,float),np.asarray(d,float));N=len(o);sg=np.sign(t1-t0);L=abs(t1-t0)
    t=np.zeros(N);lo=np.zeros(N);hi=np.full(N,np.nan);todo=np.arange(N)
    for k in range(400):
        if not len(todo):break
        f=field(o[todo]+d[todo]*(t0+sg*t[todo])[:,None])-off;hit=f<0
        hi[todo[hit]]=t[todo[hit]];todo=todo[~hit];lo[todo]=t[todo]
        t[todo]+=np.clip(.6*f[~hit],.003,.5);todo=todo[t[todo]<=L]
    ok=~np.isnan(hi);a,b=lo[ok],hi[ok];oo,dd=o[ok],d[ok]
    for _ in range(12):
        m=(a+b)/2;f=field(oo+dd*(t0+sg*m)[:,None])-off<0;b=np.where(f,m,b);a=np.where(f,a,m)
    r=np.full(N,np.nan);r[ok]=t0+sg*(a+b)/2;return o+d*r[:,None]

# --- cameras recuperadas das fotos de referencia (1280x822) ----------------------
CAM={k:np.array(v) for k,v in json.loads((Path(__file__).parent/'cameras.json').read_text())['cams'].items()}
def basis(c):
    c=CAM[c];y,p,r=c[3:6];F=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)]);R=np.array([np.cos(y),-np.sin(y),0]);U=np.cross(R,F)
    return c[:3],F,R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r),np.exp(c[6]),640+30*c[7],411+30*c[8]
def project(c,X):
    e,F,R,U,f,cx,cy=basis(c);d=np.asarray(X)-e;z=d@F;return np.stack([cx+f*(d@R)/z,cy-f*(d@U)/z],-1)
def unproject(c,uv,off=0.):
    """Pixels da foto -> pontos 3D sobre a superficie."""
    e,F,R,U,f,cx,cy=basis(c);uv=np.atleast_2d(np.array(uv,float))
    d=F+((uv[:,0]-cx)/f)[:,None]*R-((uv[:,1]-cy)/f)[:,None]*U;d/=np.linalg.norm(d,axis=1)[:,None]
    n=np.linalg.norm(e-np.array([0,0,.8]));return cast(e,d,max(n-3.2,1),n+3,360,off)
