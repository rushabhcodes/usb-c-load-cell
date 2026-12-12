# Prototype fabrication and proposal artifacts

Generated with `tsci` from editable TSX and retained native routes. SVG/3D snapshots are in `../__snapshots__`. `usb-c-load-cell-gerbers.zip` contains eight copper/silk/mask/paste Gerbers, board outline, plated and nonplated drills with maps, BOM, pick-and-place CSV, assembly PDF, fabrication notes and zero-violation independent DRC. Gerbers use the refilled KiCad conversion. CSVs also appear separately here. `fabrication-review.json` records exact geometry preservation and the source/BOM/CPL check against all 26 populated components; seven test pads and JP1 are not assembled.

`3d/` contains genuine renders of the tsci GLB with all 26 supplier package models. Orange hatching in the CAD renderer denotes keepouts, not physical copper or silkscreen. Raw supplier OBJ/STEP downloads are not committed; source references the standard remote tsci model URLs. The native CLI 3D snapshot is also committed. STEP export limitations, if any, are recorded in the validation log; use the model-backed renders and numbered footprints together for mechanical review.

`proposal/USB-C-Load-Cell-Product-Proposal.pdf` is the requested form. First 100 Sales & Decision remains blank. Its USD cost chart includes the estimator's US shipping/tax assumptions and clearly marked accessory/test allowances. Evidence and batch estimates are in `../research/proposal`.

Fabrication checks pass for an unmanufactured prototype. Supplier checkout allocation and placement preview must still be confirmed before assembly; USB/ADC/ESD performance requires physical acceptance. No order or production release has been made. Source metadata warnings are recorded in `diagnostic-counts.json` and dispositioned in `../research/validation.md`.
