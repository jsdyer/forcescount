"""Independent checks on the scope and units of the published data."""
from pathlib import Path
import json,unittest
class Data(unittest.TestCase):
    def test_published_values(self):
        text=(Path(__file__).resolve().parents[1]/'web/data.js').read_text()
        data=json.loads(text.split('=',1)[1].strip().removesuffix(';'))
        self.assertTrue(data)
        for edition in data['staff']:
            people=edition['rows']
            assert people[3]['actual']+people[4]['actual']==people[5]['actual']
            assert people[3]['target']+people[4]['target']==people[5]['target']
            assert sum(r['actual'] for r in people if r['measure']=='intake_by_occupation_authority')==people[5]['actual']
            assert len({r['as_of'] for r in people})==1
        for book in data['books']:
            assert len(set(book['years']))==len(book['years'])
            assert all(len(row)==len(book['years']) for row in book['series'].values())
