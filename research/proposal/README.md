# Product proposal evidence — 12 December 2026

The completed PDF is in `output/proposal`. Its First 100 Sales & Decision page
is unchanged, including every form control. No Slack post was made: submission
directions in the template are not authorization to send a message.

Template: https://github.com/tscircuit/handbook/blob/main/guides/product-proposal.pdf

## Cost basis

Currency: USD, as requested. `estimate-N.json` contains actual offline
`tsci quote estimate index.circuit.tsx --quantity N --assembled N --weight W --json`
output. Price table: 2026-11-12. All 15 SKUs are priced. These are estimates,
not live manufacturing checkout quotes or orders. Assembly totals include parts.
The destination model assumes US DDP, 35% import duty and 8.625% sales tax;
these are explicit estimator assumptions, not the user's confirmed address.

| Assembled quantity | Assembly mode | Shipment mass assumed | Landed total | Per board |
|---:|---|---:|---:|---:|
| 2 | Economic | 0.50 kg | $82.32 | $41.16 |
| 5 | Economic | 0.50 kg | $91.60 | $18.32 |
| 10 | Economic | 0.50 kg | $108.07 | $10.81 |
| 20 | Economic | 0.50 kg | $142.29 | $7.11 |
| 50 | Economic | 0.75 kg | $216.71 | $4.33 |
| 100 | Standard | 1.00 kg | $371.37 | $3.71 |
| 200 | Standard | 1.50 kg | $590.91 | $2.95 |

The bare FR-4 board is about 4.6 g from area/thickness/density. One kilogram for
100 assembled boards allows for components, trays and packaging; it is a planning
mass, not a measured shipment. The baseline automatic estimate assumed 9.564 kg;
`estimate-100-baseline.json` is retained only to show why that assumption changed.
The 100-unit landed estimate range is $330.85–$414.48.

Packaged COGS: $3.71 board + $0.45 JST-SH pigtail + $0.30 bag/label/card + $0.75
programming/test (two minutes at $22.50/hour) + $0.37 board contingency = $5.58.
Accessories, packaging and test are allowances requiring vendor/bench confirmation.
Inbound shipping and tax are already included once in the board price. Development,
prototype/tooling, selling fees and outbound fulfillment are excluded. This is a
unit-cost estimate, not a First 100 Sales analysis. The form's 2x target is $11.16;
the brief's retail hypothesis is $19.99, excluding sensor, USB cable and enclosure.

## Comparison sources

Public listing JSON-LD was read on 12 December 2026. Prices exclude freight/tax
and are comparison observations, not firm offers. Photos are attributed in the
form; raw listing photos are not redistributed as standalone repository assets.

- SparkFun OpenScale SEN-13261: $29.71,
  https://www.sparkfun.com/sparkfun-openscale.html
- SparkFun HX711 SEN-13879: $4.95,
  https://www.sparkfun.com/sparkfun-load-cell-amplifier-hx711.html
- SparkFun Pro Micro RP2040 DEV-18288: $11.25,
  https://www.sparkfun.com/sparkfun-pro-micro-rp2040.html
- Adafruit NAU7802: $5.95, https://www.adafruit.com/product/4538
- Adafruit QT Py RP2040: $9.95, https://www.adafruit.com/product/4900
- Adafruit QT cable: $0.95, https://www.adafruit.com/product/4210 (listed out of stock).

The third alternative uses a labelled connection sketch. It is not a product
photograph. No sales-volume or validated willingness-to-pay claim is made.
