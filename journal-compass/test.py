import unittest,json
from scan import check,host,rubric,FIELDS

class Tests(unittest.TestCase):
    book=[dict(title='Élan Studies',id='ES',issns=['0000-0000'],urls=['https://press.example'])]
    def test_boundaries(self):
        for u in ['https://press.example@other.example','http://press.example:8888','file:///press.example','https://é.example','https://press.example\\other.example']:
            self.assertIsNone(host(u))
        self.assertEqual(host('https://PRESS.example./j'),'press.example')
    def test_clone_and_migration(self):
        for domain in ('press.example.other.example','newpress.example'):
            a=check(self.book,dict(url='https://'+domain,title='Elan studies'))
            self.assertTrue(a['verdict'].startswith('possible'))
            self.assertEqual(a['consensus']['assessment'],'insufficient evidence')
    def test_ambiguous(self):
        x=dict(url='https://press.example',title='Elan Studies')
        self.assertEqual(check(self.book*2,x)['verdict'],'manual review')
        self.assertEqual(check(self.book,x)['verdict'],'listed host only')
        x.update(issn='0000-0000',title='Another publication')
        self.assertEqual(check(self.book,x)['verdict'],'manual review')
    def test_rubric(self):
        from itertools import product
        for values in product(('yes','no','unknown'),repeat=5):
            data={k:dict(finding=v,source='fictional case',reason='test') for k,v in zip(FIELDS,values)}
            answer=rubric(data)['assessment']
            self.assertEqual(answer.startswith('pattern supported'),values[0]=='yes' and 'yes' in values[1:])
        self.assertEqual(rubric({'interest':{'finding':'yes'}})['criteria']['interest']['finding'],'unknown')

if __name__=='__main__':
    unittest.main()
