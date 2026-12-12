# Validation record — 2026-12-12 UTC

Environment: Linux x86_64. Bun 1.4.5; `tsci --version` 0.0.3341; TypeScript 5.9.3. All commands below actually ran. Source was built from the committed TSX imports; no Circuit JSON was hand fabricated.

| Command | Actual result |
|---|---|
| `tsci init -y --no-install` | Initialized the single `index.circuit.tsx` project; Bun subsequently installed pinned dependencies and generated bun.lock |
| `tsci search --jlcpcb CH552E/HX711 --json` | CH552E 7,771; candidate HX711 C43656 315; cache observations only |
| `tsci search --jlcpcb TYPE-C-31-M-12 --json` | Unrelated hits; rejected them; exact C165948 query identified the correct 202,337-stock candidate |
| `tsci import C967938/C43656/C165948/C7519/C8542/C160404 --jlcpcb --use-exact-footprint --download` | Six imports succeeded, with exact footprints and downloaded local CAD assets; CAD redistribution terms unresolved |
| `bun install --frozen-lockfile` | Passed, no dependency changes |
| `bun run typecheck` | Passed |
| `tsci check netlist index.circuit.tsx` | 0 errors, 0 warnings |
| `tsci check schematic-placement index.circuit.tsx` | No issues reported |
| `tsci check placement index.circuit.tsx` | 0 DRC errors, 0 DRC warnings; advisory: C8 rotation may reduce routing crossings |
| `tsci build index.circuit.tsx --pcb-png --schematic-png --autorouter-timeout 60s` | Passed; routed PCB; 0 Circuit JSON errors; source warnings remain below |
| `bun test tests/circuit.test.ts` | 5 passed, 221 assertions: independent datasheet pin mappings, polarity, USB orientations/CC, holes/keepouts/vias, actual routing/error records |
| `tsci snapshot --update index.circuit.tsx` then `tsci snapshot --test index.circuit.tsx` | Real PCB/schematic SVGs generated; both comparisons match |
| `tsci check shorts dist/index/circuit.json` | No shorts detected (default Gerber-derived copper mode) |
| `tsci check pcb-style dist/index/circuit.json` | No style issues detected; generated overview inspected |
| `tsci check routing index.circuit.tsx` | Unsupported in this installed version; CLI exits 1. Used Circuit JSON errors, routed trace assertions, shorts and style checks instead |
| `tsci dev index.circuit.tsx --port 3020` | Started local preview and watches changes; no public deployment |
| `tsci export dist/index/circuit.json -f schematic-svg/pcb-svg/readable-netlist/gerbers/step -o ABSOLUTE_PATH` | All formats exported. Relative output paths resolve beside input JSON and initially failed; absolute paths fixed them |
| `python3 scripts/check-fabrication.py` | 26 BOM/CPL references, supplier codes, actual center coordinates/layers/rotations agree; four mounting NPTH coordinates verified; not DFM approval |

The schematic and PCB PNGs were opened for visual inspection. The schematic sheet dimensions are millimeters, unlike component schematic coordinates; correcting the initial 36x27 mm sheet to 360x270 mm removed clipped geometry and sheet-overflow warnings. A renderer panic during the initial clipped schematic build was eliminated by correcting the sheet. A separate headless Chromium capture stalled and was stopped; actual images were inspected using generated PNG/SVG outputs. Sensor silk was corrected to physical top-view order S- S+ E- E+ for the rotated connector.

Final warning counts are machine recorded in `output/diagnostic-counts.json`: 23 component availability warnings; 21 supplier footprint mismatches; 3 refdes convention; 2 unused-pin trace; 3 no-power-pin; 2 no-ground-pin; 1 sheet-style warning. These are **not silently suppressed**. The supplier footprint warnings include generic 0603 land patterns and U3's reference courtyard/pad comparison. Manufacturer pin identity checks pass, but numerical supplier footprint equivalence, bypass distances and real assembly rotations remain manufacturing gates. The CLI also emits a React `key` diagnostic; it does not prevent builds/snapshot comparison.

Gerber bundle contains F/B copper, silkscreen, mask and paste, outline, PTH and NPTH drills, BOM and pick-and-place CSV. STEP lacks vendor model geometry and cannot validate mechanical clearance. Supplier cache dates/unknown stock and unknown quote tiers are retained in research/bom.csv; no production quote or assembly eligibility is claimed.

No assembled board, actual sensor, USB enumeration, firmware upload/recovery, ADC timing/current, noise/accuracy or EMC measurements were performed. Physical acceptance in the brief requires a separate manufactured prototype and approval. No orders, reservations, release or merge were made.
