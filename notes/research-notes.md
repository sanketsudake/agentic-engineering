# Research notes — version-sensitive facts

Revision date: **5 December 2026**.
Dates on individual entries distinguish checked facts from historical notes.
Every version-sensitive claim in the book (model names, API features, SDK behavior,
MCP spec details, prices) MUST match an entry here,
and every entry carries a source and a verified date.
A stale entry (older than one build cycle) blocks reuse until re-verified.

Writing rules:

- Name a model or version only when correctness demands it; prefer "current frontier models".
- Never present a beta or preview feature as default behavior.
- Volatile numbers (prices, context sizes) live only in the dated Appendix A table.
- Anything unverifiable at writing time is phrased as a pattern, not a product claim.

## Terminology rulings (the book's fixed definitions)

- **Agent** — a model that calls tools in a loop to reach a goal.
- **Workflow** — a fixed pipeline that may call models; the code chooses the next step.
- **Harness** — the runtime that owns the loop, context assembly, and gating.
- **Context engineering** — deciding what enters the context window each turn; supersedes "prompt engineering" as the umbrella term.

## Model families & capabilities

For the December examples, Fable 5.2, Opus 5.5, Sonnet 5.5, and Haiku 5.5 each support a 1M-token context window and a 128K output limit.
Verified 2026-12-05. [Model comparison](https://platform.claude.com/docs/en/about-claude/models/overview)

- **Thinking:** adaptive thinking (`thinking: {type: "adaptive"}`) is the current mechanism;
  fixed `budget_tokens` is removed on current models.
  Depth is controlled by `output_config.effort` (`low`…`max`).
- **Model discovery:** `GET /v1/models` returns per-model `max_input_tokens`, `max_tokens`, and a `capabilities` tree — capability facts can be queried live, not hardcoded.

## Provider API feature status

Source: Anthropic API reference (via the claude-api skill bundle, cache dated 2026-06-24); verified 2026-08-12. Status tags as of that date.

- **Messages API** (`POST /v1/messages`) is the single endpoint; tools and output constraints are features of it, not separate APIs. GA.
- **Tool use** (GA): tools declared as `{name, description, input_schema}` (JSON Schema);
  the model returns `tool_use` content blocks with `stop_reason: "tool_use"`;
  the caller executes and replies with `tool_result` blocks (matching `tool_use_id`) in a single user message.
  Parallel tool calls: one assistant message may carry multiple `tool_use` blocks; ALL results must return in ONE user message.
  Failed tools return `tool_result` with `is_error: true` — never dropped.
- **Stop reasons** (GA): `end_turn`, `max_tokens`, `stop_sequence`, `tool_use`, `pause_turn` (resumable server-tool pause), `refusal` (check `stop_details`), `model_context_window_exceeded`.
- **Structured outputs** (GA): `output_config.format` with `type: "json_schema"` (constrained decoding), and `strict: true` on tool definitions (guaranteed-valid tool inputs; schema needs `additionalProperties: false` + `required`). Old top-level `output_format` is deprecated.
- **Streaming** (GA): SSE event sequence `message_start` → `content_block_start` → `content_block_delta`* → `content_block_stop` (per block) → `message_delta` (carries stop_reason + usage) → `message_stop`.
- **Prompt caching** (GA): PREFIX match — any byte change invalidates everything after it.
  Render order `tools` → `system` → `messages`.
  `cache_control: {type: "ephemeral"}`, max 4 breakpoints, default TTL 5 min (`ttl: "1h"` option).
  Cache-read prices and minimum cacheable lengths depend on the model.
  Use the December pricing snapshot below. [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
  Verification: `usage.cache_read_input_tokens` (zero across repeats ⇒ a silent invalidator).
- **Batch API** (GA): `POST /v1/messages/batches`, 50% price discount, results within 24h, keyed by `custom_id` (arrival order not guaranteed).
- **Token counting** (GA): `POST /v1/messages/count_tokens`; counts are model-specific (tokenizers differ across generations).
- **Compaction** (beta, header `compact-2026-01-12`): server-side summarization of long conversations; the returned compaction block must be passed back verbatim.
- **Context editing** (beta, header `context-management-2025-06-27`): clears old tool results/thinking (pruning, not summarizing).
- **Server-side tools** (GA unless noted): web search, web fetch, code execution, tool search; MCP connector (beta `mcp-client-2025-11-20`).
- **Task budgets** (beta `task-budgets-2026-03-13`): advisory token budget the model sees and paces against — distinct from `max_tokens` (hard, invisible to the model).

## MCP spec facts

Source: modelcontextprotocol.io spec pages + changelog + release blog (corroborated across 4 primary pages); verified 2026-08-12.

- **Current revision: 2026-07-28** (a breaking, stateless release). Previous: 2025-11-25. Date-based versioning, bumped only on incompatible changes.
- **Transports:** stdio and Streamable HTTP. Streamable HTTP in the current revision is a single POST-only endpoint per request (no `Mcp-Session-Id`, no standalone GET/SSE stream, no `Last-Event-ID` resumability); routing headers `Mcp-Method`, `Mcp-Name`, `MCP-Protocol-Version`. HTTP+SSE (2024-11-05) is formally Deprecated.
- **Lifecycle — TWO ERAS (Trace 11 must say which it traces):**
  - *Legacy (≤2025-11-25, still common in the field):* `initialize` request (protocolVersion, capabilities, clientInfo) → server responds (capabilities, serverInfo, instructions) → client sends `notifications/initialized` → normal operation.
  - *Current (2026-07-28):* NO handshake. Every request carries protocol version + clientInfo + clientCapabilities in `params._meta`; servers accept/reject per request (`UnsupportedProtocolVersionError`, -32022, lists supported versions). `server/discover` is a mandatory RPC the client MAY call up front for supportedVersions/capabilities/serverInfo. The spec defines a legacy↔modern compatibility matrix.
  - Book ruling: Trace 11 traces the CURRENT stateless flow; Concepts carries one paragraph on the legacy handshake and the compatibility reality.
- **Server primitives:** tools (`tools/list`, `tools/call`), resources (`resources/list`, `resources/read`), prompts (`prompts/list`, `prompts/get`).
  Client primitives: elicitation (kept, now via the Multi Round-Trip Request pattern — `resultType: "input_required"` + `inputRequests`/`inputResponses`); roots, sampling, logging are Deprecated (≥12-month removal window).
- **Tool results:** `result.content[]` (text/image/audio/resource blocks), optional `structuredContent` validated against `outputSchema`, and `isError: true` for tool-execution errors (model-visible) vs JSON-RPC protocol errors (malformed request/unknown tool). Every result carries `resultType` (`complete` | `input_required`). List results carry `ttlMs`/`cacheScope` caching hints.
- **Auth:** OAuth 2.1 for HTTP transports; MCP server = resource server; RFC9728 protected-resource metadata is MUST; RFC8707 `resource` parameter MUST; Client ID Metadata Documents favored, Dynamic Client Registration deprecated. stdio servers use environment credentials, not OAuth.

## Harness facts (Claude Code)

Source: code.claude.com/docs (hooks, settings, memory, skills, sub-agents, permissions, permission-modes, mcp, agent-sdk pages); verified 2026-08-12.
Claude Code is the book's worked example; these facts back Chapter 7-8 traces.

- **Session startup order (Trace 17 backing):** settings resolve by precedence
  managed policy → CLI args → `.claude/settings.local.json` → `.claude/settings.json` → `~/.claude/settings.json`.
  Memory files (CLAUDE.md) load broadest-first and CONCATENATE (never override-replace):
  managed → user `~/.claude/CLAUDE.md` → project `./CLAUDE.md` → `./CLAUDE.local.md`;
  `@path` imports, max depth 4. Subdirectory CLAUDE.md files load on demand.
- **Hooks (Trace 19 backing):** shell/HTTP/MCP handlers bound to lifecycle events in settings under `hooks.<EventName>` with matchers.
  Core events to teach: `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`, `SubagentStop`, `PreCompact`, `SessionEnd` (the full list is ~30 events; teach the shape, not the enumeration).
  Blocking semantics: exit 0 = success (stdout → context only for prompt/session events); exit 2 = BLOCKING (stops the action, wins over everything);
  JSON output can set `hookSpecificOutput.permissionDecision` (`allow`, `deny`, `ask`, or `defer`, subject to mode) (PreToolUse) and `continue: false`.
- **Permission model (Trace 18 backing):** rules `Tool` or `Tool(specifier)` in `permissions.allow/deny/ask`;
  evaluated **deny → ask → allow**, first match wins, specificity irrelevant.
  Modes: `default` (interactive prompts for most edits, shell commands, and network requests), `acceptEdits`, `plan`, `auto` (classifier-gated), `dontAsk`, `bypassPermissions`.
  Interaction: PreToolUse hooks run BEFORE rule evaluation; a hook exit-2 blocks even an allow rule; a hook "allow" cannot override a deny/ask rule.
- **Skills (Trace 20 backing):** `<dir>/skills/<name>/SKILL.md` with YAML frontmatter (`name`, `description`, `when_to_use`, `allowed-tools`, `context: fork`, `disable-model-invocation`, …).
  Progressive disclosure: description always in context; body loads on invocation and persists for the session; sidecar files load on demand.
  Discovery: enterprise > personal `~/.claude/skills` > project `.claude/skills`; plugins namespaced.
  Slash commands (`.claude/commands/<name>.md`) are unified with skills; `$ARGUMENTS`/`$N` substitution; `` !`cmd` `` injects shell output.
- **Subagents (Trace 22 backing):** `.claude/agents/<name>.md`, YAML frontmatter (`name`, `description` required; `tools`, `model` sonnet|opus|haiku|inherit, `permissionMode`, `maxTurns`, `memory`, `isolation: worktree`).
  Invoked by automatic description-match, `@agent-<name>` mention, or the harness's Agent tool; isolated context, result returned to the parent.
- **MCP config:** `.mcp.json` at project root (project scope, committed, requires interactive approval); local + user scopes in `~/.claude.json`. Precedence local > project > user > plugin. Transports stdio, http (streamable), sse (deprecated), ws.
- **Claude Agent SDK:** `claude-agent-sdk` (Python) / `@anthropic-ai/claude-agent-sdk` (TS) — the same loop, tools, and context management that power Claude Code, as an in-process library (shares hooks, subagents, MCP, permissions, skills).

## Framework facts

*(Partial — full pass in Phase 3. Feeds Appendix E.)*

- **OpenAI Agents SDK (Python):** `Runner.run()` executes the agent loop —
  calls the LLM, processes tool calls and handoffs until final output, with an
  enforced `max_turns` limit. Core primitives: agents (instructions + tools),
  handoffs (task delegation between agents), guardrails (input/output validation).
  Source: openai/openai-agents-python docs (index.md, running_agents.md, quickstart.md); verified 2026-08-12.
- **LangGraph:** the loop is an explicit `StateGraph` — you `add_node`/`add_edge`
  (plus conditional edges) and compile. Checkpointers persist graph state at every
  superstep; a `thread_id` in the invocation config resumes prior state, so
  persistence is a graph feature, not a chat feature.
  Source: langchain-ai/langgraph docs (libs/checkpoint README, graph examples); verified 2026-08-12.
- **Lab-pinned framework versions** (authoritative pins live in each lab's `uv.lock`):
  Lab 7 uses langgraph 1.2.11, langgraph-checkpoint-sqlite 3.1.1, and langchain-core 1.6.1.
  Lab 6 uses openai-agents 0.22.0 and openai 3.6.0.
  Lab 1 uses anthropic 1.2.0 and openai 3.6.0.
  These are the local lockfile versions, checked 2026-12-05.
  Sharp edge: `SqliteSaver.from_conn_string` is a context manager; construct `SqliteSaver(sqlite3.connect(...))` directly when the checkpointer must outlive a block.

## Pricing snapshot

Verified 2026-12-05 for global, standard Claude API processing.
The columns give USD per million tokens in the order plain input, output, five-minute write, one-hour write, and cached read.
[Provider prices](https://platform.claude.com/docs/en/about-claude/pricing)

| Model and prompt band | Input | Output | 5 min | 1 h | Read |
|---|---:|---:|---:|---:|---:|
| Fable 5.2 | 8 | 40 | 10 | 16 | 0.20 |
| Opus 5.5 | 4 | 20 | 5 | 8 | 0.20 |
| Sonnet 5.5 | 2 | 10 | 2.50 | 4 | 0.10 |
| Haiku 5.5, at most 100K input tokens | 0.10 | 0.50 | 0.125 | 0.20 | 0.01 |
| Haiku 5.5, above 100K input tokens | 0.50 | 2.50 | 0.625 | 1 | 0.05 |

OpenAI wire facts used by lab01's twin: chat.completions structured output rides `response_format={"type": "json_schema", "json_schema": {name, schema, strict}}`; `max_completion_tokens` is the current token cap (`max_tokens` is deprecated for newer models); the SDK's `base_url` must end in `/v1`. No OpenAI model id is pinned anywhere in the repo by design — the live test reads `OPENAI_LIVE_MODEL` from the environment (verified against openai-python 3.x request serialization via mockllm, 2026-09-01).

Concept provenance for the 2026-09 additions (spec terminal states/evidence/rollback; verifier caps and cross-family checking; control-plane credential isolation; hook-vs-review economics; harness overhead as a measured line; efficiency vs intelligence frontier; the reviewer-plateau stall; verification as the throughput ceiling): distilled from the author's reading notes on the mid-2026 practitioner literature — Cole Murray's software-factory essay (OpenInspect), the Azure Architecture Center's agent-orchestration patterns, Databricks' "Managing AI Coding Costs at Scale", Matt Pocock's harness payload-trimming guide, Dan Shapiro's L0–L5 automation levels, Geoffrey Litt's "Understanding is the new bottleneck", and the Extensible Software capability-security essay. Mechanisms only are carried into chapters; company names and unverified figures stay out of the book.

## December editorial sources

These entries were checked on 2026-12-05.

- **Conversation state.** Chat Completions accepts client-managed history. Responses can retrieve earlier context via a stored response ID. Prior input in a chain remains billable. [OpenAI API guide](https://developers.openai.com/api/docs/guides/conversation-state)
- **Hosted harness.** The OpenAI Agents API launched in public beta on 2026-09-10. It manages sessions and recovery with a selectable execution environment. The Agents SDK in Lab 6 is a separate library. [Launch announcement](https://openai.com/index/introducing-the-agents-api/) · [Runtime guide](https://developers.openai.com/api/docs/guides/agents-api/overview)
- **MCP.** Trace 11 follows the published 2026-07-28 core. Trace 20's remote skill is a Claude Code client feature introduced in beta in v2.1.332 on 2026-11-25. [MCP changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog) · [Client release](https://github.com/anthropics/claude-code/releases/tag/v2.1.332)
- **Permissions.** The ordinary interactive example uses the default mode and a command hook with no decision. Check deny, ask, and allow rules in that order. Use the documented hook output for the event. [Rules and modes](https://code.claude.com/docs/en/permissions) · [Hook reference](https://code.claude.com/docs/en/hooks)
- **Long sessions.** CompactionBench (November 2026 preprint) tests repeated compaction and measures cache reuse and foreground delay. The chapter and lab examples use illustrative data. [Study](https://www.microsoft.com/en-us/research/publication/benchmarking-long-horizon-agent-context-compaction-with-compactionbench/)
- **Memory.** Anthropic's 2026-11-06 experiments found that persistent notes helped some multi-document tasks. They also report a single-document task with no clear benefit. [Study](https://www.anthropic.com/research/components-of-agent-memory)
- **Evaluation.** METR's 2026-11-20 report describes saturation on its earlier suite and partial scoring on some new tasks. Use its task coverage and human baseline when interpreting a horizon. The book's fixed trial grid measures observed fractions on four tasks. [METR report](https://evals.alignment.org/blog/2026-11-20-q4-2026-capability-update/) · [Repeated-trial metrics](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

## Sources

*(Each fact above lists its source and verified date inline.)*
