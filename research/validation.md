# Validation record — 12 December 2026

Linux x86_64; Bun 1.4.5; tsci/tscircuit 0.0.3341; TypeScript 5.9.3;
KiCad 9.0.2; Blender 4.3.2. These checks actually ran. All previews and
Circuit JSON come from TSX and genuine native tsci routes.

| Check | Actual result |
|---|---|
| `bun run typecheck` | Passed |
| `tsci check netlist index.circuit.tsx` | 0 errors, 0 warnings |
| `tsci check placement index.circuit.tsx` | 0 DRC errors, 0 DRC warnings |
| `tsci build index.circuit.tsx --glbs --pcb-png --schematic-png --autorouter-timeout 60s` | Passed; fully routed, 0 Circuit JSON errors, 55 vias |
| `bun test tests/circuit.test.ts` | 5 tests, 193 assertions passed: independent datasheet pins, bridge polarity, USB orientations/CC, holes/keepouts/vias and actual routing |
| `tsci check shorts dist/index/circuit.json` | No shorts; default Gerber-derived copper check |
| `tsci check pcb-style dist/index/circuit.json` | No PCB style issues |
| `tsci snapshot --3d --update index.circuit.tsx --camera-preset top-center-angled`, then `--test` | PCB, schematic and native 3D snapshots match |
| `tsci export ... -f pcb-svg/schematic-svg/readable-netlist/step -o ABSOLUTE_PATH` | All exported; STEP 23 MB |
| `bash scripts/fabrication-export.sh` | Native build/export, independent KiCad DRC, Gerbers/drills/positions, enlarged native assembly PDF and checked ZIP |
| `kicad-cli pcb drc ... --severity-all --exit-code-violations --format json` | **0 violations, 0 unconnected items, no exclusions** |
| `/usr/bin/python3 scripts/check-fabrication.py` | Native/prepared physical geometry and nets exactly equal; all 26 BOM/CPL references, supplier codes, footprint anchors and rotations agree; four mounting NPTHs verified |
| `python3 -m unittest discover -s tests -p 'test_*.py'` | 10 host tests passed |
| `./tests/run-firmware-tests.sh` | Sign-extension, 25-pulse/interrupt-state and bounded-parser programs passed |
| `./firmware/build.sh` | Previously compiled unchanged firmware with CH55xDuino 0.0.26: 8,083/14,336 flash bytes and 386/876 global RAM bytes |
| `tsci quote estimate ... --quantity N --assembled N --weight W --json` | 2/5/10/20/50/100/200 estimates, all 15 SKUs priced, no unpriced-cost warnings; USD US DDP assumptions |
| `python3 scripts/supplier-stock.py` | Live LCSC exact-MPN listings: all 15 in stock; no JLC assembly allocation reserved |
| Blender rendering of `dist/index/3d.glb` | 27 meshes: board plus 26 supplier package models; actual angled/top 1500 px PNGs visually inspected |
| `python3 scripts/fill-proposal.py` | 9-page PDF filled and visually inspected; First 100 Sales & Decision page pixel-identical to original, every control blank/Off |
| Cost-page readback | Compact eight-group pie/legend plus order-lines table, matching the reference layout. Groups reconcile to $371.37 per 100 boards and cover all 26 populated references. Full 15-type supplier BOM retained in supporting JSON. One blue hue; unquoted additions remain TBD. Searchable vector PDF and PNG exported; all other proposal pages remain unchanged. |

## Fabrication conversion

0.20 mm traces, 0.17 mm copper spacing, 0.30 mm copper-to-edge/hole clearance,
0.25 mm drill spacing, 0.30/0.60 mm both-side-tented vias. The board is 24 x 30 x
1.6 mm with a USB access recess. Four 2.2 mm NPTHs retain their specified centers.
The source enforces four 2.3 mm screw keepouts against components and copper.
An independent conservative pad-bounding-box check leaves 0.576 mm beyond that
radius. USB locator-hole keepouts allow J1's own courtyard while keeping traces
and via annuli out; actual copper passes independent hole-clearance DRC.

The native KiCad export had invalid nested tenting syntax and unrefilled ground
polygons. `prepare-kicad.py` translates syntax while preserving tenting, sets
manufacturing settings/origin, uses embedded supplier geometry instead of absent
external library identifiers, adds assembly-only reference/pin-1 text, refills
GND and removes floating islands. Rule areas permit intended NPTH pads; source
and independent screw-to-pad checks cover this exception. Exact integer-coordinate
comparison proves routed tracks, vias, pads, drills, component positions/rotations,
outline and nets remain unchanged. No DRC exclusion is applied.

Gerbers, drills and CPL share a lower-left origin: X=source X+12, Y=source Y+15 mm.
Rotations are top-view CCW. Asymmetric J1's bounding-box center differs from its
footprint anchor; CPL uses the actual anchor, consistently with KiCad and its
package model. U1 -90 degrees is normalized to 270 degrees. JP1 and TP1–TP7 are
not assembled. Assembly PDF is an enlarged native KiCad vector plot, with
references and physical pin-1 labels, not a hand-drawn PCB substitute.

## Reviewed diagnostics

`output/diagnostic-counts.json` records all final warnings; none are silently hidden.
There are no layout errors or PCB style warnings.

- 24 availability warnings reflect unknown tsci catalog inventory. Separate live
  LCSC evidence verifies all 15 exact MPNs, including 4,000 C14663 capacitors versus
  800 required for 100 boards. LCSC stock is not a JLC assembly allocation.
- One U3 generic-reference footprint warning remains. Actual pads follow ST
  DS4260 rev7 figure 19, page 13: 0.60 x 1.20 mm, 0.95 mm pitch, 2.30 mm row-center
  separation, courtyard 3.60 x 4.00 mm. Datasheet pin mapping and independent DRC
  pass. This manufacturer-pattern disposition replaces earlier generic 0603
  mismatches; no real geometry violation is waived.
- Three reference-convention notices concern imported Q1/J2 chip symbols and JP1;
  two missing-trace notices are intentionally unconnected USB SBU contacts.
  Three power-pin and two ground-pin notices concern symbol metadata; independent
  datasheet pin/net assertions verify actual supply wiring.
- One sheet-style notice prefers A4 over the 360 x 270 mm labelled schematic.
  The CLI also emits an internal React `key` diagnostic.
- The installed CLI does not support `tsci check routing`; actual routed records,
  connectivity, shorts, style and independent DRC cover routing instead.
- Quote JSON had a preceding retained-routing progress line. Only that line was
  separated into `research/proposal/estimate-cli-notes.txt`; estimate values are
  unchanged. The quote tool cannot verify supplier pick/place angle metadata.
  Actual source/CPL/assembly geometry agrees, but check the supplier placement
  preview before assembly. Passive parts are nonpolar.

The GLB contains all 26 supplier models. Orange keepout hatching in its texture
is a CAD overlay, not physical copper/silkscreen. STEP also exports successfully;
physical connector mating and tolerance have not been measured. Manufacturing
Gerbers use the checked refilled KiCad ground plane.

## Remaining physical acceptance

Prototype fabrication checks pass. No assembled board, actual sensor, USB
enumeration, firmware upload/recovery, ADC timing/current, noise/calibration,
ESD or EMC measurements were performed. Bench acceptance requires a manufactured
prototype and qualified bridge/fixture. No production qualification, USB
certification or calibrated performance is claimed. The user-authorized public
tsCircuit project is linked to `rushabhcodes/usb-c-load-cell` and contains a
CLI-uploaded snapshot of the reviewed prototype, with genuine PCB/schematic/3D
previews. This does not establish automatic synchronization of future Git commits.
No manufacturing order, part reservation, GitHub release, merge or Slack submission
was made.
