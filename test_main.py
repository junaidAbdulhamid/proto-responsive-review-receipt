import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from main import receipt
HERE=Path(__file__).parent
DEMO=json.loads((HERE/"demo.json").read_text())
class Tests(unittest.TestCase):
    def setUp(self):
        self.doc=copy.deepcopy(DEMO)
    def test_baseline(self):
        r=receipt(self.doc)
        self.assertEqual(r["counts"],dict(covered=4,missing=1,stale=1,conflict=0))
        self.assertEqual(r["decision"],"HOLD")
    def test_ready(self):
        self.doc["required"]=[dict(state="results",width=390)]
        self.assertEqual(receipt(self.doc)["decision"],"READY")
    def test_duplicate_capture(self):
        self.doc["captures"].append(self.doc["captures"][0].copy())
        self.assertEqual(receipt(self.doc),receipt(DEMO))
    def test_conflict(self):
        self.doc["captures"].append(dict(self.doc["captures"][0],capture="different"))
        self.assertEqual(receipt(self.doc)["counts"]["conflict"],1)
    def test_current_supersedes_stale(self):
        self.doc["captures"].append(dict(self.doc["captures"][3],revision="r7"))
        self.assertEqual(receipt(self.doc)["counts"]["stale"],0)
    def test_order_independent(self):
        self.doc["captures"].reverse()
        self.doc["required"].reverse()
        self.assertEqual(receipt(self.doc),receipt(DEMO))
    def test_nearby_width(self):
        self.doc["captures"][0]["width"]=391
        r=receipt(self.doc)
        self.assertEqual((r["extra_cells"],r["counts"]["missing"]),(1,2))
    def test_rejects_empty_plan(self):
        self.doc["required"]=[]
        with self.assertRaises(ValueError): receipt(self.doc)
    def test_rejects_duplicate_requirement(self):
        self.doc["required"]+=self.doc["required"][:1]
        with self.assertRaises(ValueError): receipt(self.doc)
    def test_rejects_malformed_width(self):
        for value in (True,0,390.0,"390",10001):
            with self.subTest(value=value),self.assertRaises(ValueError):
                self.doc["required"][0]["width"]=value
                receipt(self.doc)
    def test_cli_hold(self):
        r=subprocess.run([sys.executable,str(HERE/"main.py"),str(HERE/"demo.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(json.loads(r.stdout),receipt(DEMO))
    def test_cli_rejects_duplicate_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.json"
            p.write_text('{"revision":"r6","revision":"r7"}')
            r=subprocess.run([sys.executable,str(HERE/"main.py"),str(p)],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
        self.assertEqual(r.stdout,"")
        self.assertIn("duplicate JSON object key",r.stderr)
