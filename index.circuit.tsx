import { A_0603WAF5101T5E } from "./imports/A_0603WAF5101T5E"
import { A_0603WAF2002T5E } from "./imports/A_0603WAF2002T5E"
import { A_0603WAF8201T5E } from "./imports/A_0603WAF8201T5E"
import { A_0603WAF4701T5E } from "./imports/A_0603WAF4701T5E"
import { A_0603WAF1002T5E } from "./imports/A_0603WAF1002T5E"
import { A_0603WAF1000T5E } from "./imports/A_0603WAF1000T5E"
import { CL10A105KB8NNNC } from "./imports/CL10A105KB8NNNC"
import { CC0603KRX7R9BB104 } from "./imports/CC0603KRX7R9BB104"
import { CL10A106KP8NNNC } from "./imports/CL10A106KP8NNNC"
import { Fragment } from "react"
import type { AutoroutingPhaseProps } from "@tscircuit/props"
import routedPaths from "./routing/pcb-trace-paths.json"
import { CH552E } from "./imports/CH552E/CH552E"
import { HX711 } from "./imports/HX711/HX711"
import { TYPE_C_31_M_12 } from "./imports/TYPE_C_31_M_12/TYPE_C_31_M_12"
import { USBLC6_2SC6 } from "./imports/USBLC6_2SC6/USBLC6_2SC6"
import { SS8550_Y2_RANGE_200_350_ as PNP } from "./imports/SS8550_Y2_RANGE_200_350_/SS8550_Y2_RANGE_200_350_"
import { SM04B_SRSS_TB_LF__SN_ as SensorConnector } from "./imports/SM04B_SRSS_TB_LF__SN_/SM04B_SRSS_TB_LF__SN_"

// Physical pin numbers checked against the datasheets in research/references.md.
export const pinNets: Record<string, string[]> = {
  VBUS: ["J1.15", "J1.16", "U1.9", "U2.1", "U2.16", "U3.5", "Q1.2", "C1.1", "C2.1", "C4.1", "C5.1", "C6.1", "TP1.1", "JP1.2"],
  GND: ["J1.1", "J1.2", "J1.3", "J1.4", "J1.13", "J1.14", "R1.2", "R2.2", "U1.8", "U2.5", "U2.9", "U2.10", "U2.14", "U3.2", "C1.2", "C2.2", "C3.2", "C4.2", "C5.2", "C6.2", "C7.2", "C8.2", "C9.2", "R4.2", "R5.2", "R6.2", "R10.2", "J2.2", "J2.5", "J2.6", "TP2.1"],
  CC1: ["J1.6", "R1.1"], CC2: ["J1.12", "R2.1"],
  USB_DP: ["J1.8", "J1.10", "U3.1", "U3.6", "U1.6", "R7.2"],
  USB_DM: ["J1.7", "J1.9", "U3.3", "U3.4", "U1.7"],
  V33: ["U1.10", "C3.1"], DOUT: ["U1.1", "U2.12", "TP3.1"],
  PD_SCK: ["U1.2", "U2.11", "R5.1", "TP4.1"], RESET: ["U1.5", "R6.1", "TP5.1"],
  REG_BASE: ["U2.2", "Q1.1"],
  AVDD: ["U2.3", "Q1.3", "R3.1", "C7.1", "C8.1", "J2.1", "TP6.1"],
  VFB: ["U2.4", "R3.2", "R4.1"], VBG: ["U2.6", "C9.1"],
  SIGNAL_P: ["J2.3", "R8.1"], SIGNAL_N: ["J2.4", "R9.1"],
  INA_P: ["U2.8", "R8.2", "C10.1"], INA_N: ["U2.7", "R9.2", "C10.2"],
  RATE: ["U2.15", "R10.1", "JP1.1"], BOOT: ["TP7.1", "R7.1"],
}

const suppliedParts = {
  C23186: A_0603WAF5101T5E,
  C4184: A_0603WAF2002T5E,
  C25981: A_0603WAF8201T5E,
  C23162: A_0603WAF4701T5E,
  C25804: A_0603WAF1002T5E,
  C22775: A_0603WAF1000T5E,
  C15849: CL10A105KB8NNNC,
  C14663: CC0603KRX7R9BB104,
  C19702: CL10A106KP8NNNC,
} as const

// name, value, supplier code, PCB x/y/rotation, schematic x/y, section
const resistors = [
  ["R1", "5.1k", "C23186", -7.3, -6.7, 90, -12, 1, "USB"],
  ["R2", "5.1k", "C23186", 6.8, -6.5, 90, -10, 1, "USB"],
  ["R3", "20k", "C4184", -2, -1.8, 0, 0, 6, "Analog"],
  ["R4", "8.2k", "C25981", -0.9, -3.6, 0, 0, 3, "Analog"],
  ["R5", "4.7k", "C23162", -5.5, -1.2, 180, -1, -3, "MCU"],
  ["R6", "10k", "C25804", -0.9, -5.3, 180, -4, -6, "MCU"],
  ["R7", "10k", "C25804", 3.8, -5.4, 0, -1, -6, "MCU"],
  ["R8", "100", "C22775", 8.5, 0, 180, 10, 7, "Analog"],
  ["R9", "100", "C22775", 8.5, 1.6, 180, 10, 4, "Analog"],
  ["R10", "10k", "C25804", -9.5, -0.5, 90, 6, -1, "Analog"],
] as const
const capacitors = [
  ["C1", "1uF", "C15849", -9.5, -7, 90, -13, -4, "USB"],
  ["C2", "100nF", "C14663", 8.4, -3, 0, -11.3, -4, "MCU"],
  ["C3", "100nF", "C14663", 8.4, -1.4, 0, -8, -6, "MCU"],
  ["C4", "100nF", "C14663", -8.3, -3.8, 90, -9.6, -4, "USB"],
  ["C5", "100nF", "C14663", -9.5, 2.5, 90, -7.9, -4, "Analog"],
  ["C6", "100nF", "C14663", -7.8, 9.1, 0, -6.2, -4, "Analog"],
  ["C7", "10uF", "C19702", -6.7, 2.0, 90, 5, 7, "Analog"],
  ["C8", "100nF", "C14663", -2, -0.3, 0, 6.7, 7, "Analog"],
  ["C9", "100nF", "C14663", 2, -0.2, 0, 3, 3, "Analog"],
  ["C10", "100nF", "C14663", 6.2, 0.8, 90, 13, 5.5, "Analog"],
] as const

export default () => (
  <board width="24mm" height="30mm" thickness="1.6mm" layers={2}
    outline={[{x:-12,y:-15},{x:-5.35,y:-15},{x:-5.35,y:-13.4},{x:5.35,y:-13.4},{x:5.35,y:-15},{x:12,y:-15},{x:12,y:15},{x:-12,y:15}]}
    title="USB-C Load Cell Controller V1 prototype" pcbStyle={{silkscreenTextPosition: "none"}}
    minTraceWidth="0.2mm" defaultTraceWidth="0.2mm"
    minTraceToPadEdgeClearance="0.17mm" minPadEdgeToPadEdgeClearance="0.17mm"
    minTraceToHoleEdgeClearance="0.3mm" minViaHoleEdgeToViaHoleEdgeClearance="0.25mm" minPlatedHoleDrillEdgeToDrillEdgeClearance="0.25mm"
    defaultViaTenting="both_sides" minBoardEdgeClearance="0.3mm" minViaHoleDiameter="0.3mm" minViaPadDiameter="0.6mm">
    <net name="VBUS" isPowerNet nominalTraceWidth="0.4mm" />
    <net name="AVDD" isPowerNet nominalTraceWidth="0.4mm" />
    <net name="GND" isGroundNet nominalTraceWidth="0.4mm" />
    <net name="V33" isPowerNet />
    {/* Native tsci routes, retained for reproducible fabrication; DOUT has a hand-finished 45-degree bend. */}
    <autoroutingphase pcbTracePaths={routedPaths as AutoroutingPhaseProps["pcbTracePaths"]} />
    <schematicsheet name="Main" displayName="V1 USB-C bridge interface" sheetWidth={360} sheetHeight={270}>
      <schematicsection name="USB" displayName="USB-C / ESD" />
      <schematicsection name="MCU" displayName="CH552E / 5 V digital" />
      <schematicsection name="Analog" displayName="HX711 / channel A / gain 128" />
      <TYPE_C_31_M_12 allowOffBoard name="J1" pcbX={0} pcbY={-9.35} schX={-11} schY={7} schSectionName="USB" />
      <USBLC6_2SC6 name="U3" pcbX={-4.5} pcbY={-4.4} pcbRotation={90} schX={-6} schY={3} schSectionName="USB" />
      <CH552E name="U1" pcbX={3.8} pcbY={-2.9} pcbRotation={270} schX={-6} schY={-2} schSectionName="MCU"
        schPinArrangement={{leftSide: [9, 10, 8, 6, 7], rightSide: [1, 2, 3, 4, 5]}} />
      <HX711 name="U2" pcbX={0} pcbY={4.5} schX={6} schY={3} schSectionName="Analog"
        schPinArrangement={{leftSide: [1, 2, 3, 4, 5, 6, 7, 8], rightSide: [16, 15, 14, 13, 12, 11, 10, 9]}} />
      <PNP name="Q1" pcbX={-7.8} pcbY={6.2} pcbRotation={90} schX={-2} schY={6} schRotation={180} schSectionName="Analog" />
      <SensorConnector name="J2" pcbX={0} pcbY={11.9} pcbRotation={180} schX={13} schY={1} schSectionName="Analog" />
      {resistors.map(([name, , part, pcbX, pcbY, pcbRotation, schX, schY, section]) => {
        const Part = suppliedParts[part]
        return <Part key={name} name={name} pcbX={pcbX} pcbY={pcbY} pcbRotation={pcbRotation}
          schX={schX} schY={schY} schRotation={270} schSectionName={section} />
      })}
      {capacitors.map(([name, , part, pcbX, pcbY, pcbRotation, schX, schY, section]) => {
        const Part = suppliedParts[part]
        return <Part key={name} name={name} pcbX={pcbX} pcbY={pcbY} pcbRotation={pcbRotation}
          schX={schX} schY={schY} schRotation={270} schSectionName={section} />
      })}
      {/* Populate JP1 instead of R10 for 80 SPS; never populate both. */}
      <resistor name="JP1" resistance="0" footprint="0603" doNotPlace pcbX={-7.1} pcbY={-9.4} pcbRotation={0} schX={8} schY={-1} schRotation={270} schSectionName="Analog" />
      {Object.entries(pinNets).flatMap(([net, pins]) => pins.map(pin =>
        <trace key={pin} from={pin.replace(".", ".pin")} to={`net.${net}`} schDisplayLabel={net} />))}
      {[["TP1", -11, -1.8, -13, -7], ["TP2", -10, -3.5, -11, -7], ["TP3", 10.5, -4, -9, -9], ["TP4", 9, -6, -6, -9], ["TP5", 1.5, -5.3, -3, -9], ["TP6", -10, 5, 10, -2], ["TP7", 6, -9.5, -1, -7.5]].map(([name, x, y, sx, sy]) =>
        <testpoint key={name} name={String(name)} pcbX={Number(x)} pcbY={Number(y)} footprintVariant="pad" padDiameter="0.9mm" doNotPlace schX={Number(sx)} schY={Number(sy)} />)}
      <schematictext text="Boot: bridge TP7 to TP1 during USB insertion; R7 limits D+ current." schX={-5} schY={-11} fontSize={0.22} />
      <schematictext text="Untested prototype. Passive full bridge >=350 ohm; excitation ~4.30 V." schX={6} schY={-6} fontSize={0.22} />
    </schematicsheet>
    {[-9.5, 9.5].flatMap(x => [-12.5, 12.5].map(y => <Fragment key={`${x},${y}`}><hole pcbX={x} pcbY={y} diameter="2.2mm" /><keepout shape="circle" pcbX={x} pcbY={y} radius="2.3mm" layers={["top", "bottom"]} /></Fragment>))}
    {/* Explicit copper keepouts also protect via annuli around J1's locator holes. */}
    {[-2.899918, 2.899918].map(x => <Fragment key={x}><keepout shape="circle" pcbX={x} pcbY={-8.4444328} radius="0.61mm" allowPlacements layers={["top", "bottom"]} /></Fragment>)}
    <copperpour connectsTo="net.GND" layer="bottom" clearance="0.17mm" boardEdgeMargin="0.3mm" cutoutMargin="0.32mm"
      outline={[{x:-11.7,y:-9.7},{x:-6.7,y:-14.7},{x:6.7,y:-14.7},{x:11.7,y:-9.7},{x:11.7,y:9.7},{x:6.7,y:14.7},{x:-6.7,y:14.7},{x:-11.7,y:9.7}]} />
    <silkscreentext text="LOADCELL" layer="bottom" pcbX={0} pcbY={-11.0} fontSize={1} />
    <silkscreentext text="V1" layer="bottom" pcbX={0} pcbY={-12.4} fontSize={1} />
    <silkscreentext text="1:E+ 2:E- 3:S+ 4:S-" layer="bottom" pcbX={0} pcbY={9.1} fontSize={1} />
    {[...resistors.map(p => [p[0],p[3],p[4]] as const), ...capacitors.map(p => [p[0],p[3],p[0] === "C6" ? 7.9 : p[4]] as const),
      ["U1",3.8,-2.9], ["U2",0,4.5], ["U3",-4.5,-4.4], ["Q1",-7.8,6.2], ["J1",0,-9.35], ["J2",0,11.9], ["JP1",-7.1,-9.4],
      ["TP1",-9.5,-2.5], ["TP2",-10,-5], ["TP3",10,-4.3], ["TP4",10,-6], ["TP5",1.5,-5.3], ["TP6",-10,5], ["TP7",6,-9.5]
    ].map(([name,x,y]) => <Fragment key={String(name)}><silkscreentext text={String(name)} pcbX={Number(x)} pcbY={Number(y)} fontSize={1} layer="bottom" /></Fragment>)}
  </board>
)
