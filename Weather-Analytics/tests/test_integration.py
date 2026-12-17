import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from benchmark_runner import benchmark, ROOT
class IntegrationTests(unittest.TestCase):
 def test_all_four_engines_match(self):
  result=benchmark(ROOT/'datasets/validated_weather.csv',(2,4),1)
  self.assertEqual(result['correctness'],'PASS')
  self.assertEqual(len(result['runs']),6)
  self.assertTrue(all(x['correct'] for x in result['runs']))
if __name__=='__main__':unittest.main()
