# Labs

Hands-on labs, one standalone uv project each.
Every lab completes **offline with zero API keys**;
live-model runs are optional extras behind the `live` pytest marker,
and they accept either provider — Anthropic or OpenAI
(or any OpenAI-compatible endpoint via `OPENAI_BASE_URL`: Ollama, vLLM, OpenRouter).

Start with Chapter 1 and Lab 3, **Build the tool loop**.
The numbers identify labs across the book.
In a new checkout, the first dependency sync needs a connection or a populated package cache.

From a lab directory:

```bash
cd labs/lab03-tool-loop
uv sync
uv run pytest                      # red tests are your task list
LAB_TARGET=solution uv run pytest  # see the reference solution pass
```

| Lab | Title | Level | Stack | Offline mechanism | Chapter |
|---|---|---|---|---|---|
| 01 | First model call + structured output | L1 | anthropic SDK + openai twin | mockllm | Ch 2 |
| 02 | Define and dispatch tools | L1 | plain Python | ScriptedModel | Ch 4 |
| 03 | Build the tool loop | L1 | plain Python | ScriptedModel | Ch 1 |
| 04 | Context truncation & compaction | L2 | plain Python | pure logic, no model | Ch 3 |
| 05 | Debug a broken agent | L2 | plain Python | ScriptedModel | Ch 4 |
| 06 | Multi-agent handoffs | L2 | OpenAI Agents SDK | mockllm | Ch 9 |
| 07 | Stateful graph agent + checkpointing | L2 | LangGraph | fake chat model | Ch 5 |
| 08 | Write an eval | L2 | plain Python | ScriptedModel + transcripts | Ch 10 |
| 09 | Operate a coding agent | L2 | Claude Code | transcripts + config linting | Ch 8 |
| 10 | Tracing & failure taxonomy | L3 | plain Python | recorded transcripts | Ch 12 |
| 11 | Guardrails & tool-permission design | L3 | framework-agnostic | adversarial scripts | Ch 11 |
| 12 | Capstone: eval-gated release | L3 | plain Python | uses the loop from Lab 3 and the eval from Lab 8 | Ch 13 |

`labs/common/` holds `worksheet_common`, the shared offline harness:
`ScriptedModel` (deterministic in-process fake model),
`mockllm` (a stdlib HTTP server with OpenAI- and Anthropic-shaped endpoints),
and transcript helpers.
