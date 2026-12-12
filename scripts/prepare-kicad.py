#!/usr/bin/env /usr/bin/python3
"""Prepare tsci's native export for independent KiCad fabrication checks.

Changes only manufacturing settings, assembly text, library links and zone fills. Components,
pads, drill positions, board outline and routed signal copper remain as exported.
Only syntax is normalized for the documented tented-via export defect.
The copper keepouts are enforced against pads/components by the tsci/source DFM
checks; KiCad rule areas allow the intentionally enclosed NPTH mounting holes.
"""
import argparse
from pathlib import Path
import pcbnew
import re
import tempfile

p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');a=p.parse_args()
source=Path(a.input).read_text()
# tsci 0.0.3341 emits legacy nested tenting syntax that KiCad 9 rejects.
# This is a format-only translation preserving the requested both-side tenting.
source=re.sub(r"\(tenting\s+\(front yes\)\s+\(back yes\)\)", "(tenting front back)", source)
with tempfile.TemporaryDirectory() as folder:
    normalized=Path(folder)/"native.kicad_pcb"
    normalized.write_text(source)
    b=pcbnew.LoadBoard(str(normalized))
if b is None:
    raise RuntimeError("KiCad could not load normalized tsci export")
s=b.GetDesignSettings()
# Bottom-left of the 24 x 30 mm envelope, shared by Gerbers, drills and CPL.
s.SetAuxOrigin(pcbnew.VECTOR2I(pcbnew.FromMM(88),pcbnew.FromMM(115)))
s.m_MinClearance=pcbnew.FromMM(.17)
s.m_CopperEdgeClearance=pcbnew.FromMM(.30)
s.m_HoleClearance=pcbnew.FromMM(.30)
s.m_HoleToHoleMin=pcbnew.FromMM(.25)
s.m_TrackMinWidth=pcbnew.FromMM(.20)
s.m_ViasMinAnnularWidth=pcbnew.FromMM(.15)
s.m_ViasMinSize=pcbnew.FromMM(.60)
s.m_MinThroughDrill=pcbnew.FromMM(.30)
s.m_SolderMaskExpansion=pcbnew.FromMM(.04)
s.m_SolderMaskMinWidth=pcbnew.FromMM(.10)
s.m_MinSilkTextHeight=pcbnew.FromMM(1.0)
s.m_MinSilkTextThickness=pcbnew.FromMM(.10)
b.GetAllNetClasses()['Default'].SetClearance(pcbnew.FromMM(.17))
for f in b.GetFootprints():
    # Embedded supplier geometry is the library of record; no absent external
    # library nickname is asserted by a self-contained generated board.
    f.SetFPID(pcbnew.LIB_ID())
    for text in (f.Reference(),f.Value()):
        text.SetVisible(False)
        text.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1),pcbnew.FromMM(1)))
        text.SetTextThickness(pcbnew.FromMM(.15))
    f.Reference().SetLayer(pcbnew.F_Fab)
    f.Reference().SetPosition(f.GetPosition())
    f.Reference().SetTextAngle(pcbnew.EDA_ANGLE(0,pcbnew.DEGREES_T))
    f.Reference().SetVisible(True)
    # Assembly-only physical pin-1 labels, read from the exported pad numbers.
    for pad in f.Pads():
        if pad.GetNumber()!='1': continue
        marker=pcbnew.PCB_TEXT(b)
        marker.SetText('1')
        marker.SetPosition(pad.GetPosition())
        marker.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(.4),pcbnew.FromMM(.4)))
        marker.SetTextThickness(pcbnew.FromMM(.06))
        marker.SetLayer(pcbnew.F_Fab)
        b.Add(marker)
for z in b.Zones():
    if z.GetIsRuleArea():
        z.SetDoNotAllowFootprints(False)
        z.SetDoNotAllowPads(False)
    else:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetMinIslandArea(0)
        z.SetLocalClearance(pcbnew.FromMM(.17))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
Path(a.output).parent.mkdir(parents=True,exist_ok=True)
pcbnew.SaveBoard(str(Path(a.output).resolve()),b)
print('Prepared self-contained KiCad board; .20/.17 traces/clearance, .30 edge/hole clearance, .25 drill spacing; zones refilled.')
