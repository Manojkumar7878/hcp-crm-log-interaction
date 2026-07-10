"""
LangGraph state graph for the HCP CRM chat assistant.

Flow: agent (LLM decides whether to call a tool) -> tools (ToolNode executes)
-> agent (LLM sees tool result, decides to respond or call another tool) -> END.

This is the standard LangGraph "ReAct-style" tool-calling loop, built with
create_react_agent-equivalent primitives so it's easy to inspect/extend.
"""
from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage

from app.agent.llm import get_llm
from app.agent.tools import make_tools

SYSTEM_PROMPT = """You are the AI assistant embedded in a pharma sales rep's CRM,
in the "Log Interaction" screen. Your job is to help the rep log HCP
(Healthcare Professional) interactions, edit past logs, look up interaction
history, recommend materials to bring to a visit, and schedule follow-ups.

Always prefer calling a tool over guessing. When a rep describes a visit in
free text (e.g. "Met Dr. Smith, discussed Product X efficacy, positive
sentiment, shared brochure"), call log_interaction with their raw note.
Be concise in your replies back to the rep."""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def build_graph(db):
    tools = make_tools(db)
    llm = get_llm().bind_tools(tools)

    def call_model(state: AgentState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        response = llm.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if getattr(last_message, "tool_calls", None):
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", ToolNode(tools))
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()
