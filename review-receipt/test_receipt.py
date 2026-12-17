from receipt import check,signals,score
import unittest,json
from pathlib import Path
class Cases(unittest.TestCase):
    def setUp(self):self.m=json.loads(Path('model.json').read_text())
    def test_length(self):
        self.assertIsNone(signals('a '*59))
        self.assertEqual(len(signals('test '*60)),len(self.m['weights']))
    def test_missing(self):
        self.assertTrue(check('','missing',self.m)['next_step'].startswith('Request'))
    def test_scope(self):
        for d in ['editing','drafting']:self.assertTrue(check('',''+d,self.m)['next_step'].startswith('Check'))
    def test_on_boundary(self):
        s='The reviewer examined a paragraph. '*30
        self.m['cut']=score(signals(s),self.m)
        q=check(s,'none',self.m)
        self.assertTrue(q['next_step'].startswith('Ask privately'))
        self.assertNotIn('examined',json.dumps(q))
        self.m['cut']+=1
        self.assertTrue(check(s,'none',self.m)['next_step'].startswith('Continue'))
    def test_invalid(self):
        with self.assertRaises(ValueError):check('','other',self.m)
if __name__=='__main__':unittest.main()
