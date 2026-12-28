"""Check the local wipe and reference files with offline Chromium, without network access."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
d=Path("/tmp/pfocus/player");d.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
 b=p.chromium.launch(args=['--disable-gpu','--renderer-process-limit=1'])
 q=b.new_page(viewport={'width':1390,'height':940},offline=True)
 q.set_default_timeout(90000)
 errs=[];q.on('pageerror',lambda e:errs.append(str(e)))
 q.goto(Path(sys.argv[1]).absolute().as_uri())
 def aligned(idx,off=11):
  n=96+24*idx+off
  q.wait_for_function("n=>+stage.dataset.frame===n&&movies.every(v=>v.readyState>=2&&!v.seeking&&Math.floor(v.currentTime*60)===n)",arg=n)
  print('beat',idx+1,n,q.evaluate('[shots.value,$("location").textContent,movies.map(v=>v.currentTime)]'),flush=True)
 aligned(85)
 q.screenshot(path=str(d/'su.jpg'),quality=91)
 assert q.locator('#shots option').count()==154
 assert q.evaluate('enlarged')
 q.locator('#zoom').click()
 q.get_by_role('button',name='小白楼').click()
 aligned(77)
 q.locator('#zoom').click()
 assert q.evaluate("enlarged")
 box=q.locator('#stage').bounding_box()
 q.mouse.move(box['x']+box['width']*.5,box['y']+200)
 q.mouse.down()
 q.mouse.move(box['x']+box['width']*.32,box['y']+160,steps=6)
 q.mouse.up()
 assert abs(q.evaluate("edge")-32)<.5
 q.screenshot(path=str(d/'tj.jpg'),quality=92)
 q.locator('#zoom').click()
 q.locator('#step').click()
 aligned(77,12)
 q.locator('#next').click()
 aligned(78,12)
 q.locator('#shots').select_option('153')
 aligned(153,12)
 q.locator('#next').click()
 aligned(0,12)
 for width in (320,390,720,1280,1500):
  q.set_viewport_size(dict(width=width,height=844))
  print('width',q.evaluate('[window.innerWidth,document.body.scrollWidth]'),flush=True)
  assert q.evaluate('document.body.scrollWidth<=window.innerWidth')
 print('errors',errs)
 assert not errs
 b.close()
