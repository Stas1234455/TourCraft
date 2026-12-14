"""Run real browser tests locally. Install: pip install playwright; python -m playwright install.
Start npm start in another terminal. Run python scripts/test_browser.py [chromium|firefox|webkit].
Add --online to allow CDNs (requires internet). By default the test verifies offline fallbacks.
"""
import argparse, json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('browser',choices=['chromium','firefox','webkit'],default='chromium',nargs='?');p.add_argument('--online',action='store_true');p.add_argument('--url',default='http://localhost:8080/');args=p.parse_args()
base=args.url.rstrip('/')+'/';root=Path(__file__).resolve().parent.parent;out=root/'test-screenshots'/args.browser/('online' if args.online else 'fallback');out.mkdir(parents=True,exist_ok=True)
n=len(json.loads((root/'data/destinations.json').read_text(encoding='utf-8')))
with sync_playwright() as pw:
    browser=getattr(pw,args.browser).launch(headless=True)
    ctx=browser.new_context(viewport={'width':1280,'height':900});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    if not args.online:ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
    def go(path,selector):
        page.goto(base+path,wait_until='domcontentloaded');page.locator(selector).first.wait_for(timeout=15000)
    go('index.html','#featured .card');assert str(n) in page.locator('#heroCount').inner_text();page.screenshot(path=str(out/'home.png'),full_page=True)
    go('tours.html','#catalog .card');assert page.locator('#catalog .card').count()==6;page.click('#next');assert 'Страница 2' in page.locator('#pageInfo').inner_text();page.fill('#search','Лиссабон');assert page.locator('#catalog .card').count()==1;page.click('[data-quick]');assert page.locator('dialog').is_visible();page.keyboard.press('Escape');assert not page.locator('dialog').is_visible();assert page.locator('[data-quick]').evaluate('(el)=>el===document.activeElement');page.locator('[data-favorite]').first.click();assert page.locator('[data-favorite]').first.get_attribute('aria-pressed')=='true';page.click('button[type=reset]');page.wait_for_timeout(150);page.screenshot(path=str(out/'catalog.png'),full_page=True)
    go('favorites.html','#favorites .card');assert 'Лиссабон' in page.locator('#comparison').inner_text();page.reload();page.locator('#favorites .card').first.wait_for();assert page.locator('#favorites .card').count()==1
    go('match.html','#nextStep');page.wait_for_function("document.querySelector('#main').getAttribute('aria-busy')==='false'");page.click('#nextStep');page.click('#nextStep');page.select_option('#matchMonth','7');page.click('#nextStep');page.select_option('[name=climate]','mild');page.click('#runMatch');page.locator('#matches .card').first.wait_for();page.screenshot(path=str(out/'match.png'),full_page=True)
    go('tour.html?id=lisbon','#detail .rating');assert page.locator('h1').inner_text()=='Лиссабон';assert '23.1' in page.locator('#chartTable').text_content();assert page.locator('.chart-fallback').count()==(0 if args.online else 1);page.screenshot(path=str(out/'detail.png'),full_page=True)
    go('map.html','#mapSelect');page.wait_for_function("document.querySelector('#mapSelect').options.length>1");page.select_option('#mapSelect','lisbon');assert 'Лиссабон' in page.locator('#mapDetail').inner_text();assert page.locator('.leaflet-container' if args.online else '.map-fallback').count()==1;page.screenshot(path=str(out/'map.png'),full_page=True)
    go('booking.html?id=lisbon','#bookingCity');page.wait_for_function("document.querySelector('#bookingCity').options.length>1");page.fill('[name=start]','2027-05-01');page.fill('[name=end]','2027-05-08');page.fill('[name=people]','2');page.fill('[name=activities]','100');assert '1710' in page.locator('#summary').inner_text().replace('\u00a0','').replace(' ','');page.click('button[type=submit]');assert page.locator('#err-name').inner_text();page.fill('[name=name]','Тест');page.fill('[name=email]','test@example.com');page.click('#saveDraft');assert 'test@example.com' not in page.evaluate('JSON.stringify(localStorage)');page.click('button[type=submit]');assert 'не отправлены' in page.locator('#dialogBody').inner_text();page.keyboard.press('Escape');page.screenshot(path=str(out/'booking.png'),full_page=True)
    for width in [320,768,1280]:
        page.set_viewport_size({'width':width,'height':900})
        for url in ['index.html','tours.html','tour.html?id=lisbon','match.html','map.html','booking.html','favorites.html','about.html','faq.html']:
            page.goto(base+url,wait_until='domcontentloaded');page.wait_for_function("document.querySelector('#main').getAttribute('aria-busy')==='false'",timeout=15000);assert not page.evaluate('document.documentElement.scrollWidth > window.innerWidth+1'),(width,url)
            if width==320 and url=='index.html':page.screenshot(path=str(out/'mobile.png'),full_page=True)
    assert not errors,errors;print('PASS:',args.browser,'27 page-width combinations, interaction scenarios and',('online libraries' if args.online else 'offline fallbacks'));browser.close()
