"""Arredonda os numeros do DAE (0,01 mm nas posicoes) para reduzir o arquivo; nao muda a topologia."""
import re,sys
from pathlib import Path
def compactar(p):
    t=Path(p).read_text(encoding='utf-8')
    def f(m):
        i=m[1];d=2 if 'olor' in i else 3 if 'normal' in i.lower() else 4 if 'map' in i.lower() else 5
        return m[0][:m.start(2)-m.start(0)]+' '.join([('%.*f'%(d,float(x))).rstrip('0').rstrip('.') or '0' for x in m[2].split()]).replace('-0 ','0 ')+m[0][m.end(2)-m.start(0):]
    t=re.sub(r'<float_array id="([^"]*)"[^>]*>([^<]*)<',f,t);Path(p).write_text(t,encoding='utf-8');return len(t)
if __name__=='__main__':print('COMPACTO',round(compactar(sys.argv[1])/1e6),'MB')
