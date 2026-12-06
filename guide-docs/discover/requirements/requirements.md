# Requirements — Module 3a: Expense Claims Tool

## Goal

Add the `get_my_expense_claims` MCP tool to the FinnacleDesk server. This tool gives an employee secure access to their own expense claims data, returning only their claims as JSON, sorted newest first by expense date.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims belonging to the employee who made the request. Each claim is a JSON object with all fields from `data/expense_claims.csv`: claim_id, employee_id, expense_date, vendor, category, amount (as a number in rupees), status, decided_by, and submitted_on (dates in YYYY-MM-DD format).

**Test:** Call the tool as E017; it returns only EXP-0033. Call it as E012; it returns only EXP-0031 and EXP-0027.

### FR2: Sort claims newest first
Claims are sorted by expense_date in descending order, so the most recent expense appears first in the list.

**Test:** E012's claims come in the order `["EXP-0031", "EXP-0027"]` because EXP-0031's expense_date (2026-12-02) is after EXP-0027's (2026-11-20).

### FR3: Accept no inputs
The tool has no parameters. The AI model cannot specify which employee's claims to fetch; that is determined by the system only.

**Test:** The tool's input schema has no properties. `pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes.

### FR4: Return empty list when no claims exist
If the asker has no claims in the CSV, or if the asker_id is unknown, return an empty JSON list `[]`.

**Test:** Call the tool as E999 (not in the data); it returns `[]`.

## Guardrails

### G1: Asker identity comes from the system
The tool reads `asker_id` from the request's `_meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The `_meta` is set by `mcp_runtime.py` and never comes from the AI model. If `asker_id` is missing or None, the tool raises an error stating that the asker is required.

**How enforced:** The tool function uses `asker_id_from(ctx)` to get the asker, then checks if it's None. If so, it raises a RuntimeError with a message containing the word "asker".

**Test:** `pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes. A call with no `_meta` returns `isError=True` and a message mentioning "asker".

### G2: No way to request another employee's data
The tool accepts zero parameters, enforced by a Pydantic model with no fields. The model has no mechanism to specify an employee_id in the tool call.

**How enforced:** A Pydantic class defines the input schema with no fields. The @mcp.tool() decorator uses this schema to validate inputs.

**Test:** `pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` confirms the tool's inputSchema has no properties.

### G3: Output goes to stderr only
All logging uses `logger.info()` or `logger.error()`, which write to stderr. No `print()` statements exist in the tool code, because the MCP protocol uses stdout for communication and any print would break the connection.

**How enforced:** Code review and testing. The tool follows the pattern of `search_handbook`, which logs to stderr.

**Test:** The tool runs without protocol errors in all pytest tests and in `tools_check.py`.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` passes all 7 tests.
2. **Manual verification:** `uv run tools_check.py --as E017` returns only EXP-0033. `uv run tools_check.py --as E012` returns only E012's claims.
3. **System health:** `uv run check.py` passes all checks, confirming the server integrates correctly with the desk.
