# USB-C Load Cell Controller

An unmanufactured CH552E + HX711 development prototype, captured and routed with tsCircuit. It connects one passive four-wire bridge through a JST-SH cable to USB-C. The 24 x 30 mm, two-layer PCB has four 2.2 mm mounting holes and a USB access recess. The prototype fabrication package passes independent KiCad DRC with zero violations and zero unconnected items. Electrical performance remains untested.

```sh
# Bun 1.4.5, tsCircuit 0.0.3341 (resolved versions in bun.lock)
bun install --frozen-lockfile
bun run check:netlist
bun run check:placement
bun run build
bun test tests/circuit.test.ts
bun run snapshot --test
bun run check:shorts
bun run check:pcb-style
bun run dev
```

The single editable entrypoint is [index.circuit.tsx](index.circuit.tsx). [Retained native routes](routing) make the manufacturing geometry reproducible. Real CLI-generated [PCB snapshot](__snapshots__/index.circuit-pcb.snap.svg), [schematic snapshot](__snapshots__/index.circuit-schematic.snap.svg) and [3D snapshot](__snapshots__/index.circuit-3d.snap.png) are committed. Download/open SVGs to zoom. [Review outputs](output) are derived from actual Circuit JSON.

[Download fabrication ZIP](output/usb-c-load-cell-gerbers.zip), [filled proposal PDF](output/proposal/USB-C-Load-Cell-Product-Proposal.pdf), [angled render](output/3d/usb-c-load-cell-angle.png) and [top render](output/3d/usb-c-load-cell-top.png). The PDF leaves the entire First 100 Sales & Decision page blank. At 100 units the USD estimate is $3.71 per landed assembled board. Pigtail, packaging and programming/testing costs are TBD, so packaged COGS is not finalized. The cost page uses a compact eight-group pie in blue shades, a per-board legend and a table of order charges. All 26 fitted parts are accounted for, with the full supplier BOM in the supporting data. [Cost evidence and shipping/tax assumptions](research/proposal) are explicit; these are not checkout quotes.

The [public tsCircuit project](https://tscircuit.com/rushabhcodes/usb-c-load-cell) links this GitHub repository and contains a CLI-uploaded snapshot of the reviewed prototype, with real schematic/PCB/3D previews. Its source is the unmerged `feat/fabrication-and-proposal` branch. This upload does not merge any PR or establish automatic synchronization of future Git commits.

[Design decisions](research/design-decisions.md), [datasheet references](research/references.md), [pin-to-net table](research/pin-net-table.md), [supplier BOM](research/bom.csv) and [validation record](research/validation.md) describe the implementation and its limits. All 15 part types were in stock on live LCSC listings; assembly allocation is not reserved. Exact supplier footprints and remote package model references are retained; raw supplier CAD downloads are excluded from Git. The U3 reference-footprint warning is reviewed against ST's manufacturer land pattern.

```sh
# KiCad 9.0.2 with its system-Python pcbnew module, plus tsci on PATH
bash scripts/fabrication-export.sh
# Refill GND, run DRC, verify geometry/BOM/CPL and package the final Gerbers.
```

Before an assembly order, confirm supplier allocation and placement preview against the numbered assembly drawing. Physical acceptance still requires USB enumeration/current/suspend, boot recovery, ADC timing, sensor noise/calibration and ESD measurements. No prototype has been assembled, calibrated or measured. No orders, releases or merges have been made.

The [firmware](firmware/README.md) implements a bounded CDC protocol and HX711 reader; the [Python library/CLI](host/README.md) supports discovery, raw/CSV streaming, tare and signed calibration. These are compiled/tested development sources; physical USB, ADC timing, suspend current and calibration are unverified.

```sh
python3 -m pip install -e ./host
python3 -m unittest discover -s tests -p 'test_*.py'
./tests/run-firmware-tests.sh
./firmware/build.sh  # after installing pinned CH55xDuino, see firmware/README.md
```
