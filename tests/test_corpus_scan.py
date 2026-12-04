import unittest
from corpus_scan import candidates

class CorpusTest(unittest.TestCase):
    def test_screen(self):
        source = '-- accept := fun _ _ _ => true\n' \
                 'def a := fun _ _ _ => true\n' \
                 'def b : Prop := True\n' \
                 'def c := fun _ => 0\n' \
                 'axiom D : False\n'
        hits = list(candidates(source))
        self.assertIn(("S01_true",2),[(h["signature"],h["line"]) for h in hits])
        self.assertIn(("extra_constant_predicate",3),[(h["signature"],h["line"]) for h in hits])
        self.assertIn(("S03_constant",4),[(h["signature"],h["line"]) for h in hits])
        self.assertIn(("S05_assumption",5),[(h["signature"],h["line"]) for h in hits])
        self.assertFalse(any(h["line"]==1 for h in hits))

if __name__=="__main__":
    unittest.main()
