"""Preserve public, annual Regular Force rank tables, including earlier editions."""
from archive_io import *
from urllib.parse import urljoin
import re
ID='460aa2e0-5a37-47cf-a858-98b4327d29de'
INDEX='https://open.canada.ca/data/api/3/action/package_show?id='+ID
LABELS=['GOFO', 'Col / Capt(N)', 'LCol / Cdr', 'Maj / LCdr', 'Capt / Lt(N)', 'Lt / SLt', '2Lt / A_Slt', 'OCdt / NCdt', 'CWO / CPO1', 'MWO / CPO2', 'WO / PO1', 'Sgt / PO2', 'MCpl / MS', 'Cpl / S1', 'Pte / Avr / S2-S3']
def read_table(blob):
    try: raw=blob.decode('utf-8-sig')
    except UnicodeError: raw=blob.decode('cp1252')
    if '31 Mar 2020' not in raw or 'Regular Force Members by Rank' not in raw:
        raise ValueError('Check coverage and year basis')
    rows=list(csv.reader(io.StringIO(raw)))
    years=list(map(int,rows[1][1:]))
    if years!=list(range(1997,max(years)+1)) or max(years)<2024:
        raise ValueError('Unexpected years')
    ed=re.search(r'DRWA Data Mart \(updated ([A-Za-z]+ \d{4})\)',raw)[1]
    result=[]
    for row in rows[2:]:
        if not row[0]:break
        rank=row[0].split(' - ')[0]
        if len(row)!=len(years)+1 or not all(v.isdecimal() for v in row[1:]):
            raise ValueError('Check suppressed or missing cells')
        result.extend(dict(edition=ed,year=y,rank=rank,members=int(v)) for y,v in zip(years,row[1:]))
    if len(result)!=len(years)*15 or len(set(r['rank'] for r in result))!=15:
        raise ValueError('Review rank groupings')
    if sorted(set(r["rank"] for r in result))!=sorted(LABELS): raise ValueError("Review rank names")
    result.sort(key=lambda row:(LABELS.index(row["rank"]),row["year"]))
    return result
def collect():
    package=json.loads(fetch(INDEX))['result']
    if package['id']!=ID:raise ValueError('Unexpected source')
    groups={}
    for r in package['resources']:
        if r['format'].upper()!='CSV':continue
        url=urljoin(INDEX,r['url'])
        if not url.startswith('https://open.canada.ca/data/dataset/'+ID+'/resource/'):raise ValueError('Review publisher')
        groups['rank_'+r['id']]=[dict(x,url=url) for x in read_table(fetch(url))]
    if not groups:raise ValueError('No rank tables')
    save(groups)
if __name__=='__main__':collect()
