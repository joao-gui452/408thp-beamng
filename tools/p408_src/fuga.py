# raios de cada assento: escapa quem nao bate em face virada para o raio nem cruza vidro (o jogo descarta faces de costas)
import bpy,numpy as np,collections,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
V=[];F=[];M=[];O=[];b=0
for o in bpy.data.objects:
    if o.type!='MESH' or any(k in o.name.lower() for k in('occup','pass','wheel','rim','tire','ocup','person')):continue
    me=o.data;n=len(me.vertices);c=np.empty(n*3);me.vertices.foreach_get('co',c);c=c.reshape(-1,3);mw=np.array(o.matrix_world);c=c@mw[:3,:3].T+mw[:3,3]
    me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);mi=np.empty(len(me.loop_triangles),int);me.loop_triangles.foreach_get('material_index',mi)
    nm=[m.name if m else '' for m in me.materials] or [''];M+=[nm[min(i,len(nm)-1)] for i in mi];O+=[o.name]*len(mi);V.append(c);F.append(t.reshape(-1,3)+b);b+=n
V=np.concatenate(V);F=np.concatenate(F);print('TRI',len(F),flush=True)
T=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
g=np.array([('glass' in m) for m in M]);P={'mot':(.368,.131,1.203),'pas':(-.36,.13,1.2),'tras':(.36,.92,1.17),'trasm':(0,.90,1.17)}
n=26000;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);th=math.pi*(1+5**.5)*i;D=np.column_stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)])
for k,e in P.items():
    C=collections.defaultdict(list);tot=0
    for d in D:
        d=Vector(d);p=Vector(e);last=None;leak=True;names=[]
        for _ in range(60):
            h=T.ray_cast(p,d)
            if h[0] is None:break
            if g[h[2]] or h[1].dot(d)<0:leak=False;break
            last=h[0];names.append(O[h[2]]+'/'+M[h[2]]);p=h[0]+d*2e-5
        if leak:tot+=1;q=last or Vector(e)+d;C[tuple(round(x/.08)*.08 for x in q)].append(names[-1] if names else 'nada')
    print('FUGA',k,tot,'de',n)
    for c,l in sorted(C.items(),key=lambda x:-len(x[1]))[:16]:print('   (%.2f %.2f %.2f)'%c,len(l),collections.Counter(l).most_common(1)[0][0])
