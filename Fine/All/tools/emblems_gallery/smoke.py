# SPDX-License-Identifier: AGPL-3.0-only
"""Test the public gallery in offline Chromium and optionally save a preview."""
from pathlib import Path
from argparse import ArgumentParser
from playwright.sync_api import sync_playwright

def check(path,preview):
    errors=[]
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True,args=['--disable-gpu','--disable-dev-shm-usage'])
        t=b.new_page(viewport={'width':1512,'height':944},offline=True)
        t.set_default_timeout(8000)
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.on('console',lambda m:errors.append(m.text[:250]) if m.type=='error' else None)
        t.on('request',lambda r:errors.append(r.url[:160]) if r.url.startswith(('http:','https:')) else None)
        def ready():t.wait_for_selector('#stage[data-ready="1"]')
        t.goto(path.resolve().as_uri())
        ready()
        assert t.locator('.item').count()==170
        assert t.evaluate('cards.reduce((n,c)=>n+Object.keys(c.views).length,0)')==330
        assert t.evaluate('cards.filter(c=>c.changed).length')==164
        assert t.evaluate('cards.every(c=>c.cars.length==c.count&&c.ids.length==c.count)')
        assert t.evaluate('cards.every(c=>Object.entries(c.views).every(([v,m])=>(m.box?["","-old","-new"]:[""]).every(s=>!!$("bin-"+c.k+"-"+v+s+".webp"))))')
        assert t.locator('#name').inner_text()=='和谐 HXD3D'
        if preview:
            t.evaluate('document.fonts.ready')
            t.screenshot(path=preview,quality=95,type='jpeg')
        for label,count in [('地铁',66),('其他城轨',50),('铁路',54),('全部',170)]:
            t.locator('#filters button',has_text=label).click()
            assert t.locator('.item:visible').count()==count
        t.keyboard.press('/')
        t.locator('#query').fill('上海地铁11号线')
        t.keyboard.press('Enter')
        ready()
        assert t.locator('.item:visible').count()==1
        assert t.locator('#train li').count()==6
        assert '139' in t.locator('#metrics').inner_text()
        assert '断环' in t.locator('#changes').inner_text()
        t.locator('#split').focus()
        t.keyboard.press('End')
        assert t.locator('#split').input_value()=='100'
        t.locator('#side').click()
        ready()
        assert t.locator('#base').get_attribute('width')=='4096'
        t.locator('#focus').select_option('1')
        t.locator('#enlarge').click()
        t.keyboard.press('=')
        assert t.locator('#level').inner_text()=='150%'
        t.keyboard.press('Escape')
        t.locator('#query').fill('25g')
        t.keyboard.press('Enter')
        ready()
        assert t.locator('#front').is_disabled()
        assert t.locator('#changes').inner_text()=='本次未变动'
        t.locator('#query').fill('cn_cr400af_access')
        assert t.locator('.item:visible').count()==1
        t.locator('#query').fill('')
        ready()
        t.set_viewport_size({'width':390,'height':812})
        t.locator('#show').click()
        t.locator('#query').fill('没有对应车的代号')
        t.locator('#hide').click()
        t.locator('#reset').click()
        ready()
        assert t.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        t.locator('#show').click()
        t.locator('#query').fill('sh11')
        t.keyboard.press('Enter')
        t.locator('#side').click()
        ready()
        assert t.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        t.locator('#newDetail').click()
        assert t.locator('#zoom').is_visible()
        t.locator('#close').click()
        b.close()
    assert not errors,errors
    print('OK Offline desktop and mobile, 170 formations, 330 pairs, filters, details, comparison and zoom.')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path)
    p.add_argument('--preview',type=Path)
    a=p.parse_args()
    check(a.path,a.preview)
