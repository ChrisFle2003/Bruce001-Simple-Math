# bruce

Dieses Paket enthaelt die laufende Python-MVP-Implementierung von BRUCE-CORE.

Aktueller Inhalt:

- `core.py`: zentraler Orchestrator der Pipeline
- `__main__.py`: CLI fuer klassischen Pfad plus expliziten Goal-Search-Modus
- `__init__.py`: Paket-Metadaten (Version)
- `language.py`: deterministische Sprach-/Intent-Erkennung
- `calculator.py`: Rechenlogik inkl. Ausdrucksauswertung (ohne `eval`)
- `module_loader.py`: Laden und Aufloesen von JSON-Modulen/Formeln/Templates
- `template_engine.py`: deterministisches Antwort-Rendering aus Templates
- `verifier.py`: Ergebnis- und Formelabgleich
- `trace_logger.py`: append-only Trace-Persistenz, Index, Lookup, Listing
- `safety.py`: Safe-Shutdown-Bausteine und Fehlercodes
- `task_spec.py`: TaskSpec-Validierung fuer `math.goal_search`
- `language_adapter.py`: deterministische DE-Pattern -> TaskSpec-Kandidat (mit Validator-Aufruf)
- `goal_search_solver.py`: deterministische Suche mit Policies (`first|shortest|all_within_limits|time_limited`)
- `runtime_pipeline.py`: Integrations-API (Language Adapter -> TaskSpec -> Solver) inkl. Safe-Shutdown-Pfad fuer ungueltige Inputs

Scope des aktuellen MVP:

- Fachbereich: Mathe
- Wissensbasis: versionierte JSON-Module
- kein LLM-Core
- keine Datenbank
