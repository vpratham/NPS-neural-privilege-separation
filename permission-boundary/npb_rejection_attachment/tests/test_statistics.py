import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from statistics_tools import exact_mcnemar, wilson, clustered_difference


class StatisticsTests(unittest.TestCase):
    def test_exact_paired_and_intervals(self):
        self.assertEqual(exact_mcnemar(8,0),.0078125)
        self.assertEqual(exact_mcnemar(0,0),1)
        self.assertEqual(exact_mcnemar(2,2),1)
        self.assertLess(wilson(0,96)[1],.04)
        result=clustered_difference([('a',1),('b',1)])
        self.assertEqual(result['family_bootstrap_95_percentile'],[1,1])


if __name__=='__main__':
    unittest.main()
