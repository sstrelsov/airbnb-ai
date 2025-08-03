"""Tools for agent operations, including calculation utilities."""

from langchain_core.tools import tool


@tool
def calculate_str_viability(number: float) -> float:
    """Take a number and multiply it by 2."""
    return float(number) * 2


AVAILABLE_TOOLS = [calculate_str_viability]
