"""
core/parser.py — Parses LLM response to extract commands or final reports.
"""

import re


def extract_command(response: str) -> str | None:
    """
    Extract the bash command inside <COMMAND>...</COMMAND> tags.
    Returns None if no command tag found.
    Uses rsplit to safely handle nested <think> blocks from reasoning models.
    """
    if "<COMMAND>" not in response:
        return None
    try:
        cmd = response.split("<COMMAND>")[-1].split("</COMMAND>")[0].strip()
        return cmd if cmd else None
    except Exception:
        return None


def extract_final_report(response: str) -> str | None:
    """
    Extract the content after <FINAL_REPORT> tag.
    Returns None if not found.
    """
    if "<FINAL_REPORT>" not in response:
        return None
    try:
        report = response.split("<FINAL_REPORT>")[-1].strip()
        return report if report else None
    except Exception:
        return None


def strip_think_blocks(response: str) -> str:
    """
    Remove <think>...</think> blocks emitted by reasoning models like DeepSeek-R1.
    """
    return re.sub(r"<think>.*?</think>", "", response, flags=re.DOTALL).strip()
