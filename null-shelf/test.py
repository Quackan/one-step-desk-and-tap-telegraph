from registry import *
import unittest
class Replay(unittest.TestCase):
    def setUp(self):
        self.rows=read('registry.jsonl')
    def test_counts(self):
        a=self.rows
        validate(a)
        self.assertEqual(report(a),dict(A=[0,6],E=[6,22],G=[1,4],H=[6,3]))
        self.assertEqual(sum(x<y for x,y in report([r for r in a if r['kind']!='Software']).values()),3)
    def test_rejected(self):
        for changes in [{'field':'X'},{'url':'https://zenodo.org.invalid/'},{'title':'Editorial'},
                        {'doi':'10.invalid/abc'}]:
            with self.assertRaises(ValueError): validate([{**self.rows[0],**changes}])
        with self.assertRaises(ValueError):validate(self.rows+self.rows[:1])
        with self.assertRaises(ValueError):validate(self.rows+[{**self.rows[0],'doi':'10.5281/zenodo.0','title':'No impact on attendance'}])
    def test_catalog(self):
        build(self.rows)
        doc=Path('index.html').read_text(encoding='utf8')
        self.assertEqual(doc.count('<article '),len(self.rows))
        for x in self.rows:self.assertIn('https://doi.org/'+x['doi']+'"',doc)
if __name__=='__main__':unittest.main()
