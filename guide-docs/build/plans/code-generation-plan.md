# Code Generation Plan — Module 3b

## Step 1: Implement `guard.refusal_for()` in guard.py
- [x] Import `re` module for regex matching
- [x] Define regex pattern `\bE\d{3}\b` with `re.IGNORECASE` flag
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Check if any found ID (uppercased) differs from the asker's ID (uppercased)
- [x] If a different ID is found, return `{"title": "Access restricted", "reason": "You can only view your own expense data."}`
- [x] Otherwise return `None`

## Step 2: Import dependencies for agent.py
- [x] Import `operator` for the `add` reducer
- [x] Import `TypedDict` and `Annotated` from `typing`
- [x] Import LangGraph: `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `Content` and `Part` from `google.genai.types`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Keep the existing `MAX_AI_CALLS = 4` constant

## Step 3: Define the State TypedDict in agent.py
- [x] Create `AgentState(TypedDict)` with these fields:
  - `conversation`: list of Content (not annotated, replaced each time)
  - `steps`: `Annotated[list, operator.add]` (accumulates)
  - `ai_calls`: `Annotated[int, operator.add]` (accumulates)
  - `input_tokens`: `Annotated[int, operator.add]`
  - `output_tokens`: `Annotated[int, operator.add]`
  - `total_tokens`: `Annotated[int, operator.add]`
  - `tool_results`: `Annotated[list, operator.add]`
  - `reply`: str (the final answer text)
  - `tool_calls`: list (temporary, holds the model's tool requests)

## Step 4: Implement `model_step()` in agent.py
- [x] Make it an async function: `async def model_step(state: AgentState) -> dict`
- [x] Get `tools` by awaiting `list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Append `result["content"]` to the conversation
- [x] Create the AI step dict with `ai_step(state["ai_calls"] + 1, result)`
- [x] Return a dict updating: `conversation`, `steps` (add one), `ai_calls` (add 1), tokens (add from result), `reply` (the text), `tool_calls` (the list)

## Step 5: Implement `tool_step()` in agent.py
- [x] Make it an async function: `async def tool_step(state: AgentState) -> dict`
- [x] Loop through `state["tool_calls"]`, for each call:
  - Await `call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - Wrap in try/except to catch exceptions
  - Measure the time taken
  - Append `(call, result_or_exception)` to a list
  - Create a tool step dict with `tool_step(call.name, result_or_exception, seconds)`
  - Build a tool_results entry: `{"name": call.name, "data": result_or_exception}`
- [x] Create the tool reply message: `tool_reply(calls_and_results)`
- [x] Append it to the conversation
- [x] Return a dict updating: `conversation`, `steps` (add all tool steps), `tool_results` (add all), `tool_calls` (clear to empty list)

## Step 6: Implement the routing edge function in agent.py
- [x] Define `def route_after_model(state: AgentState) -> str:`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] If `state.get("tool_calls")` is empty or None, return `END`
- [x] Otherwise return `"tools"` (the tool_step node name)

## Step 7: Implement `answer()` to build and run the graph
- [x] Make it async: `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Create the initial state dict with: session, asker_id, the user's message in conversation, all counters at 0, empty lists
- [x] Build the graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Add edges: `graph.add_edge(START, "model")`, conditional from "model" using `route_after_model`, and `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required fields: `reply`, `steps`, `ai_calls`, tokens, `tool_results`

## Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and check all pass
- [x] If any fail, read the error, fix the issue, and re-run

## Step 9: Run the success criteria checks
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI or tool steps
- [x] Run `uv run check.py` — should pass every line

## Step 10: Fix any issues and verify
- [x] If any check fails, diagnose and fix
- [x] Re-run all checks until they pass
