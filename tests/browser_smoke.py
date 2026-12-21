"""Exercise real, offline project pages under a GitHub Pages subpath."""
import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import tempfile
import threading

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def exercise(browser,base,width):
    page=browser.new_page(viewport={'width':width,'height':875})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(base)
    expect(page.locator('#project-title')).to_contain_text('Argyle')
    assert page.locator('#search').bounding_box()['y']<600
    assert page.locator('#matches button').count()==31
    assert page.locator('#calendar a').count()==11
    assert page.locator('#status-history a').get_attribute('href').endswith('highway-plan-2026-27.pdf#page=33')
    assert 'Moved Out' in page.locator('#status-history').inner_text()
    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
    page.screenshot(path=str(ROOT/'browser-checks'/f'road-{width}.png'),full_page=True)
    page.select_option('#earlier','2023')
    page.select_option('#later','2024')
    assert page.locator('#difference a').all_text_contents()==['2025–26','2026–27']
    page.fill('#search','hwy 103')
    assert page.locator('#matches button').count()==7
    page.click('#matches button[value="exits-6-8"]')
    assert page.locator('#panel').bounding_box()['y']<100
    assert page.locator('#related a').count()==2
    page.locator('#related a').first.click()
    expect(page.locator('#project-title')).to_contain_text('Exit 6 to Exit 7')
    page.fill('#search','Aerotech')
    page.locator('#matches button').first.press('Enter')
    expect(page.locator('#project-title')).to_contain_text('Aerotech')
    assert page.locator('#permalink').get_attribute('href')=='#project=aerotech'
    assert page.locator('#status-history strong').first.inner_text()=='Completed'
    page.fill('#search','')
    page.select_option('#county','Yarmouth')
    page.locator('#matches button').first.click()
    expect(page.locator('#project-title')).to_contain_text('Argyle')
    with page.expect_download() as download:
        page.click('#save')
    with download.value.path().open(encoding='utf-8-sig') as f:
        records=list(csv.DictReader(f))
    assert len(records)==12 and records[-1]['Reported status']=='Moved Out'
    page.select_option('#status','Completed')
    assert page.locator('#panel').is_hidden()
    page.click('#reset')
    page.fill('#search','<script>test</script>')
    assert page.locator('#matches button').count()==0
    page.goto(base+'#project=seal-island')
    expect(page.locator('#project-title')).to_contain_text('Seal Island')
    assert page.locator('#related a').first.get_attribute('href').endswith('area=ns&q=Seal+Island')
    page.reload()
    expect(page.locator('#project-title')).to_contain_text('Seal Island')
    expect(page.locator('#panel')).to_be_in_viewport()
    expect(page.locator('#project-guides a')).to_have_count(4)
    page.locator('[data-guide="tancook"]').click()
    expect(page.locator('h1')).to_contain_text('Tancook ferry')
    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
    reporting=page.locator('#evidence li').first.locator('.reports a')
    expect(reporting).to_have_count(2)
    assert all(a.get_attribute('href').endswith('2027-28.pdf#page=35') for a in reporting.all())
    page.locator('.open').click()
    expect(page.locator('#project-title')).to_contain_text('Tancook')
    expect(page.locator('#related a').first).to_have_attribute('href',base+'projects/tancook-ferry-infrastructure/')
    page.goto(base+'#project=sackville')
    expect(page.locator('#project-title')).to_contain_text('Burnside')
    page.locator('#calendar a[href="#archive-2022"]').first.click()
    expect(page.locator('#archive-2022')).to_be_in_viewport()
    assert not errors,errors
    page.close()


def main():
    (ROOT/'browser-checks').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT/'dist',Path(temporary)/'roadplanhistory')
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=temporary))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
                for width in (320,390,768,1280):
                    exercise(browser,f'http://127.0.0.1:{server.server_port}/roadplanhistory/',width)
                    print('Passed',width,flush=True)
                browser.close()
        finally:
            server.shutdown()


if __name__=='__main__':
    main()
