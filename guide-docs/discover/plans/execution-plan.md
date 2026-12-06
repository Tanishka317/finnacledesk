# Execution Plan — Module 3b

## Files to change

### 1. `guard.py` — the guard function
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the message (case-insensitive, word boundaries)
- If any ID found is not the asker's own ID, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

The regex pattern: `\bE\d{3}\b` with case-insensitive flag matches E012, e012, etc. as complete words.

### 2. `agent.py` — the agent function
Fill in `answer(session, text, asker_id)`:
- Define a state TypedDict with `Annotated` fields that accumulate across nodes
- Create a `StateGraph` with two nodes: `model_step` and `tool_step`
- Add a conditional edge from `model_step` that routes to END after 4 calls or when no tools requested, else to `tool_step`
- Add an edge from `tool_step` back to `model_step`
- Compile and invoke the graph, return the final state with the required fields

The state tracks: `conversation` (list of Content), `steps`, `ai_calls`, tokens, `tool_results`, `reply`, and temporary `tool_calls`.

## Tests to write

No new tests. The module uses the locked test file `tests/test_module3b.py`. All work is validated by:
- The existing test suite
- Manual runs with `ask.py` for the success criteria
- `check.py` for code quality

## What will not be done

- **Conversation memory**: storing earlier messages across chat sessions (full build only)
- **Questions back to the user**: when the model needs clarification (full build only)
- **YAML allow-list**: approved question patterns (full build only)
- **New test files**: the locked tests cover everything needed
- **Changes to given files**: `model_tools.py`, `mcp_runtime.py`, `handler.py`, and the test file stay as-is

## Order of work

1. Implement `guard.refusal_for()` — simpler, no dependencies
2. Implement `agent.answer()` — uses LangGraph and model_tools helpers
3. Run all tests and success criteria checks
4. Fix any failures and verify again
