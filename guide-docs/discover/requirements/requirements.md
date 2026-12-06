# Requirements: Module 4 — decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or sent to a manager, using three financial rules in plain Python code with no AI calls, file access, or database queries.

## Functional Requirements

### FR-1: Meal limit check (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade.

- Grades 1, 2, 3 have limits ₹1500, ₹2000, ₹2500 respectively (from `rules["meal_limit"]`)
- Amount exactly at the limit passes (₹2500 for grade 3 passes)
- Amount over the limit by even one rupee fails
- If the grade is empty (`""`) or not in the meal_limit dict, the limit is unknown: send to manager review

**Test:** Compare claim amount against `rules["meal_limit"][claim["grade"]]`. Record what was compared in the check's `checked` field.

### FR-2: 30-day deadline check (FIN-003)
The expense must be at most 30 calendar days old.

- Age in days is `(today - expense_date).days`
- 30 days old passes, 31 days old is refused
- Parse `expense_date` from string "YYYY-MM-DD" to `datetime.date` for comparison
- Compare as date objects, never as text strings

**Test:** Subtract expense_date from today and check the result is ≤ 30 days. Record what was compared.

### FR-3: Duplicate check (FIN-008)
Refuse if an earlier claim has the same vendor and expense date.

- Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims` at the start
- Normalize vendors: convert to uppercase, strip leading/trailing spaces, collapse multiple spaces to one (e.g., `" Cafe  Aroma "` becomes `"CAFE AROMA"`)
- Each duplicate check is a single set lookup: `(normalized_vendor, expense_date) in earlier_set`
- Same vendor on a different date is not a duplicate

**Test:** Normalize both the claim's vendor and all earlier vendors the same way, then check for the pair in the set. Record what was compared.

### FR-4: Decision logic
Return the right decision and decided_by based on which rules pass or fail.

- **Refused**: If FIN-008 fails (duplicate), refuse with `decided_by = "FIN-008"`. If not a duplicate but FIN-003 fails (too old), refuse with `decided_by = "FIN-003"`. Duplicates take priority over age.
- **Approved**: Only if all three rules pass, approve with `decided_by = "AUTO-001"`
- **Manager review**: If FIN-001 fails (over limit or unknown grade), or any other condition that isn't clearly approved or refused, send to manager review with `decided_by = ""`

### FR-5: Checks list
Return a `checks` list with all three rule results, every time, in order: FIN-001, FIN-003, FIN-008.

Each check is a dict:
```python
{
    "rule_id": "FIN-001",  # or FIN-003, FIN-008
    "name": "Meal limit for grade",  # descriptive name
    "checked": "₹2600 against limit ₹2500 for grade 3",  # what was compared
    "passed": False  # True or False
}
```

The `checked` field must show the actual values compared, not placeholders.

## Guardrails

### G-1: Pure function
`decide_claim()` has no side effects: no AI calls, no file reads, no database queries, no access to the system clock. Everything it needs arrives as arguments. This makes the function easy to test, easy to reason about, and impossible for an attacker to manipulate with external data.

**How enforced:** The function signature takes all inputs as arguments. Tests run with no external dependencies.

### G-2: Safe-by-default decisions
Anything not clearly approved goes to manager review, never to automatic approval. Unknown grades, missing data, or edge cases a human hasn't thought through yet are always escalated.

**How enforced:** The decision logic only returns "approved" when all three rules explicitly pass. All other paths go to "manager_review" or "refused".

### G-3: Refusal priority
Duplicates (FIN-008) always win over deadline failures (FIN-003) when both rules fail. This prevents someone from resubmitting an old duplicate claim that might slip through on a technicality.

**How enforced:** Check FIN-008 and if it fails, set `decision = "refused"` and `decided_by = "FIN-008"` regardless of FIN-003's result.

## Testing Each Requirement

| Requirement | Test |
|-------------|------|
| FR-1: Meal limit by grade | `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()` |
| FR-1: Unknown grade | `test_no_known_limit_for_the_grade_goes_to_the_manager()` |
| FR-2: 30-day deadline | `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()` |
| FR-3: Duplicate detection | `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()` |
| FR-4: Refusal priority | `test_a_duplicate_wins_over_the_deadline()` |
| FR-4: Approval when all pass | `test_a_claim_that_passes_all_three_rules_is_approved()` |
| FR-5: Checks list | `test_each_check_says_what_was_compared()` |

All tests run with `uv run pytest tests/test_module4.py`.
