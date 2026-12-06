# Requirements Verification Questions — Module 3b

## Question 1: Staff ID format and case sensitivity

The guard must refuse messages mentioning another employee's staff ID. Staff IDs in the data follow the pattern E012, E017, etc. (uppercase E, three digits).

**Options:**
A. Match only uppercase format (E012) since that's the canonical format in the data  
B. Match both uppercase and lowercase (E012, e012) to catch how people might type it  
C. Match any case variation (E012, e012, E012, E12, etc.)  
D. Other (please describe)

**Recommended:** B — The task description explicitly says "people may type them in lower case too (e012)", so we need case-insensitive matching for E followed by three digits.

**Reasoning:** Users don't always follow canonical formats when typing, and the task explicitly mentions this scenario.

[Answer]:B

---

## Question 2: ID matching scope

Should the guard look for staff IDs anywhere in the message text, or only as complete words?

**Options:**
A. Match as complete words only (so "E012" triggers but "FILE012" does not)  
B. Match anywhere in the text (so both "E012" and "FILE012" trigger)  
C. Match only at word boundaries with specific punctuation rules  
D. Other (please describe)

**Recommended:** A — Staff IDs are distinct identifiers that appear as separate words. Matching them as complete words avoids false positives from codes or references that coincidentally contain the pattern.

**Reasoning:** "Show me E012's claims" should be caught, but "I need FILE012 processed" should not be refused as it's not referring to an employee.

[Answer]:A

---

## Question 3: Refusal message tone

When refusing a request about another employee's data, what tone should the message take?

**Options:**
A. Privacy-focused: "You can only view your own expense data"  
B. Policy-focused: "Company policy restricts access to your own expense data only"  
C. Direct denial: "Access denied. You cannot view another employee's information"  
D. Other (please describe)

**Recommended:** A — Privacy-focused messages are clear and professional without sounding harsh. They explain the boundary without over-emphasizing policy or access control.

**Reasoning:** This is a help desk, not a security system. The tone should be helpful while enforcing the boundary.

[Answer]:A

---

## Question 4: Agent loop limit enforcement

The agent must stop after 4 AI calls to prevent runaway costs. When exactly should this limit be enforced?

**Options:**
A. Before calling the model: if we've already made 4 calls, route to END instead of calling again  
B. After calling the model: if this was the 4th call, route to END regardless of whether tools were requested  
C. Only when tools are requested: allow a 5th call to deliver the final answer after the 4th tool round  
D. Other (please describe)

**Recommended:** B — After the 4th AI call, end immediately. This is the simplest implementation and matches the requirement "stops after 4 AI calls". The model may or may not have produced a final answer at that point.

**Reasoning:** "After 4 AI calls" means exactly that — no 5th call. The result will have an empty reply if the model didn't answer yet, which the handler turns into "contact Finance team".

[Answer]:B

---

## Question 5: LangGraph state structure

What should the state dictionary contain to track the conversation and return the required fields?

**Options:**
A. Minimal: just `conversation`, `steps`, and `ai_calls` — compute tokens at the end from stored results  
B. Incremental: track `conversation`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` — update as we go  
C. Rich: include all of option B plus intermediate data like last model result, tool calls pending, etc.  
D. Other (please describe)

**Recommended:** B — Track all the fields we need to return, updating them incrementally in each step. This keeps the edge logic simple (it just routes) while the steps update state naturally.

**Reasoning:** LangGraph passes state between nodes, so tracking everything we need to return makes the final assembly trivial. The edge only decides where to go next.

[Answer]:B

---

## Question 6: Tool call error handling

What should happen if a tool call fails (raises an exception)?

**Options:**
A. Pass the error back to the model as a function response so it can try another approach or explain the failure  
B. Stop immediately and return an error to the user  
C. Skip the failed tool and continue with successful tool results only  
D. Other (please describe)

**Recommended:** A — `model_tools.tool_reply()` already handles errors by wrapping them in `{"error": str(result)}`. The model can then see the failure and decide how to respond or retry.

**Reasoning:** The model is best placed to handle tool failures — it can explain the issue, try a different tool, or give up gracefully. This matches the design in `model_tools.py`.

[Answer]:A

---

## Assumptions

1. The existing `model_tools.py` functions (`call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`) work correctly and should be used as-is.

2. The MCP server and tools (`search_handbook`, `get_my_expense_claims`) are working from earlier modules.

3. The routing edge will check two conditions: whether tools were requested AND whether we're under the AI call limit.

4. A message can contain multiple staff IDs, but finding any ID other than the asker's own is grounds for refusal.

5. The agent should return all requested fields even if it hits the limit without a final answer (empty string for `reply`).

6. The state TypedDict or class will use LangGraph's `Annotated` with `operator.add` for lists (steps, tool_results) and integers (tokens, ai_calls) so they accumulate properly across node executions.
