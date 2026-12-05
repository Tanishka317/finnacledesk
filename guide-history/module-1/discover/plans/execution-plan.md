# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (MODIFY)
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`).

**What stays unchanged:** 
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

**Why this file:** This is the only file specified in the task. It's the bridge between handler.py and Google's Gemini API.

## Implementation Steps

### Step 1: Create retry wrapper helper
Create an internal function decorated with `@retry` from tenacity:
- `stop_after_attempt(3)` — maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` — wait 1s, then 2s, then 4s

This helper will make the actual `generate_content()` call. Wrapping it separately keeps the duration measurement clean (we measure the outer function, not individual attempts).

### Step 2: Implement the main function body
1. Record start time with `time.time()`
2. Create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
3. Build config with `types.GenerateContentConfig(system_instruction=system_instruction)`
4. Call the retry wrapper (which calls `client.models.generate_content()`)
5. Record end time
6. Extract `response.text` (defaults to "" if empty)
7. Extract token counts from `response.usage_metadata` with defensive checks:
   - `getattr(usage_metadata, "prompt_token_count", 0)`
   - `getattr(usage_metadata, "candidates_token_count", 0)`
   - `getattr(usage_metadata, "total_token_count", 0)`
8. Calculate duration as `end_time - start_time`
9. Return dict with `reply`, `usage_metadata`, and `duration`

### Step 3: Add exception handling
Wrap the retry call in try-except:
- If any exception escapes after 3 retries, catch it
- Raise `GeminiAPIError` with a brief message like "Gemini API unavailable after 3 attempts"

## Tests to Run

### Unit tests (fake Gemini, no API key needed)
```bash
uv run pytest tests/test_module1.py
```
Expected: 6 tests pass, 1 skipped (live test)

### Integration test (real Gemini API)
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```
Expected: JSON output with `reply`, `steps`, and `usage` showing real token counts > 0

### System check (all 7 checks)
```bash
uv run check.py
```
Expected: Every line prints PASS

## What We Will NOT Do

- **Not changing** `tests/test_module1.py` — it's locked
- **Not changing** `handler.py`, `main.py`, `ask.py`, `check.py`, or `ui/` files — they already work
- **Not changing** `pyproject.toml` — library versions stay as given
- **Not adding** logging inside `call_gemini()` — the `@traceable` decorator handles observability
- **Not adding** extra dependencies — tenacity, genai, and time are already imported
- **Not creating** extra test files unless we discover a gap during testing (scope is minimal)

## Success Criteria

Implementation is complete when:
1. All 6 unit tests pass (live test skipped)
2. `ask.py` prints a real answer with token counts > 0
3. All 7 `check.py` lines show PASS
4. Only `gemini_client.py` appears in `git diff`
