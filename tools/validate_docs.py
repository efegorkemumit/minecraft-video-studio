"""Validate final local documentation links, media playback and responsive layout."""
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote,urlparse
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.add(a['id'])
        for key in ['src','href','poster']:
            if a.get(key):self.links.append(a[key])

def main():
    broken=[];checked=0
    for relative in ['index.html','series.html','codex/kurulum.html','claude/kurulum.html']:
        file=ROOT/relative;parser=Links();parser.feed(file.read_text('utf8'))
        for link in parser.links:
            url=urlparse(link)
            if url.scheme in ['http','https','data','blob']:continue
            if not url.path:
                if url.fragment and url.fragment not in parser.ids:broken.append([relative,link])
                continue
            path=Path(unquote(url.path).lstrip('/')) if url.scheme=='file' else (file.parent/unquote(url.path)).resolve()
            if not path.exists():broken.append([relative,link])
            checked+=1
    if broken:raise ValueError(f'Broken local links: {broken}')
    runtime=ROOT/'runtime.local.json'
    cfg=json.loads(runtime.read_text('utf8')) if runtime.exists() else {}
    errors=[];plays=[];auditions=[];series_media=[]
    out=ROOT/'tests/results'
    with sync_playwright() as p:
        executable=os.environ.get('CHROMIUM_PATH') or cfg.get('chromium_executable')
        browser=p.chromium.launch(headless=True,**({'executable_path':executable} if executable else {}))
        page=browser.new_page(viewport=dict(width=1440,height=1000))
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'index.html').as_uri())
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
        for i,video in enumerate(page.locator('video').all()):
            video.evaluate('(v)=>{v.muted=true;v.load();}')
            video.evaluate('(v)=>new Promise((resolve,reject)=>{if(v.readyState>=1)return resolve();v.addEventListener("loadedmetadata",resolve,{once:true});v.addEventListener("error",()=>reject(new Error(v.error?.message)),{once:true});})')
            info=video.evaluate('(v)=>({src:v.getAttribute("src"),duration:v.duration,width:v.videoWidth,height:v.videoHeight})')
            assert info['duration']>0 and info['width']>0
            video.evaluate('(v)=>v.play()');page.wait_for_timeout(220)
            assert video.evaluate('(v)=>v.currentTime')>0
            video.evaluate('(v)=>v.pause()');plays.append(info)
        for box in page.locator('[data-compare]').all():
            box.locator('.source').evaluate('(v)=>{v.currentTime=14;v.muted=true;}')
            box.locator('.pair-play').click();page.wait_for_timeout(300)
            assert not box.locator('.source').evaluate('(v)=>v.paused')
            assert not box.locator('.output').evaluate('(v)=>v.paused')
            box.locator('.pair-pause').click()
            assert box.locator('.source').evaluate('(v)=>v.paused') and box.locator('.output').evaluate('(v)=>v.paused')
        for audio in page.locator('audio').all():
            audio.evaluate('(a)=>{a.muted=true;a.load();}')
            audio.evaluate('(a)=>new Promise((resolve,reject)=>{if(a.readyState>=1)return resolve();a.addEventListener("loadedmetadata",resolve,{once:true});a.addEventListener("error",()=>reject(new Error(a.error?.message)),{once:true});})')
            info=audio.evaluate('(a)=>({src:a.getAttribute("src"),duration:a.duration})')
            assert info['duration']>0
            audio.evaluate('(a)=>a.play()');page.wait_for_timeout(250)
            assert audio.evaluate('(a)=>a.currentTime')>0
            audio.evaluate('(a)=>a.pause()');auditions.append(info)
        page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(out/'docs-final-desktop.png'))
        # Hide the sticky navigation only for tall element captures, where it would
        # otherwise be composited across the middle of the stitched screenshot.
        capture_style=page.add_style_tag(content='header { visibility: hidden !important; }')
        page.locator('#filmler').screenshot(path=str(out/'docs-final-films.png'))
        page.locator('#karsilastir').screenshot(path=str(out/'docs-final-comparison.png'))
        if page.locator('#ses-provasi').count():page.locator('#ses-provasi').screenshot(path=str(out/'docs-audition-desktop.png'))
        capture_style.evaluate('(node)=>node.remove()')
        for relative in ['codex/kurulum.html','claude/kurulum.html']:
            page.goto((ROOT/relative).as_uri());assert page.locator('h1').count()==1
        page.goto((ROOT/'series.html').as_uri())
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
        for video in page.locator('video').all():
            video.evaluate('(v)=>{v.muted=true;v.load();}')
            video.evaluate('(v)=>new Promise((resolve,reject)=>{if(v.readyState>=1)return resolve();v.addEventListener("loadedmetadata",resolve,{once:true});v.addEventListener("error",()=>reject(new Error(v.error?.message)),{once:true});})')
            info=video.evaluate('(v)=>({src:v.getAttribute("src"),duration:v.duration,width:v.videoWidth,height:v.videoHeight})')
            assert info['duration']>0 and info['width']>0
            series_media.append(info)
        assert len(series_media)==10
        page.locator('video').first.evaluate('(v)=>v.play()');page.wait_for_timeout(250)
        assert page.locator('video').first.evaluate('(v)=>v.currentTime')>0
        page.locator('video').first.evaluate('(v)=>v.pause()')
        page.screenshot(path=str(out/'series-desktop.png'))
        page.set_viewport_size(dict(width=390,height=844));page.goto((ROOT/'index.html').as_uri())
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
        page.screenshot(path=str(out/'docs-final-mobile.png'))
        if page.locator('#ses-provasi').count():page.locator('#ses-provasi').screenshot(path=str(out/'docs-audition-mobile.png'))
        page.goto((ROOT/'series.html').as_uri())
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
        page.screenshot(path=str(out/'series-mobile.png'))
        browser.close()
    if errors:raise ValueError(errors)
    report=dict(status='passed',local_file_open=True,checked_links=checked,broken_links=broken,javascript_errors=errors,
                viewport_desktop=[1440,1000],viewport_mobile=[390,844],horizontal_overflow=False,media=plays,
                paired_play_pause='passed',audio=auditions,series_media=series_media,
                playback_scope='Automated short muted starts and media metadata, not a full normal-speed visual or listening review')
    (out/'docs-final.json').write_text(json.dumps(report,indent=2),'utf8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
