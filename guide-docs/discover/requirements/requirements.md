# Requirements — Module 3b: Guard and Agent

## Goal

Add an AI agent to FinnacleDesk that uses a model-tool loop to answer employee questions about Finance policies and their own expense claims. The agent calls tools based on what the model requests, then lets the model answer from the results. A guard prevents cross-employee data access before any AI call, and a call limit prevents runaway costs.

## Functional Requirements

### FR1: Cross-employee guard
The guard refuses any message that mentions a staff ID other than the asker's own. Staff IDs follow the pattern E012 (letter E, three digits), case-insensitive. The guard matches them as complete words only: "Show me E012's claims" is refused, but "I need FILE012 processed" is not. The refusal happens before any AI call or tool call.

**Test:** Send "Show me E012's claims" as employee E017. The response is a refusal with a title and reason. The steps list shows only a refusal step, no AI or tool steps.

### FR2: Asker's own ID or no ID passes through
A message with no staff ID, or only the asker's own ID, is not refused and continues to the agent.

**Test:** Send "What is the status of my last claim?" as E017 (which mentions no ID), and "Show me E017's claims" as E017 (the asker's own). Both pass the guard and reach the agent.

### FR3: Agent loop with model and tools
The agent runs a LangGraph StateGraph with two nodes: a model step that calls the AI, and a tool step that executes requested tools. When the model asks for tools, the graph routes back to the model after calling them. When the model returns a text answer (no tool requests), the graph ends.

**Test:** Send "What is the status of my last claim?" as E017. The model asks for `get_my_expense_claims`, the tool runs and returns E017's claims, the model answers from the data. The steps list shows: AI call, tool call, AI call.

### FR4: Four AI call limit
The agent stops after at most 4 AI calls for one message. After the 4th call, the graph ends immediately, whether or not the model produced a final answer. If the model never answered, the reply is empty and the handler shows "contact Finance team".

**Test:** Use a fake model that requests tools endlessly (never answers). The agent makes exactly 4 AI calls then stops. The returned `ai_calls` is 4 or less.

### FR5: Steps in order
The agent returns its steps in the order they happened. Each AI call becomes an `ai` step (with tokens and seconds), and each tool call becomes a `tool` or `search` step (with detail and seconds).

**Test:** After a typical message with one tool round (AI → tool → AI), the steps list is `["ai", "tool", "ai"]`.

### FR6: Token and usage tracking
The agent returns the sum of `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls, plus `ai_calls` (the count) and `tool_results` (what each tool returned).

**Test:** A fake model that reports 100 input, 20 output, 120 total per call, over 2 calls, results in 200 input, 40 output, 240 total tokens.

## Guardrails (enforced in code)

### GR1: No AI call for refused messages
A refused message never reaches `call_model()`. The guard runs first in `handler.py` and returns a refusal immediately, before `agent.answer()` is called.

**Enforcement:** The guard is a separate function (`guard.refusal_for()`) that `handler.py` calls before the agent. If it returns a refusal dict, the handler returns that dict without calling the agent. The test checks that a fake model's call count stays at 0 for a refused message.

### GR2: Hard stop at 4 AI calls
The routing edge checks `state["ai_calls"]` after every model step. If it equals 4, the edge routes to END, not back to the model. No prompt or model behavior can bypass this: it is a graph structure decision.

**Enforcement:** The edge function is `lambda state: END if state["ai_calls"] >= MAX_AI_CALLS or not state.get("tool_calls") else "tools"`. The test uses a model that requests tools 100 times and confirms the agent stops at 4 calls.

## Privacy and tone

The guard's refusal message is privacy-focused and professional: "You can only view your own expense data." This is a help desk boundary, not a security denial, so the tone stays helpful.

## Out of scope

Conversation memory, questions back to the user, and a YAML allow-list of approved questions are in the full build shown by the facilitator. They are not part of this module.
