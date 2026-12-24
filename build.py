"""Rebuild the public comparison from immutable, verified source checks."""
import json,csv,hashlib,io
from pathlib import Path
root=Path(__file__).parent
art=root/'captures'
out=root/'web'
def compile_data():
    snapshots={}
    books={}
    for log in sorted(art.glob('check-*.json')):
        receipt=json.loads(log.read_text())
        frames={}
        for part in receipt['outputs']:
            raw=(art/part['file']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=part['sha256']:raise ValueError(part['file'])
            frame=list(csv.DictReader(io.StringIO(raw.decode())))
            if not frame or len(frame)!=part['rows']:raise ValueError('Review missing rows')
            frames[part['file'].split('-')[0]]=frame
            if part['file'].startswith('rank_'):
                yrs=sorted({int(r['year']) for r in frame})
                labels=list(dict.fromkeys(r['rank'] for r in frame))
                series={label:[int(r['members']) for r in sorted(frame,key=lambda r:int(r['year'])) if r['rank']==label] for label in labels}
                if not all(len(v)==len(yrs) for v in series.values()):raise ValueError('Incomplete ranks')
                books[part['sha256']]=dict(edition=frame[0]['edition'],url=frame[0]['url'],years=yrs,series=series)
        if 'staffing' not in frames:continue
        a=frames['staffing']
        for r in a:
            r['actual']=int(r['actual'])
            r['target']=int(r['target']) if r['target'] else None
        y=sorted(frames['external_enrolment'],key=lambda r:r['fiscal_year'])
        for r in y:r['enrolment']=int(r['enrolment'])
        if len(a)!=14 or len({(r['measure'],r['series'])for r in a})!=len(a) or len({r['as_of'] for r in a})!=1:raise ValueError('Review definitions')
        if sum(r['actual'] for r in a if r['measure']=='strength_by_occupation_authority')!=a[0]['actual']:raise ValueError('Occupation total')
        ident=tuple(x['sha256']for x in receipt['outputs'])
        snapshots[ident]=dict(date=a[0]['as_of'],seen=receipt['sources'][0]['retrieved_utc'],rows=a,years=y)
    if not snapshots or not books:raise ValueError('Both sources required')
    return dict(staff=sorted(snapshots.values(),key=lambda s:(s['date'],s['seen']),reverse=True),books=sorted(books.values(),key=lambda b:b['years'][-1],reverse=True))
if __name__=='__main__':
    d=compile_data()
    (out/'data.js').write_text('const evidence = '+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
    (out/'forces.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    for b in d['books']:print(b['edition'],b['years'][-3:],[sum(s[i] for s in b['series'].values())for i in [-3,-2,-1]])
