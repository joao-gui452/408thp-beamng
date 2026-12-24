"""Texturas procedurais do 408: tudo calculado aqui (ruido, celulas, tramas). Nenhuma foto e usada."""
import numpy as np,struct,zlib
S=512
def png_img(path,a):
    a=np.clip(np.round(a),0,255).astype(np.uint8)
    if a.ndim==2:a=np.repeat(a[...,None],3,2)
    h,w=a.shape[:2];raw=b''.join(b'\x00'+a[y].tobytes() for y in range(h));c=lambda t,d:struct.pack('!I',len(d))+t+d+struct.pack('!I',zlib.crc32(t+d)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('!2I5B',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw,9))+c(b'IEND',b''))
def normal_map(path,H,k):
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*k;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*k;n=np.stack([-gx,gy,np.ones_like(H)],-1);png_img(path,(n/np.linalg.norm(n,axis=-1,keepdims=True)*.5+.5)*255)
rng=np.random.default_rng(408);fx=np.fft.fftfreq(S)[:,None];fy=np.fft.fftfreq(S)[None]
def noise(lo,hi,ax=1.,ay=1.):r=np.hypot(fx*ax,fy*ay);h=np.fft.ifft2(np.fft.fft2(rng.standard_normal((S,S)))*np.exp(-((r-(lo+hi)/2)/(hi-lo))**2)).real;return h/h.std()
def cells(n,jit=.9,sx=1.):
    """distancias F1,F2 as sementes de uma grade n x n sorteada (periodica)"""
    P=(rng.random((n,n,2))-.5)*jit+.5;y,x=np.mgrid[0:S,0:S]*n/S;iy,ix=y.astype(int),x.astype(int);D=[]
    for dy in(-1,0,1):
        for dx in(-1,0,1):q=P[(iy+dy)%n,(ix+dx)%n];D.append(np.hypot(y-iy-dy-q[...,0],(x-ix-dx-q[...,1])*sx))
    D=np.sort(np.array(D),0);return D[0],D[1]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
yy,xx=np.mgrid[0:S,0:S]/S
def gerar(O):
    J=lambda n:O/n
    # plastico injetado: gravacao fina e irregular
    g=noise(.05,.16);normal_map(J('p408_grao.normal.png'),np.tanh(g*1.2),.30);png_img(J('p408_grao_rough.data.png'),155+8*noise(.06,.2))
    normal_map(J('p408_lente.normal.png'),np.abs(np.sin(xx*8*np.pi))**.7+.35*np.abs(np.sin(yy*8*np.pi))**.7,1.1)
    # farol: frisos verticais do refletor (com quebras em blocos), o mesmo desenho aceso, e nervuras horizontais da mascara
    f=np.abs(np.sin(xx*8*np.pi))**.8;bl=np.floor(yy*4)%2;q=np.where(bl>0,np.abs(np.sin((xx*8+.5)*np.pi))**.8,f);normal_map(J('p408_frisos.normal.png'),q,3.4);png_img(J('p408_frisos_luz.color.png'),70+185*q**1.5*(.75+.25*bl))
    normal_map(J('p408_nervura.normal.png'),np.clip(1.9-np.abs((yy*6)%1-.5)*7,0,1),3.0)
    # couro: poros em celulas com vales finos + dobras suaves; brilho gasto irregular
    a,b=cells(46);e=sm(.02,.30,b-a);c,d=cells(18);w=sm(.0,.10,d-c);H=e*(.85+.15*noise(.04,.08).clip(-1,1))+.35*w;normal_map(J('p408_couro.normal.png'),H,.62)
    png_img(J('p408_couro_rough.data.png'),170-34*e+4*noise(.1,.4));png_img(J('p408_couro.color.png'),205+34*e)
    # couro perfurado: furos em quincunce
    n=22;u,v=xx*n,yy*n*1.0;r1=np.hypot((u%1)-.5,(v%1)-.5);r2=np.hypot(((u+.5)%1)-.5,((v+.5)%1)-.5);h=np.minimum(r1,r2);hole=sm(.13,.20,h);normal_map(J('p408_perf.normal.png'),H*.6*hole+2.6*hole,.62);png_img(J('p408_perf.color.png'),(205+34*e)*(.10+.90*hole));png_img(J('p408_perf_rough.data.png'),255-(255-(165-34*e))*hole)
    # painel macio (soft-touch): grao de couro maior e raso
    a,b=cells(64,.8);e=sm(.0,.34,b-a);normal_map(J('p408_macio.normal.png'),e,.46);png_img(J('p408_macio_rough.data.png'),200-24*e+3*noise(.1,.4));png_img(J('p408_macio.color.png'),215+26*e+2*noise(.1,.4))
    # tecidos: malha do teto e trama do tampao
    n=64;t=np.abs(np.sin(xx*n*np.pi))*np.abs(np.sin((yy*n+.5*np.floor(xx*n)%2)*np.pi));H=t+.35*noise(.1,.3);normal_map(J('p408_malha.normal.png'),H,.40);png_img(J('p408_malha.color.png'),208+34*np.clip(t,0,1)+6*noise(.05,.3))
    # carpete: fibras curtas em varias direcoes
    f=noise(.10,.40,1,.25)+noise(.10,.40,.25,1)+.8*noise(.03,.10);normal_map(J('p408_carpete.normal.png'),f,.55);png_img(J('p408_carpete.color.png'),150+38*f.clip(-2,2.5))
    # cinto: trama diagonal
    t=np.sin((xx+yy*2)*24*2*np.pi)*.5+np.sin((xx-yy*2)*24*2*np.pi)*.5;normal_map(J('p408_cinto.normal.png'),t+.2*noise(.1,.3),.5)
    # metal acetinado/escovado e fundido
    st=noise(.10,.45,.03,1)+.5*noise(.03,.12,.03,1);normal_map(J('p408_escovado.normal.png'),st,.015);png_img(J('p408_escovado_rough.data.png'),165+3*st.clip(-2,2)+6*noise(.004,.02))
    c1=noise(.06,.22)+.6*noise(.02,.06);normal_map(J('p408_fundido.normal.png'),np.tanh(c1),.34);png_img(J('p408_fundido_rough.data.png'),178+16*noise(.02,.1)+12*noise(.004,.015))
    # torneado diamantado: sulcos concentricos finissimos (UV polar da roda)
    li=np.interp(xx*S,np.arange(S),rng.standard_normal(S));li=(li+np.roll(li,1,1))*.5;normal_map(J('p408_torneado.normal.png'),li,.16);png_img(J('p408_torneado_rough.data.png'),150+26*li.clip(-2,2)+6*noise(.004,.02))
    # pintura: flocos metalicos (cada celula inclinada para um lado) e verniz com poeira/lavagem quase imperceptivel
    n=170;ang=rng.random((n,n))*2*np.pi;tl=np.abs(rng.normal(0,.11,(n,n))).clip(0,.32);k=lambda q:np.repeat(np.repeat(q,4,0),4,1)[:S,:S] if 0 else q[(yy*n).astype(int),(xx*n).astype(int)]
    n_=np.stack([k(np.cos(ang)*np.sin(tl)),k(np.sin(ang)*np.sin(tl)),k(np.cos(tl))],-1);png_img(J('p408_flocos.normal.png'),(n_*.5+.5)*255)
    m=noise(.002,.008);png_img(J('p408_verniz_rough.data.png'),235+4*m+3*noise(.05,.3))
    # vidro/lente
    png_img(J('p408_cromo_rough.data.png'),170+26*noise(.003,.012)+7*noise(.03,.2))
    # disco/borracha
    png_img(J('p408_borracha_rough.data.png'),205+14*noise(.004,.02)+12*noise(.05,.25))
# material -> (textura base, repeticao tratada na UV); usado por integrate_p408
P='/vehicles/vivace/p408/'
def aplicar(short,stage,rough):
    def put(nm=None,ns=1.,rm=None,rf=None,cm=None,nuv=None):
        if nm:stage['normalMap']=P+nm+'.normal.png';stage['normalMapStrength']=ns
        if rm:stage['roughnessMap']=P+rm+'_rough.data.png';stage['roughnessFactor']=min(1.,rf)
        if cm:stage['baseColorMap']=P+cm+'.color.png'
    k={'black':lambda:put('p408_grao',.9,'p408_grao',rough*1.75),'trim':lambda:put('p408_grao',.9,'p408_grao',rough*1.7),'rubber':lambda:put('p408_grao',.6,'p408_borracha',rough*1.25),
     'soft':lambda:put('p408_macio',.45,'p408_macio',.84,'p408_macio'),'leather':lambda:put('p408_couro',.55,'p408_couro',.82,'p408_couro'),'perf':lambda:put('p408_perf',.9,'p408_perf',.84,'p408_perf'),
     'headliner':lambda:put('p408_malha',.6,None,None,'p408_malha'),'tecido':lambda:put('p408_carpete',.6,None,None,'p408_carpete'),'carpet':lambda:put('p408_carpete',1.,None,None,'p408_carpete'),'mat':lambda:put('p408_carpete',.8,None,None,'p408_carpete'),'belt':lambda:put('p408_cinto',.8),
     'satin':lambda:put('p408_escovado',.6,'p408_escovado',.50),'alloy_side':lambda:put('p408_fundido',.45,'p408_fundido',.62),'alloy_dark':lambda:put('p408_fundido',.45,'p408_fundido',.6),'caliper':lambda:put('p408_fundido',.8,'p408_fundido',.85),
     'alloy':lambda:put('p408_torneado',.5,'p408_torneado',.42),'chrome':lambda:put(None,1,'p408_cromo',.11),'gloss':lambda:put(None,1,'p408_cromo',.10),'badge':lambda:put(None,1,'p408_cromo',.24),'disc':lambda:put('p408_torneado',.7,'p408_torneado',.5)}
    k.update({n:(lambda:put('p408_frisos',1.)) for n in('refletor','lowbeam','highbeam')});k['mascara']=lambda:put('p408_nervura',1.,'p408_cromo',.12)
    if short in k:k[short]()
