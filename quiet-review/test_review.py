import json, unittest
from review import BANDS, HERE, ci, review, decide, extract, risk, audit

class TestReview(unittest.TestCase):
    def setUp(self):
        self.m=json.loads((HERE/'model.json').read_text())
    def test_bounds(self):
        for n,band in [(49,None),(50,0),(149,0),(150,1),(249,1),(250,2),(500,2),(501,None)]:
            t='result '*n
            if band is None:self.assertEqual(review(t,self.m)['result'],'abstain')
            else:self.assertEqual(extract(t)[0],BANDS[band])
    def test_reference_rank_is_conservative_at_ties(self):
        b,v=extract('A real sample. '*40)
        val=risk(v,self.m)
        self.m['calibration'][b]=[val]*120
        self.assertEqual(decide(b,v,self.m),1.0)
        self.m['calibration'][b]=[val-1]*120
        self.assertAlmostEqual(decide(b,v,self.m),1/121)
    def test_confusion_counts(self):
        a=audit([(0,True),(0,False),(1,False),(1,True),(1,True)])
        self.assertEqual((a['FP'],a['TP'],a['human_flag_rate']),(1,2,.5))
        self.assertTrue(ci(0,100)[1]>0)
    def test_audit_totals(self):
        r=json.loads((HERE/'audit.json').read_text())
        for k in ('TP','TN','FP','FN','human','generated'):
            self.assertEqual(r['tested'][k],sum(row[k] for row in r['by_length'].values()))
        self.assertEqual(sum(r['titles_per_split']),10000)
        self.assertEqual(r['tested']['FP'],12)
if __name__=='__main__':unittest.main()
