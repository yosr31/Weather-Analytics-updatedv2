import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from data_validator import normalize_csv
class ValidatorTests(unittest.TestCase):
 def test_imputes_missing_and_rejects_invalid(self):
  raw=b'date,city,temp_c,humidity_pct,wind_kmh,precip_mm\n2024-01-01,A,20,50,10,0\n2024-01-02,B,,60,12,1\n2024-01-03,C,999,50,10,0\n'
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'v.csv'; report=normalize_csv(raw,str(out))
   self.assertEqual(report['valid_rows'],2);self.assertEqual(report['rejected_rows'],1);self.assertEqual(report['imputed_values'],1)
   self.assertEqual(len(out.read_text().splitlines()),3)
 def test_missing_required_column(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):normalize_csv(b'date,temp_c\n2024-01-01,20\n',str(Path(d)/'x.csv'))
if __name__=='__main__':unittest.main()
