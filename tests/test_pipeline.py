import csv, pathlib, unittest, json
R=pathlib.Path(__file__).resolve().parents[1]
def rows(p):
    with open(R/p,newline='') as f:return list(csv.DictReader(f))
class TestRouteSense(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(len(rows('data/original/deliveries_raw.csv')),120)
        self.assertEqual(len({r['delivery_id'] for r in rows('data/original/deliveries_raw.csv')}),120)
    def test_update_same_delivery(self):
        self.assertEqual(len([r for r in rows('data/processed/estimates_deduplicated.csv') if r['delivery_id']=='D-0042']),2)
    def test_original_preserved(self):
        self.assertEqual(len(rows('data/original/estimates_raw.csv'))-len(rows('data/processed/estimates_deduplicated.csv')),1)
    def test_sensitivity_invariance(self):
        tests=json.loads((R/'reports/sensitivity_tests.json').read_text())
        self.assertNotEqual(tests[0]['before']['mean_signed_error_minutes'],tests[0]['after']['mean_signed_error_minutes'])
        self.assertEqual(tests[1]['before'],tests[1]['after'])
        self.assertEqual(tests[2]['before'],tests[2]['after'])
if __name__=='__main__':unittest.main()
