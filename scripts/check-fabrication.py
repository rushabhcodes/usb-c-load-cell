#!/usr/bin/env /usr/bin/python3
"""Verify native tsci geometry survives export; package only zero-DRC outputs."""
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import tempfile
import zipfile
import pcbnew

root = Path(__file__).resolve().parents[1]
out = root/'output'
fab = out/'fab'
j = json.loads((root/'dist/index/circuit.json').read_text())
assert not [x for x in j if x['type'].endswith('_error')]
source = {x['source_component_id']: x for x in j if x['type']=='source_component'}
placements = {source[x['source_component_id']]['name']: x for x in j
              if x['type']=='pcb_component' and source[x['source_component_id']].get('supplier_part_numbers')
              and not source[x['source_component_id']].get('do_not_place')}
positions = list(csv.DictReader((fab/'kicad-positions.csv').open()))
assert {p['Ref'] for p in positions} == set(placements)
assert len(positions) == len(placements) == 26
for p in positions:
    c = placements[p['Ref']]
    # Asymmetric J1 has a bounding-box center different from its footprint anchor.
    anchor = c.get('footprint_origin', c['center'])
    assert abs(float(p['PosX'])-anchor['x']-12) < .000002
    assert abs(float(p['PosY'])-anchor['y']-15) < .000002
    assert abs((float(p['Rot'])-c['rotation']) % 360) < .000002
    assert p['Side'] == c['layer'] == 'top'

drc = json.loads((fab/'drc.json').read_text())
assert drc['violations'] == drc['unconnected_items'] == [], drc
native_text = (out/'fabrication.kicad_pcb').read_text()
native_text = re.sub(r'\(tenting\s+\(front yes\)\s+\(back yes\)\)', '(tenting front back)', native_text)
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)/'native.kicad_pcb';path.write_text(native_text)
    native=pcbnew.LoadBoard(str(path))
board=pcbnew.LoadBoard(str(fab/'usb-c-load-cell.kicad_pcb'))

def xy(v): return (v.x, v.y)
def geometry(b):
    """Exact integer coordinates, dimensions, layers and net names; no zones/settings."""
    result=[]
    for f in b.GetFootprints():
        result.append(('fp',f.GetReference(),xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetLayer()))
        for p in f.Pads():
            result.append(('pad',f.GetReference(),p.GetNumber(),xy(p.GetPosition()),xy(p.GetSize()),
                           xy(p.GetDrillSize()),p.GetOrientationDegrees(),p.GetShape(),p.GetAttribute(),
                           p.GetLayerSet().FmtHex(),p.GetNetname()))
    for t in b.GetTracks():
        if isinstance(t,pcbnew.PCB_VIA):
            result.append(('via',xy(t.GetPosition()),t.GetWidth(pcbnew.F_Cu),t.GetDrillValue(),t.GetNetname()))
        else:
            result.append(('track',xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth(),t.GetLayer(),t.GetNetname()))
    for d in b.GetDrawings():
        if d.GetLayer()==pcbnew.Edge_Cuts:
            result.append(('edge',xy(d.GetStart()),xy(d.GetEnd()),d.GetShape()))
    return sorted(result,key=repr)

assert geometry(native)==geometry(board), 'Export adapter changed physical geometry or nets'
# KiCad rule areas allow NPTH pads. Independently prove that actual copper pads
# remain outside the four screw-head keepouts. Bounding boxes are conservative.
holes=[(100+x,100-y) for x in [-9.5,9.5] for y in [-12.5,12.5]]
minimum_screw_margin=math.inf
for p in board.GetPads():
    if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: continue
    box=p.GetBoundingBox(); x0=pcbnew.ToMM(box.GetX()); y0=pcbnew.ToMM(box.GetY())
    x1=x0+pcbnew.ToMM(box.GetWidth()); y1=y0+pcbnew.ToMM(box.GetHeight())
    for x,y in holes:
        distance=math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1))
        assert distance>=2.3, (p.GetParent().GetReference(),p.GetNumber(),distance)
        minimum_screw_margin=min(minimum_screw_margin,distance-2.3)
drill=(fab/'gerbers/usb-c-load-cell-NPTH.drl').read_text()
assert 'T2C2.200' in drill
for x in [2.5,21.5]:
    for y in [2.5,27.5]: assert f'X{x}Y{y}' in drill

with (out/'bom.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=['Comment','Designator','Footprint','JLCPCB Part #']);writer.writeheader()
    for name,p in placements.items():
        s=source[p['source_component_id']]
        writer.writerow({'Comment':s.get('manufacturer_part_number',s.get('display_value',name)),
                         'Designator':name,'Footprint':'supplier exact; see assembly drawing',
                         'JLCPCB Part #':s['supplier_part_numbers']['jlcpcb'][0]})
with (out/'pick_and_place.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=['Designator','Mid X','Mid Y','Layer','Rotation']);writer.writeheader()
    for p in positions:
        writer.writerow({'Designator':p['Ref'],'Mid X':p['PosX'],'Mid Y':p['PosY'],
                         'Layer':p['Side'],'Rotation':f"{float(p['Rot']) % 360:.6f}"})

report={'status':'PCB fabrication checks passed; unmanufactured prototype',
        'assembled_components':26,'part_skus':15,'bom_cpl_source_match':True,
        'coordinate_origin':'lower left of 24 x 30 mm envelope; X=source X+12, Y=source Y+15; mm; top-view CCW rotations',
        'native_prepared_geometry_equal':True,'physical_geometry_sha256':hashlib.sha256(repr(geometry(board)).encode()).hexdigest(),
        'mounting_npths_verified':4,'screw_keepout_radius_mm':2.3,
        'minimum_pad_bounding_box_margin_beyond_screw_keepout_mm':round(minimum_screw_margin,4),
        'kicad_version':drc['kicad_version'],'drc_violations':0,'unconnected_items':0,
        'not_tested':'Physical assembly, USB compliance, bridge noise/calibration, firmware upload and connector mating; no order or part reservation.'}
(out/'fabrication-review.json').write_text(json.dumps(report,indent=2)+'\n')
files=list((fab/'gerbers').glob('*'))+[out/'bom.csv',out/'pick_and_place.csv',
    fab/'assembly.pdf',out/'fabrication-review.json',fab/'drc.json',fab/'fabrication-notes.md']
with zipfile.ZipFile(out/'usb-c-load-cell-gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
    for path in files: z.write(path,path.name)
print(json.dumps(report,indent=2))
print('Packaged output/usb-c-load-cell-gerbers.zip')
