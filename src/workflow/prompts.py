"""Prompt template definitions."""

from enum import Enum


class PromptTemplate(Enum):
    """Enum for prompt template filenames."""
    
    SYSTEM_PROMPT = "system_prompt.j2"