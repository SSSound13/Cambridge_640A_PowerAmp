import uuid,pathlib,json,zipfile,xml.etree.ElementTree as E,subprocess,re,collections,tempfile,shutil,os
base=pathlib.Path(__file__).resolve().parent
temp=tempfile.TemporaryDirectory();out=pathlib.Path(temp.name)
exe=os.environ.get('ORCA_SLICER',r'C:\Program Files\OrcaSlicer\orca-slicer.exe')
# Tessellate the native STEP with the large insert bosses on the build plate.
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.gp import gp_Trsf
r=STEPControl_Reader();r.ReadFile(str(base.parent/'SupportFrame_M3_DRAFT.step'));r.TransferRoots()
t=gp_Trsf();t.SetValues(1,0,0,0,0,1,0,0,0,0,1,11)
shape=BRepBuilderAPI_Transform(r.OneShape(),t,True).Shape();BRepMesh_IncrementalMesh(shape,.025,False,.15,True)
w=StlAPI_Writer();w.ASCIIMode=False;w.Write(shape,str(out/'frame.stl'))
subprocess.run([exe,'--export-3mf',str(out/'template.3mf'),str(out/'frame.stl')],check=True)
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'; prod='http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
E.register_namespace('',ns);E.register_namespace('p',prod)
z=zipfile.ZipFile(out/'template.3mf'); files={n:z.read(n) for n in z.namelist()}
m=E.fromstring(files['3D/3dmodel.model']);resources=m.find('{'+ns+'}resources');components=resources.find('{'+ns+'}object/{'+ns+'}components')
meshpath=components[0].get('{'+prod+'}path').lstrip('/')
external=E.fromstring(files[meshpath]); extresources=external.find('{'+ns+'}resources')
cfg=E.fromstring(files['Metadata/model_settings.config']);obj=cfg.find('object')
# Enforcers are bounded boxes in the native XY plan, with Z in printing coordinates.
# Original top ribs plus the two new front returns, then lower ribs and S4 junction.
top=[(10,42.676108),(24.75,42.676108),(39.5,42.676108),(.9,33.876108),(.9,20.876108),(.9,7.876108),(32.25,25.176108),(-2.1,3.876108),(-2.1,40.176108)]
lower=[(24.75,42.676108),(.9,33.876108),(.9,20.876108),(.9,7.876108),(32.25,25.176108),(22.5,10.176108)]
points=[(x,y,14.15,14.55,1.4,1.4) for x,y in top]+[(x,y,1.9,2.3,1.4,1.4) for x,y in lower]
# Large lower bosses stand on the bed. Support only the smaller upper posts locally.
import math
for x,y,z0 in [(7.5,40.176108,11.57),(3.75,3.876108,11.57),(42,40.176108,11),(22.5,10.176108,11.57)]:
    for angle in [0,120,240]:
        points.append((x+2.3*math.cos(math.radians(angle)),y+2.3*math.sin(math.radians(angle)),z0-.1,z0+.3,.8,.8))
for i,(x,y,z0,z1,rx,ry) in enumerate(points,3):
    ob=E.SubElement(extresources,'{'+ns+'}object',{'id':str(i),'type':'model','{'+prod+'}UUID':str(uuid.uuid4())});mesh=E.SubElement(ob,'{'+ns+'}mesh');verts=E.SubElement(mesh,'{'+ns+'}vertices');tris=E.SubElement(mesh,'{'+ns+'}triangles')
    for a,b,c in [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:E.SubElement(verts,'{'+ns+'}vertex',x=str(x+a*rx),y=str(y+b*ry),z=str(z0+c*(z1-z0)))
    for a,b,c in [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]:E.SubElement(tris,'{'+ns+'}triangle',v1=str(a),v2=str(b),v3=str(c))
    E.SubElement(components,'{'+ns+'}component',{'objectid':str(i),'{'+prod+'}path':'/'+meshpath,'{'+prod+'}UUID':str(uuid.uuid4()),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'})
    part=E.SubElement(obj,'part',id=str(i),subtype='support_enforcer');E.SubElement(part,'metadata',key='matrix',value='1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1');E.SubElement(part,'metadata',key='name',value='Local support '+str(i-2))
# Keep the mesh resources in one model part: native Orca import needs no external component resolution.
normal=extresources.find('{'+ns+'}object')
transform=[float(v) for v in components[0].get('transform').split()]
for v in normal.iter('{'+ns+'}vertex'):
    for key,t in zip(['x','y','z'],transform[9:]):v.set(key,str(float(v.get(key))+t))
components[0].set('transform','1 0 0 0 1 0 0 0 1 0 0 0')
for c in components:
    c.attrib.pop('{'+prod+'}path',None)
for child in list(extresources):resources.insert(0,child)
m.attrib.pop('requiredextensions',None)
files['3D/3dmodel.model']=E.tostring(m,encoding='utf-8',xml_declaration=True,short_empty_elements=False);files['Metadata/model_settings.config']=E.tostring(cfg,encoding='utf-8',xml_declaration=True,short_empty_elements=False)
files.pop('3D/_rels/3dmodel.model.rels',None);files.pop(meshpath,None)
# One wall only on the three initial bridge bands; four walls everywhere else.
ranges=E.Element('objects');ob=E.SubElement(ranges,'object',id='1')
for z0,z1 in [(1.9,2.5),(10.9,12.1),(14.15,14.75)]:
    rr=E.SubElement(ob,'range',min_z=str(z0),max_z=str(z1))
    E.SubElement(rr,'option',opt_key='layer_height').text='0.2'
    E.SubElement(rr,'option',opt_key='wall_loops').text='1'
files['Metadata/layer_config_ranges.xml']=E.tostring(ranges)

with zipfile.ZipFile(out/'input.3mf','w',zipfile.ZIP_DEFLATED) as f:
    for n,b in files.items():f.writestr(n,b)
p=json.load(open(base/'process.json'));p.update(enable_support='1',support_type='normal(manual)',wall_loops='4',thick_bridges='1',bridge_no_support='0',support_remove_small_overhang='0',support_expansion='0',support_interface_top_layers='2',support_interface_spacing='0.2',support_base_pattern_spacing='1.5');(out/'process.json').write_text(json.dumps(p,indent=2))
cmd=[exe,'--load-settings',str(base/'printer.json')+';'+str(out/'process.json'),'--load-filaments',str(base/'filament.json'),'--curr-bed-type','High Temp Plate','--arrange','1','--slice','0','--outputdir',str(out),'--export-3mf','SupportFrame_PLA_Bridges.3mf',str(out/'input.3mf')]
p=subprocess.run(cmd,capture_output=True,timeout=120);print('exit',p.returncode);print(p.stdout.decode('utf-8','replace')[-1000:]);g=(out/'plate_1.gcode').read_text();print(collections.Counter(re.findall(r';TYPE:(.+)',g)));print(g[-400:])

if p.returncode: raise SystemExit(p.returncode)
# The CLI omits most dirty keys when loading flattened JSON under a system
# preset name. The GUI then replaces those values with the installed defaults.
# Mark the explicitly supplied settings as project overrides for all 3 presets.
with zipfile.ZipFile(out/'SupportFrame_PLA_Bridges.3mf') as z:
    project_files = {name: z.read(name) for name in z.namelist()}
project_config = json.loads(project_files['Metadata/project_settings.config'])
metadata_keys = {'type', 'name', 'from', 'instantiation', 'version', 'inherits',
                 'print_settings_id', 'printer_settings_id', 'filament_settings_id',
                 'compatible_printers', 'compatible_printers_condition'}
project_config['different_settings_to_system'] = [
    ';'.join(sorted(set(json.loads((base / filename).read_text()))
                    .intersection(project_config).difference(metadata_keys)))
    for filename in ('process.json', 'filament.json', 'printer.json')
]
project_files['Metadata/project_settings.config'] = json.dumps(project_config, indent=2).encode()
with zipfile.ZipFile(base/'M3_Clamp_D4p6_L8_PLA.3mf', 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in project_files.items():
        z.writestr(name, data)
shutil.copyfile(out/'plate_1.gcode',base/'plate_1.gcode')
