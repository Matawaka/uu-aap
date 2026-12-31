import json
import unittest

from replay import FIXTURE, identity, replay


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(FIXTURE.read_bytes())["receipts"]

    def test_published(self):
        self.assertEqual(len(self.rows), 9)
        self.assertEqual(replay(self.rows), [r["content_hash"] for r in self.rows])

    def test_stale_identity(self):
        self.rows[-1]["issuer"]["id"] += ":changed"
        with self.assertRaisesRegex(ValueError, "^identity$"):
            replay(self.rows)

    def test_unknown_parent(self):
        last = self.rows[-1]
        last["predecessor_receipt_hashes"] = ["sha256:" + "0" * 64]
        last["content_hash"] = identity(last)
        with self.assertRaisesRegex(ValueError, "^predecessor$"):
            replay(self.rows)

    def check_flag(self, kind, key, missing):
        # Stop at the mutated receipt so no descendant has a stale link.
        index = next(i for i, r in enumerate(self.rows) if r["receipt_type"] == kind)
        prefix = self.rows[:index + 1]
        replay(prefix)
        last = prefix[-1]
        self.assertIs(last["non_effects"][key], False)
        if missing:
            del last["non_effects"][key]
        else:
            last["non_effects"][key] = True
        last["content_hash"] = identity(last)
        with self.assertRaisesRegex(ValueError, "^non_effects$"):
            replay(prefix)

    def test_missing_intent_flag(self):
        self.check_flag("IntentReceipt", "action_performed", True)

    def test_expanded_permissions(self):
        self.check_flag("AuthorityReceipt", "permissions_expanded", False)


if __name__ == "__main__":
    unittest.main()
