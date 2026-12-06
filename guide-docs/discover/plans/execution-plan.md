# Execution Plan: Module 4

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules.

**What it will do:**
- Parse the expense_date string to a date object
- Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: compare amount against the meal limit for the grade
- Check FIN-003: compare age in days against 30
- Check FIN-008: look up (normalized_vendor, date) in the earlier claims set
- Build the checks list with all three results
- Return the decision based on which rules passed or failed

**No other files change.** The given files (`claim_decision.py`, `tests/test_module4.py`, etc.) are used as-is.

## Tests to run

1. **`uv run pytest tests/test_module4.py`** — the 12 locked tests for this module
2. **`uv run pytest`** — all tests including earlier modules, to ensure nothing broke
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`** — integration test through the chat page
4. **`uv run check.py`** — code quality and format checks

## What we will not do

- We will not change the locked test file `tests/test_module4.py`
- We will not add logging, error messages, or input validation beyond what the tests require (the caller, `claim_decision.py`, already validates its inputs before calling us)
- We will not add extra features like caching, configuration, or reporting
- We will not modify the given files (`claim_decision.py`, `receipt_reader.py`, etc.)

## Why this is safe

The function is pure Python with no side effects. It only reads its arguments and returns a result. If the implementation is wrong, the tests will catch it immediately, and nothing is written to a file or database until the tests pass.
