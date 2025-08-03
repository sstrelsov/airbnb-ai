"""Workflow orchestration for the String Viability Calculator agent.

This module defines the workflow, state management, and main loop for interacting
with the agent, which uses language models and tools to calculate string viability.
"""

from typing import Annotated, Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from typing_extensions import TypedDict

from .tools import AVAILABLE_TOOLS

model = init_chat_model("openai:gpt-4.1")
llm = model.bind_tools(AVAILABLE_TOOLS)


class WorkflowState(TypedDict):
    """State dictionary for the workflow, containing the conversation messages."""

    messages: Annotated[list[BaseMessage], add_messages]


def chatbot_node(state: WorkflowState) -> dict:
    system_prompt = """You calculate string viability.
Ask for a number if you don't have one, then use the calculate_str_viability tool.
Keep it conversational."""
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


def should_use_tools(state: WorkflowState) -> Literal["tools", "end"]:
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and len(last_message.tool_calls) > 0:
        return "tools"
    return "end"


def create_workflow():
    workflow = StateGraph(WorkflowState)
    workflow.add_node("chatbot", chatbot_node)
    workflow.add_node("tools", ToolNode(AVAILABLE_TOOLS))

    workflow.add_edge(START, "chatbot")
    workflow.add_conditional_edges(
        "chatbot", should_use_tools, {"tools": "tools", "end": END}
    )
    workflow.add_edge("tools", "chatbot")

    return workflow.compile(checkpointer=InMemorySaver())


def run_workflow():
    print("🚀 String Viability Calculator - give me numbers, I'll double them!")
    print("Type 'quit' to exit.\n")

    workflow = create_workflow()
    config = {"configurable": {"thread_id": "session_1"}}

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ["quit", "exit", "q"]:
            print("👋 Goodbye!")
            break

        if not user_input:
            continue

        try:
            events = workflow.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config,
                stream_mode="values",
            )

            for event in events:
                if event["messages"]:
                    last_message = event["messages"][-1]
                    if isinstance(last_message, AIMessage):
                        print(f"Assistant: {last_message.content}")
            print()
        except Exception as e:
            print(f"Error: {e}")


graph = create_workflow()

if __name__ == "__main__":
    run_workflow()
