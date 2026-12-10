"""Score independently written expected propositions on synthetic contract fixtures."""
import json
import sys
from semantic_report import analyze

EXPECTED={"ContractBenchmark.weakQuantifier":False,"ContractBenchmark.modelProof":False,
          "ContractBenchmark.goodQuantifier":True,"ContractBenchmark.goodModel":True}

def score(report):
    counts=dict(tp=0,tn=0,fp=0,fn=0,unknown=0)
    cases=[]
    for root,truth in EXPECTED.items():
        roots=[r for r in report["reports"] if r["root"]==root]
        events=[r for r in report["contracts"] if r["root"]==root]
        if len(roots)!=1 or not roots[0]["analysis_complete"] or len(events)!=1 or not isinstance(events[0]["definitionally_equal"],bool):
            label="unknown"
        else:
            observed=events[0]["definitionally_equal"]
            label=("tn" if observed else "fp") if truth else ("fn" if observed else "tp")
        counts[label]+=1
        cases.append(dict(root=root,expected_equality=truth,result=label))
    return dict(counts=counts,cases=cases,scope="synthetic contract fixtures only; no external accuracy estimate")

if __name__=="__main__":
    with open(sys.argv[1]) as f:r=analyze(f)
    s=score(r)
    print(json.dumps(s))
    assert s["counts"] == dict(tp=2,tn=2,fp=0,fn=0,unknown=0)
    assert {c["certificate"] for c in r["certificates"] if c["verdict"]=="certificate_dependency_policy_pass"}=={"quantifierWitness","modelWitness"}
