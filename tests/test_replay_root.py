import json,sys,tempfile,unittest
from pathlib import Path
from bounded_replay import replay
class RootTests(unittest.TestCase):
    def test_wrong_root(self):
        rows=[dict(event="start",root="wrong"),dict(event="node",declaration="wrong",kind="theorem",type_dependencies=[],value_dependencies=[],metadata_dependencies=[]),dict(event="end",root="wrong",visited=1,analysis_errors=0)]
        command=[sys.executable,"-c","print("+repr("\n".join("TROJAN_JSON "+json.dumps(r) for r in rows))+")"]
        with tempfile.TemporaryDirectory() as d:
            result=replay(command,Path(d)/"a",(2,),expected_roots=["expected"])
            self.assertEqual(result["status"],"unknown")
            self.assertIn("unexpected audit roots",result["attempts"][0]["parse_error"])
