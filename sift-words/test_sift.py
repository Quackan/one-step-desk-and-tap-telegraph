import json,unittest,tempfile
from pathlib import Path
from sift import review,ROOT,score,features,rows,words,rates,cutoff

class TestSift(unittest.TestCase):
    def test_edges_and_newlines(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'partial.tsv'
            p.write_bytes(b'fragment\t0\tarxiv\tspinbot\n"one\n'+b'word '*60+b'"\t1\tarxiv\tspinbot\nfragment')
            a=list(rows(p))
            self.assertEqual(len(a),1)
            self.assertEqual(a[0][:3],(1,'arxiv','spinbot'))
            self.assertEqual(len(a[0][-1]),61)
    def test_once_per_cue(self):
        s,h=score(['red','red','red','bird'],{'red':2,'red bird':1})
        self.assertEqual(s,1.5)
        self.assertEqual(words('ABC 123 XY.'),['abc','xy'])
    def test_abstain(self):
        self.assertEqual(review('short sample')['status'],'abstain')
        self.assertEqual(review('qxwz '*70)['status'],'abstain')
    def test_tied_cutoff(self):
        self.assertEqual(cutoff(range(100)),98)
        r=rates([(0,.2),(0,.1),(1,.2),(1,.3)],.2)
        self.assertEqual((r['FP'],r['TP'],r['FNR']),(0,1,.5))
    def test_fresh(self):
        d=json.loads((ROOT/'report.json').read_text())['fresh']
        self.assertEqual(d['spinbot']['TP'],2928)
        self.assertEqual(d['spinnerchief']['FN'],2720)
if __name__=='__main__':unittest.main()
