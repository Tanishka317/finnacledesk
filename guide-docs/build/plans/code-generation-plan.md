# Code Generation Plan: Module 4

## Steps

### Step 1: Helper function to normalize vendor names
- [x] Write a helper function `_normalize_vendor(vendor: str) -> str` inside `claim_rules.py`
- [x] Strip leading/trailing whitespace, convert to uppercase, collapse multiple spaces to one
- [x] Example: `" Cafe  Aroma "` → `"CAFE AROMA"`

### Step 2: Build the earlier claims set
- [x] At the start of `decide_claim()`, create an empty set for earlier claims
- [x] Loop through `earlier_claims` and for each one:
  - [x] Parse its `expense_date` string to a `date` object using `date.fromisoformat()`
  - [x] Normalize its vendor using the helper function
  - [x] Add the tuple `(normalized_vendor, parsed_date)` to the set

### Step 3: Parse the current claim's expense date
- [x] Parse `claim["expense_date"]` from string to `date` object using `date.fromisoformat()`
- [x] Store it in a variable for reuse

### Step 4: Check FIN-001 (meal limit)
- [x] Get the grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If the grade has no limit (None or missing), mark the check as failed
- [x] Otherwise, compare `claim["amount"] <= limit`
- [x] Build the check dict with rule_id="FIN-001", name, checked string showing the comparison, and passed boolean

### Step 5: Check FIN-003 (30-day deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check if age is <= `rules["max_age_days"]` (30)
- [x] Build the check dict with rule_id="FIN-003", name, checked string showing the comparison, and passed boolean

### Step 6: Check FIN-008 (duplicate)
- [x] Normalize the current claim's vendor using the helper function
- [x] Look up `(normalized_vendor, expense_date)` in the earlier claims set
- [x] The check passes if the tuple is NOT in the set (not a duplicate)
- [x] Build the check dict with rule_id="FIN-008", name, checked string, and passed boolean

### Step 7: Determine the decision
- [x] If FIN-008 failed (duplicate found), set `decision = "refused"` and `decided_by = "FIN-008"`
- [x] Else if FIN-003 failed (too old), set `decision = "refused"` and `decided_by = "FIN-003"`
- [x] Else if FIN-001 failed (over limit or unknown grade), set `decision = "manager_review"` and `decided_by = ""`
- [x] Else all three passed, set `decision = "approved"` and `decided_by = "AUTO-001"`

### Step 8: Return the result
- [x] Return a dict with `{"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}`
- [x] The checks list has FIN-001, FIN-003, FIN-008 in that order

## Notes

- The helper function makes the vendor normalization testable and reusable
- Building the earlier claims set once at the start means each duplicate check is O(1)
- Parsing dates early avoids repeating the parse logic
- The decision logic follows the priority: duplicates win over deadline, and anything unclear goes to manager review
