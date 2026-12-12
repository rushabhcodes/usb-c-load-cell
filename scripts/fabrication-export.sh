#!/usr/bin/env bash
set -euo pipefail
repo_dir="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_dir"
mkdir -p output/fab/gerbers
# Source/routing stays in tsci; KiCad normalizes its export and refills GND.
tsci build index.circuit.tsx --glbs --pcb-png --schematic-png --autorouter-timeout 60s
tsci export dist/index/circuit.json -f kicad_pcb -o "$repo_dir/output/fabrication.kicad_pcb"
/usr/bin/python3 scripts/prepare-kicad.py output/fabrication.kicad_pcb output/fab/usb-c-load-cell.kicad_pcb
kicad-cli pcb drc output/fab/usb-c-load-cell.kicad_pcb --severity-all --exit-code-violations --format json -o output/fab/drc.json
kicad-cli pcb export gerbers output/fab/usb-c-load-cell.kicad_pcb -o output/fab/gerbers/ --use-drill-file-origin --layers F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,F.Paste,B.Paste,Edge.Cuts
kicad-cli pcb export drill output/fab/usb-c-load-cell.kicad_pcb -o output/fab/gerbers/ --drill-origin plot --format excellon --excellon-units mm --excellon-separate-th --excellon-oval-format route --generate-map --map-format pdf
# This position export uses the exact same origin/rotation as the final Gerbers.
kicad-cli pcb export pos output/fab/usb-c-load-cell.kicad_pcb --format csv --units mm --exclude-dnp --use-drill-file-origin -o output/fab/kicad-positions.csv
kicad-cli pcb export pdf output/fab/usb-c-load-cell.kicad_pcb --layers F.Fab,F.Courtyard,F.Silkscreen,Edge.Cuts --black-and-white --sketch-pads-on-fab-layers --hide-DNP-footprints-on-fab-layers --mode-single -o output/fab/assembly.pdf
python3 scripts/format-assembly.py
/usr/bin/python3 scripts/check-fabrication.py
python3 scripts/review-artifacts.py
