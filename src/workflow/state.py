"""State definitions for the workflow."""

from typing import Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class WorkflowState(TypedDict):
    """State dictionary for the workflow, containing the conversation messages."""

    messages: Annotated[list[BaseMessage], add_messages]
