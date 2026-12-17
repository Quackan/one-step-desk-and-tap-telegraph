import unittest
from audit import action
from pairproof import index,verify,match,read,HERE,fragment,NS,ET
from benchmark import evaluate

def r(d,t,a=('one','two'),year=2023):return dict(doi=d,title=t,families=a,year=year)
def status(left,right):
    return action("p","j",dict(type="posted-content",relation=left),dict(type="journal-article",relation=right))["status"]
def edge(k,d):return {k:[{"id-type":"doi","id":d}]}
title="Déjà vu at the orchard"
class Checks(unittest.TestCase):
    def test_versions(self):
        g=index(match(dict(preprints=[r("p1",title),r("p2",title)],articles=[r("a","Deja vu at the orchard")])))
        self.assertEqual(verify(g),2)
        self.assertEqual(g["hasPreprint"],{"a":["p1","p2"]})
    def test_hold(self):
        for targets in ([],[r("j",title,())],[r("j",title,year=2002)],[r("a",title),r("b",title)]):
            g=index(match(dict(preprints=[r("p",title)],articles=targets)))
            self.assertEqual(verify(g),0)
    def test_terms(self):
        x=" based scheduling for a district cooling system with multiple buildings"
        data=dict(preprints=[r("p","DNN"+x)],articles=[r("j","GNN"+x)])
        self.assertEqual(len(index(match(data,False))["hasPreprint"]),1)
        self.assertEqual(match(data)[0]["reason"],"changed technical terms")
    def test_existing(self):
        a=edge("is-preprint-of","j");b=edge("has-preprint","p")
        self.assertIn('no action',status(a,b))
        self.assertIn('one side',status(a,{}))
        self.assertIn('other preprints',status({},edge("has-preprint","p2")))
        self.assertIn('conflicting',status(edge("is-preprint-of","j2"),b))
        self.assertIn('both absent',status({},{}))
    def test_escape(self):
        node=ET.fromstring(fragment("10.1000/a&b")).find(".//{"+NS+"}intra_work_relation")
        self.assertEqual(node.text,"10.1000/a&b")
    def test_snapshot(self):
        record=read(HERE/"metrics.json")
        self.assertEqual(evaluate('validation-'),record["validation"])
        self.assertEqual(evaluate(),record["development"])
        self.assertEqual(evaluate(guard=False),record["original"])
if __name__=='__main__':unittest.main()
