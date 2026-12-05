# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send user questions to Google's Gemini API and return the answer with accurate token usage data. The function must handle transient failures by retrying, and report total time including retries.

## Functional Requirements

### FR1: Call Gemini API correctly
**What:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (desk's personality)

**Why:** This is Google's official API pattern. The system instruction shapes Gemini's behavior as FinnacleDesk.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction reach Gemini.

### FR2: Extract real token counts with fallback
**What:** Read token usage from `response.usage_metadata`:
- `prompt_token_count` → `input_tokens`
- `candidates_token_count` → `output_tokens`
- `total_token_count` → `total_tokens`

If `usage_metadata` is missing or any field is absent, use 0 for that field (defensive coding). Return these in `usage_metadata` dict.

**Why:** LangSmith calculates cost from these numbers. While Google should always provide them, defensive checks prevent crashes. Zero signals "unknown" rather than inventing fake numbers.

**Test:** `test_it_returns_the_real_token_counts` checks that returned counts match what Gemini provided (12, 5, 17 in the fake).

### FR3: Extract response text
**What:** Use `response.text` directly as the `reply` field. If Gemini has no text (empty string), return `""`.

**Why:** This is the actual answer the user sees in the chat page. The `.text` property is Google's convenient accessor.

**Test:** `test_it_returns_the_answer` verifies the reply contains Gemini's text ("Hello from Gemini.").

### FR4: Retry transient failures
**What:** Use tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` — try at most 3 times total
- `wait_exponential(multiplier=1, min=1, max=4)` — wait 1s, 2s, 4s between attempts

Retry any exception from `generate_content()`. After 3 failures, catch the final exception and raise `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts".

**Why:** Gemini can be temporarily overloaded (503 errors). Retrying with exponential backoff gives it time to recover, making the desk more reliable.

**Test:** 
- `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds.
- `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts happen, then `GeminiAPIError` is raised.

### FR5: Measure total duration including retries
**What:** Record `time.time()` before the retry loop starts and after it completes. Return the difference as `duration` in seconds.

**Why:** Shows the real user wait time, including any retry delays. The docstring says "including any retries", reflecting true user experience.

**Test:** `test_it_reports_how_long_the_call_took` checks that `duration` is a non-negative number.

## Guardrails

### G1: Never expose the API key
**What:** Read the key only via `os.getenv("GEMINI_API_KEY")`. Never print it, log it, or write it to any file.

**How enforced:** 
- Code uses `os.getenv()` with no print/log statements for the key.
- The finish stage runs a key check on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

**Test:** Manual check at Finish stage.

### G2: Don't modify given code
**What:** Only change the body of `call_gemini()` in `gemini_client.py`. Leave imports, `MODEL_NAME`, `GeminiAPIError`, `@traceable`, and all other files untouched.

**How enforced:** Execution plan lists only `gemini_client.py` as modified. Git diff will show changes only to that file.

**Test:** `git diff` output review at Code and test run stage.

### G3: Use exact library versions
**What:** Keep library versions in `pyproject.toml` as given. Don't add new dependencies.

**How enforced:** No changes to `pyproject.toml`.

**Test:** File comparison at Code and test run stage.

## Testing Strategy

**Unit tests** (`tests/test_module1.py`):
- Uses a fake Gemini client, so no API key needed for most tests
- Six tests cover: answer extraction, token counts, API parameters, duration, single retry, three retries
- One `@pytest.mark.live` test calls real Gemini (skipped unless `RUN_LIVE=1`)

**Integration test** (`uv run ask.py`):
- Sends "What is FinnacleDesk?" through the full stack: CLI → handler → call_gemini → real Gemini
- Verifies reply and token counts appear in JSON output

**System check** (`uv run check.py`):
- Seven checks including environment settings, endpoints, Gemini API, LangSmith, and handler function
- Must all pass (PASS on every line)

**Success criteria:** All three test types pass with real output shown.
