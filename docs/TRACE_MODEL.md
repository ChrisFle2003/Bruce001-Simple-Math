# TRACE_MODEL

## Ziel

Jede Antwort wird als reproduzierbarer, auditierbarer Verarbeitungspfad gespeichert.

## Mindeststruktur (Beispiel)

```json
{
  "trace_id": "TRACE-20260601121530987654-a1b2c3",
  "timestamp": "2026-05-31T00:00:00+02:00",
  "input": "Was ist 17 mal 38?",
  "language": {
    "detected": "de",
    "confidence": 0.99
  },
  "subject": {
    "detected": "math",
    "confidence": 1.0
  },
  "intent": {
    "detected": "calculate",
    "confidence": 1.0
  },
  "hierarchy_id": "school.math.arithmetic.multiplication",
  "module": {
    "id": "MATH.ARITH.MULTIPLICATION.001",
    "version": "1.0.0"
  },
  "template": {
    "id": "TPL.MATH.MULTIPLICATION.BASIC.001",
    "version": "1.0.0"
  },
  "formula": {
    "id": "MATH.ARITH.MULTIPLICATION.FORMULA.001",
    "version": "1.0.0"
  },
  "slots": {
    "a": 17,
    "b": 38
  },
  "tool_call": {
    "tool": "calculator",
    "operation": "multiply",
    "result": 646
  },
  "output": "17 mal 38 ergibt 646.",
  "status": "success"
}
```

## Pflichtfelder

- `trace_id`, `timestamp`, `input`, `status`
- erkannte Klassifikation (`language`, `subject`, `intent`)
- aufgeloeste Referenzen (`module`, `template`, `formula`)
- Tool-Ausfuehrung inkl. Ergebnis (falls verwendet)
- finale Ausgabe oder sicherer Abbruchtext

Format `trace_id`:

- `TRACE-<YYYYmmddHHMMSSffffff>-<6hex>`

## Statuswerte

- `success`
- `failed`
- `safe_shutdown`
- `rejected`
- `tool_failed`
- `verification_failed`

## Regeln

- Traces sind unveraenderlich zu behandeln.
- Jeder Trace muss auf konkrete Versionen verweisen.
- Fehlerfaelle duerfen keine Felder still auslassen; stattdessen Fehlerstatus setzen.

## Fehlerobjekt (empfohlen)

Bei Fehlern/Safe Shutdown kann zusaetzlich ein strukturiertes Fehlerobjekt enthalten sein:

```json
{
  "error": {
    "code": "SUBJECT_UNKNOWN",
    "message": "Fachbereich nicht erkannt."
  }
}
```

Hinweis:

- `error.code` ist das primäre Fehlerfeld.
- `error_code` kann voruebergehend als Legacy-Feld fuer Rueckwaertskompatibilitaet mitgefuehrt werden.
- Empfohlene Legacy-Phase endet am 2026-07-31, danach nur `error.code` nutzen.

## Trace-Index (empfohlen)

Fuer schnelle Suche kann zusaetzlich ein append-only Index gefuehrt werden:

`traces/index.jsonl`

Beispielzeile:

```json
{"trace_id":"TRACE-20260601121530987654-a1b2c3","timestamp":"2026-06-01T12:15:30+02:00","status":"success","module_id":"MATH.ARITH.MULTIPLICATION.001","path":"traces/2026/06/01/TRACE-20260601121530987654-a1b2c3.json"}
```
