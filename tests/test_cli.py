import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class TestBruceCLI(unittest.TestCase):
    def test_cli_rejects_conflicting_modes(self) -> None:
        result = _run_cli(["Was ist 1 plus 1?", "--list-traces"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze --list-traces ohne query", result.stderr)

    def test_cli_rejects_conflicting_modes_en(self) -> None:
        result = _run_cli(["What is 1 plus 1?", "--list-traces", "--lang", "en"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Use --list-traces without query", result.stderr)

    def test_cli_help_default_de(self) -> None:
        result = _run_cli(["--help"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE minimales CLI", result.stdout)
        self.assertIn("Nutzeranfrage", result.stdout)
        self.assertIn("Verwendung:", result.stdout)
        self.assertIn("Optionen:", result.stdout)

    def test_cli_help_en(self) -> None:
        result = _run_cli(["--help", "--lang", "en"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE minimal CLI", result.stdout)
        self.assertIn("User query", result.stdout)
        self.assertIn("usage:", result.stdout)
        self.assertIn("options:", result.stdout)

    def test_cli_version_de(self) -> None:
        result = _run_cli(["--version"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE Version: 0.1.0", result.stdout)
        self.assertIn("Unterstuetzte Sprachen: de,en", result.stdout)

    def test_cli_version_en(self) -> None:
        result = _run_cli(["--version", "--lang", "en"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE-CORE Version: 0.1.0", result.stdout)
        self.assertIn("Supported languages: de,en", result.stdout)

    def test_cli_trace_lookup_roundtrip(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            first = _run_cli(["Was ist 6 mal 7?", "--trace-root", str(trace_root)])
            self.assertEqual(first.returncode, 0, msg=first.stderr)

            match = re.search(r"(TRACE-\d{20}-[0-9a-f]{6})", first.stdout)
            self.assertIsNotNone(match)
            trace_id = match.group(1)

            lookup = _run_cli(["--trace-id", trace_id, "--trace-root", str(trace_root)])
            self.assertEqual(lookup.returncode, 0, msg=lookup.stderr)
            data = json.loads(lookup.stdout)
            self.assertEqual(data["trace_id"], trace_id)
            self.assertEqual(data["status"], "success")

    def test_cli_trace_not_found_en(self) -> None:
        result = _run_cli(["--trace-id", "TRACE-DOES-NOT-EXIST", "--lang", "en"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Trace not found: TRACE-DOES-NOT-EXIST", result.stdout)

    def test_cli_list_traces_with_module_filter(self) -> None:
        with TemporaryDirectory() as tmp:
            trace_root = Path(tmp) / "traces"
            _run_cli(["Was ist 2 mal 5?", "--trace-root", str(trace_root)])
            _run_cli(["Was ist 2 plus 5?", "--trace-root", str(trace_root)])

            listed = _run_cli(
                [
                    "--list-traces",
                    "--trace-root",
                    str(trace_root),
                    "--module-id",
                    "MATH.ARITH.ADDITION.001",
                    "--limit",
                    "10",
                ]
            )
            self.assertEqual(listed.returncode, 0, msg=listed.stderr)
            records = json.loads(listed.stdout)
            self.assertTrue(len(records) >= 1)
            self.assertTrue(all(r.get("module_id") == "MATH.ARITH.ADDITION.001" for r in records))

    def test_cli_division(self) -> None:
        result = _run_cli(["Was ist 21 geteilt durch 3?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("21 geteilt durch 3 ergibt 7.", result.stdout)

    def test_cli_expression(self) -> None:
        result = _run_cli(["Was ist (2 + 3) * 4?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("(2 + 3) * 4 ergibt 20.", result.stdout)

    def test_cli_expression_unary_minus(self) -> None:
        result = _run_cli(["Was ist -3 + 5?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("-3 plus 5 ergibt 2.", result.stdout)

    def test_cli_expression_unary_minus_after_multiply(self) -> None:
        result = _run_cli(["Was ist 5 * -2?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("5 mal -2 ergibt -10.", result.stdout)

    def test_cli_expression_unary_plus_before_parentheses(self) -> None:
        result = _run_cli(["Was ist +(2 + 3) * 4?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("+(2 + 3) * 4 ergibt 20.", result.stdout)

    def test_cli_scientific_notation_en(self) -> None:
        result = _run_cli(["What is 1e-3 + 2?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("1e-3 plus 2 equals 2.001.", result.stdout)

    def test_cli_scientific_notation_uppercase_e_en(self) -> None:
        result = _run_cli(["What is 1E-3 + 2?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("1e-3 plus 2 equals 2.001.", result.stdout)

    def test_cli_leading_decimal_point_en(self) -> None:
        result = _run_cli(["What is .5 + .25?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn(".5 plus .25 equals 0.75.", result.stdout)

    def test_cli_decimal_style_comma(self) -> None:
        result = _run_cli(["Was ist 2,5 plus 1,25?", "--decimal-style", "comma"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("2,5 plus 1,25 ergibt 3,75.", result.stdout)

    def test_cli_decimal_style_auto_default_de(self) -> None:
        result = _run_cli(["Was ist 2,5 plus 1,25?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("2,5 plus 1,25 ergibt 3,75.", result.stdout)

    def test_cli_decimal_style_auto_default_en(self) -> None:
        result = _run_cli(["What is 2.5 plus 1.25?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("2.5 plus 1.25 equals 3.75.", result.stdout)

    def test_cli_english_output(self) -> None:
        result = _run_cli(["What is 17 times 38?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("17 times 38 equals 646.", result.stdout)

    def test_cli_english_safe_shutdown(self) -> None:
        result = _run_cli(["What is 17 divided by 0?"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("I cannot answer this input safely", result.stdout)
        self.assertIn("Division by zero is not allowed.", result.stdout)

    def test_cli_goal_search_first(self) -> None:
        result = _run_cli(["rechne von 1 bis 15", "--goal-search", "--solution-policy", "first"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Goal Search", result.stdout)
        self.assertIn("Status: success", result.stdout)
        self.assertIn("Policy: first", result.stdout)

    def test_cli_goal_search_shortest(self) -> None:
        result = _run_cli(["rechne von 1 bis 15", "--goal-search", "--solution-policy", "shortest"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Goal Search", result.stdout)
        self.assertIn("Policy: shortest", result.stdout)

    def test_cli_goal_search_all_with_max_solutions(self) -> None:
        result = _run_cli(
            [
                "rechne von 1 bis 15",
                "--goal-search",
                "--solution-policy",
                "all",
                "--max-solutions",
                "5",
                "--max-steps",
                "2",
            ]
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("BRUCE Goal Search", result.stdout)
        self.assertIn("Policy: all_within_limits", result.stdout)
        self.assertIn("max_solutions = 5", result.stdout)

    def test_cli_goal_search_all_includes_two_step_multiply_solution_in_json(self) -> None:
        result = _run_cli(
            [
                "rechne von 1 bis 15",
                "--goal-search",
                "--solution-policy",
                "all",
                "--max-steps",
                "2",
                "--max-solutions",
                "20",
                "--output-format",
                "json",
            ]
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        solver_result = data.get("solver_result", {})
        self.assertEqual(solver_result.get("solution_policy"), "all_within_limits")
        rendered_solutions = []
        for solution in solver_result.get("solutions", []):
            if not isinstance(solution, dict):
                continue
            steps = solution.get("steps", [])
            if not isinstance(steps, list):
                continue
            rendered = "; ".join(step.get("expression", "") for step in steps if isinstance(step, dict))
            rendered_solutions.append(rendered)
        self.assertTrue(
            "1 * 3 = 3; 3 * 5 = 15" in rendered_solutions or "1 * 5 = 5; 5 * 3 = 15" in rendered_solutions
        )

    def test_cli_goal_search_json_output(self) -> None:
        result = _run_cli(["rechne von 1 bis 15", "--goal-search", "--output-format", "json"])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("status", data)
        self.assertIn("trace", data)
        self.assertIn("solver_result", data)
        self.assertIn("output", data)

    def test_cli_goal_search_time_limit_conflict(self) -> None:
        result = _run_cli(
            [
                "rechne von 1 bis 15",
                "--goal-search",
                "--time-limit-seconds",
                "1",
                "--time-limit-minutes",
                "1",
            ]
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Nutze entweder --time-limit-seconds ODER --time-limit-minutes", result.stderr)


def _run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    repo_root = Path(__file__).resolve().parent.parent
    return subprocess.run(
        [sys.executable, "-m", "bruce", *args],
        cwd=repo_root,
        capture_output=True,
        text=True,
    )


if __name__ == "__main__":
    unittest.main()
