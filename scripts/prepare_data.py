"""Prepare static data from the original Worldwide Travel Cities CSV.
Usage: python scripts/prepare_data.py /path/to/input.csv [--out data]
Run from project root. Only rows with complete valid fields are used.
"""
import argparse,csv,json,math,statistics,re,hashlib,unicodedata
from pathlib import Path
KEYS='culture adventure nature beaches nightlife cuisine wellness urban seclusion'.split()
COST={'Budget':(220,35),'Mid-range':(350,65),'Luxury':(550,120)}

def prepare(source,out,translations_path=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    translations_path=Path(translations_path) if translations_path else Path(__file__).resolve().with_name('translations.json')
    translations=json.loads(translations_path.read_text(encoding='utf-8')) if translations_path.exists() else {}
    source=Path(source)
    source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    data=[];seen=set();skipped=[];total=0
    with open(source,encoding='utf-8-sig',newline='') as file:
        for row in csv.DictReader(file):
            total+=1
            try:
                en=row['city'].strip();country_en=row['country'].strip();region=row['region'].strip();budget=row['budget_level'].strip()
                if not en or not country_en or not region or budget not in COST:raise ValueError('empty metadata or unknown budget')
                uid=re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',en).encode('ascii','ignore').decode().lower()).strip('-') or 'city';uid=uid if uid not in seen else uid+'-'+row['id'][:8]
                if uid in seen:raise ValueError('duplicate identifier')
                lat,lon=float(row['latitude']),float(row['longitude'])
                if not (-90<=lat<=90 and -180<=lon<=180):raise ValueError('coordinates')
                rating={k:float(row[k]) for k in KEYS}
                if not all(math.isfinite(v) and 0<=v<=5 for v in rating.values()):raise ValueError('rating range')
                raw=json.loads(row['avg_temp_monthly']);temperature=[float(raw[str(i)]['avg']) for i in range(1,13)]
                if not all(math.isfinite(t) for t in temperature):raise ValueError('temperature')
                durations=json.loads(row['ideal_durations'])
                if not isinstance(durations,list) or not durations or not all(isinstance(d,str) and d for d in durations):raise ValueError('durations')
                city,country,photo=translations.get(en,(en,country_en,''));flight,night=COST[budget]
                data.append(dict(id=uid,city=city,city_en=en,country=country,country_en=country_en,region=region,lat=lat,lon=lon,budget=budget,durations=durations,ratings=rating,temperature=temperature,overall=round(statistics.mean(rating.values()),2),flight=flight,night=night,photo=photo));seen.add(uid)
            except (KeyError,ValueError,TypeError,IndexError) as exc:skipped.append({'row':total+1,'city':row.get('city'),'reason':str(exc)})
    if not data:raise ValueError('No valid records; existing JSON left unchanged')
    regions=[dict(region=r,count=len(group),overall=round(statistics.mean(d['overall'] for d in group),2)) for r in sorted({d['region'] for d in data}) for group in [[d for d in data if d['region']==r]]]
    for name,content in [('destinations.json',data),('regions.json',regions),('import-report.json',{'input_rows':total,'accepted':len(data),'skipped':skipped,'input_sha256':source_hash,'source_type':'field_extract' if source.name=='selected-fields.csv' else 'csv_import'})]:
        target=out/name;raw=json.dumps(content,ensure_ascii=False,separators=(',',':'))
        if len(raw.encode())>3_000_000:raise ValueError(f'{name} exceeds 3 MB')
        target.write_text(raw,encoding='utf-8')
    print(f'Input: {total}; accepted: {len(data)}; excluded: {len(skipped)}')
    return data,regions
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('csv');parser.add_argument('--out',default='data');parser.add_argument('--translations',default=None);args=parser.parse_args();prepare(args.csv,args.out,args.translations)
