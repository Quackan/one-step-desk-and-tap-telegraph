import csv
from io import StringIO
import json
from tempfile import TemporaryDirectory
import unittest
from xml.etree.ElementTree import fromstring
from bridge import HERE, Path, inspect, normalize, read_rows, export, relation

P, Q, R = '10.9999/p', '10.9999/q', '10.9999/r'


class Checks(unittest.TestCase):
    def test_snapshot(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp)
            stats = export(HERE/'snapshot.csv',target)
            self.assertEqual(stats['all']['papers'],400)
            self.assertEqual(stats['all']['covered'],394)
            self.assertEqual(stats['2542-4653']['reports'],928)
            self.assertEqual(stats['2590-1990']['reports'],37)
            with (target/'citations.csv').open(encoding='utf8') as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),965)
            self.assertEqual(len({r['report'] for r in rows}),965)
            with (target/'queue.csv').open(encoding='utf8') as f:
                self.assertEqual(len(list(csv.DictReader(f))),6)
            html = (target/'index.html').read_text(encoding='utf8')
            self.assertNotIn('/*CORPUS*/',html)
            self.assertIn('10.21468/scipost.report.9814',html)

    def test_negative_controls(self):
        for kind, refs, expected in [('peer-review',{Q},'reverse link differs'),
                ('peer-review',set(),'reverse link differs'),
                ('peer-review',{P,Q},'reverse link differs'),
                ('journal-article',{P},'wrong type')]:
            index,tasks,stats=inspect({P:('a',{R})},{R:(kind,refs)})
            self.assertEqual(tasks[0][2],expected)
            self.assertFalse(index[P])
            self.assertEqual(stats['all']['covered'],0)
        self.assertEqual(inspect({P:('a',{R})},{})[1][0][2],'missing record')
        self.assertEqual(inspect({P:('a',set())},{R:('peer-review',{P})})[1][-1][2],'reverse only')

    def test_collisions(self):
        index,queue,m=inspect({P:('a',{R}),Q:('a',{R})},{R:('peer-review',{P})})
        self.assertEqual(len(queue),2)
        self.assertEqual(m['all']['reports'],0)
        with self.assertRaises(ValueError):
            read_rows(StringIO('record,kind,doi,links\npaper,a,10.9999/p,\npaper,a,10.9999/P,\n'))

    def test_fragment(self):
        self.assertEqual(normalize('https://doi.org/10.9999/P'),P)
        with self.assertRaises(ValueError):
            normalize('10.9999/<bad>')
        item=fromstring(relation(P))[0][0]
        self.assertEqual((item.text,item.attrib['relationship-type']),(P,'isReviewOf'))

    def test_mutations_on_real_edges(self):
        with (HERE/'snapshot.csv').open(encoding='utf8') as f:
            papers,reports=read_rows(f)
        for test in ['drop','type','retarget']:
            changed=reports.copy()
            subset=sorted(reports)[::5]
            for d in subset:
                if test=='drop':
                    del changed[d]
                elif test=='type':
                    changed[d]=('journal-article',reports[d][1])
                else:
                    changed[d]=('peer-review',{P})
            idx,queue,stats=inspect(papers,changed)
            self.assertEqual({r[1] for r in queue if r[1]},set(subset))
            self.assertEqual(stats['all']['reports'],len(reports)-len(subset))


if __name__=='__main__':
    unittest.main()

