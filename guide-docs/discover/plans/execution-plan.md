# Execution Plan — Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (change)
Add the `get_my_expense_claims` tool function below the existing `search_handbook` tool. This includes:
- An empty Pydantic input model `GetMyExpenseClaimsInput` to enforce zero parameters
- The `@mcp.tool()` decorated function with a docstring describing what the AI model will see
- Logic to read the asker from `ctx.request_context.meta` using `getattr()`
- Error handling for missing asker_id
- CSV reading from `data/expense_claims.csv`
- Filtering claims by employee_id matching the asker
- Sorting by expense_date descending
- Converting amounts to integers
- Returning JSON

## Tests to Write

No new test files. The locked test `tests/test_module3a.py` already has 7 tests covering all requirements. I will verify the implementation by running:
1. `uv run pytest tests/test_module3a.py` (all 7 tests must pass)
2. `uv run tools_check.py --as E017` (manual check: only EXP-0033 appears)
3. `uv run tools_check.py --as E012` (manual check: only E012's claims appear)
4. `uv run check.py` (system health check)

## What We Will Not Do

- Not changing any given files: `mcp_runtime.py`, `tests/test_module3a.py`, data CSV files, or `handler.py`
- Not adding pagination or filtering options (the tool returns all claims for the asker)
- Not adding a separate tool for checking claim status or updating claims (out of scope)
- Not integrating this tool with the agent in `handler.py` yet (that's Module 3b)

## Work Units

This is **one unit of work**: adding one tool function to the existing MCP server file. It follows the established pattern of `search_handbook`, keeping the implementation focused and testable.
