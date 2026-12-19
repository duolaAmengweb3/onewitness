from verify import *
import unittest, copy
base=json.loads((ROOT/'evidence/run.json').read_text())
rows=base['rows']
class Tests(unittest.TestCase):
    def test_duplicates_cannot_cover(self):
        for r in rows:
            action=CASES[r['package']][0]
            for i in [1,10,100]:
                evidence=[r['smoke']]*i
                self.assertEqual('REVIEW',decision(action,action,r['smoke'],evidence[-1]))
    def test_wrong_method(self):
        self.assertEqual(decision('capture','switch',rows[0]['smoke'],rows[0]['extra']),'REVIEW')
    def test_withdraw(self):
        self.assertEqual(decision('switch','switch',rows[0]['smoke'],None),'REVIEW')
    def test_stale(self):
        for k in ('artifact','proof','version','decision','extra'):
            bad=copy.deepcopy(rows[1]);bad[k]=rows[2][k]
            with self.assertRaises(AssertionError):check(bad,base['book'])
    def test_unrelated(self):
        for x in json.loads((ROOT/'evidence/stress.json').read_text())[24:]:
            self.assertEqual(decision(x['meko'],'unsupported',rows[0]['smoke'],None),'REVIEW')
if __name__=='__main__':unittest.main()
