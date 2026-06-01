# Repository Analysis

## Ist-Zustand

Das Repository enthaelt einen lauffaehigen deterministischen MVP von BRUCE-CORE.

Relevante Runtime-Dateien:

- `bruce/core.py` (zentraler Orchestrator)
- `bruce/__main__.py` (CLI)
- `bruce/language.py` (deterministische Sprach-/Intent-Logik)
- `bruce/calculator.py` (deterministische Mathematik)
- `bruce/module_loader.py` (JSON-Modulauflösung)
- `bruce/template_engine.py` (Template-Rendering)
- `bruce/verifier.py` (Verifikation)
- `bruce/trace_logger.py` (Trace-Audit-Trail)
- `bruce/safety.py` (Safe Shutdown)
- `bruce/task_spec.py` (deterministische Vorbereitung fuer TaskSpec-Validierung)
- `bruce/language_adapter.py` (deterministische DE-Eingaben -> TaskSpec-Kandidaten)
- `bruce/goal_search_solver.py` (deterministische, begrenzte Suche fuer validierte goal_search-TaskSpecs)
- `bruce/runtime_pipeline.py` (Goal-Search-Runtime: Sprache -> TaskSpec -> Solver, inkl. Safe-Shutdown-Absicherung)
- `modules/` (versionierte JSON-Module, Formeln, Templates)
- `tests/` (Unit- und CLI-Tests)

## Technischer Fokus

- Deterministischer Core, kein freies LLM-Antwortverhalten
- Mathe als aktueller Fachbereich
- Dateibasierte, append-only Trace-Persistenz mit Index
- Verifikation ohne `eval`

## Was bewusst nicht enthalten ist

- keine Web-API
- keine Datenbank
- kein LLM-Core
- keine weiteren Fachmodule ausser Mathe
- kein automatisch erzwungenes Goal-Search-Routing in der zentralen `BruceCore.process(...)` Pipeline
- keine automatische/riskante Solver-Einbindung in `BruceCore.process(...)`

## Risiken / offene Punkte

- Der Orchestrator `core.py` ist weiterhin der zentrale Einstiegspunkt; weitere Feingranularitaet kann spaeter folgen, ist aber aktuell bewusst nicht erzwungen.
- Der aktuelle MVP-Scope ist bewusst eng; Erweiterungen auf weitere Fachbereiche sind nicht Teil des aktuellen Stands.
- Goal Search ist in der CLI bewusst explizit (`--goal-search`) und bleibt vom klassischen Pfad getrennt.
- Langfristige Governance fuer Modul-Freigaben und Versionierungsprozesse bleibt als organisatorischer Punkt offen.
