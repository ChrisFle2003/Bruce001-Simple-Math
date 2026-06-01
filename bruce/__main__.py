from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .core import BruceCore
from .runtime_pipeline import process_goal_search_text


class LocalizedArgumentParser(argparse.ArgumentParser):
    def __init__(self, *args, ui_language: str = "de", **kwargs):
        self.ui_language = ui_language
        super().__init__(*args, **kwargs)

    def _localize_help_text(self, text: str) -> str:
        if self.ui_language != "de":
            return text
        return (
            text.replace("usage: ", "Verwendung: ")
            .replace("\npositional arguments:\n", "\nPositionale Argumente:\n")
            .replace("\noptions:\n", "\nOptionen:\n")
        )

    def format_help(self) -> str:
        return self._localize_help_text(super().format_help())

    def format_usage(self) -> str:
        return self._localize_help_text(super().format_usage())


def _detect_cli_language(query: str | None) -> str:
    if not query:
        return "de"
    lowered = query.strip().lower()
    if lowered.startswith("what is") or lowered.startswith("how much is"):
        return "en"
    return "de"


def _cli_text(language: str, key: str, **kwargs: str) -> str:
    messages = {
        "de": {
            "description": "BRUCE-CORE minimales CLI",
            "query_help": "Nutzeranfrage, z. B. 'Was ist 17 mal 38?'",
            "help_help": "Diese Hilfemeldung anzeigen und beenden.",
            "trace_out_help": "Optionaler Pfad zum Schreiben der Trace-JSON-Datei.",
            "trace_root_help": "Root-Verzeichnis fuer automatische append-only Trace-Speicherung.",
            "trace_id_help": "Bestehenden Trace per trace_id laden und ausgeben.",
            "list_traces_help": "Trace-Eintraege aus dem Index mit optionalen Filtern listen.",
            "status_help": "Optionaler Status-Filter fuer --list-traces.",
            "date_help": "Optionaler Datumsfilter YYYY-MM-DD fuer --list-traces.",
            "module_id_help": "Optionaler module_id-Filter fuer --list-traces.",
            "limit_help": "Maximale Anzahl der Trace-Eintraege fuer --list-traces.",
            "decimal_style_help": "Dezimaltrennzeichen fuer gerenderte Ausgabewerte.",
            "lang_help": "Sprache fuer CLI-Systemmeldungen und Hilfe.",
            "version_help": "BRUCE-CORE-Version und Faehigkeiten anzeigen.",
            "goal_search_help": "Explizit den Goal-Search-Pfad nutzen.",
            "solution_policy_help": "Suchstrategie: first|shortest|all|time_limited.",
            "max_solutions_help": "Maximale Anzahl gefundener Loesungen im Goal-Search-Modus.",
            "max_steps_help": "Maximale Schritttiefe fuer Goal Search (ueberschreibt TaskSpec).",
            "max_visited_help": "Maximale Anzahl besuchter Zustaende.",
            "time_limit_seconds_help": "Hartes Zeitlimit in Sekunden fuer Goal Search.",
            "time_limit_minutes_help": "Hartes Zeitlimit in Minuten fuer Goal Search.",
            "output_format_help": "Ausgabeformat fuer Goal Search: text oder json.",
            "mode_list_conflict": "Nutze --list-traces ohne query und ohne --trace-id.",
            "mode_trace_conflict": "Nutze entweder query ODER --trace-id, nicht beides.",
            "mode_missing_query": "Bitte eine query angeben oder --trace-id nutzen.",
            "time_limit_conflict": "Nutze entweder --time-limit-seconds ODER --time-limit-minutes, nicht beides.",
            "trace_not_found": "Trace nicht gefunden: {trace_id}",
            "version_text": (
                "BRUCE-CORE Version: {version}\n"
                "Unterstuetzte Sprachen: {languages}\n"
                "Unterstuetzte Operationen: {operations}\n"
                "Trace-Schema: {trace_schema}"
            ),
        },
        "en": {
            "description": "BRUCE-CORE minimal CLI",
            "query_help": "User query, e.g. 'What is 17 times 38?'",
            "help_help": "Show this help message and exit.",
            "trace_out_help": "Optional path to write the trace JSON file.",
            "trace_root_help": "Root directory for automatic append-only trace storage.",
            "trace_id_help": "Lookup and print an existing trace by trace_id.",
            "list_traces_help": "List trace records from index with optional filters.",
            "status_help": "Optional status filter for --list-traces.",
            "date_help": "Optional date filter YYYY-MM-DD for --list-traces.",
            "module_id_help": "Optional module_id filter for --list-traces.",
            "limit_help": "Maximum number of trace records for --list-traces.",
            "decimal_style_help": "Decimal separator style for rendered output values.",
            "lang_help": "Language for CLI system messages and help.",
            "version_help": "Show BRUCE-CORE version and capabilities.",
            "goal_search_help": "Use the explicit goal-search pipeline.",
            "solution_policy_help": "Search policy: first|shortest|all|time_limited.",
            "max_solutions_help": "Maximum number of found solutions in goal-search mode.",
            "max_steps_help": "Maximum search depth for goal search (overrides TaskSpec).",
            "max_visited_help": "Maximum number of visited states.",
            "time_limit_seconds_help": "Hard time limit in seconds for goal search.",
            "time_limit_minutes_help": "Hard time limit in minutes for goal search.",
            "output_format_help": "Goal-search output format: text or json.",
            "mode_list_conflict": "Use --list-traces without query and without --trace-id.",
            "mode_trace_conflict": "Use either query OR --trace-id, not both.",
            "mode_missing_query": "Please provide a query or use --trace-id.",
            "time_limit_conflict": "Use either --time-limit-seconds OR --time-limit-minutes, not both.",
            "trace_not_found": "Trace not found: {trace_id}",
            "version_text": (
                "BRUCE-CORE Version: {version}\n"
                "Supported languages: {languages}\n"
                "Supported operations: {operations}\n"
                "Trace schema: {trace_schema}"
            ),
        },
    }
    lang = "en" if language == "en" else "de"
    template = messages[lang][key]
    return template.format(**kwargs)


def _resolve_cli_language(selected: str, query: str | None) -> str:
    if selected in {"de", "en"}:
        return selected
    return _detect_cli_language(query)


def _prescan_help_language(argv: list[str]) -> str:
    for i, token in enumerate(argv):
        if token == "--lang" and i + 1 < len(argv):
            if argv[i + 1] in {"de", "en"}:
                return argv[i + 1]
        if token.startswith("--lang="):
            value = token.split("=", 1)[1]
            if value in {"de", "en"}:
                return value
    return "de"


def _build_parser(language: str) -> argparse.ArgumentParser:
    parser = LocalizedArgumentParser(
        description=_cli_text(language, "description"),
        add_help=False,
        ui_language=language,
    )
    parser.add_argument("-h", "--help", action="help", help=_cli_text(language, "help_help"))
    parser.add_argument("query", nargs="?", help=_cli_text(language, "query_help"))
    parser.add_argument(
        "--trace-out",
        default="",
        help=_cli_text(language, "trace_out_help"),
    )
    parser.add_argument(
        "--trace-root",
        default="traces",
        help=_cli_text(language, "trace_root_help"),
    )
    parser.add_argument(
        "--trace-id",
        default="",
        help=_cli_text(language, "trace_id_help"),
    )
    parser.add_argument(
        "--list-traces",
        action="store_true",
        help=_cli_text(language, "list_traces_help"),
    )
    parser.add_argument(
        "--status",
        default="",
        help=_cli_text(language, "status_help"),
    )
    parser.add_argument(
        "--date",
        default="",
        help=_cli_text(language, "date_help"),
    )
    parser.add_argument(
        "--module-id",
        default="",
        help=_cli_text(language, "module_id_help"),
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help=_cli_text(language, "limit_help"),
    )
    parser.add_argument(
        "--decimal-style",
        choices=["dot", "comma", "auto"],
        default="auto",
        help=_cli_text(language, "decimal_style_help"),
    )
    parser.add_argument(
        "--lang",
        choices=["auto", "de", "en"],
        default="auto",
        help=_cli_text(language, "lang_help"),
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help=_cli_text(language, "version_help"),
    )
    parser.add_argument(
        "--goal-search",
        action="store_true",
        help=_cli_text(language, "goal_search_help"),
    )
    parser.add_argument(
        "--solution-policy",
        choices=["first", "shortest", "all", "time_limited"],
        default="first",
        help=_cli_text(language, "solution_policy_help"),
    )
    parser.add_argument(
        "--max-solutions",
        type=int,
        default=None,
        help=_cli_text(language, "max_solutions_help"),
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=None,
        help=_cli_text(language, "max_steps_help"),
    )
    parser.add_argument(
        "--max-visited-states",
        type=int,
        default=None,
        help=_cli_text(language, "max_visited_help"),
    )
    parser.add_argument(
        "--time-limit-seconds",
        type=float,
        default=None,
        help=_cli_text(language, "time_limit_seconds_help"),
    )
    parser.add_argument(
        "--time-limit-minutes",
        type=float,
        default=None,
        help=_cli_text(language, "time_limit_minutes_help"),
    )
    parser.add_argument(
        "--output-format",
        choices=["text", "json"],
        default="text",
        help=_cli_text(language, "output_format_help"),
    )
    return parser


def main() -> int:
    help_language = _prescan_help_language(sys.argv[1:])
    parser = _build_parser(help_language)
    args = parser.parse_args()

    cli_language = _resolve_cli_language(args.lang, args.query)
    core = BruceCore(decimal_style=args.decimal_style)
    trace_root = Path(args.trace_root)
    if args.version:
        print(
            _cli_text(
                cli_language,
                "version_text",
                version=__version__,
                languages="de,en",
                operations="multiply,add,subtract,divide,expression_eval",
                trace_schema="1.0.0",
            )
        )
        return 0

    if args.list_traces:
        if args.query or args.trace_id:
            parser.error(_cli_text(cli_language, "mode_list_conflict"))
        records = core.list_trace_records(
            trace_root=trace_root,
            status=args.status or None,
            day=args.date or None,
            module_id=args.module_id or None,
            limit=max(1, args.limit),
        )
        print(json.dumps(records, ensure_ascii=False, indent=2))
        return 0

    if args.trace_id:
        if args.query:
            parser.error(_cli_text(cli_language, "mode_trace_conflict"))
        found = core.lookup_trace_by_id(args.trace_id, trace_root=trace_root)
        if found is None:
            print(_cli_text(cli_language, "trace_not_found", trace_id=args.trace_id))
            return 1
        print(json.dumps(found, ensure_ascii=False, indent=2))
        return 0

    if not args.query:
        parser.error(_cli_text(cli_language, "mode_missing_query"))

    if args.goal_search:
        if args.time_limit_seconds is not None and args.time_limit_minutes is not None:
            parser.error(_cli_text(cli_language, "time_limit_conflict"))

        solver_options = _build_goal_search_options(args)
        processed = process_goal_search_text(args.query, solver_options=solver_options)

        if args.output_format == "json":
            print(json.dumps(processed, ensure_ascii=False, indent=2))
            return 0

        print(_render_goal_search_output(processed))
        return 0

    processed = core.process(args.query)
    print(processed.output)

    auto_path = core.persist_trace_append_only(processed.trace, trace_root=trace_root)
    print(f"[trace] {auto_path}")

    if args.trace_out:
        out_path = Path(args.trace_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(processed.trace, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return 0


def _build_goal_search_options(args: argparse.Namespace) -> dict[str, Any]:
    options: dict[str, Any] = {
        "solution_policy": args.solution_policy,
    }
    if isinstance(args.max_solutions, int) and args.max_solutions > 0:
        options["max_solutions"] = args.max_solutions
    if isinstance(args.max_steps, int) and args.max_steps > 0:
        options["max_steps"] = args.max_steps
    if isinstance(args.max_visited_states, int) and args.max_visited_states > 0:
        options["max_visited_states"] = args.max_visited_states
    if isinstance(args.time_limit_seconds, (int, float)) and args.time_limit_seconds > 0:
        options["time_limit_seconds"] = float(args.time_limit_seconds)
    if isinstance(args.time_limit_minutes, (int, float)) and args.time_limit_minutes > 0:
        options["time_limit_seconds"] = float(args.time_limit_minutes) * 60.0
    return options


def _render_goal_search_output(processed: dict[str, Any]) -> str:
    status = str(processed.get("status") or "safe_shutdown")
    solver_result = processed.get("solver_result") if isinstance(processed.get("solver_result"), dict) else {}
    if status == "safe_shutdown":
        reason = (processed.get("trace") or {}).get("safe_shutdown_reason") if isinstance(processed.get("trace"), dict) else None
        return f"BRUCE Goal Search\n\nStatus: safe_shutdown\nReason: {reason}\n\n{processed.get('output')}"

    lines = [
        "BRUCE Goal Search",
        "",
        f"Status: {status}",
        f"Policy: {solver_result.get('solution_policy')}",
        f"Start: {solver_result.get('start')}",
        f"Target: {solver_result.get('target')}",
        f"Solutions found: {solver_result.get('solutions_found')}",
        f"Complete within limits: {'yes' if solver_result.get('complete') else 'no'}",
    ]

    solutions = solver_result.get("solutions")
    if isinstance(solutions, list) and solutions:
        lines.append("")
        lines.append("Solutions:")
        for i, solution in enumerate(solutions, start=1):
            rendered = _render_solution_steps(solution)
            lines.append(f"{i}. {rendered}")

    lines.extend(
        [
            "",
            "Search limits:",
            f"max_steps = {solver_result.get('max_steps')}",
            f"max_solutions = {solver_result.get('max_solutions')}",
            f"max_visited_states = {solver_result.get('max_visited_states')}",
            f"operand_limit = {solver_result.get('operand_limit')}",
            f"visited_states = {solver_result.get('visited_states')}",
        ]
    )

    reason = solver_result.get("reason")
    if reason:
        lines.append(f"reason = {reason}")

    lines.extend(
        [
            "",
            "Note:",
            "The result only claims coverage within the configured limits.",
        ]
    )
    return "\n".join(lines)


def _render_solution_steps(solution: Any) -> str:
    if not isinstance(solution, dict):
        return "(invalid solution)"
    steps = solution.get("steps")
    if not isinstance(steps, list) or not steps:
        return str(solution.get("result"))
    rendered: list[str] = []
    for step in steps:
        if isinstance(step, dict):
            expr = step.get("expression")
            if isinstance(expr, str):
                rendered.append(expr)
    if not rendered:
        return str(solution.get("result"))
    return "; ".join(rendered)


if __name__ == "__main__":
    raise SystemExit(main())
