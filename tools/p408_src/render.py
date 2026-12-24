"""render: blender -b arq.blend --python render.py -- saida.png vista|f|g|s|r [larg]"""
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).parent));import surface as sf
out,views=sys.argv[-2:];views=views.split(',');view=views[0];sc=bpy.context.scene # varias vistas: v1,v2 e saida com {}
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.sensor_width=36;sc.render.resolution_x,sc.render.resolution_y=1280,822
V=dict(farol2=((-2.0,-4.2,1.05),(-.62,-1.80,.80),125),farol3=((1.5,-3.0,1.0),(.68,-1.78,.80),85),k6=((4.2,-1.6,1.25),(.8,-.80,1.0),95),k7=((3.0,-3.4,1.35),(.75,-.75,1.05),95),k1=((.9,-3.3,1.7),(.25,-1.95,.85),45),k2=((-1.5,-2.9,1.9),(0,-1.1,1.05),50),k3=((1.6,-2.2,1.6),(.6,-.9,1.1),50),i_k4=((.368,.131,1.203),(.80,-.75,1.0),20),i_k5=((-.05,.10,1.0),(0,-.32,.60),36),i_dir=((.368,.20,1.185),(.368,-.60,.90),34),i_pdir=((-.35,.25,1.15),(.75,-.62,.78),24),i_ppas=((.30,.15,1.15),(-.75,-.62,.80),26),z1=((1.5,.5,1.9),(.62,.23,1.42),70),z2=((1.6,1.9,2.0),(.57,.95,1.40),60),z3=((1.9,.9,1.35),(.80,.6,1.03),70),z4=((2.0,-1.9,1.5),(.78,-.98,.98),70),i_vol=((.366,.06,1.12),(.366,-.55,.845),30),col=((2.2,-2.4,1.5),(.55,-.55,1.12),62),jan=((3.6,1.9,1.35),(.6,.75,1.10),75),leao=((.25,-3.6,.85),(0,-2.25,.62),110),i_mot=((.36,.16,1.17),(.28,-.75,.86),17),i_tras=((.0,.62,1.22),(.02,-.75,.80),19),i_banco=((-.30,-.62,1.28),(.25,.75,.60),17),i_quadro=((.368,-.05,1.12),(.368,-.68,.915),40),i_torre=((.04,.02,1.06),(0,-.55,.76),34),i_pass=((-.60,.35,1.25),(.35,-.55,.72),18),i_cons=((-.12,.30,1.10),(0,-.22,.58),30),i_porta=((-.25,.05,1.05),(.80,-.25,.68),20),i_atras=((0,-.15,1.25),(0,1.1,.68),17),escape=((1.9,3.6,.55),(.62,2.2,.42),85),biela=((2.6,-2.9,.55),(.78,-1.85,.3),85),roda=((3.2,-2.0,.55),(.85,-1.342,.32),75),diant=((3.6,-5.4,1.35),(0,-.35,.70),46),tras=((3.4,5.6,1.5),(0,.5,.72),42),frontal=((0,-9,.95),(0,0,.72),75),traseiro=((0,9,1.0),(0,0,.75),75),cima=((0,-.01,12),(0,0,0),80),lat=((14,0,.9),(0,0,.72),95),farol=((1.7,-3.9,1.0),(.45,-2.0,.62),52),grade=((.6,-4.2,.9),(0,-2.1,.6),55),lanterna=((1.8,4.2,1.1),(.5,2.1,.75),52),porta=((3.6,-.6,1.2),(.7,-.3,.85),50))
if view in 'fgsr':
    e,F,R,U,f,cx,cy=sf.basis(view);cam.matrix_world=Matrix.Translation(e)@Matrix(np.stack([R,U,-F],1).tolist()).to_4x4();cam.data.lens=f*36/1280;cam.data.shift_x=-(cx-640)/1280;cam.data.shift_y=(cy-411)/1280
else:
    e,t,l=V[view];cam.location=e;cam.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();cam.data.lens=l
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];env=nt.nodes.new('ShaderNodeTexEnvironment')
env.image=bpy.data.images.load(str(Path(bpy.utils.resource_path('LOCAL'))/'datafiles/studiolights/world/city.exr'));tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value[2]=math.radians(150)
nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],env.inputs[0]);nt.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75;sc.view_settings.exposure=-.35
l=bpy.data.lights.new('sol','SUN');l.energy=2.6;l.angle=.02;o=bpy.data.objects.new('sol',l);sc.collection.objects.link(o);o.rotation_euler=(math.radians(48),0,math.radians(205 if view in('r','tras','traseiro','lanterna') else 35))
g=bpy.data.meshes.new('g');g.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);go=bpy.data.objects.new('g',g);sc.collection.objects.link(go);m=bpy.data.materials.new('g');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.07,.072,.075,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;g.materials.append(m)
if view[:2]=='i_': # interior: so luz do ceu + preenchimento
    cam.data.clip_start=.02;bg.inputs[1].default_value=2.2;l.energy=3.;sc.view_settings.exposure=.9
sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=24;sc.eevee.use_raytracing=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';
if view[:2]=='i_':sc.render.resolution_x,sc.render.resolution_y=1000,642;sc.eevee.taa_render_samples=12
for v in views:
    if v in V:
        e,t,le=V[v];cam.location=e;cam.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();cam.data.lens=le
    sc.render.filepath=out.replace('{}',v);bpy.ops.render.render(write_still=True)
