# Execution Plan: Module 5

## Files to change

### links.py (modify)
Fill in the four functions that currently raise `NotImplementedError`:

1. **sign(payload, key)** — Use `hmac.new()` with the key and `hashlib.sha256`, compute the HMAC over the UTF-8-encoded payload, and return `.hexdigest()` (which gives lowercase hex).

2. **make_token(claim_id, decision, expires_at, key)** — Join the first three parts with dots, call `sign()` on that string, and return the payload with the signature appended.

3. **check_token(token, key, now)** — Validate structure (four parts, claim_id matches `[A-Z]{3}-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 lowercase hex), compute the expected signature, compare with `hmac.compare_digest()`, check expiry, return the appropriate tuple.

4. **record_decision(conn, claim_id, new_status)** — Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and return `cursor.rowcount == 1`.

## Tests to write

No new test files. The locked tests in `tests/test_module5.py` cover all four functions.

## Tests to run

1. `uv run pytest tests/test_module5.py` — Seven unit tests for the four functions
2. `uv run pytest` — All tests including earlier modules
3. `uv run approvals.py list` — Shows waiting claims with links (integration test)
4. `uv run approvals.py decide "<link>"` — Records decision, then shows "already recorded" on second run
5. `uv run check.py` — Code quality checks

## What we will not do

- We will not modify `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given and locked).
- We will not add logging or error handling beyond what the docstrings specify.
- We will not create new test files unless the existing tests fail to cover something (they appear complete).
- We will not validate the key length or other properties of the key (the given code handles this).

## Order of work

1. Implement `sign()` first (the other functions depend on it)
2. Implement `make_token()` (uses `sign()`)
3. Implement `check_token()` (uses `sign()` and `hmac.compare_digest()`)
4. Implement `record_decision()` (independent of the signature functions)
5. Run the tests and fix any issues
