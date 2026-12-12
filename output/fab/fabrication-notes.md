# USB-C Load Cell Controller V1 — prototype fabrication

24 x 30 mm envelope, 1.6 mm FR-4, 2 copper layers, nominal 1 oz copper,
green solder mask, white silkscreen, lead-free HASL. All 26 populated components
are on top. JP1 and TP1–TP7 are not assembled. Fit R10 for 10 SPS; do not fit JP1.

Use the Gerbers and drills together from this archive. Copper/edge clearance is
at least 0.30 mm; trace width 0.20 mm; copper spacing 0.17 mm. Vias are 0.30 mm
drill / 0.60 mm copper, tented both sides. Routed USB shell slots are plated;
the separate NPTH file contains four 2.2 mm mounting holes and two 0.6 mm USB
locator holes. Mounting centers are 19 x 25 mm; 4.6 mm diameter screw-head
keepouts contain no copper or component bodies. Do not plate the mounting holes.

The USB access recess is 10.70 mm wide and 1.60 mm deep. Internal milling radius
up to 0.50 mm is acceptable; do not square the recess by adding copper or plating.
Connector metal intentionally projects beyond the recess. Preserve the supplied
outline and confirm routing/tool capability during the fabricator's file review.

All manufacturing coordinates use the lower-left corner of the rectangular board
envelope as (0,0), in mm: source X+12, source Y+15. Gerbers, Excellon and the
pick-and-place file share this origin. Top rotations are counterclockwise; U1
is 270 degrees. Check pin 1 against the assembly drawing and each supplier's
placement preview before assembly; supplier centroid conventions can differ.
J1 is a reflow USB connector with plated mechanical slots, not hand-inserted
signal pins. Use the exact BOM supplier codes. No alternate components are approved.

The KiCad file is a checked fabrication conversion of native tsci output.
Its adapter translates tented-via syntax, sets manufacturing rules/origin,
uses embedded supplier footprints and refills/removes floating GND islands.
Pads, holes, outline, component positions, routed tracks and net names are
compared exactly before packaging. All four screw keepouts remain enforced
in source; an additional independent pad-to-screw check covers the KiCad NPTH
rule-area exception. Independent KiCad DRC must report zero violations and
zero unconnected items. No DRC exclusions are used.

This package is ready for prototype PCB fabrication review. The physical
prototype has not been assembled, programmed or measured. USB timing/current,
bridge noise, accuracy, ESD and calibration require bench acceptance. These are
not production qualification results. Live LCSC stock is not reserved JLCPCB
assembly stock. Obtain a checkout quote and confirm allocations and rotations
before any order. No manufacturing order, part reservation, merge or release
has been placed by this project.
