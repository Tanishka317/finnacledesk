# Test Report - Module 1: The Gemini Call

## Unit Tests (Fake Gemini)

**Command:** `uv run pytest tests/test_module1.py`

**Result:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.42s
```

**Status:** ✓ All 6 unit tests passed. The live test was skipped (as expected, needs `RUN_LIVE=1`).

**Tests verified:**
- `test_it_returns_the_answer` — Reply text extraction works
- `test_it_returns_the_real_token_counts` — Token counts (12, 5, 17) match fake Gemini's metadata
- `test_it_sends_the_question_and_the_instruction` — API parameters correct (model, contents, config)
- `test_it_reports_how_long_the_call_took` — Duration is a non-negative number
- `test_a_failure_is_retried` — One failure triggers second attempt
- `test_it_gives_up_after_three_attempts` — Exactly 3 attempts before raising `GeminiAPIError`

## Integration Test (Real Gemini API)

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help answer your HR, IT, and internal policy questions quickly and professionally. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 3.13,
      "tokens": 85
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 41,
    "total_tokens": 85,
    "seconds": 3.13
  }
}
```

**Status:** ✓ Real Gemini responded successfully. Token counts are real (44 input, 41 output, 85 total). Duration measured as 3.13 seconds.

## System Check (All Components)

**Command:** `uv run check.py`

**Result:**
```
Results: 7/7 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✓ All 7 checks passed:
1. PASS: All .env settings have values
2. PASS: GET / returns the chat page
3. PASS: GET /api/employees returns staff list
4. PASS: POST /api/chat returns reply, steps, usage
5. PASS: Gemini answers test question
6. PASS: LangSmith tracing is configured
7. PASS: handle() returns a reply

**Interesting observation:** During the system check, one call received HTTP 429 (Too Many Requests), and the retry logic automatically retried after 1 second and succeeded on the second attempt. This demonstrates the retry mechanism working in production.

## Code Changes

**Command:** `git diff gemini_client.py`

**Result:** Only `gemini_client.py` was modified. Changes are confined to the `call_gemini()` function body:
- Added internal `_call_with_retry()` function with tenacity decorator
- Implemented time measurement, client creation, config setup
- Added exception handling that wraps failures in `GeminiAPIError`
- Extracted response text and token counts with defensive `getattr()`
- Returns dict with `reply`, `usage_metadata`, and `duration`

**Unchanged:** Imports, `MODEL_NAME`, `GeminiAPIError` class, `@traceable` decorator, function signature, and docstring all remain as given.

## Summary

All success criteria met:
1. ✓ `uv run pytest tests/test_module1.py` — 6 passed, 1 skipped
2. ✓ `uv run ask.py "What is FinnacleDesk?" --as E012` — Reply and real token counts (44, 41, 85)
3. ✓ `uv run check.py` — 7/7 PASS

The implementation correctly:
- Calls Gemini with the specified API pattern
- Retries up to 3 times with exponential backoff
- Extracts real token counts from `usage_metadata`
- Measures total duration including retries
- Raises `GeminiAPIError` after exhausting retries
- Never exposes the API key
