
from playwright.sync_api import sync_playwright
import subprocess,os,time,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'data/REPORTS_V47/browser';out.mkdir(parents=True,exist_ok=True)
srv=subprocess.Popen(['node','scripts/local-server-v19.mjs'],cwd=root,env=dict(os.environ,PORT='4444'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(.6)
report={'screens':[],'errors':[]}
try:
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None,headless=True)
  page=br.new_page(viewport={'width':1440,'height':900})
  page.on('pageerror',lambda e:report['errors'].append(str(e)))
  page.on('response',lambda r:report['errors'].append(f'{r.status}: {r.url}') if r.status>=400 and r.url.startswith('http://127.0.0.1:4444') else None)
  page.goto('http://127.0.0.1:4444',wait_until='domcontentloaded',timeout=8000)
  page.wait_for_selector('#app .topbar',timeout=7000)
  def shot(name):
   page.screenshot(path=str(out/(name+'.png')))
   report['screens'].append(name)
  def click(selector):
   page.locator(selector).first.click(timeout=3000)
  shot('01-home')
  click('[data-action="page"][data-page="setup"]')
  click('[data-action="new-run"]')
  page.wait_for_selector('.draft-offers',timeout=5000)
  shot('02-draft')
  for i in range(7):
   click('[data-action="draft-choose"]')
   page.wait_for_timeout(2400)
  page.wait_for_selector('.map47-track',timeout=5000)
  shot('03-map')
  click('.map47-node.reachable')
  page.wait_for_selector('[data-action="fight"]',timeout=5000)
  click('[data-action="fight"]')
  page.wait_for_timeout(1800)
  shot('04-combat')
  click('[data-action="page"][data-page="packs"]')
  page.wait_for_selector('.pack-grid')
  if page.locator('[data-action="open-packs"]:not([disabled])').count()==0:click('[data-action="grant-packs"]')
  shot('05-packs')
  click('[data-action="open-packs"][data-count="1"]')
  if page.locator('.pack47-stage').count():shot('06-opening')
  page.wait_for_selector('.pack-results',timeout=6000)
  click('[data-action="reveal-all"]')
  page.wait_for_timeout(650)
  shot('07-reveal')
  br.close()
except Exception as e:report['errors'].append(str(e))
finally:
 srv.terminate()
 (out/'report.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(report,indent=2))
