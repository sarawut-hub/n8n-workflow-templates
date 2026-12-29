import json
import pathlib
import subprocess
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / "workflows"


def workflow(name):
    return json.loads((WORKFLOWS / name / "workflow.json").read_text(encoding="utf-8"))


def run_code(flow, node_name, items, now="2026-01-15T12:00:00Z"):
    node = next(node for node in workflow(flow)["nodes"] if node["name"] == node_name)
    script = """
const input = JSON.parse(process.argv[1]);
const RealDate = Date;
global.Date = class extends RealDate {
  constructor(...args) { super(...(args.length ? args : [process.argv[2]])); }
  static now() { return new RealDate(process.argv[2]).getTime(); }
};
const $input = { all: () => input.map(json => ({ json })) };
const result = (new Function('$input', process.argv[3]))($input);
process.stdout.write(JSON.stringify(result.map(item => item.json)));
"""
    result = subprocess.run(
        ["node", "-e", script, json.dumps(items), now, node["parameters"]["jsCode"]],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


class WorkflowTests(unittest.TestCase):
    def test_expiry_alerts_include_only_upcoming_policies(self):
        policies = [
            {"id": "POL-SYN-1", "expiryDate": "2026-01-15"},
            {"id": "POL-SYN-2", "expiryDate": "2026-02-14"},
            {"id": "POL-SYN-3", "expiryDate": "2026-02-15"},
            {"id": "POL-SYN-4", "expiryDate": "2026-01-14"},
        ]
        result = run_code("policy-expiry", "Find Expiring Policies", policies)
        self.assertEqual([item["id"] for item in result], ["POL-SYN-1", "POL-SYN-2"])
        self.assertEqual([item["daysRemaining"] for item in result], [0, 30])

    def test_daily_report_counts_expiring_policies(self):
        policies = [
            {"id": "POL-SYN-1", "expiryDate": "2026-01-15"},
            {"id": "POL-SYN-2", "expiryDate": "2026-02-14"},
            {"id": "POL-SYN-3", "expiryDate": "2026-02-15"},
            {"id": "POL-SYN-4", "expiryDate": "2026-01-14"},
        ]
        result = run_code("daily-report", "Build Daily Report", policies)
        self.assertEqual(result[0]["totalPolicies"], 4)
        self.assertEqual(result[0]["expiringWithin30Days"], 2)

    def test_retrieval_handles_known_and_unknown_questions(self):
        known = run_code("line-rag", "Retrieve Synthetic Context", [
            {"question": "What is the renewal period?", "replyToken": "synthetic"},
        ])
        self.assertIn("renewal", known[0]["context"].lower())
        unknown = run_code("line-rag", "Retrieve Synthetic Context", [
            {"question": "unmatchedword", "replyToken": "synthetic"},
        ])
        self.assertEqual(unknown[0]["context"], "")


if __name__ == "__main__":
    unittest.main()
