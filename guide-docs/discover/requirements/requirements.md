# Requirements: Module 5 — Signed Links and "First Click Wins"

## Goal

Fill in four functions in `links.py` to create and validate approval links with HMAC-SHA256 signatures, and enforce "first click wins" for manager decisions.

## Functional Requirements

### FR1: Create a signature (sign)
The `sign(payload, key)` function computes the HMAC-SHA256 of the payload string (UTF-8 encoded) using the key bytes, and returns it as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` checks that the signature for a known payload and key matches the expected hex string, that different payloads and keys produce different signatures, and that every character is a hex digit.

### FR2: Create a token (make_token)
The `make_token(claim_id, decision, expires_at, key)` function builds a token in the format `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

**Test:** `test_a_good_link_works()` checks that the token starts with the claim_id, has exactly four dot-separated parts, and passes validation.

### FR3: Validate a token (check_token)
The `check_token(token, key, now)` function validates the token's structure, signature, and expiry, and returns a tuple `(outcome, claim_id, decision)`:
- **outcome = "invalid"**: The token has the wrong structure (not four dot-separated parts; claim_id doesn't match pattern `[A-Z]{3}-\d+`; decision is not "approve" or "reject"; expiry is not digits; signature is not 64 lowercase hex characters), or the signature doesn't match. Return `("invalid", "", "")`.
- **outcome = "expired"**: The token is valid but `now >= expires_at`. Return `("expired", claim_id, decision)`.
- **outcome = "ok"**: The token is valid and not expired. Return `("ok", claim_id, decision)`.

Validation order: check structure first, then compute and compare signatures (using `hmac.compare_digest()` for timing safety), then check expiry.

**Tests:** 
- `test_a_good_link_works()`: valid token returns "ok"
- `test_a_changed_letter_is_refused()`: changing any part makes outcome "invalid"
- `test_a_link_signed_with_another_key_is_refused()`: wrong key makes outcome "invalid"
- `test_a_badly_formed_token_is_refused()`: malformed tokens return "invalid"
- `test_an_expired_link_is_refused()`: expired tokens return "expired" with claim_id and decision

### FR4: Record the first decision (record_decision)
The `record_decision(conn, claim_id, new_status)` function records the manager's decision using one guarded UPDATE: `UPDATE claims SET status = new_status, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether this was the first click (1 = first, 0 = already decided). Return True if first, False if already decided. Don't commit; the caller owns the transaction.

**Tests:**
- `test_the_first_click_records_the_decision()`: first click returns True and sets status to "approved"
- `test_a_second_click_changes_nothing()`: second click returns False and status stays "approved"
- `test_a_claim_that_is_not_waiting_is_never_changed()`: claims not in "manager_review" are never changed

## Guardrails

### G1: No forged or altered links
Every token carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing any character in the claim_id, decision, expiry, or signature makes validation fail. The signature is compared with `hmac.compare_digest()` instead of `==`, so the comparison time doesn't reveal how many characters matched (timing attack protection).

**Code enforcement:** `check_token()` computes the expected signature and compares it with `hmac.compare_digest()`. Any mismatch returns "invalid".

**Test:** `test_a_changed_letter_is_refused()` changes one character in each part of the token and verifies all are refused.

### G2: Only the first decision counts
If the manager clicks Approve twice, or Approve then Reject, only the first click changes the database. Even if two clicks arrive at the same moment (concurrent requests), only one succeeds. This is enforced with one SQL UPDATE whose WHERE clause includes `status = 'manager_review'`. The row count tells whether the row was still waiting: 1 means first click, 0 means already decided.

**Code enforcement:** `record_decision()` uses `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and returns True if `cursor.rowcount == 1`, False otherwise. No separate read-then-write.

**Test:** `test_a_second_click_changes_nothing()` calls `record_decision()` twice and checks the second returns False and the status is unchanged.

### G3: The key never leaks
The secret key (32 random bytes in `data/approval.key`) is never printed, logged, or committed to version control. The four functions in `links.py` receive the key as a parameter but don't store or output it.

**Code enforcement:** No print, log, or file write in the four functions. `data/approval.key` is already in `.gitignore`.

**Test:** At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for hardcoded keys (finds nothing), and `git check-ignore data/approval.key` confirms the key file is ignored.

## Testing Summary

- **Unit tests:** `uv run pytest tests/test_module5.py` runs seven tests that call the four functions directly with test data (no web server, no API key).
- **Integration test:** `uv run approvals.py list` shows a waiting claim with Approve and Reject links; `uv run approvals.py decide "<link>"` prints "Decision recorded: approved" the first time and "Decision already recorded" the second time.
- **Full suite:** `uv run pytest` passes all tests from earlier modules.
- **Code quality:** `uv run check.py` passes every line (style, type hints, etc.).
