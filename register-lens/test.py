import unittest
from lens import build,key,valid

class Coverage(unittest.TestCase):
    def test_issn(self):
        self.assertTrue(valid('2448-6132'))
        self.assertFalse(valid('2448-6133'))
        self.assertTrue(valid('2007-428X'))
        self.assertEqual(key('Ciência'),key('ciencia'))
    def test_ambiguous(self):
        r=[('MX','2448-6132')]
        a=['S1','A',['2448-6132','2007-428X'],'journal',1,[1,0,0,0]]
        self.assertEqual(build(r,[a,a])[0][r[0]],a)
        self.assertEqual(build(r,[a,['S2']+a[1:]])[1][r[0]],'ambiguous')
        self.assertEqual(build(r,[])[1][r[0]],'absent')
        self.assertEqual(build(r+[('MX','2007-428X')],[a])[0],{})
        self.assertEqual(build(r,[a[:4]+[0,[]]])[0],{})
        self.assertEqual(build(r,[a[:3]+['repository',100,[]]])[0],{})

if __name__=='__main__': unittest.main()
