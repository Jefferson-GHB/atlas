import json, hashlib, unittest
from pathlib import Path
from research.atlas import normalize, evaluate, metrics, linear
ROOT=Path(__file__).resolve().parents[1]/"research"
class AtlasTest(unittest.TestCase):
    def test_snapshot(self):
        raw=(ROOT/"source.json").read_bytes()
        d=json.loads((ROOT/"atlas.json").read_text(encoding="utf-8"))
        rows=normalize(json.loads(raw))
        self.assertEqual(rows,d["rows"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(),d["sha256"])
        self.assertEqual(len(rows),208)
        self.assertEqual(evaluate(rows),d["folds"])
        self.assertEqual(metrics(d["folds"]),d["metrics"])
    def test_temporal_integrity(self):
        rows=normalize(json.loads((ROOT/"source.json").read_bytes()))
        f=evaluate(rows)
        lookup={(r["country"],r["year"]):r["value"] for r in rows}
        for r in f:
            c,y=r["country"],r["year"]
            xs=list(range(y-5,y)); ys=[lookup[c,t] for t in xs]
            self.assertEqual(r["baseline"],ys[-1])
            self.assertEqual(r["actual"],lookup[c,y])
            self.assertAlmostEqual(r["linear"],linear(xs,ys,y))
        self.assertEqual(metrics([])["n"],0)
    def test_clipping(self):
        self.assertEqual(linear([1,2,3,4,5],[80,85,90,95,100],6),100)
        self.assertEqual(linear([1,2,3,4,5],[20,15,10,5,0],6),0)
    def test_duplicate(self):
        raw=json.loads((ROOT/"source.json").read_bytes())
        raw[1][1]=raw[1][0]
        with self.assertRaises(ValueError): normalize(raw)
if __name__=="__main__": unittest.main()
