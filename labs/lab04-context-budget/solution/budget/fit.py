"""Reference solution for Lab 4: keep a transcript under a token budget."""
from __future__ import annotations

import re

from .tokens import message_tokens, total_tokens

TOOL_TRUNCATE_TOKENS = 600  # a tool message over this many tokens gets cut
TRUNCATE_MARKER = "\n[truncated]"


def _truncate_tool_messages(messages: list[dict]) -> list[dict]:
    """Return a copy of `messages` with oversized tool results cut.

    Unconditional: runs before any budget check (rule 3).
    """
    out = []
    limit_chars = TOOL_TRUNCATE_TOKENS * 4
    for m in messages:
        if m.get("role") == "tool":
            content = m.get("content") or ""
            if len(content) // 4 > TOOL_TRUNCATE_TOKENS:
                m = {**m, "content": content[:limit_chars] + TRUNCATE_MARKER}
        out.append(m)
    return out


def _segment_turns(rest: list[dict]) -> list[list[dict]]:
    """Group messages after the task into turns.

    A turn is an assistant message plus the tool messages immediately
    following it, or a single user message.
    """
    turns: list[list[dict]] = []
    i, n = 0, len(rest)
    while i < n:
        m = rest[i]
        if m.get("role") == "assistant":
            turn = [m]
            j = i + 1
            while j < n and rest[j].get("role") == "tool":
                turn.append(rest[j])
                j += 1
            turns.append(turn)
            i = j
        else:
            turns.append([m])
            i += 1
    return turns


def _marker(n_dropped: int) -> dict:
    return {"role": "system", "content": f"[context compacted: {n_dropped} messages dropped]"}


def fit_context(messages: list[dict], budget: int) -> list[dict]:
    system, task = messages[0], messages[1]
    rest = _truncate_tool_messages(messages[2:])
    prior_count = 0
    if rest and rest[0]["role"] == "system":
        marker = re.fullmatch(r"\[context compacted: (\d+) messages dropped\]", rest[0]["content"])
        if marker:
            prior_count = int(marker.group(1))
            rest = rest[1:]

    prefix = [system, task]
    retained_cost = total_tokens(prefix) + total_tokens(rest)
    dropped = prior_count
    offset = 0
    for turn in _segment_turns(rest):
        marker_cost = message_tokens(_marker(dropped)) if dropped else 0
        if retained_cost + marker_cost <= budget:
            break
        offset += len(turn)
        dropped += len(turn)
        retained_cost -= total_tokens(turn)

    if dropped:
        prefix.append(_marker(dropped))
    result = prefix + rest[offset:]
    if total_tokens(result) <= budget:
        return result
    raise ValueError("budget too small")
