"""Run after gallery.py --steps selector. Needs Playwright and Chromium.

The browser runs locally. Nothing from the game pack is sent to a server.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Fine/All/tools'))
import select_pack as select

SAMPLES={'mixed':'cr400af hxd3d bj1 cd3 hkt cq3 whsky smt csm tp381','single':'cr400af'}


def export(page,folder,key):
    with page.expect_download(timeout=60000) as info:
        page.click('#make')
    info.value.save_as(folder/(key+'.zip'))


def exercise(source,selector,folder):
    issues=[]
    with sync_playwright() as api:
        browser=api.chromium.launch(headless=True,args=['--renderer-process-limit=2'])
        page=browser.new_page(viewport={'width':1240,'height':824},locale='zh-CN',accept_downloads=True)
        page.on('pageerror',lambda e:issues.append(str(e)))
        page.on('request',lambda r:issues.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.goto(selector.as_uri()+'#'+SAMPLES['mixed'].replace(' ',','))
        page.locator('#total').filter(has_text='10 款').wait_for()
        assert page.locator('input[type=checkbox]').count()==170
        page.fill('#query','CR 400 AF')
        assert page.locator('input[value=cr400af]').is_visible()
        page.fill('#query','')
        page.click('button[data-group=Metro]')
        assert page.locator('.item:visible').count()==66
        page.set_input_files('#file',{'name':'wrong.zip','mimeType':'application/zip','buffer':b'bad'})
        page.locator('#status.error').wait_for(timeout=5000)
        assert page.locator('#make').is_disabled()
        page.set_input_files('#file',str(source))
        page.locator('#status').filter(has_text='校验通过').wait_for(timeout=120000)
        assert page.locator('#make').is_enabled()
        page.click('button[data-group=""]')
        export(page,folder,'mixed')
        page.set_viewport_size({'width':390,'height':846})
        page.click('#clear')
        page.locator('[value="cr400af"]').check()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        export(page,folder,'single')
        page.click('#add')
        assert '170' in page.locator('#total').inner_text()
        page.click('#remove')
        assert page.locator('#make').is_disabled()
        browser.close()
    assert not issues,issues
    with ZipFile(source) as z:
        cards=select.catalogue()
        fleet=select.Fleet(z,cards)
        for key,keys in SAMPLES.items():
            dst=folder/(key+'.zip')
            selected=[cards[k] for k in keys.split()]
            meta,cfg,assets=fleet.subset(selected)
            with ZipFile(dst) as result:
                names=set(select.SHARED)|{select.INDEX,select.META}|set(assets)
                assert set(result.namelist())==names and len(result.namelist())==len(names)
                assert json.loads(result.read(select.META))==meta
                assert json.loads(result.read(select.INDEX))==cfg
                assert all(result.read(n)==z.read(n) for n in [*select.SHARED,*assets])
            print(dst.name,len(cfg['vehicles']),'vehicles,',len(cfg['rails']),'tracks,',
                  len(assets),'resources,',dst.stat().st_size,'bytes')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--pack',type=Path,default=select.SOURCE)
    parser.add_argument('--page',type=Path,default=ROOT/'MTR-China-Trains-Select.html')
    parser.add_argument('--keep',type=Path,help='Save both subsets in a new directory for native tests')
    arg=parser.parse_args()
    with TemporaryDirectory() as temp:
        if arg.keep:arg.keep.mkdir()
        exercise(arg.pack.resolve(strict=True),arg.page.resolve(strict=True),arg.keep or Path(temp))
