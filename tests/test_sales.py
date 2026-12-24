from pathlib import Path
import csv, tempfile, sys, unittest, itertools
ROOT = Path(__file__).resolve().parents[1] / "b2b-icp"
sys.path.insert(0, str(ROOT / "scripts"))
from qualify import run, assess, FIELDS

class Sales(unittest.TestCase):
    def test_sample(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "test.csv"
            run(ROOT / "assets/example.csv",out)
            with out.open(encoding="utf-8-sig") as f:
                self.assertEqual([(r["fit"], r["stage"]) for r in csv.DictReader(f)],
                                 [("100","目标账户"), ("80","早期有效商机"), ("80","暂停"), ("55","需求核实")])
            with self.assertRaises(FileExistsError):
                run(ROOT / "assets/example.csv",out)

    def test_gate(self):
        for flags in itertools.product("01?", repeat=9):
            w,s,i,t,p,o,f,n,b = flags
            r = assess(dict(zip(FIELDS,["org","use",*flags,"source"])))
            self.assertEqual(r["stage"] == "早期有效商机",
                             w == p == o == f == n == "1" and b == "0" and i != "0")
            if "0" in [w,i,p,f] or b == "1":
                self.assertEqual(r["stage"],"暂停")
            self.assertTrue(0 <= r["fit"] <= r["coverage"] <= 100)

    def test_evidence(self):
        for ev in ["","待补充","?"]:
            with self.assertRaises(ValueError):
                assess(dict(zip(FIELDS,["org","use",*"111111110",ev])))
