"""Compare exported BOM/CPL against real board placements; this is not DFM approval."""
import csv
import io
import json
import zipfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
j=json.loads((root/'dist/index/circuit.json').read_text())
source={x['source_component_id']: x for x in j if x['type']=='source_component'}
placements={source[x['source_component_id']]['name']: x for x in j if x['type']=='pcb_component' and source[x['source_component_id']].get('supplier_part_numbers') and not source[x['source_component_id']].get('do_not_place')}
with zipfile.ZipFile(root/'output/usb-c-load-cell-gerbers.zip') as z:
    bom=list(csv.DictReader(io.StringIO(z.read('bom.csv').decode())))
    cpl=list(csv.DictReader(io.StringIO(z.read('pick_and_place.csv').decode())))
    assert {r['Designator'] for r in bom}==set(placements)
    assert {r['Designator'] for r in cpl}==set(placements)
    assert len(bom)==len(cpl)==len(placements)==26
    for row in bom:
        p=placements[row['Designator']];s=source[p['source_component_id']]
        assert row['JLCPCB Part #'] in s['supplier_part_numbers']['jlcpcb']
    for row in cpl:
        p=placements[row['Designator']]
        assert abs(float(row['Mid X'])-p['center']['x'])<=0.001
        assert abs(float(row['Mid Y'])-p['center']['y'])<=0.001
        assert float(row['Rotation'])==p['rotation']
        assert row['Layer']==p['layer']=='top'
    drill=z.read('drill_npth.drl').decode()
    assert 'T11C2.200000' in drill
    for x in [-9.5,9.5]:
        for y in [-12.5,12.5]:
            assert f'X{x:.4f}Y{y:.4f}' in drill
    for name in ['bom.csv','pick_and_place.csv']:
        (root/'output'/name).write_bytes(z.read(name))
    report={'status':'review only; DFM not approved','assembled_components':26,'bom_cpl_match':True,'cpl_position_rotation_match':True,'all_assembled_on_top':True,'mounting_npths_verified':4,'archive_files':z.namelist()}
    (root/'output/fabrication-review.json').write_text(json.dumps(report,indent=2)+'\n')
print('26 BOM/CPL references, supplier codes, placements and rotations match; 4 mounting NPTHs verified.')
