# Requirements Verification Questions — Module 3a

Please answer each question by filling in the `[Answer]:` line. Each question has options A to D and an "Other" choice if you want to describe something different.

---

## Question 1: What should the tool return when an employee has no claims in the CSV file?

**Options:**
- A. An empty JSON list `[]`
- B. An error message saying "No claims found"
- C. A JSON object with a message field: `{"message": "No claims found"}`
- D. null

**Recommended:** A — An empty list is the standard pattern for "no results" in collection queries. It's simple for the model to handle and matches how other search tools work.

**Why this matters:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list for employee E999 who isn't in the data, so the behavior needs to be consistent.

[Answer]: A

---

## Question 2: What fields from the CSV should the tool return?

**Options:**
- A. All fields from the CSV exactly as they appear: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- B. Only the fields the test checks: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on (omit decided_by)
- C. A subset focused on what an employee would care about: claim_id, expense_date, vendor, category, amount, status, submitted_on
- D. Other (please describe)

**Recommended:** A — Return all fields. The test checks eight specific fields exist, but that doesn't mean we should hide decided_by. More data is safer than less, and the model can ignore what it doesn't need.

**Why this matters:** The tool description must list every field we return, and the model uses that description to interpret results.

[Answer]: A

---

## Question 3: Should the amount field be returned as a number or as a string?

**Options:**
- A. As a number (integer): `4200`
- B. As a string: `"4200"`
- C. As a formatted string with currency: `"₹4200"`
- D. Other (please describe)

**Recommended:** A — As a number. The description says "amounts in rupees" to explain the unit, but the value itself should be a number so the model can compare or sum amounts if needed. JSON numbers are safer for math.

**Why this matters:** The model might need to calculate totals or check if an amount exceeds a limit. Keeping it as a number makes that simpler.

[Answer]: A

---

## Question 4: How should the tool sort the claims?

**Options:**
- A. By expense_date, newest first (most recent expense at the top)
- B. By submitted_on, newest first (most recent submission at the top)
- C. By claim_id descending (assuming higher IDs are newer)
- D. Other (please describe)

**Recommended:** A — By expense_date, newest first. The requirement says "newest first" and the test for E012 expects `["EXP-0031", "EXP-0027"]`. EXP-0031's expense_date is 2026-12-02, EXP-0027's is 2026-11-20, so expense_date descending gives the right order.

**Why this matters:** The locked test `test_claims_come_newest_first` will fail if we sort incorrectly.

[Answer]: A

---

## Question 5: What should happen if the CSV file is missing or unreadable?

**Options:**
- A. Raise an error that stops the tool (the desk will show the error to the user)
- B. Return an empty list, as if the employee has no claims
- C. Log a warning to stderr and return an empty list
- D. Other (please describe)

**Recommended:** A — Raise an error. A missing data file is a system failure, not a "no results" scenario. The desk should know something is broken so it can be fixed.

**Why this matters:** We want to distinguish between "you have no claims" (normal) and "the data is unavailable" (a problem).

[Answer]: A

---

## Question 6: Should the tool validate that the asker_id exists in employees.csv?

**Options:**
- A. No validation needed; just return an empty list if the employee_id isn't in expense_claims.csv
- B. Yes; raise an error if the asker_id isn't a known employee
- C. Log a warning to stderr if the employee is unknown, but return an empty list
- D. Other (please describe)

**Recommended:** A — No validation. The test `test_an_unknown_employee_gets_no_claims` expects an empty list for E999, who isn't in employees.csv. Checking against employees.csv would add complexity and isn't required.

**Why this matters:** The tool's job is to return expense claims. If someone has no claims, the result is an empty list, whether they're a real employee or not.

[Answer]: A

---

## Assumptions

Based on the prompt, tests, and existing code, I'm assuming:

1. **The CSV files are in `data/` relative to the project root**, matching how other data files are organized.

2. **CSV reading uses Python's csv module or pandas**, following standard Python patterns. The csv module is lighter and already available.

3. **The tool description will be written in plain English for the AI model**, following the pattern of `search_handbook`: what it returns, the format, and that it takes no input.

4. **Error handling focuses on the "no asker" case**, as required by the test. Other errors (file I/O, invalid CSV) can use standard Python exceptions.

5. **The tool will be added below the comment "# Module 3a: add the get_my_expense_claims tool below this line."** in server.py.

Please confirm these assumptions are correct, or let me know what I should change.
