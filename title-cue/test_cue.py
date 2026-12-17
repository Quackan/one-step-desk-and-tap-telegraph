import unittest, json
from pathlib import Path
from cue import clean,features,signal,intake
from local import fold
class Checks(unittest.TestCase):
    def setUp(self):self.m={'cut':.51,'weights':{'a new':1.2,'form':-.2}}
    def test_markup(self):
        self.assertEqual(clean('<b>Two</b> Studies &amp; Methods'),'two studies methods')
    def test_repetition(self):
        self.assertEqual(signal('a new form',self.m['weights']),signal('a new form a new form',self.m['weights']))
    def test_review(self):
        self.assertIn('second reading',intake('A new form for tests',self.m)['action'])
        self.assertIn('Ordinary',intake('a test of this form',self.m)['action'])
    def test_notices(self):
        for x in ['[Retracted] A new form for tests','a form']:self.assertIn('Not scorable',intake(x,self.m)['action'])
    def test_task(self):
        self.assertEqual(fold(clean('Learning at the library!')),fold(clean('learning at the library')))
    def test_counts(self):
        out=[]
        for f in ['local-scores.json','validation.json']:
            m=json.loads(Path(f).read_text())['pooled']
            out.append((m['tp']+m['fn'],m['fp']+m['tn']))
        self.assertEqual(out,[(1230,3679)]*2)
if __name__=='__main__':unittest.main()
