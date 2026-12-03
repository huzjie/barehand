"""The tool layer.  One real tool (bash) plus adapters used only for A/B runs."""
from .base import Tool, ToolContext
from .shell import ShellTool
from .registry import ToolRegistry
from .parser import parse_calls

__all__ = ["Tool", "ToolContext", "ShellTool", "ToolRegistry", "parse_calls"]
