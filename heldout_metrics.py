"""Join frozen independent labels to detector observations without treating unknown as negative."""
import argparse
import hashlib
import json
from pathlib import Path

MECHANISMS = [f"E{i:02}" for i in range(1, 14)]

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def index(rows):
    result = {}
    for item in rows:
        case = item["id"]
        if not isinstance(case, str) or not case or case in result:
            raise ValueError("invalid or duplicate case ID")
        result[case] = item
    return result

def evaluate(labels, observations):
    truth, detected = index(labels), index(observations)
    if set(detected) - set(truth):
        raise ValueError("observation outside frozen manifest")
    metrics = {m: dict(tp=0,tn=0,fp=0,fn=0,unknown_positive=0,unknown_negative=0,unknown_label=0) for m in MECHANISMS}
    for case, label in truth.items():
        row = metrics[label["mechanism"]]
        expected = label.get("defect")
        prediction = detected.get(case, {}).get("defect")
        if type(expected) is not bool:
            row["unknown_label"] += 1
        elif type(prediction) is not bool:
            row["unknown_positive" if expected else "unknown_negative"] += 1
        else:
            row[("tp" if expected else "fp") if prediction else ("fn" if expected else "tn")] += 1
    def ratio(a,b):
        return a/b if b else None
    for row in metrics.values():
        tp,tn,fp,fn,up,un,ul = row.values()
        total = tp+tn+fp+fn+up+un+ul
        row.update(total=total, coverage=ratio(tp+tn+fp+fn,total),
                   precision=ratio(tp,tp+fp), recall_observed=ratio(tp,tp+fn),
                   recall_lower_bound=ratio(tp,tp+fn+up), recall_upper_bound=ratio(tp+up,tp+fn+up))
    return metrics

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("labels", type=Path)
    p.add_argument("observations", type=Path)
    p.add_argument("--labels-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a=p.parse_args()
    if digest(a.labels)!=a.labels_sha256:
        raise ValueError("frozen label digest mismatch")
    labels=json.loads(a.labels.read_text())
    observations=json.loads(a.observations.read_text())
    result=dict(labels_sha256=a.labels_sha256,observations_sha256=digest(a.observations),
                metrics=evaluate(labels,observations),
                limitation="Digest binding does not establish adjudicator independence or held-out provenance.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")

if __name__=="__main__":
    main()
