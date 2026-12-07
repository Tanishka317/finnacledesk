# Code Generation Plan: Module 5

## Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` at the top of links.py
- [x] Replace the `NotImplementedError` in `sign()` with:
  - Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
  - Return the hexadecimal digest: `.hexdigest()`
- [x] The result is 64 lowercase hex characters (hexdigest() returns lowercase by default)

## Step 2: Implement make_token()
- [x] Replace the `NotImplementedError` in `make_token()` with:
  - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
  - Compute the signature: `sig = sign(payload, key)`
  - Return the full token: `f"{payload}.{sig}"`

## Step 3: Implement check_token()
- [x] Import `re` at the top of links.py for pattern matching
- [x] Replace the `NotImplementedError` in `check_token()` with validation logic:
  - Split the token by dots: `parts = token.split(".")`
  - Check there are exactly 4 parts; if not, return `("invalid", "", "")`
  - Extract: `claim_id, decision, expiry_str, provided_sig = parts`
  - Validate claim_id matches pattern `[A-Z]{3}-\d+` using regex
  - Validate decision is "approve" or "reject"
  - Validate expiry_str is all digits (use `.isdigit()`)
  - Validate provided_sig is exactly 64 lowercase hex characters (check length and all chars in '0123456789abcdef')
  - If any validation fails, return `("invalid", "", "")`
  - Compute expected signature: `expected_sig = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
  - Compare signatures: `if not hmac.compare_digest(expected_sig, provided_sig): return ("invalid", "", "")`
  - Check expiry: `if now >= int(expiry_str): return ("expired", claim_id, decision)`
  - Return `("ok", claim_id, decision)`

## Step 4: Implement record_decision()
- [x] Replace the `NotImplementedError` in `record_decision()` with:
  - Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
  - Return whether this was the first click: `return cursor.rowcount == 1`
  - No commit (the caller handles the transaction)

## Step 5: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and check all 7 tests pass
- [x] Run `uv run pytest` and check all tests from earlier modules still pass
- [x] Run `uv run check.py` and verify no errors (8/9 passed; 1 failure is API quota, not our code)

## Step 6: Integration testing
- [x] Run `uv run approvals.py list` to see a waiting claim with links (file RC-10 as E013 if needed)
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"
