"""Check the actual exported mesh, material paths, and assembled JBeam slot tree."""
import json, math, xml.etree.ElementTree as ET
from pathlib import Path
from beamng_assets import ROOT, game_parts, loads

OUT=ROOT/'vehicles/vivace/p408';MODELS=ROOT/'modelos_3d'
NS={'c':'http://www.collada.org/2005/11/COLLADASchema'}
manifest=json.loads((MODELS/'mesh_manifest.json').read_text())
dae=ET.parse(OUT/'p408.dae');root=dae.getroot();errors=[];warnings=[]
def check(condition,message):
    if not condition:errors.append(message)
objects={e.attrib['name']:e for e in root.findall('.//c:visual_scene/c:node',NS)}
expected=set(manifest['parts']);check(expected==set(objects),'DAE object names differ from mesh manifest')
check(root.find('c:asset/c:up_axis',NS).text=='Z_UP','DAE up axis is not Z')
check(float(root.find('c:asset/c:unit',NS).attrib['meter'])==1,'DAE units are not metres')
for n,node in objects.items():
    m=node.find('c:matrix',NS)
    if m is not None:
        values=list(map(float,m.text.split()));identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
        check(all(abs(a-b)<1e-5 for a,b in zip(values,identity)),n+' has unapplied transforms')
geometry_count=0;tri_count=0;degenerate=0;degenerate_parts={}
for geo in root.findall('c:library_geometries/c:geometry',NS):
    geometry_count+=1;mesh=geo.find('c:mesh',NS)
    sources={s.attrib['id']:s for s in mesh.findall('c:source',NS)}
    vertex_source=mesh.find('c:vertices/c:input',NS).attrib['source'][1:]
    positions=list(map(float,sources[vertex_source].find('c:float_array',NS).text.split()))
    check(all(math.isfinite(v) for v in positions),geo.attrib['id']+' has invalid coordinates')
    xyz=[positions[i:i+3] for i in range(0,len(positions),3)]
    for tri in mesh.findall('c:triangles',NS):
        inputs=tri.findall('c:input',NS);stride=max(int(i.attrib.get('offset','0')) for i in inputs)+1
        off=next(int(i.attrib['offset']) for i in inputs if i.attrib['semantic']=='VERTEX')
        indices=list(map(int,tri.find('c:p',NS).text.split()));count=int(tri.attrib['count']);tri_count+=count
        check(len(indices)==count*3*stride,geo.attrib['id']+' index count mismatch')
        vi=indices[off::stride]
        check(min(vi)>=0 and max(vi)<len(xyz),geo.attrib['id']+' invalid vertex index')
        for i in range(0,len(vi),3):
            a,b,c=[xyz[k] for k in vi[i:i+3]];u=[b[j]-a[j] for j in range(3)];v=[c[j]-a[j] for j in range(3)]
            cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
            if sum(t*t for t in cross)<1e-18:
                degenerate+=1;degenerate_parts[geo.attrib['id']]=degenerate_parts.get(geo.attrib['id'],0)+1
    check(bool(mesh.findall('c:source',NS)),'No mesh sources')
check(degenerate==0,f'{degenerate} zero-area triangles in export')

mats=json.loads((OUT/'p408.materials.json').read_text())
used=set(m for p in manifest['parts'].values() for m in p['materials'])
check(used<=set(mats),'Missing material definitions: '+str(used-set(mats)))
for n,m in mats.items():
    check(m['mapTo']==n,n+' mapTo does not match')
    for stage in m['Stages']:
        for key,val in stage.items():
            if key.endswith('Map') and isinstance(val,str) and not val.startswith(('/vehicles/common/','@')):check((ROOT/val.lstrip('/')).is_file(),'Missing texture '+val)

parts=game_parts();new=json.loads((OUT/'p408_exterior.jbeam').read_text());parts.update(new)
for f in OUT.glob('*.jbeam'):
    if f.name!='p408_exterior.jbeam':parts.update(loads(f.read_text(encoding='utf-8-sig')))
assemblies={}
for path in (ROOT/'vehicles/vivace').glob('p408_2016*.pc'):
    cfg=json.loads(path.read_text());selected=cfg['parts'];active={};unresolved=[]
    def visit(name):
        if name in active or not name:return
        if name not in parts:
            unresolved.append(name);return # Common wheel, tire, and bulb parts are external dependencies.
        p=parts[name];active[name]=p
        for section,idx in [('slots2',3),('slots',1)]:
            for row in p.get(section,[])[1:]:
                if not isinstance(row,list):continue
                child=selected.get(row[0],row[idx])
                if child in new:
                    accepted=row[1] if section=='slots2' else [row[0]]
                    check(new[child]['slotType'] in accepted,child+' not allowed in '+row[0])
                visit(child)
    visit('vivace')
    # Collect inherited groups, then per-row groups, just like the JBeam table format.
    groups=set();node_count=0
    for p in active.values():
        options={}
        for row in p.get('nodes',[])[1:]:
            if isinstance(row,dict):options.update(row);continue
            if not isinstance(row,list) or len(row)<4:continue
            node_count+=1;opt=dict(options)
            for v in row[4:]:
                if isinstance(v,dict):opt.update(v)
            group=opt.get('group',[])
            groups.update([group] if isinstance(group,str) else group)
    assigned=[]
    for name,p in active.items():
        for row in p.get('flexbodies',[])[1:]:
            if isinstance(row,list) and isinstance(row[0],str) and row[0].startswith('p408_'):
                assigned.append(row[0]);check(row[0] in expected,'Undefined mesh '+row[0])
                for group in row[1]:check(group in groups or (row[0]=='p408_wheel' and group.startswith('wheel_')),'Missing node group '+group+' for '+row[0])
    for p in active.values():
        for row in p.get('props',[])[1:]:
            if isinstance(row,list) and str(row[1]).startswith('p408_') and row[1] not in assigned:assigned.append(row[1]);check(row[1] in expected,'Undefined prop mesh '+row[1])
    outra={'p408_shifter_M','p408_shifter_boot_M'} if 'MT6' not in path.stem else {'p408_shifter_A','p408_shifterbase_A'} # alavanca do outro cambio
    assigned+=sorted(outra)
    check(set(assigned)==expected,path.name+' does not assemble all exterior meshes: '+str(expected-set(assigned)))
    assigned=[a for i,a in enumerate(assigned) if a!='p408_wheel' or i==assigned.index(a)]
    check(len(assigned)==len(set(assigned)),path.name+' duplicates an exterior mesh')
    assemblies[path.stem]={'active_local_parts':len(active),'exterior_meshes':len(assigned),'donor_nodes':node_count,'common_dependencies':sorted(set(unresolved))}

report={'status':'PASS' if not errors else 'FAIL','objects':len(objects),'geometries':geometry_count,'triangles':tri_count,'zero_area_triangles':degenerate,'degenerate_parts':degenerate_parts,'materials':len(mats),'assemblies':assemblies,'errors':errors,'warnings':warnings,'in_game_tested':False,'scope':'Static asset/slot validation and Blender render QA; not a physics or game runtime test.'}
(MODELS/'validation_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='assemblies'},indent=2))
if errors:raise SystemExit(1)
