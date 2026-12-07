# Requirements Verification Questions: Module 5

## Question 1: Token validation order
When checking a token, which validation should happen first: form validation (checking the structure has 4 parts separated by dots) or signature validation (computing and comparing the HMAC)?

A. Check the form first, then only compute the signature if the form is valid (saves computation on obviously bad tokens)  
B. Always compute the signature first to avoid timing attacks  
C. Check both simultaneously  
D. Other (please describe)

**Recommended: A** — Computing a signature is more expensive than checking a string's structure. If the token is "nonsense" or missing parts, we can reject it immediately without touching cryptography. The timing-safe comparison with `hmac.compare_digest()` protects against timing attacks when we do compare signatures.

[Answer]:A

---

## Question 2: Expired token details
When a token has expired but has a valid signature, should `check_token()` return the claim_id and decision, or return empty strings like it does for invalid tokens?

A. Return the claim_id and decision (the test expects this: "expired", claim_id, decision)  
B. Return empty strings like invalid tokens  
C. Other (please describe)

**Recommended: A** — The test `test_an_expired_link_is_refused()` expects `("expired", "EXP-0035", "reject")`, so the caller can show a helpful message like "This link for EXP-0035 has expired" instead of just "Invalid link".

[Answer]:A

---

## Question 3: Database error handling
If the UPDATE in `record_decision()` raises a database exception (connection lost, constraint violation, etc.), should the function catch it or let it bubble up to the caller?

A. Let it bubble up — `approvals.py` owns the transaction and will roll back on any exception  
B. Catch it and return False  
C. Catch it, log it, and return False  
D. Other (please describe)

**Recommended: A** — The docstring says "`approvals.py` runs this inside its own transaction", and the given code in `approvals.py` has `try/except BaseException` with rollback. If we catch the exception here, the caller won't know something went wrong.

[Answer]:A

---

## Question 4: Claim ID validation in check_token
The tests show claim IDs like "EXP-0035". Should `check_token()` validate that the claim_id part matches this pattern, or accept any non-empty string as long as the token has four dot-separated parts?

A. Validate the pattern: starts with three uppercase letters, hyphen, then digits  
B. Accept any non-empty string in the claim_id position  
C. Check only that it's not empty  
D. Other (please describe)

**Recommended: A** — The docstring says "claim IDs look like EXP-0035", and the tests use this pattern. Validating it means a token like "nonsense.approve.123.abc..." gets rejected as invalid instead of being checked further.

[Answer]:A

---

## Question 5: Decision validation
Should `check_token()` validate that the decision is exactly "approve" or "reject", or accept any non-empty string?

A. Validate it must be exactly "approve" or "reject"  
B. Accept any non-empty string  
C. Other (please describe)

**Recommended: A** — The docstring says "the decision is approve or reject", and the tests only use these two values. Any other value means the token is invalid.

[Answer]:A

---

## Question 6: Signature case sensitivity
The docstring for `sign()` says "64 lower-case hexadecimal characters". Should `check_token()` reject a token if the signature has uppercase hex characters (A-F instead of a-f)?

A. Reject tokens with uppercase hex in the signature  
B. Accept both uppercase and lowercase (normalize before comparing)  
C. Other (please describe)

**Recommended: A** — The contract says lowercase. If someone hand-edits a link and types "A" instead of "a", that's a changed character and the signature won't match anyway when we compare it to our computed signature (which is lowercase).

[Answer]:A

---

## Assumptions

1. **The key is always 32 bytes**: The tests use `KEY = b"k" * 32`, and `approvals.py` creates 32 random bytes. The code doesn't need to validate key length.

2. **Expiry timestamps fit in a Python int**: The tests use Unix timestamps (seconds since 1970), and Python 3 ints have unlimited precision, so no overflow checking is needed.

3. **UTF-8 encoding for the payload**: When signing, the payload string is encoded as UTF-8 bytes.

4. **The database connection is open and working**: `record_decision()` doesn't check if the connection is valid; the caller handles that.

5. **No logging in the four functions**: The functions are pure logic; `approvals.py` handles logging.
