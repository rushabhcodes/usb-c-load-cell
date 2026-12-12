import { test, expect } from "bun:test"
import { readFileSync } from "node:fs"

// Tests read the actual CLI output; the expected mappings come from datasheets,
// not the implementation's exported pinNets table.
const circuit = JSON.parse(readFileSync("dist/index/circuit.json", "utf8")) as Record<string, any>[]
const ofType = (type: string) => circuit.filter(x => x.type === type)
const components = ofType("source_component")
const ports = ofType("source_port")
const nets = ofType("source_net")
function netFor(name: string, pin: number): string[] {
  const component = components.find(c => c.name === name)!
  const port = ports.find(p => p.source_component_id === component.source_component_id && p.pin_number === pin)!
  expect(port).toBeDefined()
  const ids = ofType("source_trace").filter(t => t.connected_source_port_ids.includes(port.source_port_id)).flatMap(t => t.connected_source_net_ids)
  return [...new Set(ids)].map(id => nets.find(n => n.source_net_id === id)!.name)
}

test("CH552E physical USB and GPIO pins use compatible rails", () => {
  for (const [pin, net] of [[1,"DOUT"],[2,"PD_SCK"],[6,"USB_DP"],[7,"USB_DM"],[8,"GND"],[9,"VBUS"],[10,"V33"]] as const)
    expect(netFor("U1", pin)).toEqual([net])
  expect(netFor("U2", 16)).toEqual(["VBUS"])
})
test("HX711 regulator, reference and bridge polarity", () => {
  for (const [pin, net] of [[1,"VBUS"],[2,"REG_BASE"],[3,"AVDD"],[4,"VFB"],[5,"GND"],[6,"VBG"],[7,"INA_N"],[8,"INA_P"],[9,"GND"],[10,"GND"],[11,"PD_SCK"],[12,"DOUT"],[14,"GND"],[15,"RATE"]] as const)
    expect(netFor("U2",pin)).toEqual([net])
  expect(netFor("U2",13)).toEqual([])
  for (const [pin,net] of [[1,"REG_BASE"],[2,"VBUS"],[3,"AVDD"]] as const) expect(netFor("Q1",pin)).toEqual([net])
  for (const [pin,net] of [[1,"AVDD"],[2,"GND"],[3,"SIGNAL_P"],[4,"SIGNAL_N"]] as const) expect(netFor("J2",pin)).toEqual([net])
})
test("both USB orientations and separate CC pull downs", () => {
  for (const pin of [8,10]) expect(netFor("J1",pin)).toEqual(["USB_DP"])
  for (const pin of [7,9]) expect(netFor("J1",pin)).toEqual(["USB_DM"])
  expect(netFor("J1",6)).toEqual(["CC1"])
  expect(netFor("J1",12)).toEqual(["CC2"])
  for (const name of ["R1","R2"]) {
    expect(components.find(c => c.name===name)!.resistance).toBe(5100)
    expect(netFor(name,2)).toEqual(["GND"])
  }
})
test("mechanical constraints and fabrication minimums survive generation", () => {
  const board=ofType("pcb_board")[0]
  expect([board.width,board.height,board.thickness,board.num_layers]).toEqual([24,30,1.6,2])
  const holes=ofType("pcb_hole").filter(h=>h.hole_diameter===2.2)
  expect(holes.map(h=>[h.x,h.y]).sort()).toEqual([[-9.5,-12.5],[-9.5,12.5],[9.5,-12.5],[9.5,12.5]].sort())
  expect(ofType("pcb_keepout").filter(k=>k.radius===2.3 && k.layers.includes("top") && k.layers.includes("bottom"))).toHaveLength(4)
  for (const via of ofType("pcb_via")) {
    expect(via.hole_diameter).toBeGreaterThanOrEqual(.3)
    expect(via.outer_diameter).toBeGreaterThanOrEqual(.6)
  }
})
test("CLI generated routed copper without circuit errors", () => {
  expect(ofType("pcb_trace").length).toBeGreaterThan(50)
  expect(circuit.filter(x=>x.type.endsWith("_error"))).toEqual([])
})
