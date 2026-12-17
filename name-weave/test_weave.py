from weave import weave
import unittest
def example(first,co,org='',block='k park'):
    return dict(block=block,first=first,middle='',last='park',org=[org] if org else [],co=co,venue='',year=2021,title=[])
class Tests(unittest.TestCase):
    def test_homonym(self):
        out=weave({'s1':example('kora',['b'],'A'),'s2':example('kora',['c'],'B')})
        self.assertEqual(len(set(out['group'].values())),2)
    def test_overlap(self):
        out=weave({'s1':example('kora',['person1'],'A'),'s2':example('kora',['person1'],'B')})
        self.assertEqual(out['links'],[['s1','s2','collaborator']])
    def test_block(self):
        self.assertFalse(weave({'s1':example('kat',[],'A'),'s2':example('kay',[],'A')})['links'])
    def test_input_order(self):
        d={'s1':example('kora',['person1'],'A'),'s2':example('kora',['person1'],'B'),'s3':example('kora',['person2'],'B')}
        r=weave(d)
        self.assertEqual(r,weave(dict(reversed(list(d.items())))))
        self.assertEqual(len(set(r['group'].values())),1)
if __name__=='__main__':unittest.main()
