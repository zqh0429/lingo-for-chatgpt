import csv,json,math,re,unittest
from pathlib import Path
from tools.reference_model import Event,valid_events,memory,allowed
from tools.build_requests import build
ROOT=Path(__file__).resolve().parents[1]

def e(n,item='W001',skill='productive',outcome='correct',time=1,session=None,exposure=0,kind='practice'):
    return Event(str(n),session or f's{n}',item,skill,outcome,time,exposure,kind)

class ModelTests(unittest.TestCase):
    def test_unknown_not_zero_or_one(self):
        self.assertIsNone(memory([],'W001','productive',3)['probability'])
    def test_decay_and_due(self):
        rows=[e(1,time=1)]; m=memory(rows,'W001','productive',3)
        self.assertAlmostEqual(m['half_life'],2); self.assertAlmostEqual(m['probability'],.5)
        self.assertAlmostEqual(memory(rows,'W001','productive',m['due'])['probability'],.85)
    def test_failure_and_exposure(self):
        rows=[e(1,time=1)]; before=memory(rows,'W001','productive',4)
        after=memory(rows+[e(2,outcome='incorrect',time=3),e(3,outcome='assisted',time=4),e(4,outcome='exposure',time=4,exposure=5)],'W001','productive',4)
        self.assertEqual(after['correct'],1); self.assertEqual(after['incorrect'],1); self.assertEqual(after['exposures'],5)
        self.assertLess(after['half_life'],before['half_life']); self.assertLess(after['due'],before['due'])
    def test_duplicates(self):
        rows=[e(1,session='x'),e(1,session='y'),e(2,session='x'),e(3,session='z'),e(4,outcome='exposure',exposure=0)]
        self.assertEqual([x.event_id for x in valid_events(rows,{'W001'})],['1','3'])
    def test_unlock_after_delayed_mastery(self):
        items=[('W001',0,'unassessed'),('W002',0,'unassessed'),('W003',1,'unassessed')]
        self.assertEqual(allowed(items,[],0,1,0),{'W001':'active','W002':'locked','W003':'locked'})
        rows=[e(1,skill='receptive',time=1),e(2,time=1),e(3,time=1.5),e(4,time=1.75)]
        self.assertEqual(allowed(items,rows,0,1,2)['W001'],'learning')
        rows.append(e(5,time=3))
        self.assertEqual(allowed(items,rows,0,1,3),{'W001':'mastered','W002':'active','W003':'locked'})
    def test_placement_failure_does_not_unlock(self):
        items=[('W001',1,'unassessed')]
        self.assertEqual(allowed(items,[e(1,outcome='incorrect',kind='placement')],0,1,1)['W001'],'locked')
    def test_foundation_is_not_mastered(self):
        self.assertEqual(allowed([('W001',0,'self_reported')],[],0,1,1)['W001'],'foundation')

class RepoTests(unittest.TestCase):
    def test_manifest_files(self):
        m=json.loads((ROOT/'manifest.json').read_text())
        for x in [m['entrypoint'],m['runtime'],m['workbook'],m['curriculum'],*m['workflows'].values()]:self.assertTrue((ROOT/x).is_file(),x)
    def test_curriculum(self):
        with (ROOT/'curriculum/starter.csv').open(encoding='utf-8') as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),179); self.assertEqual(len({r['item_id'] for r in rows}),179)
        self.assertEqual(sum(r['type']=='word' for r in rows),161)
        self.assertEqual(sum(r['type']=='grammar' for r in rows),18)
        self.assertEqual([int(r['order']) for r in rows],list(range(1,180)))
        self.assertEqual(set(r['baseline'] for r in rows),{'unassessed'})
    def test_schema_formula_shape(self):
        spec=json.loads((ROOT/'install/workbook.json').read_text()); sheets=spec['sheets']
        self.assertEqual([s['name'] for s in sheets],['System','Knowledge','Practice_Log','Memory','Daily_Queue','Dashboard'])
        for s in sheets:
            formulas=list(s.get('formula_fill',{}).values())+list(s.get('seed_cells',{}).values())+[x for r in s.get('seed',[]) for x in r if isinstance(x,str) and x.startswith('=')]
            for formula in formulas:
                self.assertTrue(formula.startswith('='))
                stripped=re.sub(r'"[^"]*"','',formula)
                level=0
                for char in stripped:
                    level+=(char=='(')-(char==')');self.assertGreaterEqual(level,0,formula)
                self.assertEqual(level,0,formula)
    def test_batch_valid_structure(self):
        req=build(1001,'demo-id','demo-revision')['requests']
        self.assertTrue(all(len(x)==1 for x in req))
        self.assertEqual(len([x for x in req if 'addSheet' in x]),5)
        ids=[x['addSheet']['properties']['sheetId'] for x in req if 'addSheet' in x];self.assertNotIn(1001,ids);self.assertEqual(len(set(ids)),5)
        cells=[x['repeatCell'] for x in req if 'repeatCell' in x and 'userEnteredValue' in x['repeatCell']['cell']]
        self.assertEqual(len(cells),24) # 8 Knowledge + 2 Practice + 14 Memory
        for c in cells:self.assertEqual(c['range']['startRowIndex'],1)
        self.assertTrue(any(x['updateCells']['rows'][5]['values'][1]['userEnteredValue']=={'stringValue':'demo-revision'} for x in req if 'updateCells' in x and len(x['updateCells']['rows'])==25))

if __name__=='__main__': unittest.main()
