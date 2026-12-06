"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed between nodes in the agent graph."""
    # Not accumulated, just passed through
    session: ClientSession
    asker_id: str
    conversation: list[types.Content]
    reply: str
    tool_calls: list
    
    # Accumulated with operator.add
    steps: Annotated[list, operator.add]
    ai_calls: Annotated[int, operator.add]
    input_tokens: Annotated[int, operator.add]
    output_tokens: Annotated[int, operator.add]
    total_tokens: Annotated[int, operator.add]
    tool_results: Annotated[list, operator.add]


async def model_step(state: AgentState) -> dict:
    """Call the AI model with the current conversation and available tools."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Append the model's response to the conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Create the AI step for the steps list
    step = ai_step(state["ai_calls"] + 1, result)
    
    return {
        "conversation": conversation,
        "steps": [step],
        "ai_calls": 1,
        "input_tokens": result["usage_metadata"]["input_tokens"],
        "output_tokens": result["usage_metadata"]["output_tokens"],
        "total_tokens": result["usage_metadata"]["total_tokens"],
        "reply": result["text"],
        "tool_calls": result["tool_calls"],
    }


async def tools_step(state: AgentState) -> dict:
    """Execute all requested tools and return their results to the model."""
    calls_and_results = []
    steps = []
    tool_results = []
    
    for call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        calls_and_results.append((call, result))
        steps.append(make_tool_step(call.name, result, seconds))
        tool_results.append({"name": call.name, "data": result})
    
    # Create the tool reply message for the conversation
    tool_message = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_message]
    
    return {
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
        "tool_calls": [],  # Clear tool calls after executing them
    }


def route_after_model(state: AgentState) -> str:
    """Decide where to go after a model call: tools, or end."""
    # Stop if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Stop if the model didn't request any tools (it gave a final answer)
    if not state.get("tool_calls"):
        return END
    
    # Otherwise, execute the requested tools
    return "tools"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initial state
    initial_state = {
        "session": session,
        "asker_id": asker_id,
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "tool_calls": [],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_step)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model)
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
