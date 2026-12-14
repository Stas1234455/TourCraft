"""Offline Chromium DOM/layout smoke test; no HTTP navigation or external services.
Loads actual markup, CSS, JS and JSON, with isolated fixture implementations of fetch,
query string and localStorage. This supplements, not replaces, test_browser.py.
"""
import argparse,base64,json,mimetypes,re,os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--executable',default=None);p.add_argument('--screenshots',default='test-screenshots/offline');args=p.parse_args()
root=Path(__file__).resolve().parent.parent;out=root/args.screenshots;out.mkdir(parents=True,exist_ok=True)
def css(path):
    return re.sub(r"@import\s+url\(['\"]?([^)'\"]+)['\"]?\);",lambda m:css(path.parent/m[1]),path.read_text(encoding='utf-8'))
styles=css(root/'style.css');logic=(root/'scripts/logic.js').read_text();app=(root/'scripts/app.js').read_text().replace('location.search','window.__fixtureQuery');data={f'data/{x}':json.loads((root/'data'/x).read_text()) for x in ['destinations.json','regions.json']}
images={f'images/{f.name}':f'data:{mimetypes.guess_type(f)[0]};base64,'+base64.b64encode(f.read_bytes()).decode() for f in (root/'images').glob('*.webp')}
with sync_playwright() as pw:
    kw={'headless':True};kw.update({'executable_path':args.executable} if args.executable else {});browser=pw.chromium.launch(**kw);ctx=browser.new_context(viewport={'width':1280,'height':900});page=None;storage={};errors=[]
    def go(url,width=1280,fail=False):
        global page,storage
        if page:
            storage=page.evaluate('window.__fixtureStorage');page.close()
        page=ctx.new_page();page.set_viewport_size({'width':width,'height':900});page.on('pageerror',lambda e:errors.append(str(e)))
        u=urlsplit(url);html=(root/u.path).read_text(encoding='utf-8');html=re.sub(r'<script\b[^>]*>.*?</script>','',html,flags=re.S|re.I);html=re.sub(r'<link\b[^>]*>','',html,flags=re.I)
        # Replace image URLs only in the fixture (all real images are embedded locally).
        def inline(m):
            return m[0].replace(m[1],images.get(m[1],m[1]))
        html=re.sub(r'(?:src|srcset)="(images/[^" ]+)',inline,html)
        html=re.sub(r'\s+srcset="[^"]*"','',html)
        page.set_content(html,wait_until='domcontentloaded');page.add_style_tag(content=styles)
        page.evaluate('''({data,storage,query,fail,images})=>{window.__fixtureStorage=storage;window.__fixtureQuery=query;Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>storage[k]??null,setItem:(k,v)=>storage[k]=String(v),removeItem:k=>delete storage[k]}});window.fetch=async url=>({ok:!fail&&Object.hasOwn(data,url),json:async()=>structuredClone(data[url])});const fix=()=>{for(const img of document.querySelectorAll('img')){const key=img.getAttribute('src');if(images[key]){img.removeAttribute('srcset');img.src=images[key]}}};new MutationObserver(fix).observe(document.body,{childList:true,subtree:true});fix()}''',{'data':data,'storage':storage,'query':'?'+u.query if u.query else '', 'fail':fail,'images':images})
        page.add_script_tag(content=logic);page.add_script_tag(content=app);page.wait_for_function("document.querySelector('#main').getAttribute('aria-busy')==='false'")
        if not fail:assert page.locator('.notice.error').count()==0,url
    def snap(name):page.screenshot(path=str(out/(name+'.png')),full_page=True,animations='disabled')
    go('index.html');assert page.locator('#featured .card').count()==3;assert str(len(data['data/destinations.json'])) in page.locator('#heroCount').inner_text();snap('home')
    go('tours.html');assert page.locator('#catalog .card').count()==6;page.click('#next');assert 'Страница 2' in page.locator('#pageInfo').inner_text();page.fill('#search','Лиссабон');assert page.locator('#catalog .card').count()==1;page.click('[data-quick]');assert page.locator('dialog').is_visible();page.keyboard.press('Escape');assert not page.locator('dialog').is_visible();assert page.locator('[data-quick]').evaluate('(el)=>el===document.activeElement');page.locator('[data-favorite]').first.click();assert page.locator('[data-favorite]').first.get_attribute('aria-pressed')=='true';page.click('button[type=reset]');page.wait_for_timeout(100);snap('catalog')
    go('favorites.html');assert 'Лиссабон' in page.locator('#comparison').inner_text();assert page.locator('#favorites .card').count()==1
    go('match.html');page.click('#nextStep');page.click('#nextStep');page.select_option('#matchMonth','7');page.click('#nextStep');page.select_option('[name=climate]','mild');page.click('#runMatch');assert page.locator('#matches .card').count()>0;snap('match')
    go('tour.html?id=lisbon');assert page.locator('h1').inner_text()=='Лиссабон';assert '23.1' in page.locator('#chartTable').text_content();assert page.locator('.chart-fallback').count()==1;snap('detail')
    go('map.html');page.select_option('#mapSelect','lisbon');assert 'Лиссабон' in page.locator('#mapDetail').inner_text();assert page.locator('.map-fallback').count()==1;snap('map')
    go('booking.html?id=lisbon');page.fill('[name=start]','2027-05-01');page.fill('[name=end]','2027-05-08');page.fill('[name=people]','2');page.fill('[name=activities]','100');assert '1710' in page.locator('#summary').inner_text().replace('\u00a0','').replace(' ','');page.click('button[type=submit]');assert page.locator('#err-name').inner_text();page.fill('[name=name]','Тест');page.fill('[name=email]','test@example.com');page.click('#saveDraft');assert 'test@example.com' not in page.evaluate('JSON.stringify(window.__fixtureStorage)');page.click('button[type=submit]');assert 'не отправлены' in page.locator('#dialogBody').inner_text();page.keyboard.press('Escape');snap('booking')
    go('tour.html?id=unknown');assert 'не найдено' in page.locator('#detail').inner_text();go('tours.html',fail=True);assert page.locator('.notice.error').count()==1
    issues=[]
    for width in [320,768,1280]:
        for url in ['index.html','tours.html','tour.html?id=lisbon','match.html','map.html','booking.html','favorites.html','about.html','faq.html']:
            go(url,width);actual=page.evaluate('document.documentElement.scrollWidth');
            if actual>width+1:issues.append((width,url,actual));print('OVERFLOW',issues[-1],flush=True)
            if width==320 and url=='index.html':
                page.click('#menu');assert page.locator('#nav').is_visible();assert page.locator('#menu').get_attribute('aria-expanded')=='true';page.keyboard.press('Escape');assert page.locator('#menu').get_attribute('aria-expanded')=='false';snap('mobile')
    assert not errors,errors;assert not issues,issues;print('PASS: 27 page-width layouts, catalog, favorites, quiz, details, fallback chart/map, form, errors; offline fixtures.');browser.close()
