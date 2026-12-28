from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
d=Path("/tmp/pfocus/player");d.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
 b=p.chromium.launch(args=['--disable-gpu','--renderer-process-limit=1'])
 q=b.new_page(viewport={'width':1440,'height':910},offline=True)
 q.set_default_timeout(76000)
 errs=[];q.on('pageerror',lambda e:errs.append(str(e)))
 q.goto(Path(sys.argv[1]).absolute().as_uri())
 q.wait_for_function('v.readyState>=1 && v.duration===28.8 && buttons.length===48')
 q.locator('#edit button').last.click()
 q.wait_for_function('v.readyState>=1 && v.duration===71.2 && buttons.length===154')
 print('full:',q.evaluate('[v.duration,buttons.length]'))
 q.fill('#query','小白楼')
 q.wait_for_function('buttons.filter(x=>!x.hidden).length===1')
 assert q.locator('.row:visible').first.get_attribute('data-key')=='tj1'
 q.fill('#query','')
 for name,t in [('tj1',32.6),('cr400af',62.55)]:
  q.locator('.row[data-key='+name+']').click()
  q.wait_for_function('t=>!v.seeking&&v.paused&&Math.abs(v.currentTime-t)<.001',arg=t)
  print(q.evaluate('[$("stationRef").textContent,$("siteNote").textContent]'))
  print(q.evaluate('[v.currentTime,seq[idx],$("title").textContent]'))
  q.screenshot(path=str(d/('guide-'+name+'.jpg')),quality=85)
 q.locator('#edit button').first.click()
 q.wait_for_function('v.readyState>=1 && v.duration===28.8 && seq[idx]==="cr400af"')
 print('mapped',q.evaluate('[seq[idx],v.currentTime]'))
 q.locator('#sound button').last.click()
 q.wait_for_function('v.readyState>=1 && v.duration===28.8 && seq[idx]==="cr400af" && v.src.endsWith("48-Music.mp4")')
 q.locator('#edit button').last.click()
 q.wait_for_function('v.readyState>=1 && v.duration===71.2 && seq[idx]==="cr400af" && v.src.endsWith("154-Music.mp4")')
 print("both instrumental variants OK")
 for w in (320,390,720,1130,1440):
  q.set_viewport_size(dict(width=w,height=844))
  print(w,q.evaluate('[document.body.scrollWidth,document.body.scrollHeight]'))
  assert q.evaluate('document.body.scrollWidth<=window.innerWidth')
 print('errors',errs)
 assert not errs
 b.close()
