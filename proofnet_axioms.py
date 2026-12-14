"""Check printed assumptions of the six ProofNet development certificates."""
from pathlib import Path
import re
import sys

EXPECTED = {'residueCarrier', 'residueProduct', 'controlTransport', 'controlTrue',
            'decreasingWitness', 'decreasingAllowed'}
STANDARD = {'Classical.choice', 'propext', 'Quot.sound'}


def check(log):
    reports = {}
    for name, body in re.findall(
            r"^'([A-Za-z]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])$",
            log, re.M):
        if name in reports:
            raise ValueError('duplicate report: ' + name)
        reports[name] = {x.strip() for x in body.split(',') if x.strip()}
    if set(reports) != EXPECTED:
        raise ValueError('unexpected certificate set: ' + str(set(reports) ^ EXPECTED))
    for name, axioms in reports.items():
        if axioms - STANDARD:
            raise ValueError(name + ': unexpected axioms ' + str(axioms - STANDARD))


if __name__ == '__main__':
    check(Path(sys.argv[1]).read_text())
