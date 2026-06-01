# ERROR_MODEL

## Ziel

Fehler werden standardisiert codiert und im Trace dokumentiert.

## Fehlercodes

- `INVALID_INPUT`
- `LANGUAGE_UNKNOWN`
- `SUBJECT_UNKNOWN`
- `INTENT_UNKNOWN`
- `MODULE_NOT_FOUND`
- `TEMPLATE_NOT_FOUND`
- `FORMULA_VERSION_MISSING`
- `EXPRESSION_INVALID`
- `SLOT_MISSING`
- `TOOL_FAILED`
- `VERIFICATION_FAILED`
- `DIVISION_BY_ZERO`
- `SAFE_SHUTDOWN`

## Mapping-Hinweise

- `LANGUAGE_UNKNOWN`, `SUBJECT_UNKNOWN`, `INTENT_UNKNOWN` fuehren typischerweise zu `safe_shutdown`.
- `MODULE_NOT_FOUND`, `TEMPLATE_NOT_FOUND`, `FORMULA_VERSION_MISSING` sind Struktur-/Konfigurationsfehler.
- `TOOL_FAILED` und `VERIFICATION_FAILED` sind Laufzeit-/Prueffehler.
- `DIVISION_BY_ZERO` fuehrt zu Safe Shutdown mit klarer Begründung.
- `EXPRESSION_INVALID` fuehrt zu Safe Shutdown bei ungueltigem Rechenausdruck.
- `INVALID_INPUT` kann je nach Kontext direkt abgelehnt oder in Safe Shutdown ueberfuehrt werden.

## Trace-Integration

Jeder Fehlerfall soll mindestens enthalten:

- `error.code`
- `error.message` (kurz und sachlich)
- `status`
- `timestamp`
- bisherige Verarbeitungsschritte (soweit vorhanden)

Kompatibilitaet:

- `error_code` kann zeitlich befristet als Legacy-Feld mitgefuehrt werden.
- Empfohlene Migration:
  - Bis 2026-07-31: beide Felder (`error.code` und `error_code`) schreiben.
  - Ab 2026-08-01: nur noch `error.code` als Pflichtfeld behandeln.
