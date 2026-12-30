import unittest
from pathlib import Path

from src.analyzer import CodeAnalyzer
from src.ai_explainer import build_evidence


FIXTURE_DIR = Path(__file__).parent / "fixtures" / "ai_eval"
EXPECTED_COMPLEXITIES = {
    "branchy.py": {"classify": 6},
    "nested.py": {"outer": 1, "inner": 2},
    "simple.py": {"label": 1},
}


class TestAIEvaluationFixtures(unittest.TestCase):
    def test_known_complexity_and_evidence_are_stable(self):
        for filename, expected_functions in EXPECTED_COMPLEXITIES.items():
            with self.subTest(filename=filename):
                analysis = CodeAnalyzer().analyze_file(str(FIXTURE_DIR / filename))
                actual_functions = {
                    function["name"]: function["complexity"]
                    for function in analysis["functions"]
                }

                self.assertEqual(actual_functions, expected_functions)
                self.assertEqual(build_evidence(analysis)[0]["id"], "F001")

        branchy_analysis = CodeAnalyzer().analyze_file(str(FIXTURE_DIR / "branchy.py"))
        branchy_evidence = build_evidence(branchy_analysis)
        self.assertEqual(branchy_evidence[1]["kind"], "function_complexity")
        self.assertEqual(branchy_evidence[1]["name"], "classify")
        self.assertEqual(branchy_evidence[1]["cyclomatic_complexity"], 6)


if __name__ == "__main__":
    unittest.main()