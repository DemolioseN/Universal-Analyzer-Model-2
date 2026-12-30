import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from src.ai_explainer import (
    AIExplanationError,
    _validate_response,
    build_evidence,
    explain_analysis,
)
from src.cli import main as analyzer_main


class FakeResponse:
    def __init__(self, content):
        self.content = content

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit):
        return self.content[:limit]


class TestAIExplainerEvidence(unittest.TestCase):
    def setUp(self):
        self.analysis = {
            "file": "sample.py",
            "lines": 6,
            "classes": [],
            "imports": ["math"],
            "complexity": 7,
            "functions": [
                {"name": "simple", "line": 1, "end_line": 2, "complexity": 1},
                {"name": "classify", "line": 4, "end_line": 7, "complexity": 6},
            ],
        }

    def test_source_is_omitted_unless_explicitly_supplied(self):
        evidence = build_evidence(self.analysis)

        self.assertEqual(len(evidence), 2)
        self.assertEqual(evidence[0]["id"], "F001")
        self.assertEqual(evidence[0]["file"], "sample.py")
        self.assertEqual(evidence[1]["kind"], "function_complexity")
        self.assertEqual(evidence[1]["file"], "sample.py")
        self.assertNotIn("source_excerpt", evidence[1])

    def test_explicit_source_inclusion_is_limited_to_finding_lines(self):
        source = "def simple():\n    return 1\n\ndef classify(x):\n    if x:\n        return 1\n    return 0\n"
        evidence = build_evidence(self.analysis, source=source)

        self.assertEqual(evidence[1]["source_excerpt"], "def classify(x):\n    if x:\n        return 1\n    return 0")

    def test_response_must_cite_a_supplied_finding(self):
        findings = build_evidence(self.analysis)
        response = json.dumps({
            "summary": "The file has a branch-heavy function.",
            "explanations": [{
                "finding_id": "F999",
                "explanation": "This function has several decision paths.",
                "recommendation": "Split the cases into helpers.",
            }],
        })

        with self.assertRaisesRegex(AIExplanationError, "not supplied"):
            _validate_response(response, findings)

    def test_response_cannot_attach_function_claim_to_file_summary(self):
        findings = build_evidence(self.analysis)
        response = json.dumps({
            "summary": "The file has one function.",
            "explanations": [{
                "finding_id": "F001",
                "explanation": "The classify function has complexity 6.",
                "recommendation": "Review the finding.",
            }],
        })

        with self.assertRaisesRegex(AIExplanationError, "wrong citation"):
            _validate_response(response, findings)

    def test_unsupported_quality_claim_is_rejected_even_with_source(self):
        source = "def classify(value):\n    if value:\n        return 1\n    return 0\n"
        findings = build_evidence(self.analysis, source=source)
        response = json.dumps({
            "summary": "The function is high complexity.",
            "explanations": [{
                "finding_id": "F002",
                "explanation": "The measured complexity is high.",
                "recommendation": "Refactor the function.",
            }],
        })

        with self.assertRaisesRegex(AIExplanationError, "uncalibrated quality label"):
            _validate_response(response, findings)

    def test_valid_response_preserves_cited_finding_id(self):
        findings = build_evidence(self.analysis)
        response = json.dumps({
            "summary": "The analyzer found one branch-heavy function.",
            "explanations": [{
                "finding_id": "F002",
                "explanation": "The function's measured complexity is 6.",
                "recommendation": "Review whether its decisions can be separated.",
            }],
        })

        result = _validate_response(response, findings)

        self.assertEqual(result["explanations"][0]["finding_id"], "F002")

    def test_json_response_inside_markdown_fence_is_recovered(self):
        findings = build_evidence(self.analysis)
        response = """Here is the requested result:
```json
{"summary":"One function has elevated complexity.","explanations":[{"finding_id":"F002","explanation":"Its measured complexity is 6.","recommendation":"Review the branch structure."}]}
```
"""

        result = _validate_response(response, findings)

        self.assertEqual(result["explanations"][0]["finding_id"], "F002")

    def test_remote_plain_http_endpoint_is_rejected(self):
        from src.ai_explainer import _validate_base_url

        with self.assertRaisesRegex(AIExplanationError, "Use HTTPS"):
            _validate_base_url("http://example.com/v1")

    def test_request_excludes_source_by_default(self):
        provider_content = json.dumps({
            "choices": [{"message": {"content": json.dumps({
                "summary": "The file has one function.",
                "explanations": [{
                    "finding_id": "F001",
                    "explanation": "The deterministic summary reports one function.",
                    "recommendation": "Review the function list in the analyzer output.",
                }],
            })}}],
            "usage": {"prompt_tokens": 30, "completion_tokens": 20},
        }).encode("utf-8")
        with patch("src.ai_explainer.urlopen", return_value=FakeResponse(provider_content)) as mocked_urlopen:
            result = explain_analysis(
                self.analysis,
                base_url="http://localhost:11434/v1",
                model="test-model",
            )

        request = mocked_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        request_evidence = json.loads(payload["messages"][1]["content"])
        self.assertNotIn("source_excerpt", json.dumps(request_evidence))
        self.assertEqual(payload["response_format"], {"type": "json_object"})
        self.assertEqual(result["explanations"][0]["finding_id"], "F001")
        self.assertEqual(result["usage"]["prompt_tokens"], 30)

    def test_missing_configuration_fails_without_network_access(self):
        with patch.dict(os.environ, {
            "ANALYZER_AI_BASE_URL": "",
            "ANALYZER_AI_MODEL": "",
            "ANALYZER_AI_API_KEY": "",
        }):
            with patch("src.ai_explainer.urlopen") as mocked_urlopen:
                with self.assertRaisesRegex(AIExplanationError, "Set ANALYZER_AI_BASE_URL"):
                    explain_analysis(self.analysis)
        mocked_urlopen.assert_not_called()

    def test_request_timeout_is_bounded_and_configurable(self):
        from src.ai_explainer import _request_timeout_seconds

        with patch.dict(os.environ, {"ANALYZER_AI_TIMEOUT_SECONDS": "120"}):
            self.assertEqual(_request_timeout_seconds(), 120)
        with patch.dict(os.environ, {"ANALYZER_AI_TIMEOUT_SECONDS": "181"}):
            with self.assertRaisesRegex(AIExplanationError, "from 5 to 180"):
                _request_timeout_seconds()

    def test_cli_falls_back_to_deterministic_report(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source_path = Path(temp_dir) / "sample.py"
            report_path = Path(temp_dir) / "report.txt"
            source_path.write_text("def sample():\n    return 1\n", encoding="utf-8")
            stderr = StringIO()
            argv = [
                "cli.py", "analyze", "--file", str(source_path),
                "--ai-explain", "--output", str(report_path),
            ]
            with patch("sys.argv", argv), patch.dict(os.environ, {
                "ANALYZER_AI_BASE_URL": "",
                "ANALYZER_AI_MODEL": "",
                "ANALYZER_AI_API_KEY": "",
            }), redirect_stderr(stderr):
                analyzer_main()

            self.assertIn("AI explanation unavailable", stderr.getvalue())
            report = report_path.read_text(encoding="utf-8")
            self.assertIn("UNIVERSAL ANALYZER REPORT", report)
            self.assertIn("sample (lines 1-2): cyclomatic complexity 1", report)

    def test_cli_exports_cited_ai_explanation_as_json(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source_path = Path(temp_dir) / "sample.py"
            output_path = Path(temp_dir) / "report.json"
            source_path.write_text("def sample():\n    return 1\n", encoding="utf-8")
            explanation = {
                "summary": "The file contains one function.",
                "explanations": [{
                    "finding_id": "F001",
                    "explanation": "The analyzer counted one function.",
                    "recommendation": "Review the function list if more detail is needed.",
                }],
                "usage": {"prompt_tokens": 30, "completion_tokens": 20},
            }
            argv = [
                "cli.py", "analyze", "--file", str(source_path),
                "--ai-explain", "--format", "json", "--output", str(output_path),
            ]
            with patch("sys.argv", argv), patch("src.ai_explainer.explain_analysis", return_value=explanation):
                analyzer_main()

            output = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(output["ai_explanation"]["explanations"][0]["finding_id"], "F001")


if __name__ == "__main__":
    unittest.main()