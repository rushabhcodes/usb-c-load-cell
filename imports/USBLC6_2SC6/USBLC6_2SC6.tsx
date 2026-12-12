import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["pin1"],
  pin2: ["pin2"],
  pin3: ["pin3"],
  pin4: ["pin4"],
  pin5: ["pin5"],
  pin6: ["pin6"]
} as const

// ST DS4260 Rev 7, Fig.19: 0.60 x 1.20 pads, 0.95 pitch, 2.30 row centers.
const pinAttributes = {
  pin1: {isPassive: true},
  pin2: {requiresGround: true, mustBeConnected: true},
  pin3: {isPassive: true},
  pin4: {isPassive: true},
  pin5: {isPassive: true, mustBeConnected: true, shouldHaveDecouplingCapacitor: true, recommendedDecouplingCapacitorCapacitance: "100nF"},
  pin6: {isPassive: true}
} satisfies NonNullable<ChipProps["pinAttributes"]>

export const USBLC6_2SC6 = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C7519"
  ]
}}
      manufacturerPartNumber="USBLC6-2SC6"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-0.95mm" pcbY="-1.15mm" width="0.60mm" height="1.20mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="0mm" pcbY="-1.15mm" width="0.60mm" height="1.20mm" shape="rect" />
<smtpad portHints={["pin3"]} pcbX="0.95mm" pcbY="-1.15mm" width="0.60mm" height="1.20mm" shape="rect" />
<smtpad portHints={["pin4"]} pcbX="0.95mm" pcbY="1.15mm" width="0.60mm" height="1.20mm" shape="rect" />
<smtpad portHints={["pin5"]} pcbX="0mm" pcbY="1.15mm" width="0.60mm" height="1.20mm" shape="rect" />
<smtpad portHints={["pin6"]} pcbX="-0.95mm" pcbY="1.15mm" width="0.60mm" height="1.20mm" shape="rect" />
<silkscreencircle pcbX="-1.668272mm" pcbY="-1.301496mm" radius="0.150114mm" />
<courtyardrect width="3.6mm" height="4.0mm" />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C7519.obj?uuid=229b69761e2c45dba6a83d8866dec72d",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C7519.step?uuid=229b69761e2c45dba6a83d8866dec72d",
        pcbRotationOffset: 90,
        modelOriginPosition: { x: -0.000012700000070253736, y: 0.000012700000070253736, z: -0.048939 },
      }}
      {...props}
    />
  )
}