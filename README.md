# agentic-engineering

[![Agentic Engineering Worksheet](.github/book-card.png)](https://ssudake.com/books/agentic-engineering/)

**Agentic Engineering Worksheet** —
a trace-first handbook that skills engineers at every level,
from first agent loop to org-scale judgment:
build agents end to end,
operate coding agents well,
and prove it against labs and per-level exams.

[![Latest release](https://img.shields.io/github/v/release/sanketsudake/agentic-engineering)](https://github.com/sanketsudake/agentic-engineering/releases/latest)
[![PDF downloads](https://img.shields.io/github/downloads/sanketsudake/agentic-engineering/total?label=PDF%20downloads)](https://github.com/sanketsudake/agentic-engineering/releases)
[![License](https://img.shields.io/github/license/sanketsudake/agentic-engineering)](LICENSE)

**[Read online](https://ssudake.com/books/agentic-engineering/)** ·
**[Download the PDF](https://github.com/sanketsudake/agentic-engineering/releases/latest/download/agentic-engineering-worksheet.pdf)** ·
[candidate edition](https://github.com/sanketsudake/agentic-engineering/releases/latest/download/agentic-engineering-worksheet-candidate.pdf) (model answers stripped, for self-testing) ·
[all releases](https://github.com/sanketsudake/agentic-engineering/releases)

## Start with the tool loop

Read Chapter 1, then open Lab 3.
You need Git, Python 3.10 or later, and [uv](https://docs.astral.sh/uv/).
From a terminal, run:

```bash
git clone https://github.com/sanketsudake/agentic-engineering.git
cd agentic-engineering/labs/lab03-tool-loop
uv sync --frozen
uv run pytest
```

The first sync downloads the dependencies.
After setup, the tests run offline without API keys.
The first starter test stops with `NotImplementedError: your loop goes here`.
Start with `starter/agent/loop.py` and follow the first tool call to its result.
[Lab 3 instructions](labs/lab03-tool-loop/README.md)

## Chapters

**Part A — Foundations**

- [Chapter 1 — The Agent Loop: Big Picture](chapters/ch01.md)
- [Chapter 2 — Models & the API Surface](chapters/ch02.md)
- [Chapter 3 — Context Engineering](chapters/ch03.md)

**Part B — Capabilities**

- [Chapter 4 — Tool Design & MCP](chapters/ch04.md)
- [Chapter 5 — Memory & State](chapters/ch05.md)
- [Chapter 6 — Retrieval & RAG](chapters/ch06.md)

**Part C — Coding agents**

- [Chapter 7 — Inside a Coding-Agent Harness](chapters/ch07.md)
- [Chapter 8 — Operating Coding Agents: Workflows](chapters/ch08.md)

**Part D — Systems**

- [Chapter 9 — Multi-Agent Orchestration](chapters/ch09.md)
- [Chapter 10 — Evals](chapters/ch10.md)
- [Chapter 11 — Safety & Guardrails](chapters/ch11.md)
- [Chapter 12 — Production Ops, Cost & Latency](chapters/ch12.md)

**Part E — Judgment**

- [Chapter 13 — Architecture Judgment & Org Adoption](chapters/ch13.md)
- [Chapter 14 — Lineage, Frontier & Capstones](chapters/ch14.md)

**Reference**

- [The 35 traces](TRACES.md)
- Labs — hands-on, offline-first exercises in [labs/](labs/)
- Exams — per-level assessment in [exams/](exams/)

If the worksheet helps you build or operate agents, a ⭐ helps others find it —
and watching releases gets you new chapters as they land.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md); the style contract is [STYLE.md](STYLE.md).
