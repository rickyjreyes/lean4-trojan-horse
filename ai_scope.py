"""Provenance-gated source scope. Authorship is documented, not inferred from code style."""
import json
from pathlib import Path
import re

DEFAULT = Path(__file__).parent / "corpus/ai-targets.json"


def load_targets(path=DEFAULT):
    rows = json.loads(Path(path).read_text())["targets"]
    seen = set()
    for row in rows:
        key = (row["repository"], row["commit"])
        if (key in seen or row["repository"].split("/")[0].lower() == "rickyjreyes"
                or row["authorship"] != "reported_ai_generated"
                or not re.fullmatch("[0-9a-f]{40}", row["commit"])
                or not row["includes"] or not row["evidence"]):
            raise ValueError("invalid AI provenance record: " + str(key))
        for item in row["evidence"]:
            if not re.fullmatch("[0-9a-f]{40}", item["blob"]) or not item["path"]:
                raise ValueError("invalid provenance blob")
        seen.add(key)
    return rows


def target_for(repository, commit, registry=DEFAULT):
    matches = [row for row in load_targets(registry)
               if (row["repository"], row["commit"]) == (repository, commit)]
    if len(matches) != 1:
        raise ValueError("repository/commit is not in the AI-generated source registry")
    return matches[0]


def selected(path, target):
    parts = path.split("/")
    if (any(part.lower() in {"challenge", "comparatorchallenges", "scripts", "tests", "test"}
            for part in parts[:-1]) or parts[-1].lower() in {"challenge.lean", "challenges.lean"}):
        return False
    return any(path == prefix or path.startswith(prefix.rstrip("/") + "/")
               for prefix in target["includes"])


def verify_evidence(root, commit, target):
    from corpus_scan import git
    for item in target["evidence"]:
        actual = git(root, "rev-parse", commit + ":" + item["path"]).decode().strip()
        if actual != item["blob"]:
            raise ValueError("provenance blob mismatch: " + item["path"])


if __name__ == "__main__":
    print("value=" + json.dumps({"include": [
        {"repository": x["repository"], "commit": x["commit"]}
        for x in load_targets()]}))
