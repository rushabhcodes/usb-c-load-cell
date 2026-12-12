# Retained native tsci routes

`pcb-trace-paths.json` is the real `tsci` autorouter path export, loaded by
`<autoroutingphase pcbTracePaths={...} />`. Retaining it makes the reviewed
manufacturing geometry reproducible. The DOUT path from U1.P1_4 was hand-finished
with two 45-degree segments and a short horizontal segment; connectivity,
clearance, shorts and style are checked again by tsci and KiCad. This is routing
input, not fabricated Circuit JSON or a drawn preview.

After moving components, delete/recompute the retained paths with `tsci build`
and re-run the full fabrication workflow. Never edit the generated Circuit JSON.
