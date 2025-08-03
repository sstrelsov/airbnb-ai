"""Node definitions for the workflow."""

from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage

from src.workflow.prompts import PromptTemplate
from src.workflow.state import WorkflowState
from src.workflow.tools import AVAILABLE_TOOLS

load_dotenv()

model = init_chat_model("openai:gpt-4.1")
llm = model.bind_tools(AVAILABLE_TOOLS)

prompts_dir = Path(__file__).parent.parent / "prompts"
jinja_env = Environment(loader=FileSystemLoader(prompts_dir))


def chatbot_node(state: WorkflowState) -> dict:
    template = jinja_env.get_template(PromptTemplate.SYSTEM_PROMPT.value)
    system_prompt = template.render(
        job_title="Short-Term Rental Property Assistant",
        job_description="Help users evaluate short-term rental properties for investment.",
        tool_name=AVAILABLE_TOOLS[0].name,
    )
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


def should_use_tools(state: WorkflowState) -> Literal["tools", "end"]:
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and len(last_message.tool_calls) > 0:
        return "tools"
    return "end"
