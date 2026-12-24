import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "b2b-icp" / "scripts"))
import unittest

from pilot import classify


def make_row(**overrides):
    row = {
        "workflow": "?",
        "sample": "?",
        "access": "?",
        "owner": "?",
        "feedback": "?",
        "retest": "?",
        "blocker": "?",
        "buying": "?",
    }
    row.update(overrides)
    return row


class TestClassify(unittest.TestCase):
    def test_valid_pilot_opportunity(self):
        row = make_row(
            workflow="1",
            sample="1",
            access="1",
            owner="1",
            feedback="1",
            retest="1",
            blocker="0",
        )
        self.assertEqual(classify(row), "有效共测机会")

    def test_pause_when_any_required_gate_is_zero(self):
        for gate in ("workflow", "sample", "access", "feedback"):
            with self.subTest(gate=gate):
                row = make_row(
                    workflow="1",
                    sample="1",
                    access="1",
                    owner="1",
                    feedback="1",
                    retest="1",
                    blocker="0",
                )
                row[gate] = "0"
                self.assertEqual(classify(row), "暂停")

    def test_pause_when_blocker_is_one(self):
        row = make_row(
            workflow="1",
            sample="1",
            access="1",
            owner="1",
            feedback="1",
            retest="1",
            blocker="1",
        )
        self.assertEqual(classify(row), "暂停")

    def test_pause_overrides_owner_or_feedback_and_candidate_defaults(self):
        self.assertEqual(classify(make_row(blocker="1")), "暂停")
        self.assertEqual(classify(make_row(owner="1", blocker="1")), "暂停")
        self.assertEqual(classify(make_row(feedback="1", workflow="0")), "暂停")

    def test_pending_verification_when_blocker_is_unknown(self):
        row = make_row(
            workflow="1",
            sample="1",
            access="1",
            owner="1",
            feedback="1",
            retest="1",
            blocker="?",
        )
        self.assertEqual(classify(row), "共测待核实")

    def test_pending_verification_when_owner_or_feedback_is_one(self):
        cases = [
            make_row(owner="1", blocker="0"),
            make_row(feedback="1", blocker="?"),
            make_row(
                workflow="1",
                sample="1",
                access="1",
                owner="1",
                feedback="1",
                retest="?",
                blocker="0",
            ),
            make_row(
                workflow="1",
                sample="1",
                access="1",
                owner="0",
                feedback="1",
                retest="1",
                blocker="0",
            ),
            make_row(
                workflow="1",
                sample="1",
                access="1",
                owner="1",
                feedback="1",
                retest="0",
                blocker="0",
            ),
        ]
        for row in cases:
            with self.subTest(row=row):
                self.assertEqual(classify(row), "共测待核实")

    def test_candidate_account(self):
        cases = [
            make_row(),
            make_row(blocker="0"),
            make_row(workflow="1", sample="1", access="1", retest="1", blocker="0"),
            make_row(owner="0", feedback="?", retest="0", blocker="0"),
        ]
        for row in cases:
            with self.subTest(row=row):
                self.assertEqual(classify(row), "候选账户")

    def test_buying_does_not_change_result(self):
        base_rows = [
            ("暂停", make_row(workflow="0")),
            ("暂停", make_row(blocker="1")),
            (
                "有效共测机会",
                make_row(
                    workflow="1",
                    sample="1",
                    access="1",
                    owner="1",
                    feedback="1",
                    retest="1",
                    blocker="0",
                ),
            ),
            ("共测待核实", make_row(owner="1", blocker="0")),
            ("共测待核实", make_row(feedback="1", blocker="?")),
            ("候选账户", make_row(workflow="1", blocker="0")),
        ]
        for expected, base in base_rows:
            for buying_val in ("0", "1", "?"):
                with self.subTest(expected=expected, buying=buying_val):
                    row = dict(base)
                    row["buying"] = buying_val
                    self.assertEqual(classify(row), expected)

    def test_does_not_mutate_input_dict(self):
        row = make_row(owner="1", blocker="0", buying="1")
        snapshot = dict(row)
        classify(row)
        self.assertEqual(row, snapshot)


if __name__ == "__main__":
    unittest.main()
