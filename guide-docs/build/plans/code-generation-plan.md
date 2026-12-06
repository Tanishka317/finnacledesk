# Code Generation Plan — Module 3a

## Steps

- [x] **Step 1:** Add the empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields, to enforce that the tool accepts no parameters.

- [x] **Step 2:** Add the `@mcp.tool()` decorated function `get_my_expense_claims` that takes only `ctx: Context` as a parameter.

- [x] **Step 3:** Write the function's docstring describing what the AI model sees: the tool returns a JSON list of the asker's expense claims with all CSV fields (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees as a number, status, decided_by, submitted_on as YYYY-MM-DD), sorted newest first by expense_date, and takes no input.

- [x] **Step 4:** Inside the function, call `asker_id_from(ctx)` to get the asker_id from the request's `_meta`.

- [x] **Step 5:** Check if asker_id is None; if so, raise a RuntimeError with a message that includes the word "asker".

- [x] **Step 6:** Log the tool call to stderr using `logger.info()` with the asker_id.

- [x] **Step 7:** Read `data/expense_claims.csv` using Python's csv.DictReader to get all claims as dictionaries.

- [x] **Step 8:** Filter the claims to keep only those where `employee_id` matches the asker_id.

- [x] **Step 9:** Convert the `amount` field from string to integer for each claim.

- [x] **Step 10:** Sort the filtered claims by `expense_date` in descending order (newest first).

- [x] **Step 11:** Return the sorted claims list as JSON using `json.dumps()` with `ensure_ascii=False`.

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass.

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears.

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify only E012's claims appear in the correct order.

- [x] **Step 15:** Run `uv run check.py` and verify all checks pass.
