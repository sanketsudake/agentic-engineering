"""Lab 8 — your task: run every task through an agent and grade it."""
from __future__ import annotations

from typing import Callable


def score_trials(trials: list[list[bool]]) -> dict[str, float]:
    """Return the fractions of tasks passing their first, any, and all attempts.

    Return keys "first", "any", and "all". Each row is one task, in attempt order.
    Raise ValueError for empty input, empty rows, or unequal numbers of attempts.
    """
    raise NotImplementedError("score the recorded attempts for each task")


def run_eval(agent_fn: Callable[[dict], object], tasks: list[dict],
             graders: dict[str, Callable[[list[dict], dict], float]]) -> dict:
    """Run every task, score it with every grader, aggregate.

    `agent_fn(task) -> AgentResult` — an object with a `.transcript`
    attribute (see `agents_under_test/good_agent.py`).
    `graders` maps a name to a `(transcript, task) -> float` callable. Bind
    extra arguments a grader needs (e.g. `judge_grader`'s `judge_model`)
    with a closure before putting it in this dict — `run_eval` calls every
    grader as `grader(transcript, task)`.

    Returns a report:
        {"per_task": {task_id: {grader_name: score, ..., "mean": <float>}},
         "aggregate": <float>}  # mean over tasks of each task's mean
    """
    raise NotImplementedError("run agent_fn over tasks, score with graders, aggregate")
