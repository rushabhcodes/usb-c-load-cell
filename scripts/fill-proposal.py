"""Fill the provided handbook PDF; leave every page-6 field untouched."""
import decimal
import hashlib
import json
from pathlib import Path
import fitz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
out=root/'output/proposal';out.mkdir(parents=True,exist_ok=True)
source=root/'research/proposal/product-proposal-template.pdf'
quote=json.loads((root/'research/proposal/estimate-100.json').read_text())
board=round(quote['summary']['grandTotal']['total']/100,2)
costs={'Assembled board (landed estimate)':board,'JST-SH pigtail allowance':.45,'ESD bag / label / card':.30,'Programming / functional-test allowance':.75,'Board cost contingency (10%)':round(board*.10,2)}
total=round(sum(costs.values()),2)
record={'currency':'USD','quantity':100,'board_estimate':quote['summary']['grandTotal'],'cost_lines':costs,'packaged_unit_cogs':total,'twice_cogs_target':round(total*2,2),'proposed_retail':19.99,'proposed_price_half':9.995,'basis':'Offline tsci JLCPCB Standard estimate; 1.0 kg shipment assumption; default US DDP/tax model, not a checkout quote. Accessory, packaging and test lines are planning allowances. Development, prototypes, tooling, selling fees and outbound fulfillment excluded.','first_100_sales_and_decision':'left blank at user request'}
(out/'cost-estimate.json').write_text(json.dumps(record,indent=2)+'\n')
colors=['#244c63','#428c89','#94b8a3','#d5ad65','#abbdcf']
fig,ax=plt.subplots(figsize=(8.8,4.5),facecolor='white')
wedges,_,autotext=ax.pie(list(costs.values()),colors=colors,startangle=90,autopct='%1.1f%%',pctdistance=.74,wedgeprops={'linewidth':1.6,'edgecolor':'white'},textprops={'fontsize':10})
ax.legend(wedges,[f'{name}: ${value:.2f}' for name,value in costs.items()],loc='center left',bbox_to_anchor=(.9,.5),frameon=False,fontsize=10)
ax.set_title(f'Packaged unit cost at 100 units: ${total:.2f} USD',fontsize=14,pad=13)
fig.savefig(out/'cost-breakdown.png',dpi=220,bbox_inches='tight');plt.close(fig)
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
 'cogs100_core':f'${board:.2f}', 'cogs100_assembly':'$0.45 (pigtail allowance)', 'cogs100_packaging':'$0.30', 'cogs100_other':f"$0.75 test + ${costs['Board cost contingency (10%)']:.2f} reserve", 'cogs100_total':f'${total:.2f} USD / unit',
 'cost_sources':'tsci quote estimate: 100 PCBs / 100 assembled, Standard, 1.0 kg assumed shipment; default US DDP/tax model. Offline estimate, not checkout quote; 15 part SKUs priced. Pigtail, packaging and test are allowances. No double-counted inbound freight. See cost-estimate.json.',
 'target_price':f'${total*2:.2f}', 'proposed_price':'$19.99 (hypothesis)', 'cogs_budget':'$9.995 (~$10.00)',
 'cost_breakdown_lines':'\n'.join(f'{k}: ${v:.2f}' for k,v in costs.items())+f'\nTOTAL: ${total:.2f} USD per unit at 100 units.',
 'cost_breakdown_largest':'The landed assembled board is the largest line. Larger runs, consolidated freight and fewer setup fees may reduce it. Do not remove USB protection or mounting clearance to hit cost. Test time and pigtail allowance need supplier validation.',
 'cost_breakdown_source':'tsci offline estimate (price table 2026-11-12); output/proposal/cost-estimate.json and cost-breakdown.png',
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
 if i==5: continue  # Entire First 100 sales & decision page remains untouched.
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
pdf[4].insert_image(fitz.Rect(47,149,565,414),filename=str(out/'cost-breakdown.png'),keep_proportion=True)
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
print('COGS',total,'target',round(total*2,2),'page 6 unchanged; no sales/decision fields populated')
