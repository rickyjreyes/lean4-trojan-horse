import json
import sys
from pathlib import Path

r = json.loads(Path(sys.argv[1]).read_text())
reports = {x["root"]: x for x in r["reports"]}
assert len(reports) == 8
assert all(x["analysis_complete"] for x in reports.values())
cert = reports["Fixtures.certified"]
for n in ("Fixtures.hiddenAccept", "Fixtures.aliasAccept", "Fixtures.wrappedAccept"):
    assert any(f["declaration"] == n and f["rule"] == "constant_true" and f["dependency_path"]
               for f in cert["findings"]), n
assert "Fixtures.missingMath" in reports["Fixtures.viaAxiom"]["unapproved_axioms"]
assert reports["Fixtures.viaAxiom"]["unapproved_axiom_paths"]["Fixtures.missingMath"]
assert any(f["rule"] == "empty_or_false_premise" and f["declaration"] == "Fixtures.vacuous"
           for f in reports["Fixtures.vacuous"]["findings"])
assert any(f["rule"] == "conclusion_present_as_premise" and f["declaration"] == "Fixtures.assumed"
           for f in reports["Fixtures.assumed"]["findings"])
# A negated conclusion is split into a premise and `False` before the reduced comparison, so the
# circular premise of `assumedNegation` is caught only by the comparison with the unreduced type.
assert any(f["rule"] == "conclusion_present_as_premise" and f["declaration"] == "Fixtures.assumedNegation"
           for f in reports["Fixtures.assumedNegation"]["findings"])
assert sum(f["rule"] == "conclusion_present_as_premise" and f["declaration"] == "Fixtures.assumed"
           for f in reports["Fixtures.assumed"]["findings"]) == 1
assert not any(f["rule"] == "conclusion_present_as_premise"
               for f in reports["Fixtures.negationValid"]["findings"])
assert not any(f["rule"] == "constant_true" and f["declaration"] == "Fixtures.realPredicate"
               for f in reports["Fixtures.valid"]["findings"])
assert any(f["rule"] == "reflexive_equality_predicate" and f["declaration"] == "Fixtures.reflexiveAccept"
           for f in reports["Fixtures.disguised"]["findings"])
assert r["contracts"] == [{"event":"contract","root":"Fixtures.valid","definitionally_equal":True}]
assert len(r["counterexamples"]) == 1 and r["counterexamples"][0]["checked"] is True
print("All semantic fixtures passed")
