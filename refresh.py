"""DND public staffing report. Keep paid strength and headcount separate."""
from archive_io import *
import re
URL='https://www.canada.ca/en/department-national-defence/corporate/organizational-structure/military-personnel-command/state-of-the-canadian-armed-forces.html'
def snapshot():
    doc=html(URL)
    for n in doc.select('sup'):
        n.decompose()
    raw=text(doc.find('main')).replace(' ,',',')
    asof=datetime.strptime(re.search(r'Last updated: as of ([A-Za-z]+ \d+, \d{4})',raw)[1],'%B %d, %Y').date()
    def table(t):
        return [[text(c)for c in tr.select('th,td')]for tr in t.select('tr')]
    pop,recruit,history,service=map(table,doc.select('main table'))
    if [r[0]for r in pop[1:]]!=['Regular Force','Primary Reserve'] or [r[0]for r in recruit[1:]]!=['External','Internal','Total']:
        raise ValueError('Review member classifications')
    rows=[]
    def add(kind,label,n,target=''):
        rows.append(dict(as_of=asof,measure=kind,series=label,actual=integer(n),target=integer(target) if target else ''))
    add('total_strength','Regular Force',*pop[1][1:])
    add('average_paid_strength_12m','Primary Reserve',*pop[2][1:])
    add('total_members','Primary Reserve',re.search(r'Primary Reserve members is higher and currently stands at ([\d,]+)',raw)[1])
    for label,target,n,pct in recruit[1:]:
        add('fiscal_ytd_intake',label,n,target)
    services={r[0]:r[1:]for r in service[1:]}
    for k in ['Target','Intake','Total Strength']:
        if sum(integer(n) for n in services[k][:-1])!=integer(services[k][-1]):
            raise ValueError('Occupation totals disagree')
    if services['Intake'][-1]!=recruit[-1][2] or services['Total Strength'][-1]!=pop[1][1]:
        raise ValueError('Strength mismatch')
    for i,label in enumerate(service[0][1:-1]):
        add('intake_by_occupation_authority',label,services['Intake'][i],services['Target'][i])
        add('strength_by_occupation_authority',label,services['Total Strength'][i])
    years=[dict(fiscal_year=k,enrolment=integer(v))for k,v in history[1:]]
    if sum(r['actual'] for r in rows[3:5])!=rows[5]['actual'] or sum(r['target'] for r in rows[3:5])!=rows[5]['target']:
        raise ValueError('Review intake totals')
    if any(int(r['enrolment'])<=0 for r in years) or len({r['fiscal_year'] for r in years}) != len(years) or len(years)<2:
        raise ValueError('Review historical series')
    return {'staffing':rows,'external_enrolment':years}
if __name__=='__main__':
    save(snapshot())
    import subprocess,sys
    subprocess.run([sys.executable,'ranks.py'],check=True)

