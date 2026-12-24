"""Create selectable exterior parts, retaining the installed Vivace's physical structure.

Does not patch the installation. Generated JBeam derivatives retain BeamNG attribution.
"""
import copy, json, struct, zlib, zipfile
from pathlib import Path
from beamng_assets import ROOT, GAME_ZIP, game_parts, loads
import numpy as np

OUT=ROOT/'vehicles/vivace/p408'; MODELS=ROOT/'modelos_3d'
stock=game_parts(); new={}; assignments={}

def clone(source,target,meshes,label):
    part=copy.deepcopy(stock[source]);part['information']['name']='408 - '+label
    part['information']['authors']='BeamNG (estrutura Vivace); projeto Peugeot 408 THP (malhas e adaptacao)'
    part['flexbodies']=[['mesh','[group]:','nonFlexMaterials']]+meshes
    new[target]=part;assignments[part['slotType']]=target
    return part

def row(mesh,group):return [mesh,[group]]

body=clone('vivace_body','p408_body_2016',[
    row('p408_body','vivace_body'),row('vivace_engbay','vivace_enginebay'),
    row('p408_rearwindow','vivace_body'),row('p408_chmsl','vivace_body')
], 'Carroceria sedan 2017 (facelift)')
LAMP=json.loads((MODELS/'mesh_manifest.json').read_text())['lamps']
def at(k,sign,back=0.):x,y,z=LAMP[k];return {'$posX':sign*round(abs(x),3),'$posY':round(y+back,3),'$posZ':round(z,3)}
if any(isinstance(r,list) and r[0]=='vivace_underbody' for r in stock['vivace_body'].get('flexbodies',[])):body['flexbodies']+=[r for r in stock['vivace_body']['flexbodies'] if isinstance(r,list) and r[0]=='vivace_underbody']
clone('vivace_roof','p408_roof',[row('p408_roof','vivace_body'),row('p408_sunroof','vivace_body')],'Teto com teto solar fechado')
clone('vivace_hood','p408_hood',[row('p408_hood','vivace_hood')],'Capo')
clone('vivace_quarterpanels','p408_quarterpanels',[row('p408_quarterpanel_L','vivace_body'),row('p408_quarterpanel_R','vivace_body')],'Laterais traseiras sedan')
trunk=clone('vivace_tailgate','p408_trunklid',[row('p408_trunklid','vivace_tailgate')],'Tampa do porta-malas (estrutura doadora)')
trunk.pop('slots2',None) # No hatch window, spoiler, rear wiper or hatch light hardware.
for end in ('F','R'):
    rows=[row('p408_bumper_'+end,'vivace_bumper_'+end)]
    if end=='F': rows += [row('p408_drl_'+s,'vivace_bumper_F') for s in ('L','R')]
    bumper=clone('vivace_bumper_'+end,'p408_bumper_'+end,rows,'Para-choque '+('dianteiro' if end=='F' else 'traseiro'))
    bumper.pop('slots2',None) # Plates are original geometry on the new model.
for side in ('L','R'):
    clone('vivace_fender_F'+side,'p408_fender_F'+side,[row('p408_fender_F'+side,'vivace_fender_F'+side)],'Para-lama dianteiro '+side)
    clone('vivace_sideskirt_'+side,'p408_sideskirt_'+side,[row('p408_sideskirt_'+side,'vivace_sideskirt_'+side)],'Saia lateral '+side)
    for end in ('F','R'):
        suffix=end+side;group='vivace_door_'+suffix
        clone(group,'p408_door_'+suffix,[row('p408_door_'+suffix,group)],'Porta '+suffix)
        p=clone('vivace_doorglass_'+suffix,'p408_doorglass_'+suffix,[
            ['p408_doorglass_'+suffix,[group],[],{'deformGroup':'doorglass_'+suffix+'_break','deformMaterialBase':'p408_glass','deformMaterialDamaged':'p408_glass_damaged'}]
        ],'Vidro da porta '+suffix)
    head=clone('vivace_headlight_'+side,'p408_headlight_'+side,[
        row('p408_'+name+'_'+side,'vivace_headlight_'+side) for name in ('headlight','lowbeam','highbeam')
    ]+[row('p408_signal_F'+side,'vivace_headlight_'+side)],'Farol '+side)
    # Reposition the donor's functional projected lights onto the new lamp units.
    for slot in head.get('slots2',[])[1:]:
        if not isinstance(slot,list) or len(slot)<6:continue
        var=slot[5].get('variables',{});sign=1 if side=='L' else -1
        if '_low_' in slot[0]: var.update(at('lowbeam',sign,-.06))
        elif '_high_' in slot[0]:var.update(at('highbeam',sign,-.06))
        else:var.update(at('signal',sign,-.03))
    tail=clone('vivace_taillight_'+side,'p408_taillight_'+side,[
        row('p408_'+name+'_'+side,'vivace_taillight_'+side) for name in ('taillight','brakelight','reverse')
    ]+[row('p408_signal_R'+side,'vivace_taillight_'+side)],'Lanterna '+side)
    for slot in tail.get('slots2',[])[1:]:
        if isinstance(slot,list) and len(slot)>5:
            slot[5].get('variables',{}).update(at('tail',1 if side=='L' else -1,.03))
    mirror=clone('vivace_mirror_'+side,'p408_mirror_'+side,[
        row('p408_mirror_'+side,'vivace_mirror_'+side),row('p408_mirror_glass_'+side,'vivace_mirror_'+side),row('p408_mirror_signal_'+side,'vivace_mirror_'+side)
    ],'Retrovisor '+side)
    # The new mesh uses a reflective material; donor render-to-texture mapping is incompatible.
    mirror.pop('mirrors',None)
clone('vivace_glass_F','p408_windshield',[
    ['p408_windshield',['vivace_windshield'],[],{'deformGroup':'windshield_break','deformMaterialBase':'p408_glass','deformMaterialDamaged':'p408_glass_damaged'}]
],'Para-brisa')
# --- interior
INT=lambda n,o,rows,l:clone(n,o,rows,l)
dash=INT('vivace_dash','p408_dash',[row('p408_dash','vivace_dash'),['p408_console',['vivace_floor','vivace_console']],['p408_handbrake',['vivace_floor','vivace_console']],row('p408_carpet','vivace_body'),row('p408_roof_int','vivace_body')],'Interior')
for r in dash.get('triggers2',[]):
    if isinstance(r,list) and r[0]=='hazard':r[-2 if isinstance(r[-1],dict) and 'color' in r[-1] else -1]={'x':.353,'y':.037,'z':-.100}
for r in dash['props']:
    if isinstance(r,list) and 'stalk' in r[1]:r.append({'baseTranslationGlobal':{'x':.368,'y':-.660,'z':.818}}) # chaves acompanham o volante
g_=INT('vivace_gauges_basic','p408_gauges',[row('p408_gauges','vivace_dash')],'Quadro de instrumentos analogico');g_.pop('slots2',None)
DIAL=json.loads((MODELS/'mesh_manifest.json').read_text())['dials']
def ponteiro(func,d,vmin,vmax,big):
    k=DIAL[d];rot=(k['a1']-k['a0'])/(vmax-vmin);x,y,z=k['pos'];return [func,'p408_needle_'+('big' if big else 'small'),'int_strw','dsh2l','dsh2r',{'x':0,'y':90,'z':180},{'x':0,'y':0,'z':-round(rot,6)},{'x':0,'y':0,'z':0},vmin,vmax,round(k['a0']/rot-vmin,4),1,{'baseTranslationGlobal':{'x':round(x,4),'y':round(y,4),'z':round(z,4)}}]
g_['props']=[['func','mesh','idRef:','idX:','idY:','baseRotation','rotation','translation','min','max','offset','multiplier'],ponteiro('rpmTacho','tacho',0,7000,True),ponteiro('wheelspeed','speedo',0,round(240/3.6,4),True),ponteiro('watertemp','temp',50,130,False),ponteiro('fuel','fuel',0,1,False)]
g_['gauge']['configuration'].update({'materialName':'@p408_gauges_screen','htmlPath':'local://local/vehicles/vivace/p408/quadro_408.html','displayWidth':1024,'displayHeight':1024})
g_['glowMap']={'p408_quadro':{'simpleFunction':{'ignitionLevel':.1,'lowhighbeam':1},'off':'p408_quadro','on':'p408_quadro_on','on_intense':'p408_quadro_noite'},'p408_nav':{'simpleFunction':{'ignitionLevel':.5},'off':'p408_nav','on':'p408_nav_on','on_intense':'p408_nav_on'},
 'p408_digit':{'simpleFunction':{'ignitionLevel':.5},'off':'p408_digit','on':'p408_digit_on','on_intense':'p408_digit_on'},'p408_amber':{'simpleFunction':{'ignitionLevel':.5},'off':'p408_amber','on':'p408_amber_on','on_intense':'p408_amber_on'},
 'p408_dial':{'simpleFunction':{'lowhighbeam':1,'running':.4},'off':'p408_dial','on':'p408_dial_on','on_intense':'p408_dial_on'},'p408_needle':{'simpleFunction':{'ignitionLevel':.5},'off':'p408_needle','on':'p408_needle_on','on_intense':'p408_needle_on'},'p408_print':{'simpleFunction':{'lowhighbeam':1,'running':.4},'off':'p408_print','on':'p408_print_on','on_intense':'p408_print_on'}}
INT('vivace_shifter_A','p408_shifter_A',[row('p408_shifterbase_A','vivace_shifterboot_A'),row('p408_shifter_A','vivace_shifterknob_A')],'Alavanca automatica');assignments.pop('vivace_shifter')
INT('vivace_shifter_M','p408_shifter_M',[['p408_shifter_boot_M',['vivace_shifterboot_M']],row('p408_shifter_M','vivace_shifterknob_M')],'Alavanca manual');assignments.pop('vivace_shifter')
st_=INT('vivace_steer','p408_steer',[],'Volante de couro');st_.pop('flexbodies')
st_['props']=[r for r in st_['props'] if not(isinstance(r,list) and r[1]=='vivace_steering_wheel_buttons')]
for r in st_['props']:
    if isinstance(r,list) and r[1]=='vivace_steering_wheel':r[1]='p408_steering_wheel';r[-1]={'baseTranslationGlobal':{'x':.368,'y':-.4660,'z':.8895}} # 41 mm acima do Vivace, no plano da coluna
for s_ in('FL','FR'):INT('vivace_seat_'+s_,'p408_seat_'+s_,[['p408_seat_'+s_,['vivace_floor','vivace_seat_'+s_]]],'Banco de couro '+s_)
INT('vivace_seats_R','p408_seats_R',[['p408_seats_R',['vivace_floor','vivace_seats_R']]],'Banco traseiro de couro')
for s_ in('FL','FR','RL','RR'):INT('vivace_doorpanel_'+s_,'p408_doorpanel_'+s_,[row('p408_doorpanel_'+s_,'vivace_door_'+s_)],'Forro da porta '+s_)
INT('vivace_shelf','p408_shelf',[row('p408_shelf','vivace_shelf')],'Tampao traseiro')
# --- portas, capo e porta-malas: gatilhos sobre a malha do 408, acoes proprias, teclas e controlador
# (peca, gatilho, centro na malha, tamanho, acao). Os nos sao os do Vivace; so a caixa muda de lugar.
ABRE=[('p408_door_'+c,'door_'+c,(s*(.905 if f else .880),-.057 if f else 1.003,.880 if f else .956),(.25,.05,.09),a) for c,s,f,a in(('FL',1,1,'p408_porta_DE'),('FR',-1,1,'p408_porta_DD'),('RL',1,0,'p408_porta_TE'),('RR',-1,0,'p408_porta_TD'))]
ABRE+=[(('p408_doorpanel_' if f else 'p408_door_')+c,'door_'+c+'_int',(s*.785,-.560 if f else .334,.877 if f else .881),(.13,.05,.07),a) for c,s,f,a in(('FL',1,1,'p408_porta_DE'),('FR',-1,1,'p408_porta_DD'),('RL',1,0,'p408_porta_TE'),('RR',-1,0,'p408_porta_TD'))]
ABRE+=[('p408_hood','hood',(0,-2.03,.865),(.30,.10,.09),'p408_capo'),('p408_hood','hood_int',(.655,-.625,.610),(.09,.09,.09),'p408_capo'),('p408_trunklid','tailgate',(0,2.275,.895),(.20,.10,.18),'p408_porta_malas')]
# O jogo toma baseTranslationGlobal como um canto da caixa, girado com os nos: distancia medida no jogo do canto ao centro.
MEIA={'door_FL':(-0.015,-0.124,-0.051),'door_FL_int':(0.019,0.074,-0.017),'door_FR':(-0.034,-0.125,-0.039),'door_FR_int':(0.026,0.074,0.003),'door_RL':(0.048,0.125,-0.02),'door_RL_int':(0.016,0.073,-0.023),'door_RR':(-0.006,0.127,-0.046),'door_RR_int':(0.028,0.073,0.0),'hood':(-0.15,0.028,0.061),'hood_int':(-0.048,-0.005,0.062),'tailgate':(-0.098,-0.053,0.091)}
for peca,gat,centro,tam,acao in ABRE:
    p=new[peca];r=next(r for r in p['triggers2'] if isinstance(r,list) and r[0]==gat)
    r[5]=dict(zip('xyz',tam));r[9]={'x':0,'y':0,'z':0};r[10:]=[{'color':[1,.5,0,1],'baseTranslationGlobal':{k:round(c-d,3) for k,c,d in zip('xyz',centro,MEIA[gat])}}]
    for k in p['triggerEventLinks2']:
        if k[0]==gat:k[2]=acao
    if 'actionsEnabled' in p:p['actionsEnabled']=[['id'],[acao]]
body['actionsEnabled']=[['id'],['p408_tudo']]
body['controller'].append(['p408Aberturas',{}])
# --- tampa de seda: a do Vivace e de hatch e girava no teto. Os nos vao para a tampa do 408 e a dobradica para a base do vidro.
TN={'t1':(0,1.72,1.150),'t1l':(.60,1.72,1.130),'t2ll':(.64,1.90,1.090),'t2l':(.33,1.94,1.140),'t2':(0,1.95,1.145),'t3ll':(.63,2.12,1.080),'t3l':(.25,2.19,1.100),'t4ll':(.607,2.169,.928),'t4l':(.28,2.21,.954),'t4':(0,2.22,.957),'t5ll':(.563,2.15,.75),'t5l':(.277,2.212,.735),'t5':(0,2.222,.735),'t6':(0,1.92,.80)}
BN={'rf3l':(.58,.961,1.38),'rf4l':(.58,1.455,1.294)} # nos da carroceria usados para calcular o batente
def tampa_seda(p):
    for r in p['nodes']:
        if isinstance(r,list) and r[0] in TN or isinstance(r,list) and r[0].replace('r','l') in TN:
            x,y,z=TN[r[0].replace('r','l')];r[1:4]=[-x if 'r' in r[0] else x,y,z]
    ab=[];SUP=False
    for r in p['beams']:
        if isinstance(r,dict) and 'beamType' in r:SUP=r['beamType']=='|SUPPORT' and r.get('beamLongBound')==3
        if isinstance(r,list) and len(r)>1 and not r[1].startswith('t') and r[0]!='id1:':
            a,b=r[0],r[1];lado=a[-1]
            if SUP: # apoios: so os que seguram a tampa fechada
                if a[:2] in('t1','t2') or a in('t3rr','t3ll'):continue
            elif a[:2]=='t1': # dobradica
                r[1]={'rf3'+lado:'q3'+lado,'rf4':'q2'+lado}.get(b,b)
        ab.append(r)
    for r in ab: # amortecedores: a tampa curta pesa menos no braco que a de hatch; com a mola de 300 ela nao fechava
        if isinstance(r,dict) and r.get('beamSpring')==300:r.update(beamSpring=230,beamDamp=120)
    p['tailgateCoupler'].update(closeForceMagnitude=900,closeForceDuration=2.5)
    # batente: a uns 75 graus, medido com a tampa girando em t1
    cos,sin=np.cos,np.sin;e,Y0,Z0=np.radians(75),TN['t1l'][1],TN['t1l'][2];x,y,z=TN['t3l'];dy,dz=y-Y0,z-Z0;ab_=np.array([x,Y0+dy*cos(e)-dz*sin(e),Z0+dy*sin(e)+dz*cos(e)]);fe=np.array([x,y,z]);fim=[{'beamType':'|SUPPORT','beamLongBound':3},{'beamSpring':60000,'beamDamp':900},{'beamDeform':9000,'beamStrength':60000}]
    for n,pos in BN.items():
        k=np.linalg.norm(ab_-pos)/np.linalg.norm(fe-pos);fim.append({'beamPrecompression':round(float(k),3)})
        for l in 'rl':fim.append(['t3'+l,n[:-1]+l,{'breakGroup':'tailgatehinge_'+l.upper()}])
    p['beams']=ab+fim+[{'beamPrecompression':1,'beamType':'|NORMAL','beamLongBound':1.0,'beamShortBound':1.0}]
tampa_seda(new['p408_trunklid'])
sh=new['p408_shelf']['beams'];novo=[]
for r in sh: # tampao fixo: num seda ele nao sobe com a tampa
    if isinstance(r,list) and r[0] in('t3ll','t3rr'):continue
    novo.append(r)
new['p408_shelf']['beams']=novo+[{'beamPrecompression':1,'beamType':'|NORMAL','beamLongBound':1.0,'beamShortBound':1.0},{'beamSpring':101000,'beamDamp':50},{'beamDeform':3000,'beamStrength':12000}]+[['sh2'+l,b+l,{'breakGroup':'shelf_'+l.upper()}] for l in 'rl' for b in('q3','q2','r4'+l)]
# --- carga: ocupantes com peso regulavel (presos as estruturas dos bancos)
PESSOAS=[('mot',.368,'F',1),('pas',-.368,'F',-1),('te',.385,'R',1),('td',-.385,'R',-1),('tc',0.,'R',0)]
def carga(nome,titulo,quem,bagagem=False):
    N=[['id','posX','posY','posZ'],{'nodeMaterial':'|NM_METAL'},{'frictionCoef':.5},{'collision':False},{'selfCollision':False}];Bm=[['id1:','id2:'],{'beamPrecompression':1,'beamType':'|NORMAL','beamLongBound':1,'beamShortBound':1},{'beamDeform':'FLT_MAX','beamStrength':'FLT_MAX'},{'optional':True},{'beamSpring':70000,'beamDamp':450}];fx_=[['mesh','[group]:','nonFlexMaterials']];pr_=[['func','mesh','idRef:','idX:','idY:','baseRotation','rotation','translation','min','max','offset','multiplier']]
    for k,x,fr,s in PESSOAS:
        if k not in quem:continue
        i='oc408_'+k;yb,zb=(.05,.555) if fr=='F' else(.84,.520);pts=[(i+'q',x,yb+.05,zb+.10,.46),(i+'t',x,yb+.17,zb+.42,.40),(i+'p',x,yb-.30,zb+.02,.14)];N.append({'group':i})
        for n,px,py,pz,f in pts:N.append([n,round(px,3),round(py,3),round(pz,3),{'nodeWeight':f'$=$massa_ocupante*{f}'}])
        # dois nos leves laterais dao volume ao corpo (malha flexivel)
        for lado in(1,-1):N.append([i+('e' if lado>0 else 'd'),round(x+lado*.15,3),round(yb+.17,3),round(zb+.44,3),{'nodeWeight':.6}])
        if fr=='F':l='l' if s>0 else 'r';A=[f'sf1{l}',f'sf1{l*2}',f'sf2{l}',f'sf2{l*2}',f'sf3{l}',f'sf3{l*2}',f'sf4{l}']
        else:A=['sr1','sr2','sr3','sr1ll','sr2ll','sr3ll','sr4l'] if s>0 else ['sr1','sr2','sr3','sr1rr','sr2rr','sr3rr','sr4r'] if s<0 else ['sr1','sr2','sr3','sr1ll','sr1rr','sr2ll','sr2rr','sr3ll','sr3rr']
        for n,*_ in pts:Bm+=[[n,a] for a in A]
        Bm+=[[i+'q',i+'t'],[i+'q',i+'p'],[i+'t',i+'p'],{'beamSpring':20000,'beamDamp':25}]
        for q in 'ed':Bm+=[[i+q,i+'q'],[i+q,i+'t'],[i+q,i+'p'],[i+q,A[4]],[i+q,A[2]]]
        Bm+=[[i+'e',i+'d'],{'beamSpring':70000,'beamDamp':450}]
        if k!='mot': # o motorista nao aparece (camera interna)
            sn,cs=np.sin(np.radians(15)),np.cos(np.radians(15));o={'pos':{'x':x,'y':round(yb-.65*sn,3),'z':round(zb-.65*cs,3)},'rot':{'x':-15,'y':0,'z':0}};fx_+=[['character_torso',[i],[],o]]
            # cabeca como 'prop', igual ao ocupante do jogo: como flexbody ela descia 1,19 m (transform do no no DAE) e ficava embaixo do carro
            pr_+=[['nop','character_head',i+'t',i+'e',i+'q',{'x':0,'y':0,'z':0},{'x':0,'y':0,'z':0},{'x':0,'y':0,'z':0},0,1,0,1,{'baseTranslationGlobal':{'x':x,'y':round(yb+.543*sn+.028*cs,3),'z':round(zb+.543*cs-.028*sn,3)},'baseRotationGlobal':{'x':0,'y':0,'z':0}}]]
    if bagagem:
        N+=[{'group':'oc408_mala'}]+[[f'oc408_m{a}{b}',.30*(a*2-1),1.35+.45*b,.62,{'nodeWeight':'$=$massa_bagagem/4'}] for a in(0,1) for b in(0,1)]
        Bm+=[[f'oc408_m{a}{b}',q] for a in(0,1) for b in(0,1) for q in('r1','r1rr','r1ll','r2rr','r2ll','r4rr','r4ll','sr2ll','sr2rr')]+[[f'oc408_m{a}{b}',f'oc408_m{c}{d}'] for a,b,c,d in((0,0,0,1),(0,0,1,0),(1,0,1,1),(0,1,1,1),(0,0,1,1),(0,1,1,0))]
    v=[['name','type','unit','category','default','min','max','title','description'],['$massa_ocupante','range','kg','Carga',75,40,130,'Peso de cada pessoa','Massa de cada ocupante',{'stepDis':1}]]
    if bagagem:v.append(['$massa_bagagem','range','kg','Carga',60,0,200,'Bagagem','Massa no porta-malas',{'stepDis':5}])
    p={'information':{'authors':'projeto Peugeot 408 THP','name':titulo,'value':0},'slotType':'p408_carga','variables':v,'nodes':N+[{'group':''}],'beams':Bm+[{'optional':False}]}
    if len(fx_)>1:p['flexbodies']=fx_;p['props']=pr_
    new[nome]=p
carga('p408_carga_1','1 pessoa (motorista)',('mot',));carga('p408_carga_2','2 pessoas (frente)',('mot','pas'));carga('p408_carga_5','5 pessoas',('mot','pas','te','td','tc'));carga('p408_carga_5b','5 pessoas + bagagem',('mot','pas','te','td','tc'),True)
body['slots2'].append(['p408_carga',['p408_carga'],[],'','Carga: pessoas no carro'])
# Roda original do 408 (17 pol., 12 raios diamantados): malha propria sobre a fisica da roda 17x7 do doador.
WHEELS={}
with zipfile.ZipFile(GAME_ZIP.with_name('common.zip')) as z:
    for ax in 'FR':
        w=copy.deepcopy(loads(z.read(f'vehicles/common/wheels/wheels_5lug/cherrier_wheels_{ax}_5.jbeam').decode('utf-8-sig'))[f'cherrier_wheel_01a_17x7_{ax}'])
        w['information'].update({'name':'17x7 Peugeot 408 THP '+('dianteiras' if ax=='F' else 'traseiras'),'authors':'BeamNG (fisica); projeto Peugeot 408 THP (malha)'})
        n=0
        for r in w['flexbodies'][1:]:
            if isinstance(r,list) and r[0]=='cherrier_wheel_01a_17x7':r[0]='p408_wheel';r[-1]['scale']={'x':1,'y':1,'z':1};n+=1
        assert n==2;new[f'p408_wheel_17x7_{ax}']=w;WHEELS[f'wheel_{ax}_5']=f'p408_wheel_17x7_{ax}'

# Replace default exterior slot choices throughout this new body tree.
remove_slots={'vivace_roofrack','vivace_quarterglass_FR','vivace_quarterglass_FL','vivace_quarterglass_RR','vivace_quarterglass_RL','vivace_towhitch','vivace_roofscoop','vivace_antenna'}
for name,p in new.items():
    for section in ('slots','slots2'):
        if section not in p:continue
        slotrows=p[section];rows=[slotrows[0]]
        for r in slotrows[1:]:
            if not isinstance(r,list):rows.append(r);continue
            if r[0] in remove_slots:continue
            default_col=3 if section=='slots2' else 1
            if r[0] in assignments:r[default_col]=assignments[r[0]]
            if 'fenderflare' in r[0]:r[default_col]=''
            rows.append(r)
        p[section]=rows

# Glow switches are additive to the donor electrics, with unique material names.
glow={}
functions={'p408_lowbeam':{'lowbeam':.49,'highbeam':.49},'p408_highbeam':{'highbeam':1},'p408_drl':{'running':.49},'p408_brake':{'lowhighbeam':.30,'brakelights':.70},'p408_tail':{'lowhighbeam':.45,'running':.02,'brakelights':.55},'p408_taild':{'lowhighbeam':.45,'running':.02,'brakelights':.55},'p408_lente':{'lowhighbeam':.45,'brakelights':.55},'p408_lente2':{'lowhighbeam':.45,'brakelights':.55},'p408_seta_L':{'signal_L':1},'p408_seta_R':{'signal_R':1},'p408_chmsl':{'brakelights':1},'p408_fog':{'fog':1},'p408_reverse':{'reverse':1},'p408_signal_L':{'signal_L':1},'p408_signal_R':{'signal_R':1}}
for mat,fun in functions.items():
    glow[mat]={'simpleFunction':fun,'off':mat,'on':mat+'_on','on_intense':mat+'_on_intense'}
body['glowMap']=glow
(OUT/'p408_exterior.jbeam').write_text(json.dumps(new,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def png(path,rgba):
    def chunk(tag,data):return struct.pack('!I',len(data))+tag+data+struct.pack('!I',zlib.crc32(tag+data)&0xffffffff)
    w=h=16;raw=b''.join(b'\x00'+bytes(rgba)*w for _ in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
png(OUT/'p408_white.color.png',(255,255,255,255))
png(OUT/'p408_glass_opacity.data.png',(168,168,168,255))
png(OUT/'p408_lens_opacity.data.png',(26,26,26,255))
import sys;sys.path.insert(0,str(ROOT/'tools/p408_src'));import texturas;texturas.gerar(OUT)

specs=json.loads((MODELS/'material_specs.json').read_text());mats={};SEMAO=('refletor','lowbeam','highbeam','glass','glassd','glass_damaged','headlight_lens','lens','mirror','nav','lcd','quadro','digit','amber','drl','bulb')
for name,s in specs.items():
    stage={'baseColorFactor':s['color'],'metallicFactor':s['metal'],'roughnessFactor':s['rough'],'pixelSpecular':True}
    m={'name':name,'mapTo':name,'class':'Material','Stages':[stage,{}, {}, {}],'dynamicCubemap':True,'materialTag0':'beamng','materialTag1':'vehicle','version':1.5}
    short=name[5:]
    texturas.aplicar(short,stage,s['rough'])
    if short not in SEMAO:stage['vertColor']=True
    if short in('red','redd','lente','lente2','taild','tail','box','seta_L','seta_R','brake','chmsl','reverse','signal_L','signal_R','drl'):
        stage['normalMap']='/vehicles/vivace/p408/p408_lente.normal.png';stage['normalMapStrength']=.5;stage['clearCoatFactor']=1;stage['clearCoatRoughnessFactor']=.03
    if short=='red':stage['normalMapStrength']=0;stage['clearCoatFactor']=0;stage['roughnessFactor']=.45 # refletivos voltados para o chao: sem espelhar o piso
    if short=='headlight_lens':
        m.update({'translucent':True,'translucentBlendOp':'PreMulAlpha','translucentRecvShadows':True,'castShadows':False,'alphaRef':0})
        stage['opacityMap']='/vehicles/vivace/p408/p408_lens_opacity.data.png'
    if name=='p408_paint':
        stage['baseColorFactor']=[1,1,1,1];stage['colorPaletteMap']='/vehicles/common/nullcolormaskR.color.png';stage['metallicFactor']=1;stage['roughnessFactor']=1
        stage['normalMap']='/vehicles/common/orange_peel_n.normal.png';stage['normalMapStrength']=.03;stage['detailNormalMap']='/vehicles/vivace/p408/p408_flocos.normal.png';stage['detailNormalMapStrength']=.12;stage['detailScale']=[7,7];stage['roughnessMap']='/vehicles/vivace/p408/p408_verniz_rough.data.png';stage['clearCoatFactor']=1;stage['clearCoatRoughnessFactor']=.03
    if name in ('p408_glass','p408_glass_damaged'):
        m.update({'translucent':True,'translucentBlendOp':'PreMulAlpha','translucentRecvShadows':True,'castShadows':False,'alphaRef':0})
        stage['opacityMap']='/vehicles/vivace/p408/p408_glass_opacity.data.png'
        stage['baseColorFactor']=[.03,.045,.045,1]
    mats[name]=m
def aceso(name,nits,cor,mapa=None):
    m=copy.deepcopy(mats[name]);n=name+'_on';m['name']=m['mapTo']=n;s=m['Stages'][0];s['emissive']=True;s['emissiveFactor']=cor;s['emissiveIntensityNits']=nits;s['emissiveMap']=mapa or '/vehicles/vivace/p408/p408_white.color.png';mats[n]=m
aceso('p408_quadro',1900,[1,1,1],'@p408_gauges_screen');mats['p408_quadro_on']['Stages'][0]['baseColorFactor']=[.03,.03,.03,1]
q_=copy.deepcopy(mats['p408_quadro_on']);q_['name']=q_['mapTo']='p408_quadro_noite';q_['Stages'][0]['emissiveIntensityNits']=330;mats['p408_quadro_noite']=q_
q_=copy.deepcopy(mats['p408_glass']);q_['name']=q_['mapTo']='p408_quadro';q_['Stages'][0]['opacityFactor']=0;mats['p408_quadro']=q_ # desligado: transparente, aparecem os mostradores brancos
aceso('p408_nav',420,[1,1,1],'@vivace_gps_screen');aceso('p408_digit',700,[1,.05,.012]);aceso('p408_amber',500,[1,.40,.02]);aceso('p408_dial',22,[1,.96,.90]);aceso('p408_needle',420,[1,.06,.015]);aceso('p408_print',30,[1,.55,.35])
for name in functions:
    for suffix,intensity in {'p408_tail':[('_on',2600),('_on_intense',9000)],'p408_taild':[('_on',1000),('_on_intense',3800)],'p408_lente':[('_on',60),('_on_intense',260)],'p408_lente2':[('_on',260),('_on_intense',1100)],'p408_signal_L':[('_on',900),('_on_intense',2800)],'p408_signal_R':[('_on',900),('_on_intense',2800)],'p408_lowbeam':[('_on',9000),('_on_intense',22000)],'p408_highbeam':[('_on',9000),('_on_intense',22000)]}.get(name,[('_on',1500),('_on_intense',9000)]):
        n=name+suffix;m=copy.deepcopy(mats[name]);m['name']=m['mapTo']=n
        stage=m['Stages'][0];stage['emissiveFactor']=[1,.012,.006] if name[5:] in('tail','taild','lente','lente2') else [1,.36,.02] if 'seta' in name else specs[name]['color'][:3]
        stage['emissiveMap']='/vehicles/vivace/p408/p408_white.color.png';stage['emissiveIntensityNits']=intensity
        if name in('p408_lowbeam','p408_highbeam'):stage['emissiveMap']='/vehicles/vivace/p408/p408_frisos_luz.color.png'
        mats[n]=m
(OUT/'p408.materials.json').write_text(json.dumps(mats,indent=2)+'\n',encoding='utf-8')

# Add two configurations; preserve both original mechanical-only configurations.
for old,suffix,title,carga_ in [('p408_thp_griffe_AT6','p408_2016_griffe_AT6','408 Griffe THP 2017 (AT6)',''),('p408_thp_MT6','p408_2016_MT6','408 THP 2017 Manual (MT6)',''),('p408_thp_griffe_AT6','p408_2016_griffe_AT6_5pessoas','408 Griffe THP 2017 (AT6) - 5 pessoas','p408_carga_5')]:
    base=ROOT/'vehicles/vivace';cfg=json.loads((base/(old+'.pc')).read_text(encoding='utf-8-sig'))
    cfg['parts'].update(assignments);cfg['parts'].update(WHEELS);cfg['parts'].update({'p408_carga':carga_,'vivace_shifter':'p408_shifter_'+('M' if 'MT6' in old else 'A')})
    for slot in remove_slots|{'vivace_sunvisors','vivace_intercarpet_trunk','skin_interior','vivace_gauges_max_speed','vivace_gauges_max_rpm','vivace_tailgateglass','vivace_spoiler','vivace_lettering','vivace_licenseplate_F','vivace_licenseplate_R'}:cfg['parts'][slot]=''
    cfg['paints']=[{'baseColor':[.70,.715,.73,1],'metallic':.82,'roughness':.46,'clearcoat':1,'clearcoatRoughness':.03}]*3
    (base/(suffix+'.pc')).write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf-8')
    meta=json.loads((base/('info_'+old+'.json')).read_text(encoding='utf-8-sig'));meta['Configuration']=title
    meta['Description']='Peugeot 408 THP brasileiro 2017 (facelift). Carroceria, rodas e interior modelados para o projeto; estrutura fisica e pneus do Cherrier Vivace. Motor THP do projeto.'+(' Sai com 5 pessoas a bordo (375 kg, ajustavel).' if carga_ else '')
    meta['defaultPaintName1']='silver';(base/('info_'+suffix+'.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
(MODELS/'integration_manifest.json').write_text(json.dumps({'part_slots':assignments,'donor':'Installed BeamNG Vivace; original physical structure preserved','notes':['Rear overhang extends beyond donor collision nodes.','Trunk retains donor hatch physical hinges and nodes.','Tyres and wheel physics retained; wheel and interior meshes are original.','Mirrors use reflective PBR; no new render-to-texture mirrors.']},indent=2),encoding='utf-8')
(OUT/'quadro_408.html').write_text((ROOT/'tools/p408_src/quadro_408.html').read_text(encoding='utf-8'),encoding='utf-8');(OUT/'visor_408.html').unlink(missing_ok=True)
print('INTEGRATION_OK',len(new),'parts',len(mats),'materials')
