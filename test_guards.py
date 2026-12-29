"""Three inputs for every guard: already correct, nothing to find, checker unavailable.
Each 'before' test passes only if the old guard still shows the bug. Run: python3 -m unittest -v"""
import unittest
from guards import accents, fail_open, finding_schema as fs

def down(_answer):
    raise TimeoutError("model unavailable")

class AlreadyCorrect(unittest.TestCase):
    def test_before_turns_a_right_answer_wrong(self):
        self.assertFalse(accents.final_verdict(True, "Café", "café", accents.missing_accent_before))
    def test_after_keeps_a_right_answer(self):
        self.assertTrue(accents.final_verdict(True, "Café", "café", accents.missing_accent_after))
    def test_after_still_catches_what_the_guard_is_for(self):
        for attempt in ("cafe", "Cafe"):
            self.assertFalse(accents.final_verdict(True, attempt, "café", accents.missing_accent_after))

class NothingToFind(unittest.TestCase):
    def test_before_makes_the_true_answer_impossible(self):
        self.assertFalse(fs.allows(fs.BEFORE, {"findings": []}))
    def test_after_can_say_nothing_was_found(self):
        self.assertTrue(fs.allows(fs.AFTER, {"status": "none_found", "findings": []}))
    def test_after_still_catches_a_missing_list(self):
        self.assertFalse(fs.allows(fs.AFTER, {}))

class CheckerUnavailable(unittest.TestCase):
    def test_before_reports_an_outage_as_a_pass(self):
        self.assertEqual(fail_open.check_before("x", down), fail_open.check_before("x", lambda _: True))
    def test_after_says_it_did_not_check(self):
        skipped = []
        self.assertEqual(fail_open.check_after("x", down, skipped.append), {"accepted": True, "status": "not_checked"})
        self.assertEqual(len(skipped), 1)

if __name__ == "__main__":
    unittest.main()
