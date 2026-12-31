"""Replay byte-identical full Core fixtures through Python and the JS CLI."""
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from replay import CORE, FIXTURE, identity, replay


def rebuild(rows):
    replacements = {}
    for i, original in enumerate(rows):
        # Rewrite all exact hash values, including assertions and payload links.
        encoded = json.dumps(original)
        for old, new in replacements.items():
            encoded = encoded.replace(json.dumps(old), json.dumps(new))
        row = rows[i] = json.loads(encoded)
        old = original["content_hash"]
        row["content_hash"] = replacements[old] = identity(row)
    changed = {old for old, new in replacements.items() if old != new}
    if any(old in json.dumps(rows) for old in changed):
        raise AssertionError("stale reference")


class SharedTest(unittest.TestCase):
    def compare(self, kind=None, reason=None, expected_python="accepted"):
        data = json.loads(FIXTURE.read_bytes())
        rows = data["receipts"]
        self.assertEqual(len(rows), 9)
        if kind in ("responsibility", "neither", "coordination_only_gap"):
            auth = next(r for r in rows if r["receipt_type"] == "AuthorityReceipt")
            if kind == "responsibility":
                auth.update(
                    receipt_type="ResponsibilityReceipt",
                    assertions={"responsibility_bound": True},
                    payload={"basis": "preexisting_test_responsibility"},
                    non_effects=dict.fromkeys(("authority_expanded", "permissions_expanded",
                                               "action_performed", "liability_established"), False),
                )
            else:
                targets = {"CoordinationReceipt"}
                if kind == "neither":
                    rows.remove(auth)
                    targets.add("ActionPermit")
                for row in rows:
                    if row["receipt_type"] in targets:
                        row["predecessor_receipt_hashes"].remove(auth["content_hash"])
                if kind == "neither":
                    self.assertNotIn(auth["content_hash"], json.dumps(rows))
            rebuild(rows)
        elif kind in ("missing_coordination", "frontier_mismatch"):
            permit = next(r for r in rows if r["receipt_type"] == "ActionPermit")
            if kind == "missing_coordination":
                coordination = next(r for r in rows if r["receipt_type"] == "CoordinationReceipt")
                permit["predecessor_receipt_hashes"].remove(coordination["content_hash"])
            else:
                revision = "git:example/mismatched@" + "c" * 40
                self.assertNotEqual(permit["frontier"]["revision"], revision)
                permit["frontier"]["revision"] = revision
            rebuild(rows)
        elif kind:
            flags = next(r for r in rows if r["receipt_type"] == kind)["non_effects"]
            if kind == "IntentReceipt":
                self.assertIs(flags.pop("action_performed"), False)
            else:
                self.assertIs(flags["permissions_expanded"], False)
                flags["permissions_expanded"] = True
            rebuild(rows)
        seen = set()
        for row in rows:
            self.assertEqual(identity(row), row["content_hash"])
            self.assertTrue(set(row["predecessor_receipt_hashes"]) <= seen)
            seen.add(row["content_hash"])

        with tempfile.TemporaryDirectory() as tmp:
            for name in ("validate-core.js", "receipt-envelope.schema.json"):
                shutil.copyfile(CORE / name, Path(tmp) / name)
            path = Path(tmp) / FIXTURE.name
            raw = json.dumps(data, separators=(",", ":")).encode()
            path.write_bytes(raw)
            result = subprocess.run(["node", "validate-core.js"], cwd=tmp,
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(path.read_bytes(), raw)
            try:
                replay(json.loads(raw)["receipts"])
                py = "accepted"
            except ValueError as exc:
                py = str(exc)
            js = next((s for s in result.stderr.splitlines() if s.startswith("Error:")), "")
            print(kind or "baseline", hashlib.sha256(raw).hexdigest(), py, js or result.returncode)
            self.assertEqual(py, expected_python)
            if kind == "responsibility":
                # validateChain finishes before the CLI runs its own negative controls.
                self.assertIn("PASS positive: " + data["fixture_id"], result.stdout)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("TypeError: Cannot read properties of undefined", result.stderr)
                self.assertIn("receipt.non_effects.permissions_expanded = true", result.stderr)
            elif reason:
                self.assertNotIn("PASS positive:", result.stdout)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(reason, js)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("PASS positive:", result.stdout)

    def test_responsibility(self):
        self.compare("responsibility")

    def test_neither(self):
        self.compare("neither", "CoordinationReceipt missing required predecessor type: "
                     "one of AuthorityReceipt, ResponsibilityReceipt", "missing_prerequisite")

    def test_coordination_only_gap(self):
        self.compare("coordination_only_gap", "CoordinationReceipt missing required predecessor type: "
                     "one of AuthorityReceipt, ResponsibilityReceipt", "accepted")

    def test_baseline(self):
        self.compare()

    def test_intent(self):
        self.compare("IntentReceipt", "missing required non_effect action_performed", "non_effects")

    def test_authority(self):
        self.compare("AuthorityReceipt", "non_effect permissions_expanded must be exactly false", "non_effects")

    def test_missing_coordination(self):
        self.compare("missing_coordination", "missing required predecessor type: one of CoordinationReceipt",
                     expected_python="missing_coordination")

    def test_frontier_mismatch(self):
        self.compare("frontier_mismatch", "ActionPermit prerequisite frontier mismatch",
                     expected_python="frontier_mismatch")


if __name__ == "__main__":
    unittest.main()
