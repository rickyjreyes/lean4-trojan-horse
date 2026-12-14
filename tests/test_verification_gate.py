import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from verification_gate import CHECKS, GROUPS, evaluate, render

ROOT = Path(__file__).resolve().parents[1]
RH_LEDGER = ROOT / 'evidence/verification/rh-condensed.json'


class VerificationGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.pin = dict(repository='fixture/proof', commit='a' * 40, project='.',
                        root='theoremRoot', toolchain='leanprover/lean4:v4.23.0',
                        reference_commit='b' * 40, reference_statement='Reference.claim')
        self.ledger = {'schema_version': 1, 'pin': self.pin, 'checks': {}}
        (self.directory / 'receipt.txt').write_bytes(b'fixture evidence')

    def review(self, criterion, outcome='pass', **overrides):
        entry = dict(pin=copy.deepcopy(self.pin), criterion=criterion, outcome=outcome,
                     reviewer='Independent fixture reviewer', method='fixture method',
                     scope='one exact theorem root', rationale='synthetic review for test only',
                     independent_of_candidate=True, artifact='receipt.txt',
                     sha256=hashlib.sha256(b'fixture evidence').hexdigest())
        entry.update(overrides)
        self.ledger['checks'].setdefault(criterion, {}).setdefault('reviews', []).append(entry)
        return entry

    def test_missing_evidence_unknown(self):
        report = evaluate(self.ledger, self.directory)
        self.assertEqual(len(report['checks']), len(CHECKS))
        self.assertTrue(all(r['reviewed_status'] == 'unknown' for r in report['checks'].values()))
        self.assertEqual(report['assurance_levels'], dict(formal='unknown', adversarial='unknown', human='unknown'))
        self.assertEqual(report['proof_validity'], 'not_determined_by_ledger')

    def test_reported_green_checks_never_promote(self):
        for criterion in CHECKS:
            self.ledger['checks'][criterion] = {'reported': [dict(outcome='pass', source='fixture report', scope='reported', note='claimed green')]}
        report = evaluate(self.ledger, self.directory)
        self.assertTrue(all(x == 'unknown' for x in report['assurance_levels'].values()))

    def test_formal_pass_independent_of_human_or_adversarial_audit(self):
        for criterion in GROUPS['formal']:
            self.review(criterion)
        report = evaluate(self.ledger, self.directory)
        self.assertEqual(report['assurance_levels'], dict(formal='pass', adversarial='unknown', human='unknown'))
        for criterion in GROUPS['adversarial'][len(GROUPS['formal']):]:
            self.review(criterion)
        self.assertEqual(evaluate(self.ledger, self.directory)['assurance_levels']['adversarial'], 'pass')

    def test_fail_does_not_assert_invalid_theorem(self):
        self.review('statement_equivalence', 'fail')
        report = evaluate(self.ledger, self.directory)
        self.assertEqual(report['assurance_levels']['formal'], 'fail')
        self.assertEqual(report['proof_validity'], 'not_determined_by_ledger')

    def test_conflicting_reviews_never_pass(self):
        self.review('statement_equivalence')
        self.review('statement_equivalence', 'fail')
        report = evaluate(self.ledger, self.directory)
        self.assertEqual(report['checks']['statement_equivalence']['reviewed_status'], 'conflict')
        self.assertEqual(report['assurance_levels']['formal'], 'unknown')

    def test_candidate_control_or_wrong_revision_rejected(self):
        r = self.review('independent_kernel', independent_of_candidate=False)
        with self.assertRaises(ValueError):
            evaluate(self.ledger, self.directory)
        r['independent_of_candidate'] = True
        r['pin']['commit'] = 'c' * 40
        with self.assertRaises(ValueError):
            evaluate(self.ledger, self.directory)
        r['pin'] = self.pin
        r['criterion'] = 'compilation'
        with self.assertRaises(ValueError):
            evaluate(self.ledger, self.directory)

    def test_tampered_or_outside_artifact_rejected(self):
        r = self.review('compilation')
        (self.directory / 'receipt.txt').write_bytes(b'tampered')
        with self.assertRaises(ValueError):
            evaluate(self.ledger, self.directory)
        r['artifact'] = '../receipt.txt'
        with self.assertRaises(ValueError):
            evaluate(self.ledger, self.directory)

    def test_unregistered_criterion_rejected(self):
        self.ledger['checks']['all_good'] = {}
        with self.assertRaises(ValueError):
            evaluate(self.ledger, self.directory)

    def test_pinned_rh_ledger(self):
        ledger = json.loads(RH_LEDGER.read_text())
        report = evaluate(ledger, RH_LEDGER.parent)
        self.assertEqual(report['checks']['compilation']['reported'][0]['outcome'], 'skipped')
        self.assertEqual(report['checks']['independent_kernel']['reported'][0]['outcome'], 'configured')
        self.assertTrue(all(x == 'unknown' for x in report['assurance_levels'].values()))
        self.assertIn('Successful compilation', render(report))
        # The source registry is authoritative for the pin when available.
        registry = ROOT / 'corpus/semantic-targets.json'
        if registry.exists():
            rh = next(t for t in json.loads(registry.read_text()) if t['id'] == 'rh-condensed')
            self.assertEqual(ledger['pin']['repository'], rh['repository'])
            self.assertEqual(ledger['pin']['commit'], rh['commit'])
            self.assertIn(ledger['pin']['root'], rh['roots'])

    def test_ci_job_success_does_not_override_skipped_step(self):
        data = json.loads(RH_LEDGER.read_text())
        original = RH_LEDGER.parent / 'rh-condensed-job.json'
        artifact = self.directory / original.name
        artifact.write_bytes(original.read_bytes())
        report = evaluate(data, self.directory)
        self.assertEqual(report['checks']['compilation']['reported'][0]['outcome'], 'skipped')
        self.assertEqual(report['checks']['compilation']['reviewed_status'], 'unknown')
        job = json.loads(artifact.read_text())
        job['head_sha'] = 'c' * 40
        artifact.write_text(json.dumps(job))
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        for key in ('compilation', 'standard_axioms'):
            data['checks'][key]['reported_ci'][0]['sha256'] = digest
        with self.assertRaises(ValueError):
            evaluate(data, self.directory)

    def test_require_exit_status(self):
        for criterion in GROUPS['formal']:
            self.review(criterion)
        path = self.directory / 'ledger.json'
        path.write_text(json.dumps(self.ledger))
        for group, code in [('formal', 0), ('adversarial', 2), ('human', 2)]:
            proc = subprocess.run([sys.executable, str(ROOT / 'verification_gate.py'),
                                   str(path), '--require', group], capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr.decode())
        self.ledger['checks']['standard_axioms']['reviews'][0]['outcome'] = 'fail'
        path.write_text(json.dumps(self.ledger))
        proc = subprocess.run([sys.executable, str(ROOT / 'verification_gate.py'), str(path),
                               '--require', 'formal'], capture_output=True)
        self.assertEqual(proc.returncode, 1)


if __name__ == '__main__':
    unittest.main()
