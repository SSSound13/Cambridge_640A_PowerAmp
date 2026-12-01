"""Independent STEP check. Run with OCP installed (cadquery-ocp)."""
from pathlib import Path
import json
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

base = Path(__file__).resolve().parent
reader = STEPControl_Reader()
assert reader.ReadFile(str(base / 'SupportFrame_M3_DRAFT.step')) == IFSelect_RetDone
reader.TransferRoots()
shape = reader.OneShape()
assert BRepCheck_Analyzer(shape).IsValid()
exp = TopExp_Explorer(shape, TopAbs_SOLID)
count = 0
while exp.More():
    count += 1
    exp.Next()
assert count == 1

def volume(s):
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(s, props)
    return abs(props.Mass())

def overlap(s):
    return volume(BRepAlgoAPI_Common(shape, s).Shape())

centers = [(7.5, 40.176108), (3.75, 3.876108), (42, 40.176108)]
bores, sockets = [], []
for x, y in centers:
    bores.append(overlap(BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,-8.6),gp_Dir(0,0,1)),1.699,16.7).Shape()))
    sockets.append(overlap(BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,-8.5),gp_Dir(0,0,1)),2.499,5.499).Shape()))
assert max(bores+sockets) < 1e-5, (bores, sockets)
# The main board front edge is provisionally X=0. Test the whole local board
# slab conservatively, including areas not covered by the repair overlay.
main = BRepPrimAPI_MakeBox(gp_Pnt(0,-10,-1.5),75,65,1.5).Shape()
repair = BRepPrimAPI_MakeBox(gp_Pnt(0,0,.07),31,81.376108,.5).Shape()
slabs = {'main':overlap(main), 'repair':overlap(repair)}
assert max(slabs.values()) < 1e-5, slabs
report = dict(step_valid=True, solid_count=count, passage_diameter_mm=3.4,
              bore_obstruction_mm3=bores, socket_obstruction_mm3=sockets,
              board_intersection_mm3=slabs, main_board_thickness_mm=1.5,
              repair_stack_mm=.57, insert_outer_diameter_provisional_mm=5.5,
              insert_length_provisional_mm=5.5, socket_diameter_provisional_mm=5.0,
              lower_boss_outer_diameter_mm=9.5, lower_boss_bottom_z_mm=-8.5,
              front_edge_assumed_x_mm=0, front_bridge_clearance_mm=.6,
              solder_clearance_under_ribs_mm=3.0,
              insertion_path_verified=False, complete_factory_board_components_verified=False)
(base/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
