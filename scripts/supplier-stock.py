"""Read public manufacturer/SKU inventory evidence; never reserve or order."""
import concurrent.futures
import datetime
import json
import re
import subprocess
from pathlib import Path

root=Path(__file__).resolve().parents[1]
codes=['C967938','C43656','C165948','C7519','C8542','C160404','C23186','C4184','C25981','C23162','C25804','C22775','C15849','C14663','C19702']
def fetch(code):
 url=f'https://www.lcsc.com/product-detail/{code}.html'
 result=subprocess.run(['curl','-Ls','--fail','--max-time','30',url],capture_output=True,text=True)
 if result.returncode:return {'code':code,'url':url,'error':result.stderr.strip()}
 for value in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>',result.stdout,re.S):
  try:j=json.loads(value)
  except ValueError:continue
  if isinstance(j,dict) and j.get('@type')=='Product' and j.get('sku')==code:
   offer=j.get('offers',{});offer=offer[0] if isinstance(offer,list) else offer
   return {'code':code,'url':url,'mpn':j.get('mpn'),'brand':j.get('brand'),'availability':offer.get('availability'),'stock':offer.get('inventoryLevel'),'offer':offer}
 return {'code':code,'url':url,'error':'matching Product JSON-LD not found'}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 records=list(pool.map(fetch,codes))
output={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'note':'Live LCSC listing quantities. LCSC inventory is not a JLCPCB assembly allocation. No order or reservation.','parts':records}
(root/'research/supplier/live-stock.json').write_text(json.dumps(output,indent=2)+'\n')
for p in records:print(p['code'],p.get('mpn'),p.get('stock'),p.get('error',''))
