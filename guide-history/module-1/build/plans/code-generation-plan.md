# Code Generation Plan - Module 1: The Gemini Call

## File: `gemini_client.py`

### Step 1: Create the retry-wrapped internal function
- [x] Define `_call_with_retry(client, message_text, config)` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside this function, call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why internal function:** Keeps the retry logic separate from duration measurement. The outer function measures total time; tenacity handles the retry waits.

### Step 2: Set up the client and configuration
- [x] Record start time: `start_time = time.time()`
- [x] Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`

**Why this order:** Time starts before any API calls. Client creation is cheap (no network call yet). Config is built once and reused across retries.

### Step 3: Call Gemini with exception handling
- [x] Wrap `_call_with_retry(client, message_text, config)` in a try-except block
- [x] In the try block, capture the response
- [x] In the except block (catching `Exception`), raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why broad exception:** Tenacity will retry any exception, then re-raise the last one. We catch whatever escapes and wrap it in our custom error type. `handler.py` turns this into a friendly message.

### Step 4: Extract response data
- [x] Get text: `reply = response.text` (empty string if no text)
- [x] Get usage metadata: `usage = response.usage_metadata`
- [x] Extract token counts with defensive checks:
  - `input_tokens = getattr(usage, "prompt_token_count", 0)`
  - `output_tokens = getattr(usage, "candidates_token_count", 0)`
  - `total_tokens = getattr(usage, "total_token_count", 0)`

**Why getattr with defaults:** Per Q6 answer, return zeros if fields are missing rather than crashing. This handles unexpected API responses gracefully.

### Step 5: Calculate duration and build return dict
- [x] Record end time: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`
- [x] Build and return dict:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why this structure:** Matches the docstring's return type and what `handler.py` expects. LangSmith's `@traceable` decorator will automatically extract these values.

### Step 6: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`

**Why last:** Ensures we don't leave a half-implemented function that still raises.

## Verification Checklist (before marking done)

After writing the code:
- [x] The `@traceable` decorator line above the function is unchanged
- [x] The function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:` is unchanged
- [x] The docstring is unchanged
- [x] All imports at the top of the file are unchanged
- [x] `MODEL_NAME` and `GeminiAPIError` definitions are unchanged
- [x] No API keys are printed or logged in the code
- [x] The code uses exactly `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] The code uses exactly `types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] The retry decorator uses exactly `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
