"""Fill the provided handbook PDF; leave every page-6 field untouched."""
import colorsys
import json
from pathlib import Path
import fitz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams['text.parse_math']=False

root=Path(__file__).resolve().parents[1]
out=root/'output/proposal';out.mkdir(parents=True,exist_ok=True)
source=root/'research/proposal/product-proposal-template.pdf'
quote=json.loads((root/'research/proposal/estimate-100.json').read_text())
board=round(quote['summary']['grandTotal']['total']/100,2)
components=[]
for line in quote['bom']:
 part=line['part'];needed=line['quantity']*100
 tier=max((t for t in part['priceTiers'] if t['fromQuantity']<=needed),key=lambda t:t['fromQuantity'])
 components.append({'references':line['designators'],'mpn':part['mfr'],'lcsc':part['lcsc'],
  'quantity_per_board':line['quantity'],'unit_price_usd':tier['unitPrice'],
  'price_tier_min_quantity':tier['fromQuantity'],
  'cost_per_board_usd':round(line['quantity']*tier['unitPrice'],4)})
components.sort(key=lambda c:c['cost_per_board_usd'],reverse=True)
assert len(components)==15 and sum(c['quantity_per_board'] for c in components)==26
parts_subtotal=round(sum(c['cost_per_board_usd'] for c in components),4)
parts_order=next(r['total'] for r in quote['summary']['rows'] if r['key']=='parts')
spares_order=round(parts_order-parts_subtotal*100,2)
rows={r['key']:r['total'] for r in quote['summary']['rows']}
by_code={c['lcsc']:c for c in components}
main_codes={'C967938','C43656','C165948','C160404','C7519'}
other=[c for c in components if c['lcsc'] not in main_codes]
groups=[
 {'label':'Shipping, duties\n& taxes','total':round(sum(rows[k] for k in ['shipping','import_taxes','disbursement_fee','sales_tax']),2),'references':[]},
 {'label':'PCB fab + assembly','total':round(sum(rows[k] for k in ['fabrication','additional_fees','assembly']),2),'references':[]},
 {'label':'MCU: CH552E (U1)','total':round(by_code['C967938']['cost_per_board_usd']*100,2),'references':['U1']},
 {'label':'ADC: HX711 (U2)','total':round(by_code['C43656']['cost_per_board_usd']*100,2),'references':['U2']},
 {'label':'Connectors: J1, J2\nUSB-C / JST-SH','total':round(sum(by_code[k]['cost_per_board_usd'] for k in ['C165948','C160404'])*100,2),'references':['J1','J2']},
 {'label':'Passives + Q1\nR1–R10, C1–C10','total':round(sum(c['cost_per_board_usd'] for c in other)*100,2),'references':[r for c in other for r in c['references']]},
 {'label':'USB ESD: USBLC6\n(U3)','total':round(by_code['C7519']['cost_per_board_usd']*100,2),'references':['U3']},
 {'label':'Estimated spares','total':spares_order,'references':[]},
]
groups.sort(key=lambda g:g['total'],reverse=True)
grand=quote['summary']['grandTotal']['total']
assert round(sum(g['total'] for g in groups),2)==grand
assert {r for g in groups for r in g['references']}=={r for c in components for r in c['references']}
merchandise=round(sum(rows[k] for k in ['fabrication','additional_fees','assembly','parts']),2)
order_lines=[
 ('Parts (BOM, including estimated spares)',rows['parts'],False),
 ('PCB fabrication',rows['fabrication'],False),
 ('Small-board deburring fee',rows['additional_fees'],False),
 ('SMT assembly (setup, stencil, loading, placement)',rows['assembly'],False),
 ('Merchandise subtotal',merchandise,True),
 ('Shipping (DHL Express, 1 kg assumed)',rows['shipping'],False),
 ('Import duties (35% of merchandise)',rows['import_taxes'],False),
 ('Duty / tax disbursement fee',rows['disbursement_fee'],False),
 ('Sales tax (8.625% of merchandise)',rows['sales_tax'],False),
 ('Grand total',grand,True),
]
record={'currency':'USD','quantity':100,'board_estimate':quote['summary']['grandTotal'],
 'component_lines':components,'component_subtotal_per_board_usd':parts_subtotal,
 'estimator_spares_per_100_boards_usd':spares_order,'estimated_parts_total_per_100_boards_usd':parts_order,
 'board_cost_groups':groups,'order_cost_lines':[{'label':name,'order_usd':value,'per_board_usd':round(value/100,4)} for name,value,_ in order_lines],
 'packaged_unit_cogs':None,'twice_cogs_target':None,'proposed_retail':19.99,'proposed_price_half':9.995,
 'unpriced_additions':['JST-SH pigtail','Packaging','Programming and functional testing'],
 'basis':'Offline tsci Standard estimate; 1.0 kg shipment; default US DDP/tax assumptions, not a checkout quote. Pie shows the full landed board estimate in eight groups. All 26 fitted components are covered; exact supplier prices remain in component_lines. Accessories, packaging and programming/testing are TBD; no assumed labor charge or contingency is added.',
 'first_100_sales_and_decision':'left blank at user request'}
(out/'cost-estimate.json').write_text(json.dumps(record,indent=2)+'\n')
# Reference-style cost page: a compact grouped pie/legend and order-line table.
# All shades use the same blue hue; the full BOM stays in the supporting data.
colors=[colorsys.hls_to_rgb(210/360,.28+.50*i/(len(groups)-1),.62) for i in range(len(groups))]
fig=plt.figure(figsize=(8.5,11),facecolor='white')
fig.text(.07,.952,'tscircuit',fontsize=10,weight='bold',color='#193e65')
fig.text(.195,.952,'Handbook',fontsize=8,color='#46617a')
fig.text(.93,.952,'PRODUCT PROPOSAL  /  COST BREAKDOWN',fontsize=7,ha='right',color='#193e65')
fig.add_artist(plt.Line2D([.07,.93],[.935,.935],transform=fig.transFigure,color='#c5d3e1',lw=.7))
fig.text(.07,.902,'Cost breakdown, 100 units',fontsize=22,weight='bold',color='#1e3042')
fig.text(.07,.877,'Offline tsci estimate · 100 assembled boards · USD · assumed US delivery',fontsize=9.5,color='#46617a')
fig.text(.07,.84,f'Estimated landed board: ${board:.2f} each   (order total ${grand:.2f})',fontsize=11,weight='bold')
ax=fig.add_axes([.055,.435,.46,.36])
wedges,_,percent_text=ax.pie([g['total'] for g in groups],colors=colors,startangle=90,
 counterclock=False,autopct=lambda p:f'{p:.1f}%' if p>=6 else '',pctdistance=.72,
 wedgeprops={'linewidth':.6,'edgecolor':'white'},textprops={'fontsize':10.5,'weight':'bold'})
for text,color in zip(percent_text,colors):text.set_color('white' if sum(color)/3<.52 else '#152c43')
legend=fig.add_axes([.56,.465,.38,.295]);legend.axis('off')
legend.set_xlim(0,1);legend.set_ylim(0,1)
legend.text(.0,1.04,'Item',fontsize=9.5,weight='bold',color='#46617a')
legend.text(.81,1.04,'Per board',fontsize=9.5,weight='bold',ha='right',color='#46617a')
legend.text(1,1.04,'Share',fontsize=9.5,weight='bold',ha='right',color='#46617a')
legend.plot([0,1],[1,1],color='#b9cbdc',lw=.7)
for i,(g,color) in enumerate(zip(groups,colors)):
 y=.92-i*.105
 legend.add_patch(Rectangle((0,y-.013),.034,.026,color=color))
 legend.text(.055,y,g['label'],fontsize=9.5,va='center',linespacing=1.12)
 legend.text(.81,y,f"${g['total']/100:.4f}",fontsize=9.5,ha='right',va='center')
 legend.text(1,y,f"{g['total']/grand*100:.1f}%",fontsize=9.5,ha='right',va='center')
legend.plot([0,1],[.095,.095],color='#b9cbdc',lw=.7)
legend.text(.055,.035,'Total',fontsize=9.5,weight='bold')
legend.text(.81,.035,f'${grand/100:.4f}',fontsize=9.5,weight='bold',ha='right')
legend.text(1,.035,'100%',fontsize=9.5,weight='bold',ha='right')
fig.text(.07,.405,'Estimated order lines (100 boards)',fontsize=11,weight='bold',color='#1e3042')
table=fig.add_axes([.07,.15,.86,.235]);table.axis('off')
table.set_xlim(0,1);table.set_ylim(0,1)
table.text(0,1.0,'Line',fontsize=9.5,weight='bold',color='#46617a')
table.text(.81,1.0,'Order',fontsize=9.5,weight='bold',ha='right',color='#46617a')
table.text(1,1.0,'Per board',fontsize=9.5,weight='bold',ha='right',color='#46617a')
table.plot([0,1],[.95,.95],color='#b9cbdc',lw=.7)
for i,(name,value,bold) in enumerate(order_lines):
 y=.875-i*.088
 weight='bold' if bold else 'normal'
 table.text(0,y,name,fontsize=9.4,weight=weight,va='center')
 table.text(.81,y,f'${value:,.2f}',fontsize=9.4,weight=weight,ha='right',va='center')
 table.text(1,y,f'${value/100:.4f}',fontsize=9.4,weight=weight,ha='right',va='center')
 if bold:table.plot([0,1],[y-.04,y-.04],color='#b9cbdc',lw=.7)
fig.text(.07,.122,'All 26 fitted components are accounted for; the supporting data retains the full supplier BOM.',fontsize=8.5,color='#46617a')
fig.text(.07,.105,'US DDP assumptions: 35% duty, 8.625% sales tax and a 1 kg shipment. Not a checkout quote.',fontsize=8.5,color='#46617a')
fig.text(.07,.088,'Pigtail, packaging and programming/testing: TBD. No assumed labor charge has been added.',fontsize=8.5,color='#46617a')
fig.text(.07,.071,'Per-board values use four decimals so the grouped costs reconcile to the order total.',fontsize=8.5,color='#46617a')
fig.add_artist(plt.Line2D([.07,.93],[.052,.052],transform=fig.transFigure,color='#c5d3e1',lw=.7))
fig.text(.07,.032,'Concept  /  Renders  /  Alternatives  /  Pricing  /  Decision',fontsize=7,color='#46617a')
fig.text(.93,.032,'5 OF 9',fontsize=7,ha='right',color='#46617a')
fig.savefig(out/'cost-breakdown.png',dpi=220)
fig.savefig(out/'cost-breakdown.pdf')
plt.close(fig)
D='12 Dec 2026'
fields={
 'product_name':'USB-C Load Cell Controller (V1)', 'proposer':'rushabhcodes (draft)', 'proposal_date':D,
 'product_description':'One assembled CH552E + HX711 USB-C board, four-wire JST-SH pigtail and ESD bag. USB CDC raw counts with Python tare/calibration. Load cell, USB cable and enclosure excluded. Development/automation module; not certified weighing equipment.',
 'buyer_and_workaround':'Robotics, 3D-printing and automation makers measuring one passive full bridge. Today: HX711 breakout + MCU, wiring and custom firmware, or a larger OpenScale. They need compact USB-C, machine-readable serial and host calibration.',
 'demand_evidence':'Direct project request in the development brief (12 Dec 2026): compact native-USB load-cell interface. Existing OpenScale and NAU7802 listings establish a product category, not validated sales volume. No interviews or marketplace unit data claimed.',
 'sales_channel':'Proposed: tsCircuit/GitHub, robotics maker groups and direct online store.', 'currency':'USD (planning)',
 'concept_caption':'Native USB-C plus a complete bridge ADC on one 24 x 30 mm board. Actual tsci-exported CAD render; included pigtail is illustrated separately. Prototype has not been assembled or electrically tested.',
 'concept_image':'output/3d/usb-c-load-cell-angle.png; accessory sketch below',
 'detail_caption':'Four 2.2 mm mounting holes on 19 x 25 mm centers; USB access recess; single-sided SMT. Sensor contact map: 1 E+, 2 E-, 3 S+, 4 S-. Bare bridge >=350 ohm; nominal excitation 4.30 V. No powered sensor inputs.',
 'detail_image':'output/3d/usb-c-load-cell-top.png (actual CAD view)',
 'cogs100_core':f'${board:.2f} (estimate)', 'cogs100_assembly':'TBD: sensor pigtail', 'cogs100_packaging':'TBD', 'cogs100_other':'TBD: programming / testing', 'cogs100_total':'$3.71 + TBD additions',
 'cost_sources':'tsci estimate: 100 boards / 100 assembled, Standard, 1.0 kg assumed shipment, default US DDP (35% duty; 8.625% sales tax). $371.37 total includes inbound freight/tax. This is an offline estimate, not checkout pricing. Pigtail, packaging and programming/testing remain unquoted/TBD. No assumed labor charge or contingency is included in COGS.',
 'target_price':'TBD: 2 x final COGS', 'proposed_price':'$19.99 (hypothesis)', 'cogs_budget':'$9.995 (~$10.00)',
 'alt1_name':'SparkFun OpenScale (SEN-13261), board only', 'alt1_price':'$29.71 USD listed', 'alt1_source':'https://www.sparkfun.com/sparkfun-openscale.html', 'alt1_date':D,
 'alt1_image':'SparkFun listing photo (SEN-13261); source URL above, accessed '+D,
 'alt1_tradeoff':'Established integrated weighing interface with screw terminals. Ours proposes USB-C, smaller PCB and a bounded JSON/Python interface at $19.99. No accuracy advantage is claimed before bench testing.',
 'alt2_name':'DIY: SparkFun HX711 + Pro Micro RP2040 + wire', 'alt2_price':'$16.70 = $16.20 + $0.50 wire',
 'alt2_source':'https://www.sparkfun.com/sparkfun-load-cell-amplifier-hx711.html\nhttps://www.sparkfun.com/sparkfun-pro-micro-rp2040.html', 'alt2_date':D,
 'alt2_image':'SparkFun listing photos: SEN-13879 $4.95 + DEV-18288 $11.25; wire allowance $0.50.',
 'alt2_tradeoff':'Two boards and soldered wiring; buyer develops firmware/protocol. Lower hardware price, but larger assembly and more integration. USB cable and load cell excluded on the same basis as our board.',
 'alt3_name':'DIY: Adafruit NAU7802 + QT Py RP2040 + QT cable', 'alt3_price':'$16.85 = $5.95 + $9.95 + $0.95',
 'alt3_source':'https://www.adafruit.com/product/4538\nhttps://www.adafruit.com/product/4900 ; cable /product/4210', 'alt3_date':D,
 'alt3_image':'Configuration sketch. Adafruit product 4538, 4900 and 4210 listing prices; 4210 cable listed out of stock.',
 'alt3_tradeoff':'NAU7802 has configurable excitation and I2C support; needs two boards, cable and application firmware. The priced cable is currently out of stock. Ours proposes one compact USB-C board with a ready serial protocol.'
}
pdf=fitz.open(source)
for i,page in enumerate(pdf):
 if i in (4,5): continue  # Custom cost page below; entire decision page untouched.
 for widget in page.widgets():
  if widget.field_name in fields:
   text=fields[widget.field_name]
   widget.field_value=text
   widget.text_font='Helv'
   widget.text_color=(.07,.12,.16)
   widget.text_fontsize=8.2 if widget.rect.height>30 else 8.8
   if widget.field_name.endswith('_source') or widget.field_name=='cost_breakdown_source':widget.text_fontsize=7.2
   if '\n' in text or len(text)>100:widget.field_flags|=fitz.PDF_TX_FIELD_IS_MULTILINE
   widget.update()
# Product images are the actual board GLB rendered by Blender, no image generation.
pdf[1].insert_image(fitz.Rect(52,149,560,528),filename=str(root/'output/3d/usb-c-load-cell-angle.png'),keep_proportion=True)
# Include a labelled accessory sketch because the planned unit includes a pigtail.
p=pdf[1];p.insert_text((68,557),'Included accessory (schematic sketch): 4-wire JST-SH pigtail',fontsize=9,color=(.15,.2,.25))
p.draw_rect(fitz.Rect(77,569,103,587),color=(.3,.3,.3),fill=(.88,.88,.88))
for j,col in enumerate([(0.7,.12,.12),(.1,.1,.1),(.16,.5,.24),(.25,.4,.7)]):p.draw_line(fitz.Point(103,572+j*4),fitz.Point(233+j*8,572+j*4),color=col,width=1.8)
p.insert_text((279,581),'Load cell / USB cable / enclosure excluded',fontsize=8,color=(.2,.2,.2))
pdf[2].insert_image(fitz.Rect(52,150,560,594),filename=str(root/'output/3d/usb-c-load-cell-top.png'),keep_proportion=True)
# Use the reference-style cost page; the decision page remains untouched.
cost_page=fitz.open(out/'cost-breakdown.pdf')
pdf.delete_page(4);pdf.insert_pdf(cost_page,start_at=4)
image_dir=root/'research/proposal/images'
pdf[6].insert_image(fitz.Rect(52,302,560,585),filename=str(image_dir/'openscale.jpg'),keep_proportion=True)
pdf[7].insert_image(fitz.Rect(50,310,300,565),filename=str(image_dir/'sparkfun-hx711.jpg'),keep_proportion=True)
pdf[7].insert_image(fitz.Rect(312,310,562,565),filename=str(image_dir/'pro-micro.jpg'),keep_proportion=True)
pdf[7].insert_text((73,581),'HX711 $4.95        +        Pro Micro RP2040 $11.25        +        wire $0.50 allowance',fontsize=8)
# A factual connection sketch is explicitly permitted by the template.
p=pdf[8];p.insert_text((72,321),'DIY configuration sketch (not a product photograph)',fontsize=10,color=(.1,.15,.2))
for rect,title,sub in [(fitz.Rect(62,365,218,447),'QT Py RP2040','$9.95, USB-C MCU'),(fitz.Rect(355,365,550,447),'NAU7802','$5.95, bridge ADC')]:
 p.draw_rect(rect,color=(.18,.3,.4),fill=(.91,.95,.97),width=1)
 p.insert_text((rect.x0+14,rect.y0+32),title,fontsize=12,color=(.08,.2,.3));p.insert_text((rect.x0+14,rect.y0+57),sub,fontsize=9)
p.draw_line(fitz.Point(218,406),fitz.Point(355,406),color=(.2,.4,.5),width=2)
p.insert_text((236,388),'4-wire QT cable',fontsize=9);p.insert_text((241,426),'$0.95 listed',fontsize=9)
p.insert_textbox(fitz.Rect(66,478,550,568),'The ADC and MCU are connected by I2C over the STEMMA QT cable. A passive load cell connects to the ADC terminal block (load cell excluded). Cable SKU 4210 is listed out of stock; price is a comparison reference, not an immediately available kit.',fontsize=10,color=(.2,.2,.2))
# Keep all original form controls; page 6 can be filled later by the owner.
target=out/'USB-C-Load-Cell-Product-Proposal.pdf'
pdf.save(target,garbage=4,deflate=True)
check=fitz.open(target);blank=[w.field_name for w in check[5].widgets() if w.field_value not in ('','Off',None)]
assert not blank,blank
# Page 6 is left pixel-for-pixel unchanged, including its empty controls.
original=fitz.open(source)
a=original[5].get_pixmap().samples;b=check[5].get_pixmap().samples
assert a==b,'Excluded page changed'
check[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(out/'proposal-page-1.png')
check[3].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(out/'proposal-cost-page.png')
for i,page in enumerate(check):page.get_pixmap(matrix=fitz.Matrix(.65,.65)).save(out/f'page-{i+1:02d}-review.png')
print(target)
print('Board estimate',board,'component subtotal',parts_subtotal,'packaged COGS TBD; decision page unchanged')
