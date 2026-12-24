"""Confere a superficie contra as fotos: silhueta (verde) + sombreado. uso: python overlay.py refdir outdir"""
import sys,numpy as np,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import surface as s
ref,out=Path(sys.argv[1]),Path(sys.argv[2]);names=dict(f='f34',g='f34b',s='side',r='r34')
for c in (sys.argv[3] if len(sys.argv)>3 else 'fgsr'):
    st=4;u,v=np.meshgrid(np.arange(0,1280,st)+2,np.arange(0,822,st)+2);P=s.unproject(c,np.stack([u.ravel(),v.ravel()],1))
    ok=~np.isnan(P[:,0]);n=np.zeros_like(P);n[ok]=s.grad(P[ok])
    e,F,R,U,*_=s.basis(c);L=np.array([.3,-.3 if c!='r' else .3,.9]);L/=np.linalg.norm(L)
    sh=np.clip(.25+.6*np.clip(n@L,0,1),0,1);refl=n*2*(n@-F)[:,None]+F
    band=.10*np.sign(np.sin(18*refl[:,2]));img=np.zeros((len(P),3));img[ok]=(sh+band)[ok,None]*[1,.95,.9]
    img=img.reshape(*u.shape,3).repeat(st,0).repeat(st,1)[:822,:1280]
    assert u.shape[0]*st>=822
    m=ok.reshape(u.shape).repeat(st,0).repeat(st,1)[:822,:1280]
    p=subprocess.run(['ffmpeg','-v','error','-i',str(ref/(names[c]+'.jpg')),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    ph=np.frombuffer(p,np.uint8).reshape(822,1280,3)/255.
    ed=m!=np.roll(m,2,0);ed|=m!=np.roll(m,2,1);a=ph.copy();a[ed]=[0,1,0]
    o=np.concatenate([a,np.where(m[...,None],img,ph*.3)],0)
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x1644','-i','-',str(out/f'ov_{c}.png')],input=(np.clip(o,0,1)*255).astype(np.uint8).tobytes())
