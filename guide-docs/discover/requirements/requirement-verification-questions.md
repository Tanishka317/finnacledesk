# Requirement Verification Questions: Module 4

## Questions

### 1. Date comparison boundary
When comparing expense_date to today for the 30-day deadline, should a claim that is exactly 30 days old pass?

**A)** Yes, 30 days old passes (today minus 30 days is the oldest allowed date)  
**B)** No, 30 days old fails (only 0-29 days pass)  
**C)** Use "less than or equal to 30 days" as the strict interpretation  
**D)** Other (please describe)

**Recommended: A** — The test `test_thirty_days_old_passes()` and the docstring "30 days passes, 31 fails" make this clear. The age in days is `(today - expense_date).days`, and that must be <= 30.

[Answer]:A

---

### 2. Duplicate check: vendor normalization details
The rule says vendors match "ignoring capitals and extra spaces". Should we also strip leading/trailing spaces?

**A)** Yes, strip and normalize all whitespace: `" Cafe  Aroma "` becomes `"cafe aroma"`  
**B)** Only collapse internal spaces but keep leading/trailing  
**C)** The tests show the approach: strip, lowercase, and collapse multiple spaces to one  
**D)** Other (please describe)

**Recommended: A/C** — The test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`, which requires stripping outer spaces, lowercasing, and collapsing internal spaces.

[Answer]:D
Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it."

---

### 3. Order of refusal when multiple rules fail
If a claim is both past the deadline (FIN-003) and a duplicate (FIN-008), which decided_by should win?

**A)** FIN-008 (duplicate) — it's checked last in the order  
**B)** FIN-003 (deadline) — it's checked before duplicates  
**C)** Check duplicates first, so FIN-008 wins  
**D)** Other (please describe)

**Recommended: A** — The test `test_a_duplicate_wins_over_the_deadline()` shows that FIN-008 wins. This means we check in order but refusals from later checks take precedence, OR we check duplicates first despite the "in this order" note.

[Answer]:A

---

### 4. What counts as "no limit known" for the meal limit check?
Should the following cases go to manager review?

- Empty grade string `""`
- Grade not in the meal_limit dict (e.g., grade "4")

**A)** Yes, both should go to manager review  
**B)** Only empty string; unknown grades should raise an error  
**C)** The tests show both should go to manager review  
**D)** Other (please describe)

**Recommended: A/C** — The docstring says "no limit known for the grade" goes to manager review. The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` uses an empty grade.

[Answer]:A

---

### 5. Exactly at the limit
If a claim amount equals the meal limit exactly (e.g., ₹2500 for grade 3), does it pass FIN-001?

**A)** Yes, at or under the limit passes  
**B)** No, only under (not equal) passes  
**C)** The docstring says "at or under"  
**D)** Other (please describe)

**Recommended: A/C** — The docstring says "at or under the limit" and the test `test_exactly_at_the_meal_limit_passes()` confirms this.

[Answer]:A

---

### 6. Date format in earlier_claims
The claim has `expense_date` as a string "YYYY-MM-DD". Do earlier_claims also have it as a string, or as a date object?

**A)** String, same format as the incoming claim  
**B)** Already parsed as datetime.date objects  
**C)** The tests and claim_decision.py show it's a string  
**D)** Other (please describe)

**Recommended: A/C** — The test shows `{"vendor": "...", "expense_date": "2026-12-07"}` as a string. We'll parse both.

[Answer]:A

---

## Assumptions

Based on the code and tests, I'm making these assumptions:

1. **All three checks run every time**: Even if a claim fails FIN-001, we still check FIN-003 and FIN-008 so the `checks` list always has all three entries.

2. **The checks list order**: FIN-001, then FIN-003, then FIN-008, as stated in the docstring.

3. **Refusal priority**: If multiple rules fail, the last failing rule (in check order) determines `decided_by` for a refusal. But the test `test_a_duplicate_wins_over_the_deadline()` suggests FIN-008 wins even if FIN-003 also failed, which means duplicates might be checked first OR take priority.

4. **Manager review conditions**: Any of these sends the claim to manager review (not approval):
   - Amount over the meal limit for the grade
   - Grade is empty or not in the meal_limit dict
   - Any scenario not explicitly "approved" or "refused"

5. **Date parsing**: We'll parse `expense_date` from string format "YYYY-MM-DD" to `datetime.date` for comparison.

6. **Vendor normalization**: Convert to lowercase, strip leading/trailing whitespace, and collapse multiple spaces to single spaces for comparison.

Please review these questions and assumptions. If they all look correct based on the tests, I'll proceed with writing the requirements document.
