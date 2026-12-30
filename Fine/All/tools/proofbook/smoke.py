#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Optional offline browser smoke test. Requires Playwright with Chromium."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

def test(path, captures=None):
    path=Path(path).resolve()
    if captures: captures.mkdir(exist_ok=True,parents=True)
    errors=[]
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True,args=['--disable-gpu','--disable-dev-shm-usage'])
        t=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1,offline=True)
        t.set_default_timeout(5000)
        t.on('pageerror',lambda ex:errors.append(str(ex)))
        t.on('console',lambda msg:errors.append(msg.text[:240]) if msg.type=='error' else None)
        t.goto(path.as_uri()+'#sh11')
        t.wait_for_selector('.entry')
        cards=json.loads(t.locator('#data').text_content())['cards']
        assert len(cards)==t.locator('.entry').count()==170
        for c in cards:
            for u in c['files'].values(): assert (path.parent/u).is_file(),u
        assert '上海' in t.title()
        if captures: t.screenshot(path=captures/'wide.png')
        if t.locator('#expand').is_enabled():
            t.locator('#expand').click()
            t.keyboard.press('=')
            assert t.locator('#scale').inner_text()=='150%'
            t.keyboard.press('ArrowRight')
            assert '14号线' in t.title()
            t.keyboard.press('Escape')
        t.keyboard.press('/')
        t.keyboard.type('hz19')
        assert t.locator('.entry').count()==1
        t.keyboard.press('Enter')
        t.keyboard.press('Escape')
        t.locator('#query').fill('上海地铁11号线')
        assert t.locator('.entry').count()==1
        t.locator('#query').fill('')
        t.locator('[data-group="Metro"]').click()
        assert t.locator('.entry').count()==66
        t.locator('[data-group="All"]').click()
        for prev, current, label in [('orig','new','前后对比'),('side','sideNew','侧面对比')]:
            eligible=[]
            for c in cards:
                images=c['files']
                main_side=c.get('sideMain') and not {'side','sideNew'}.intersection(images)
                if main_side:
                    if prev=='side' and 'orig' in images and 'new' in images:
                        eligible.append(c['key'])
                elif prev in images and current in images:
                    eligible.append(c['key'])
            if prev=='side':
                t.locator('#scope').select_option('side')
                assert t.locator('.entry').count()==len(eligible)
                t.locator('#scope').select_option('all')
            if not eligible: continue
            n='sh11' if 'sh11' in eligible else eligible[0]
            t.locator('#item-'+n).click()
            t.get_by_role('button',name=label,exact=True).click()
            assert t.locator('#frame img').count()==2
            t.locator('#frame input').focus()
            t.keyboard.press('End')
            assert t.locator('#frame input').input_value()=='100'
            t.locator('#expand').click()
            t.keyboard.press('+')
            t.keyboard.press('0')
            assert t.locator('#scale').inner_text()=='100%'
            t.keyboard.press('Escape')
            print(label,n,'OK')
        t.set_viewport_size({'width':390,'height':820})
        t.wait_for_timeout(120)
        if captures:t.screenshot(path=captures/'thin.png',full_page=True)
        assert t.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        t.locator('#show-index').click()
        t.locator('#query').fill('测试不存在的记录')
        t.locator('#hide-index').click()
        t.locator('#reset').click()
        assert t.locator('.entry').count()==170
        b.close()
    assert not errors,errors
    print('Checked 170 records, local assets, desktop and mobile navigation, zoom, search and reset.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index',type=Path)
    parser.add_argument('--captures',type=Path)
    opts=parser.parse_args()
    test(opts.index,opts.captures)
