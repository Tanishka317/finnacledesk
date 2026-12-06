# G.U.I.D.E. Audit Trail — Module 3a

## Start, 2026-12-06T05:22:45Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide state (new module), existing MCP server pattern, tests, data files, and runtime code.
**Decision:** Starting Module 3a at Requirements stage.

## Requirements, 2026-12-06T05:34:21Z
**Student said:** "i have given all the answers now continue"
**Done:** Wrote requirements.md covering the tool's goal, four functional requirements, three guardrails, and how each will be tested.
**Decision:** Requirements document complete, waiting for approval.

## Requirements Approval, 2026-12-06T05:38:04Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Moving to execution plan.

## Execution Plan, 2026-12-06T05:42:00Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md showing one file to change, no new tests, four verification steps, and one unit of work.
**Decision:** Execution plan approved, moving to code generation plan.

## Code Generation Plan, 2026-12-06T05:44:51Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 15 steps: define input model, tool function and docstring, read and validate asker, read CSV, filter and sort claims, return JSON, then run all four verification commands.
**Decision:** Code generation plan approved, moving to code implementation.

## Code and Test Run, 2026-12-06T05:47:07Z
**Student said:** (continuing)
**Done:** Added get_my_expense_claims tool to server.py. Ran all tests: pytest 7/7 pass, tools_check.py confirms E017 sees only EXP-0033 and E012 sees only their claims in correct order, check.py 7/8 pass (1 failure is Gemini API quota, not Module 3a code).
**Decision:** Code complete and verified, waiting for student's done checks approval.

## Finish, 2026-12-06T05:54:37Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Updated guide-state.md and audit.md. Ready to stage files, check for keys, and commit.
**Decision:** Proceeding to git operations.
