"""Workflow orchestration for the String Viability Calculator agent.

This module defines the workflow creation and main loop for interacting
with the agent, which uses language models and tools to calculate string viability.
"""

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from src.workflow.nodes import chatbot_node, should_use_tools
from src.workflow.state import WorkflowState
from src.workflow.tools import AVAILABLE_TOOLS


def create_workflow():
    workflow = StateGraph(WorkflowState)
    workflow.add_node("chatbot", chatbot_node)
    workflow.add_node("tools", ToolNode(AVAILABLE_TOOLS))

    workflow.add_edge(START, "chatbot")
    workflow.add_conditional_edges(
        "chatbot", should_use_tools, {"tools": "tools", "end": END}
    )
    workflow.add_edge("tools", "chatbot")

    return workflow.compile()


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
