# Requirement Verification Questions - Module 1

## Question 1: Response text extraction

When Gemini returns a response, how should we extract the answer text?

**A)** Use `response.text` directly (simplest approach, works for single-part responses)  
**B)** Iterate through `response.candidates[0].content.parts` and concatenate  
**C)** Check if response has candidates before accessing text  
**D)** Other (please describe)

**Recommended: A** — The docstring asks for `response.text`, and Google's genai library provides this as a convenient property. If there's no text, it returns an empty string, which the docstring specifies as the fallback.

[Answer]:A

---

## Question 2: Exception handling for retries

Which exceptions should trigger a retry (network issues, rate limits), vs immediately failing?

**A)** Retry all exceptions from `generate_content()` (safest, handles any transient issue)  
**B)** Retry only specific exceptions like `ResourceExhausted`, `ServiceUnavailable`  
**C)** Retry only `RuntimeError` (matches what the test file raises)  
**D)** Other (please describe)

**Recommended: A** — We can't predict all transient errors Gemini might return. The tenacity retry wrapper will catch any exception from the call, try 3 times total, then let the exception through. We'll catch that final exception and wrap it in `GeminiAPIError` with a helpful message.

[Answer]:A

---

## Question 3: Duration measurement scope

What should the `duration` field measure?

**A)** Only the successful API call time (excludes retry waits)  
**B)** Total time including all retries and waits (reflects real user experience)  
**C)** Average time per attempt  
**D)** Other (please describe)

**Recommended: B** — The docstring says "the seconds the call took, including any retries." This gives an accurate picture of how long the user waited. We'll record `time.time()` before the retry loop starts and after it completes.

[Answer]:B

---

## Question 4: Empty response handling

If Gemini returns a response with no text (edge case), what should we do?

**A)** Return `reply: ""` as the docstring specifies  
**B)** Raise `GeminiAPIError("No response text")`  
**C)** Retry the call  
**D)** Other (please describe)

**Recommended: A** — The docstring explicitly says `reply: the answer's text ("" if there is none)`. An empty response isn't an error; Gemini responded successfully, it just had nothing to say. The token counts will still be valid.

[Answer]:A

---

## Question 5: Tenacity retry configuration

The rules specify exponential backoff with `multiplier=1, min=1, max=4`. Should we retry on all exceptions?

**A)** Yes, use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`  
**B)** No, add `retry=retry_if_exception_type(...)` to limit which exceptions trigger retry  
**C)** Use `before_sleep` logging to track retry attempts  
**D)** Other (please describe)

**Recommended: A** — The simplest approach that matches the requirements. Any exception from `generate_content()` triggers retry. After 3 total attempts, tenacity stops retrying and re-raises the last exception, which we catch and wrap in `GeminiAPIError`.

[Answer]:A

---

## Question 6: Token count fallback

If `usage_metadata` is missing or incomplete (defensive coding), what should we do?

**A)** Return zeros for missing token counts  
**B)** Raise `GeminiAPIError` immediately  
**C)** Trust that Google always provides `usage_metadata` (match the docstring requirement)  
**D)** Other (please describe)

**Recommended: C** — The requirements say "Never estimate or invent them." If Gemini doesn't provide token counts, that's an API contract violation and should fail. The tests show that `usage_metadata` is always present. We'll access the fields directly; if they're missing, Python will raise `AttributeError`, which becomes a `GeminiAPIError`.

[Answer]:A

---

## Assumptions

1. **API key is valid**: `.env` contains a working `GEMINI_API_KEY`. Invalid keys will fail all 3 retries and raise `GeminiAPIError`.

2. **LangSmith integration**: The existing `@traceable` decorator will automatically receive the returned dict and extract token counts from `usage_metadata`. We don't need to call LangSmith directly.

3. **Single-turn only**: Module 1 handles one message at a time (no conversation history). The `contents` parameter takes a simple string, not a list of turns.

4. **Model name is correct**: `MODEL_NAME = "gemini-3.5-flash-lite"` is a valid model identifier. If it's wrong, all calls will fail.

5. **Synchronous execution**: No async needed. The function signature shows regular `def`, not `async def`.

6. **Test fidelity**: The fake client in tests accurately simulates the real Google genai API's response structure.
