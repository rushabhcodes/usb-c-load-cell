"""Fill the provided handbook PDF; leave every page-6 field untouched."""
import colorsys
import json
from pathlib import Path
import fitz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

root=Path(__file__).resolve().parents[1]
out=root/'output/proposal';out.mkdir(parents=True,exist_ok=True)
source=root/'research/proposal/product-proposal-template.pdf'
quote=json.loads((root/'research/proposal/estimate-100.json').read_text())
board=round(quote['summary']['grandTotal']['total']/100,2)
labels={
 'C967938':'U1 · CH552E MCU', 'C43656':'U2 · HX711 ADC',
 'C165948':'J1 · USB-C receptacle', 'C160404':'J2 · JST-SH connector',
 'C7519':'U3 · USB ESD protection', 'C8542':'Q1 · SS8550 transistor',
 'C23186':'R1, R2 · 5.1 kΩ', 'C4184':'R3 · 20 kΩ',
 'C25981':'R4 · 8.2 kΩ', 'C23162':'R5 · 4.7 kΩ',
 'C25804':'R6, R7, R10 · 10 kΩ', 'C22775':'R8, R9 · 100 Ω',
 'C15849':'C1 · 1 µF', 'C14663':'C2–C6, C8–C10 · 100 nF', 'C19702':'C7 · 10 µF',
}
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
record={'currency':'USD','quantity':100,'board_estimate':quote['summary']['grandTotal'],
 'component_lines':components,'component_subtotal_per_board_usd':parts_subtotal,
 'estimator_spares_per_100_boards_usd':spares_order,'estimated_parts_total_per_100_boards_usd':parts_order,
 'packaged_unit_cogs':None,'twice_cogs_target':None,'proposed_retail':19.99,'proposed_price_half':9.995,
 'unpriced_additions':['JST-SH pigtail','Packaging','Programming and functional testing'],
 'basis':'Offline tsci Standard estimate; 1.0 kg shipment; default US DDP/tax assumptions, not a checkout quote. Component pie uses exact 100-board quantity tiers. Estimated spares are shown separately. Accessories, packaging and programming/test costs are TBD; no assumed labor charge or contingency is included in COGS.',
 'first_100_sales_and_decision':'left blank at user request'}
(out/'cost-estimate.json').write_text(json.dumps(record,indent=2)+'\n')
# One fixed blue hue; the numbered table identifies even the smallest slices.
colors=[colorsys.hls_to_rgb(210/360,.28+.50*i/14,.62) for i in range(15)]
fig=plt.figure(figsize=(8.2,9.7),facecolor='white')
fig.text(.04,.973,f'Components: ${parts_subtotal:.4f} / board',fontsize=18,weight='bold',color='#193e65')
fig.text(.04,.945,'26 fitted components · 15 part types · 100-board quantity tiers · USD',fontsize=11)
ax=fig.add_axes([.025,.57,.49,.35])
wedges,_,percent_text=ax.pie([c['cost_per_board_usd'] for c in components],colors=colors,startangle=90,
 counterclock=False,autopct=lambda p:f'{p:.1f}%' if p>=4 else '',pctdistance=.72,
 wedgeprops={'linewidth':.25,'edgecolor':'white'},textprops={'fontsize':11,'weight':'bold'})
for text,color in zip(percent_text,colors):
 text.set_color('white' if sum(color)/3<.52 else '#152c43')
ax.set_xlim(-1.1,1.1);ax.set_ylim(-1.1,1.1)
fig.text(.55,.87,'Parts subtotal / 100 boards',fontsize=11,color='#46617a')
fig.text(.55,.831,f'${parts_subtotal*100:.2f}',fontsize=23,weight='bold',color='#193e65')
fig.text(.55,.785,f'+ ${spares_order:.2f} estimator spares',fontsize=11)
fig.text(.55,.748,f'= ${parts_order:.2f} estimated parts total',fontsize=11,weight='bold')
fig.text(.55,.69,'Pie excludes PCB fabrication, SMT\nassembly, freight and taxes.\nThose are included in the landed\nboard estimate of $3.71.',fontsize=11,linespacing=1.5,va='top')
table=fig.add_axes([.04,.145,.92,.405]);table.axis('off')
table.text(.00,1.04,'#',fontsize=11,weight='bold')
table.text(.075,1.04,'References / part [LCSC]',fontsize=11,weight='bold')
table.text(.70,1.04,'Qty',fontsize=11,weight='bold',ha='right')
table.text(.87,1.04,'USD/board',fontsize=11,weight='bold',ha='right')
table.text(1,1.04,'Share',fontsize=11,weight='bold',ha='right')
for i,(c,color) in enumerate(zip(components,colors)):
 y=.965-i/15
 if i%2==0:table.add_patch(Rectangle((-.01,y-.026),1.02,.063,color='#f0f5fa',zorder=-1))
 table.text(.00,y,str(i+1),fontsize=10.5,va='center')
 table.add_patch(Rectangle((.038,y-.014),.022,.028,color=color))
 table.text(.075,y,labels[c['lcsc']]+f" [{c['lcsc']}]",fontsize=10.5,va='center')
 table.text(.70,y,str(c['quantity_per_board']),fontsize=10.5,ha='right',va='center')
 table.text(.87,y,f"${c['cost_per_board_usd']:.4f}",fontsize=10.5,ha='right',va='center')
 table.text(1,y,f"{c['cost_per_board_usd']/parts_subtotal*100:.2f}%",fontsize=10.5,ha='right',va='center')
fig.text(.04,.105,f'BOM ${parts_subtotal*100:.2f} + estimated spares ${spares_order:.2f} = ${parts_order:.2f} / 100 boards.',fontsize=10)
fig.text(.04,.081,'Clockwise slices follow table order from 12 o’clock. JP1 / test pads are not assembled.',fontsize=9.5)
fig.text(.04,.057,'Pigtail, packaging and programming/testing: TBD. Packaged COGS is not finalized.',fontsize=9.5)
fig.text(.04,.033,'Source: tsci estimate, price table 2026-11-12. Planning prices, not a checkout quote.',fontsize=9.5)
fig.savefig(out/'cost-breakdown.png',dpi=240)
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
# A full-page component chart keeps all 15 rows legible, following the reference's
# pie-plus-table structure. Its content and numbers are independently generated.
cost_page=fitz.open();p=cost_page.new_page(width=612,height=792)
p.insert_text((44,35),'tscircuit  Handbook',fontsize=9,color=(.10,.22,.36))
p.draw_line(fitz.Point(44,47),fitz.Point(568,47),color=(.78,.84,.90),width=.6)
p.insert_text((44,78),'Board component cost breakdown',fontsize=22,color=(.10,.20,.32))
p.insert_text((44,99),'USB-C Load Cell Controller · 100-board estimate · USD',fontsize=10,color=(.22,.32,.42))
chart_pdf=fitz.open(out/'cost-breakdown.pdf')
p.show_pdf_page(fitz.Rect(44,111,568,744),chart_pdf,0,keep_proportion=True)
p.insert_text((44,774),'Concept  /  Renders  /  Pricing  /  Decision  /  Alternatives',fontsize=7,color=(.25,.35,.45))
p.insert_text((532,774),'5 OF 9',fontsize=7,color=(.25,.35,.45))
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
