# USB-C Load Cell Controller

An unmanufactured CH552E + HX711 development prototype, captured and routed with tsCircuit. It connects one passive four-wire bridge through a JST-SH cable to USB-C. PCB target: 24 x 30 mm, two layers, four 2.2 mm mounting holes. This design is **not approved for manufacture**.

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

The single editable entrypoint is [index.circuit.tsx](index.circuit.tsx). Real CLI-generated [PCB snapshot](__snapshots__/index.circuit-pcb.snap.svg) and [schematic snapshot](__snapshots__/index.circuit-schematic.snap.svg) are committed. Download/open SVGs to zoom. [Review outputs](output) are derived from actual Circuit JSON, not drawn mockups.

[Design decisions](research/design-decisions.md), [datasheet references](research/references.md), [pin-to-net table](research/pin-net-table.md), [supplier BOM](research/bom.csv) and [validation record](research/validation.md) describe the implementation and its limits. Supplier search captures are cached observations, not assembly reservations or current quotes. Unverified supplier CAD redistribution terms prevent committing downloaded OBJ/STEP models; the generated board STEP is incomplete for enclosure/connector clearance review.

Open gates include supplier footprint warnings and stock/assembly confirmation, USB impedance/return-path geometry, local bypass routing, sensor-side ESD, a qualified sensor/fixture, programming and boot recovery, power/suspend measurements, and electrical/DFM review. No prototype has been assembled, calibrated or measured. No orders, releases or merges are authorized by these artifacts.

The [firmware](firmware/README.md) implements a bounded CDC protocol and HX711 reader; the [Python library/CLI](host/README.md) supports discovery, raw/CSV streaming, tare and signed calibration. These are compiled/tested development sources; physical USB, ADC timing, suspend current and calibration are unverified.

```sh
python3 -m pip install -e ./host
python3 -m unittest discover -s tests -p 'test_*.py'
./tests/run-firmware-tests.sh
./firmware/build.sh  # after installing pinned CH55xDuino, see firmware/README.md
```
