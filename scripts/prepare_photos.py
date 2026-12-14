"""Download ten selected Wikimedia Commons photos with live attribution metadata.
Run from the project folder: python -m pip install Pillow; python scripts/prepare_photos.py
Each verified photo is saved immediately, and completed downloads are skipped on reruns.
HTTP 429 stops the importer without retrying or requesting an original image.
"""
from pathlib import Path
from urllib.parse import urlencode,quote,urlsplit,urlunsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
from html.parser import HTMLParser
from html import escape
from PIL import Image,ImageOps
import json,io,re,tempfile,shutil,time
ROOT=Path(__file__).resolve().parent.parent
FILES={
'antalya':('Kaleiçi Limanı.jpg','Гавань Антальи'),
'sharm-el-sheikh':('Sharm el-Sheikh Banner.jpg','Побережье Шарм-эль-Шейха'),
'nafplio':('Panorama of Nafplio and periphery.jpg','Нафплион'),
'lisbon':('Lisboa, panorámica.jpg','Панорама Лиссабона'),
'cappadocia':('Kapadokya balonlar.jpg','Воздушные шары в Каппадокии'),
'paris':('Paris Eiffel Tower from Trocadero.jpg','Эйфелева башня, Париж'),
'rome':('Rome colosseum.jpg','Колизей в Риме'),
'dubai':("A view of Dubai's skyline.jpg",'Панорама Дубая'),
 'tokyo':('Tokyo-skyline.jpg','Панорама Токио'),
 'rio-de-janeiro':('Panoramic view of Rio de Janeiro.jpg','Панорама Рио-де-Жанейро')}
class Plain(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]
    def handle_data(self,data): self.parts.append(data)
def plain(s):
    p=Plain();p.feed(s);return ' '.join(' '.join(p.parts).split())
ALLOWED_HOSTS={'commons.wikimedia.org','upload.wikimedia.org'}
def trusted_url(url):
    if not isinstance(url,str) or not url.strip():
        raise ValueError('Missing Wikimedia URL')
    url=url.strip()
    if url.startswith('//'):url='https:'+url
    parts=urlsplit(url)
    if parts.scheme not in {'http','https'} or parts.hostname not in ALLOWED_HOSTS or parts.username or parts.password or parts.port not in {None,443,80}:
        raise ValueError('Unsupported Wikimedia URL: '+url)
    return urlunsplit(('https',parts.hostname,parts.path,parts.query,''))
class TrustedRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return super().redirect_request(req,fp,code,msg,headers,trusted_url(newurl))
OPENER=build_opener(TrustedRedirect())
def read(url,limit=35_000_000):
    url=trusted_url(url)
    for attempt in range(3):
        try:
            with OPENER.open(Request(url,headers={'User-Agent':'TourCraftCourse/3.3.2 (educational Wikimedia image attribution importer)'}),timeout=60) as f:
                trusted_url(f.geturl())
                result=f.read(limit+1)
            if len(result)>limit:raise ValueError('File exceeds download limit')
            return result
        except HTTPError as exc:
            if exc.code not in {500,502,503,504} or attempt==2:raise
            retry=exc.headers.get('Retry-After','')
            time.sleep(max(2**(attempt+1),min(60,int(retry))) if retry.isdigit() else 2**(attempt+1))
        except (URLError,TimeoutError):
            if attempt==2:raise
            time.sleep(2**(attempt+1))
def load_photo(info,title):
    errors=[];seen=set()
    for field in ('thumburl','url'):
        try:
            url=trusted_url(info.get(field))
            if url in seen:continue
            seen.add(url)
            with Image.open(io.BytesIO(read(url))) as source:
                im=ImageOps.exif_transpose(source).convert('RGB')
            if im.width<640:raise ValueError('Image width is below 640 pixels')
            return im
        except (ValueError,OSError,HTTPError,URLError) as exc:
            if isinstance(exc,HTTPError) and exc.code==429:raise
            errors.append(f'{field}: {exc}')
            print(f'WARNING: {title}: {field} failed; trying another source.',flush=True)
    raise ValueError(f'Could not download {title}: '+ '; '.join(errors))
def obtain(name,title,caption,stage):
    query=urlencode({'action':'query','titles':'File:'+title,'prop':'imageinfo','iiprop':'url|extmetadata','format':'json','redirects':'1','iiurlwidth':'1280'})
    pages=json.loads(read('https://commons.wikimedia.org/w/api.php?'+query,2_000_000))['query']['pages'];page=next(iter(pages.values()));info=page['imageinfo'][0];meta=info['extmetadata']
    def val(k):return plain(meta.get(k,{}).get('value',''))
    license_name,license_url,artist=val('LicenseShortName'),val('LicenseUrl'),val('Artist')
    if license_name=='CC0' or license_name.startswith('CC0 '):license_url=license_url or 'https://creativecommons.org/publicdomain/zero/1.0/'
    if not (license_name.startswith(('CC BY ','CC BY-SA ','CC0')) and 'creativecommons.org/' in license_url and artist):raise ValueError(f'Unverified or unsupported licence: {title} ({license_name}, {artist})')
    im=load_photo(info,title)
    if im.width<640:raise ValueError(f'Insufficient resolution for {title}')
    sizes={}
    for width,suffix in [(1280,''),(640,'-640')]:
        copy=im.copy();copy.thumbnail((width,100000),Image.Resampling.LANCZOS);filename=f'photo-{name}{suffix}.webp';copy.save(stage/filename,'WEBP',quality=86,method=6);sizes[suffix or 'large']=copy.width
    return {'id':name,'title':title,'caption':caption,'author':artist,'license':license_name,'license_url':license_url,'source':info['descriptionurl'],'changes':'Изменение размера, конвертация в WebP; отображение с кадрированием CSS.','widths':sizes}
def apply(stage,credits):
    # Preserve existing illustrations and apply only validated photos.
    for file in stage.glob('*.webp'):shutil.copy2(file,ROOT/'images'/file.name)
    (ROOT/'data'/'photo-credits.json').write_text(json.dumps(credits,ensure_ascii=False,indent=2),encoding='utf-8')
    def attr(m):
        tag=m.group(0)
        for c in credits:
            if 'images/art-'+c['id']+'.webp' not in tag:continue
            tag=tag.replace('images/art-'+c['id'],'images/photo-'+c['id'])
            tag=re.sub(r'alt="[^"]*"','alt="'+escape(c['caption'],quote=True)+'"',tag)
            tag=tag.replace('640w, images/photo-'+c['id']+'.webp 1600w','640w, images/photo-'+c['id']+'.webp '+str(c['widths']['large'])+'w')
            if c['widths']['large']==640:tag=re.sub(r'\s+srcset="[^"]+"',' srcset="images/photo-'+c['id']+'-640.webp 640w"',tag)
            break
        return tag
    for path in ROOT.glob('*.html'):
        src=path.read_text(encoding='utf-8');src=re.sub(r'<img\b[^>]*>',attr,src)
        if path.name=='about.html':
            li=''.join('<li><a href="'+escape(c['source'],quote=True)+'">'+escape(c['caption'])+'</a> — '+escape(c['author'])+' · <a href="'+escape(c['license_url'],quote=True)+'">'+escape(c['license'])+'</a>. '+escape(c['changes'])+'</li>' for c in credits)
            section='<section class="layout__section layout__panel" id="photo-credits"><h2>Источники фотографий</h2><ul>'+li+'</ul></section>'
            src=re.sub(r'<section\b[^>]*id="photo-credits"[^>]*>.*?</section>','',src,flags=re.S)
            src=src.replace('</main>',section+'</main>')
            photo_text=f'В проекте используются фотографии направлений из Wikimedia Commons в формате WebP (фотографий: {len(credits)}). Авторы и лицензии приведены в разделе источников фотографий. Остальные изображения являются условными иллюстрациями, а не фотографиями реальных мест.'
            src=re.sub(r'Десять условных авторских пейзажных иллюстраций созданы специально для TourCraft с помощью собственного скрипта\. Они выполнены в формате WebP в двух размерах; это не фотографии реальных мест\. Иллюстрации используются для оформления, а не как документальные фотографии мест\.|В проекте используются фотографии десяти направлений из Wikimedia Commons в формате WebP\. Авторы и лицензии приведены в разделе источников фотографий\. Условные авторские иллюстрации сохранены в исходниках как резерв\.|В проекте используются фотографии направлений из Wikimedia Commons в формате WebP \(фотографий: \d+\)\. Авторы и лицензии приведены в разделе источников фотографий\. Остальные изображения являются условными иллюстрациями, а не фотографиями реальных мест\.',lambda _:photo_text,src)
        path.write_text(src,encoding='utf-8')
    trans=ROOT/'scripts'/'translations.json';mapping=json.loads(trans.read_text(encoding='utf-8'));dfile=ROOT/'data'/'destinations.json';dest=json.loads(dfile.read_text(encoding='utf-8'));ids={c['id'] for c in credits}
    for v in mapping.values():
        if v[2].startswith('art-') and v[2][4:] in ids:v[2]='photo-'+v[2][4:]
    for d in dest:
        if d['id'] in ids:d['photo']='photo-'+d['id']
    trans.write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8');dfile.write_text(json.dumps(dest,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    report='# Фотографии Wikimedia Commons\n\nАвтоматически полученные сведения о лицензиях и авторах. Оригиналы не изменялись кроме изменения размера и конвертации; CSS может кадрировать изображение.\n\n'+ '\n'.join(f"- [{c['caption']}]({c['source']}) — {c['author']}, [{c['license']}]({c['license_url']})." for c in credits)+'\n'
    (ROOT/'docs'/'PHOTO_CREDITS.md').write_text(report,encoding='utf-8');readme=ROOT/'README.md';s=readme.read_text(encoding='utf-8');s=re.sub(r'\n<!-- PHOTO-IMPORT -->.*?<!-- /PHOTO-IMPORT -->\n','\n',s,flags=re.S);readme.write_text(s+f'\n<!-- PHOTO-IMPORT -->\n## Импорт фотографий: {len(credits)}/{len(FILES)}\n'+report+'<!-- /PHOTO-IMPORT -->\n',encoding='utf-8')
def existing_credits():
    path=ROOT/'data'/'photo-credits.json'
    if not path.exists():return []
    records=json.loads(path.read_text(encoding='utf-8'))
    valid=[]
    for c in records:
        name=c['id']
        if name not in FILES or c['title']!=FILES[name][0]:continue
        if not (c['license'].startswith(('CC BY ','CC BY-SA ','CC0')) and c['author']):continue
        try:
            for suffix in ('','-640'):
                with Image.open(ROOT/'images'/f'photo-{name}{suffix}.webp') as im:im.verify()
        except (OSError,ValueError):continue
        valid.append(c)
    return valid

def main():
    credits=existing_credits()
    completed={c['id'] for c in credits}
    for name,(title,caption) in FILES.items():
        if name in completed:
            print('SKIP (already saved):',name,flush=True);continue
        try:
            with tempfile.TemporaryDirectory() as folder:
                stage=Path(folder)
                print('Downloading:',name,flush=True)
                credit=obtain(name,title,caption,stage)
                credits.append(credit)
                apply(stage,credits)
                print('OK (saved):',name,credit['license'],flush=True)
            time.sleep(2)
        except HTTPError as exc:
            if exc.code!=429:raise
            retry=exc.headers.get('Retry-After','not specified') if exc.headers else 'not specified'
            print(f'HTTP 429: Wikimedia rate limit. Retry-After: {retry}.',flush=True)
            print(f'{len(credits)}/{len(FILES)} photos saved. Stop here; resume later with the same script.',flush=True)
            return 1
        except (OSError,ValueError,KeyError) as exc:
            print(f'ERROR: {name}: {exc}',flush=True)
            print(f'{len(credits)}/{len(FILES)} photos saved. Run the script again to resume.',flush=True)
            return 1
    print(f'{len(credits)} photos imported. Run npm test; inspect all photos and licence attributions.',flush=True)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
