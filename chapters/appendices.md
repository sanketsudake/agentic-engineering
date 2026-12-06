# Appendices

## Appendix A — Quick-reference tables

The numbers and checklists worth reviewing last.
Every number that changes with time sits in the dated snapshot at the end;
everything before it is structural.

### Context budget per turn

The six segments of [Trace 7](ch03.md#trace-7-what-happens-when-the-context-for-a-turn-is-assembled), with typical sizes for a coding-agent turn.

| Segment | Typical size | Grows with |
|---|---|---|
| System prompt | 1–5K tokens | new prompt deploys only; stable across turns |
| Tool definitions | 5–20K tokens (thirty rich schemas) | number of tools, size of each schema |
| Memory and instructions | 1–10K tokens | store size, unless the injection budget caps it |
| History | the largest segment; ~2K per tool result | number of turns, size of each result |
| Injected content | 0–20K tokens | chunks retrieved, chunk size, hook output |
| Current turn | usually the smallest | task data |

For example: fifty tool calls at 2,000 tokens each add 100K tokens to every later request ([Chapter 3](ch03.md)).

### Cache economics

For the same model and the same prefix, compare one cache write plus later reads with sending plain input each time.
Cache lifetime determines the write rate.
A changed prefix or an expired entry can require another write.
The dated pricing table below gives a worked example.
Check the minimum cacheable prefix for the selected model.

Four changes break the cache and give no error ([Trace 6](ch02.md#trace-6-what-happens-when-a-prompt-cache-hits--and-misses)):

- A timestamp in the system prompt.
- A serialization that does not sort its keys.
- A tool-set change.
- A model switch.

Verify with `usage.cache_read_input_tokens`: a zero across repeats means one of the four.

### Tool-schema quality checklist

| Check | Why it matters |
|---|---|
| Description says when to use the tool and when not | the model reads the description as a prompt; an unclear one causes wrong calls |
| Every parameter described | the model guesses values you do not describe |
| Enum wherever the value set is finite | the model picks a value instead of inventing a string |
| `required` list correct | an accidentally optional parameter disappears with no error |
| `additionalProperties: false` | `strict` mode needs it; it blocks invented arguments |
| Result size capped | one large result can fill the context window ([Chapter 4](ch04.md)) |
| Idempotency stated | this decides whether the harness may retry the tool |

### Retry and timeout defaults

| Stage | Retry? | Backoff | Show to the model? |
|---|---|---|---|
| Model call (429, 5xx) | yes, capped attempts | exponential with jitter | no; the harness handles it |
| Idempotent tool | yes, once or twice | short fixed delay | only the final failure, as `is_error` |
| Non-idempotent tool | never automatically | — | yes; the model decides with the new state |
| Subagent | write a new brief; do not repeat the old one | — | return the failure report to the parent |

Every tool call gets a timeout.
After a non-idempotent tool times out, its state is unknown; check it before you act again ([Trace 10](ch04.md#trace-10-what-happens-when-a-tool-call-fails)).

### Where the latency comes from

| Component | Scales with | What to change |
|---|---|---|
| Time to first token (TTFT) | length of the input the cache misses | cache the prefix; shorten the context |
| Generation time | output tokens divided by tokens per second | ask for less output; the speed is fixed for a tier |
| Loop iterations | turn count | use fewer turns; each turn pays a full TTFT plus generation |

Streaming improves only the latency the user feels; the total time does not change ([Chapter 12](ch12.md)).

### Reliability over a loop

Suppose every step is required, each succeeds independently with probability *p*, and a failed step ends the run.
The chance of completing *n* steps is *p* raised to the power *n*.
Shared outages and recovery steps change that calculation.

| Reliability per step | 5 steps | 10 steps | 20 steps | 50 steps |
|---|---|---|---|---|
| 99% | 95% | 90% | 82% | 61% |
| 95% | 77% | 60% | 36% | 8% |
| 90% | 59% | 35% | 12% | <1% |
| 80% | 33% | 11% | 1% | <1% |

Read the 95% row. A step that works nineteen times in twenty finishes a twenty-step task about a third of the time.
Two levers move that number, and only two:

- Raise the reliability of each step: better tool schemas, surfaced errors, a verification step.
- Use fewer steps: a shorter loop, a smaller task, code instead of a model where the path is already known.

A better prompt moves the first lever a little. Removing ten steps moves the second one a lot.

### Model selection

| Dimension | The question to ask |
|---|---|
| Capability tier | does this step need judgment, or mechanics? |
| Context window | does the working set fit, with space left for results? |
| Cost | what does each model cost per task that meets the acceptance criterion? |
| Latency | does a user wait for this call? |

Route by the cost of the decision: mechanical steps to a cheap tier, judgment to a capable one.
When a wrong answer is cheap to detect, use the cheap tier and verify ([Chapter 12](ch12.md)).

### Failure modes and where to look

Twelve rows from the chapters' "Where this can fail" lists.

| Symptom | Likely cause | Where to look | Chapter |
|---|---|---|---|
| The loop never ends | no maximum-turn stop | turn count in the transcript | 1 |
| Response cut off inside the JSON | output hit `max_tokens`; the rest was cut | `stop_reason` and usage | 2 |
| Cache reads zero on every repeat | something in the prefix changed | the rendered request bytes | 2 |
| The agent loses a fact mid-task | compaction dropped the evidence | the transcript around the compaction | 3 |
| The tool reported success but nothing changed | the code hid the error from the context | the raw tool result | 4 |
| A stored fact is never used | recall missed it, or the budget cut it | the injected memory segment | 5 |
| Confident answer with wrong facts | retrieval missed; the model answered from weights | the retrieved chunks | 6 |
| The agent stalls mid-task | a gate waits for an answer nobody gave | the permission log | 7 |
| The subagent returns irrelevant work | a constraint never entered the brief | the brief | 8–9 |
| Eval scores change from run to run | sampling variance; too few attempts | attempts per task | 10 |
| The agent did something nobody asked for | an injected instruction in fetched content | full tool results in the transcript | 11 |
| The fleet changes overnight, with no deploy | a floating model alias, not a pin | the model id on the spans | 12 |

### Sampling parameters

| Parameter | What it does | When to change it |
|---|---|---|
| Temperature | makes the next token more random or less random | lower it for extraction and routing; keep the default for open-ended work |
| Output cap (`max_tokens`) | a hard limit the model cannot see | set it above the largest output you expect; always branch on `stop_reason` |
| Stop sequences | end generation at a string the caller gives | rarely; only for caller protocols |

No setting makes the model deterministic: the same prompt can give a different answer on each run.
Measure over many runs ([Chapter 10](ch10.md));
never claim that output is deterministic because the temperature is zero.

### Model and pricing snapshot (5 December 2026)

These standard Claude API rates use global routing and US dollars per million tokens.
Each listed model has a one-million-token context window and a maximum output of 128,000 tokens.
Haiku 5.5 has two price bands based on the prompt size.
[Model limits](https://platform.claude.com/docs/en/about-claude/models/overview) · [Price table](https://platform.claude.com/docs/en/about-claude/pricing)

| Model | Input | Output | Cache write, 5 min | Cache write, 1 h | Cache read |
|---|---:|---:|---:|---:|---:|
| Fable 5.2 | 8.00 | 40.00 | 10.00 | 16.00 | 0.20 |
| Opus 5.5 | 4.00 | 20.00 | 5.00 | 8.00 | 0.20 |
| Sonnet 5.5 | 2.00 | 10.00 | 2.50 | 4.00 | 0.10 |
| Haiku 5.5, up to 100,000 input tokens | 0.10 | 0.50 | 0.125 | 0.20 | 0.01 |
| Haiku 5.5, above 100,000 input tokens | 0.50 | 2.50 | 0.625 | 1.00 | 0.05 |

Example: two Sonnet 5.5 calls share a 10,000-token prefix within five minutes.
Plain input for that prefix costs 0.02 dollars on each call, or 0.04 dollars total.
A five-minute write costs 0.025 dollars and the read costs 0.001 dollars.
The prefix costs 0.026 dollars in total.
Add the new input and output for each call separately.

### Claude Code permission modes (5 December 2026)

| Mode | What the operator can expect |
|---|---|
| `default` | Prompts for most edits, shell commands, and network requests |
| `acceptEdits` | Accepts edits and certain filesystem operations in the working directories |
| `plan` | Supports exploration while preserving the source files |
| `auto` | Uses a classifier for actions that require review |
| `dontAsk` | Denies calls that would normally require a prompt |
| `bypassPermissions` | Skips most prompts. Isolation depends on the execution environment. |

Check the mode and applicable rules when reading a permission decision.
[Claude Code permissions](https://code.claude.com/docs/en/permissions)

## Appendix B — Glossary

- **Agent** — a model that calls tools in a loop to reach a goal.
- **Agentic search** — a search the model drives itself: grep, list, and read calls, sharpened over turns.
- **Batch API** — offline processing at half price; results within 24 hours, in any order.
- **Brief** — the instructions and context a subagent receives; the only world it gets.
- **Cache breakpoint** — a request marker (`cache_control`) that says where the stored prefix ends.
- **Candidate edition** — this book built with the model answers removed, for self-testing.
- **Checkpoint** — saved run state that the harness can restore.
- **Checkpointer** — a LangGraph store that saves graph state at every superstep.
- **Chunking** — splitting documents into pieces small enough to embed and inject.
- **Compaction** — replacing old turns with a summary to keep the input under the model's limit.
- **Consolidation** — the memory step that updates, merges, or deletes existing entries as it writes.
- **Constrained decoding** — blocking invalid next tokens so output must match a schema.
- **Context engineering** — deciding what text enters the model's input each turn.
- **Context rot** — old facts that stay in the input, which the model reads as current.
- **Context window** — the token budget one model call carries; the model's entire world for a turn.
- **Cost per solve** — the cost of a session divided by the fraction of sessions that finish.
- **Elicitation** — a tool call that stops and asks the user for input.
- **Embedding** — a vector for a text chunk; similar meanings land near each other.
- **Entity resolution** — merging the names that mean one entity before they enter a graph index.
- **Ephemeral node** — an agent that exists for one step: a brief in, a report out, nothing kept.
- **Eval suite** — a scored task set that turns "it seems better" into a number you can defend.
- **Excessive agency** — capability beyond the task's needs, which an attacker can use.
- **Grader** — the code, model, or person that scores an eval attempt.
- **Graph engineering** — a 2026 name with two meanings: wiring agents into nodes and edges, and graph retrieval. Ask which one the writer means.
- **Graph retrieval** — storing facts as triples and querying the relations, instead of ranking text by similarity.
- **Guard metric** — a second metric that a shortcut on the target metric damages; it makes the shortcut visible.
- **Guardrail** — a classifier on what enters or leaves a run; a filter, never a boundary.
- **Handoff** — one agent transfers the conversation to another; control moves with it.
- **Harness** — the runtime that owns the loop, context assembly, and gating.
- **Hook** — a handler the harness runs at a lifecycle event; it can block the action.
- **Hybrid search** — vector and keyword search combined into one ranking.
- **Idempotent** — safe to run twice; the property that decides whether a tool may be retried.
- **Lethal trifecta** — private data, untrusted content, and a channel that sends data out, in one session.
- **LLM judge** — a model that scores transcripts against a rubric; it needs calibration itself.
- **Loop engineering** — a 2026 name for designing the agent loop, its checks, and its stop conditions instead of writing single prompts.
- **MCP** — Model Context Protocol; the open standard that puts tools outside the agent's process.
- **Memory** — information retained for use in a later session.
- **Model turn** — one model response to the context the harness supplies. A user request can require several model turns.
- **Orchestrator** — the agent that divides the work, briefs the workers, and merges their reports.
- **Permission rule** — a deny, ask, or allow policy evaluated before a tool call dispatches.
- **Prompt caching** — the provider reuses a matching input prefix and reports cached tokens in usage.
- **Prompt injection** — an instruction that hides in the data the agent reads.
- **RAG** — retrieval-augmented generation: the harness searches an index and injects the top results.
- **Recall@k** — of the chunks the search should find, the fraction that appears in the top k.
- **Regression gate** — a score threshold a change must pass before it ships.
- **Reranker** — a stronger scorer that puts search candidates in a better order.
- **Request** — one message to a service, such as a call to the model API.
- **Resident node** — an agent that owns a domain across many runs and keeps that domain's context.
- **Role structure** — which agent holds which domain, tools, and permissions; it changes by deploy.
- **Sandbox** — a limit on what an approved process can touch, whoever approved it.
- **Session** — a series of related turns with a shared history.
- **Session state** — the stored messages, tool results, and progress for that session.
- **Skill** — instructions the harness loads only when the task needs them.
- **Solve rate** — the fraction of sessions that finish the task.
- **Stop reason** — the API's value for why generation ended; the loop reads it to choose the next step.
- **Streaming** — output sent piece by piece as the model writes it; only the latency the user feels improves.
- **Structured output** — output that must match a JSON Schema the caller supplies.
- **Subagent** — an agent another agent starts, with an isolated context; it returns a report.
- **System prompt** — the standing instructions the harness sets; stable across turns.
- **Temperature** — the setting that makes the next token more random or less random.
- **Token** — the model's unit of text; a piece of a word, a few characters long.
- **Tool** — a schema the model reads, plus the code you run for it.
- **Transcript** — the complete record of a session; the primary evidence when you debug.
- **Triple** — a subject, a relation, and an object; the unit a graph index stores.
- **TTFT** — time to first token; grows with the input the cache misses.
- **Verifier** — a node that tries to break a result, in a fresh context, against written criteria.
- **Work structure** — the task shape of one run; the orchestrator may reshape it while the run continues.
- **Workflow** — a fixed pipeline that may call models; the code chooses the next step.
- **Worktree** — a separate git checkout, so parallel agents write files without conflicts.

## Appendix C — Answer-quality rubric

This rubric grades every question in the book, the written exam sections, and the Part E capstones.
Question tiers carry the levels: Tier 1 → L1, Tier 2 and Tier 3 → L2, Tier 4 → L3.

### What each tier probes

| Tier | Probes | Strong signal | Weak signal |
|---|---|---|---|
| 1 — Explain | Can you describe the mechanism? | names the acting component at each step; keeps the correct order; defines terms as they appear | says "the system" instead of a component; skips steps; memorized phrases with no mechanism |
| 2 — Reason | Can you predict behavior from the mechanism? | derives the answer from a trace; states the trade-off both ways; knows what changes the answer | states conclusions with no chain of cause; one side of the trade-off only |
| 3 — Design & Debug | Can you work through a scenario? | forms a hypothesis, names the evidence that would disprove it, checks the cheapest first; fixes the class of fault, not the instance | jumps to a fix; changes settings before reading the transcript; no verification step |
| 4 — Judge | Can you commit to a position? | names assumptions and kill-criteria; argues the strongest counter-position honestly; then decides and owns it | surveys the options ("it depends") with no decision; weak counter-positions; no exit condition |

Signals of a strong engineer at every tier:

1. Reads the transcript before theorizing. The transcript is the primary evidence in an agentic system.
2. Separates the model from the harness. Most problems people call model problems are harness problems.
3. Quantifies with tokens, turns, and dollars — not adjectives.
4. States what would change their mind.

### One question at three quality levels

**Q — An agent re-reads the same three files every turn. What is happening, and what do you change?**

**Weak (does not pass L1).** "The model is forgetting. Use a bigger context window or a better model."
Names no component, spends money before a diagnosis, and treats the model as the whole system.

**Strong (passes L2).** "Re-reads mean the file contents are not in the context the harness assembles: compaction dropped them, or the harness never saved them.
I would read one transcript. If the reads are there but early, compaction is removing them, so I would pin or summarize them into the system segment.
If each turn starts with nothing, the harness is not carrying the history, and that is a state bug, not a model choice.
I would verify by running the same task again and counting read calls before and after."
Works through the bisection, names harness mechanisms, ends with a measurable check.

**Principal (passes L3).** Everything in the strong answer, plus:
"Re-reads are a class of symptom, not one incident. Any long session meets it. I would add turn count and repeated tool calls to the eval suite ([Chapter 10](ch10.md)) and gate merges on them.
The choice between pinned files and file memory ([Chapter 5](ch05.md)) depends on the task: pin for a fixed repository, memory for a fleet.
Kill-criterion: if the repeated-read rate stays above 10% after pinning, the compaction policy itself is wrong."
Turns the fix into a regression gate, names the choice to make, and sets an exit condition.

### Practice from memory

At each **Predict** prompt, cover the steps below it.
Write your answer before you read further.
Compare it with a specific trace event, test result, or source passage.
If they disagree, circle the first event your answer cannot explain.
Try the case again with one fact changed.

Keep a row for each skill you want to check.
Beside each case, write the date, your answer, and the evidence you used.
Try the second case in a later session with your notes closed.

| Skill | First check | Later check from memory |
|---|---|---|
| Follow a tool call | Match a call to its result in Lab 3. | Diagnose the missing result in Lab 5. |
| Recover a fact | Find the source after the second reduction in Lab 4. | Explain which record survives the restart in Lab 7. |
| Judge a run | Score the attempts in Lab 8. | Use the failed task in Lab 12 to defend a release decision. |

Mark a skill independent after you can explain both cases without help.
If you needed a hint, ask which event would have looked different if your answer were true.
After two unsuccessful attempts, read the worked answer and try a different case.
For a harder check, change one assumption and teach the case to another engineer.
Finish with the exam on your route.
Use its key after you have committed to your answers.

### How to read at your level

| You are | Read | Do | Prove it |
|---|---|---|---|
| Builder | Parts A–B, then [Chapter 7](ch07.md) | Start with Lab 3, then Labs 1 and 2. Try Labs 4 and 5 for harder practice. | Explain Traces 1, 2, and 9. Sit the [L1 exam](../exams/l1/exam.md). |
| Operator | Find a symptom in Appendix A, then read its chapter | Diagnose it in Lab 5. Use Lab 8 to check the fix. Follow the other lab callouts in reading order. | Explain the first event that identifies the failure. Sit the [L2 exam](../exams/l2/exam.md). |
| Architect | [Chapter 13](ch13.md) and the decisions in Appendix D | Run Lab 12. Write one design capstone in [Chapter 14](ch14.md). | State a decision and its reversal condition. Sit the [L3 exam](../exams/l3/exam.md). |

## Appendix D — The architect's lens

Chapters 1–12 teach mechanisms; the architect owns decisions.
This appendix gives each chapter as the decision it hands you,
states the recurring bets with kill-criteria,
and ends with critique prompts to argue out loud.

### The decision in each chapter

- **The loop (Ch 1).** The loop is a commodity. You decide which loops your organization runs, who owns each, and what evidence would retire it.
- **The API surface (Ch 2).** The provider contract is your biggest dependency. Pinned model ids and a branch on the stop reason freeze your interface against a vendor who ships monthly.
- **Context (Ch 3).** Context is the scarce resource your platform allocates. The budget for each segment is a policy document, and a stable cache order enforces it.
- **Tools (Ch 4).** Every tool is an API contract you will maintain; the schema freezes the interface, and MCP makes it public.
- **Memory (Ch 5).** Memory is a data product with a lifecycle. Someone owns curation, staleness, and deletion, or the store decays into a liability.
- **Retrieval (Ch 6).** The ingest pipeline is infrastructure: the pinned embedding model, re-ingest triggers, and index freshness are operations commitments, not model choices.
- **The harness (Ch 7).** Settings, permission rules, and hooks are real organization policy. Whoever writes them governs every session — review them like production code.
- **Operating agents (Ch 8).** Gate placement states your risk position: where human review sits decides which mistakes stay cheap.
- **Multi-agent (Ch 9).** Topology is a decision about cost and failure modes. Every context boundary is a contract you specify: a brief goes in, a report comes out.
- **Evals (Ch 10).** The eval suite holds your definition of good. It is the asset you always build and never buy.
- **Safety (Ch 11).** The permission surface is least-privilege design, and the budget for asks is the economics of human attention: too many prompts is a security regression.
- **Production (Ch 12).** Cost per solve is the number you defend. Pins, staged rollouts, and cache hit rate are how a fleet stays a business.

### The recurring bets

**Agents vs workflows.**
Choose for each decision; it is never an identity ([Chapter 13](ch13.md)).
Where the path depends on what earlier steps find, the model chooses — that is what you pay it for.
Where steps are known and variance is expensive, code chooses.
Kill-criterion: demote it to code if its variance never changes the outcome,
or its error rate stays above a fixed pipeline's after two eval cycles.

**Long context vs retrieval.**
Million-token windows plus cached reads make "put it all in" practical for corpora that fit ([Chapter 6](ch06.md)).
Long context pays a token cost every turn, and attention degrades;
retrieval pays for an ingest pipeline and recall failures.
Neither side has won; the choice is per corpus.
Kill-criterion: switch when the corpus outgrows the window,
or the cost of a query passes the pipeline's amortized cost — then measure recall@k.

**Single vs multi-agent.**
One agent beats several until context isolation or parallel wall-clock time pays ([Chapter 9](ch09.md)).
Coordination is a real cost: briefs, merges, reconciliation, and the failure modes of each.
Kill-criterion: collapse to one agent if merge cost passes the context savings,
or merged output scores below the single-agent baseline on your suite.

**Prompting vs fine-tuning.**
This is the one place this book discusses fine-tuning.
Frontier models with disciplined context engineering cover most enterprise needs.
Every mechanism in this book — briefs, retrieval, skills, memory — is prompting-side and survives a model upgrade.
Fine-tuning writes behavior into the weights.
It needs training data, an eval suite to prove the gain, and a repeat at every base-model upgrade — a recurring cost prompting never pays.
It earns its cost on narrow, stable, high-volume tasks where a small tuned model beats a prompted cheap tier on cost or latency at scale.
Kill-criterion: if a prompted cheap-tier model matches the tuned model's eval scores, the tuning pipeline is pure overhead — delete it.

**Build vs buy.**
Build what holds your judgment — domain tools, eval suites, your data.
Test recovery and evidence export on the same failed task before choosing a harness ([Chapter 13](ch13.md)).
An organization that inverts this has bought its judgment and built its plumbing.
Kill-criterion: a harness you built has already lost if a quarter of maintenance costs more than the switch; schedule the migration.

**Autonomy vs oversight.**
Autonomy extends where verification is automatic — tests, CI, typed schemas — and stops where a human must decide the work is done ([Chapter 14](ch14.md)).
The bottleneck is verification, not model capability,
so build milestones a machine can check before you extend the autonomy.
Kill-criterion: when unattended failure cost times failure rate passes the review time saved, reduce the autonomy.

### Critique prompts

Argue both sides out loud, then commit — expect the next question to attack the side you take.

1. **"The harness is a commodity; building your own is malpractice."** For: vendors improve it monthly, and a loop you build adds maintenance with no advantage. Against: a bought harness fixes your permission model, context policy, and telemetry to someone else's roadmap, and some regulated environments cannot accept that trust surface. A position: buy the harness, own the config surface and the evals. Build your own only when a hard constraint — isolation, latency, audit — fails on every product you can buy. Write the kill-criterion into the decision record.
2. **"RAG is dead; long context killed it."** For: large windows and discounted cache reads make "put it all in" cheap for corpora that fit. Against: corpora grow past any window, attention degrades on bulk text, and access control still has to happen somewhere. A position: long context won the small-corpus case; retrieval keeps the large, fresh, and permissioned ones — decide per corpus, and let recall@k settle it.
3. **"Multi-agent systems are a workaround for small context windows."** For: most fan-outs only divide the reading, and a bigger window plus agentic search does the same with no merge step. Against: isolation is about attention, cost, and permission separation, not only capacity — and parallel wall-clock time does not come from window size. A position: mostly true for read fan-outs, false for parallel writes and trust boundaries; justify each topology by what crosses its boundaries.
4. **"Prompt injection is unsolvable, so agents must never touch production data."** For: the model cannot reliably separate instruction from data; compliance stays probabilistic. Against: what the model cannot solve, the system can contain — deterministic gates, sandboxes, and breaking the trifecta are engineering, not hope. A position: contain it like the injection attacks of the last era — never solved in general, contained everywhere it matters. Size each capability to the damage you can accept.
5. **"LLM judges cannot be trusted to grade LLMs."** For: bias by position, by verbosity, and toward its own output is documented, and an unpinned judge drifts. Against: calibrated against human labels, pinned, and tested for bias, a judge grades at a scale no human team matches. A position: trust the judge as an instrument, not an oracle. Calibrate before use, re-calibrate on drift, and keep humans on the sample where judge and human disagree.

## Appendix E — Framework Rosetta

One table maps the book's recurring concepts to their names in the three stacks.
A "—" means the stack has no first-class primitive there; you build the pattern yourself.

| Concept | Anthropic API / SDK | OpenAI Agents SDK | LangGraph |
|---|---|---|---|
| The loop | your code around `POST /v1/messages`; the Claude Agent SDK ships the Claude Code loop as a library | `Runner.run()` drives the loop to a final output, and enforces `max_turns` | you build it: `StateGraph` nodes and edges, then compile |
| Tool definition | `{name, description, input_schema}` — JSON Schema | tools attached to an agent's definition | tools bound to a node that executes tools |
| Handoff / delegation | subagents: an isolated context, a report returned to the parent | handoffs: first-class delegation of a task between agents | conditional edges that route to another node or graph |
| Memory / state | owned by the harness: instruction files plus session state | conversation state carried between runs, as a pattern | checkpointers save graph state at every superstep |
| Guardrail / gate | permission rules and hooks, evaluated before dispatch | guardrails: validation of input and output | guard nodes and conditional edges you wire yourself |
| Streaming | SSE events, `message_start` through `message_stop` | — | — |
| Structured output | `output_config.format` with a JSON Schema; `strict: true` on tools | — | — |
| Persistence | owned by the harness; store the rendered request so you can replay it | — | a `thread_id` in the invocation config resumes the earlier state |

### Which stack when

**Provider SDK first.**
The book's default is plain Python plus the provider SDK:
the loop you build in Lab 3 is the whole core, a few dozen lines.
A framework must earn its abstraction —
adopt one for a primitive you need, never for the loop itself.

**The Agents SDK when handoffs are the shape.**
If the product is a triage agent plus specialists, control moves between agents in one conversation.
The Agents SDK makes that handoff pattern of [Trace 25](ch09.md#trace-25-what-happens-when-one-agent-hands-off-to-another) first-class,
with guardrails at the boundaries and a turn cap already enforced.

**LangGraph when the workflow graph is the product.**
When the deliverable is a fixed pipeline with conditional routes and resumable state,
LangGraph makes the graph explicit and saves checkpoints of the state.
There the code chooses the next step, which is what the agents-vs-workflows record in [Chapter 13](ch13.md) asks for on irreversible steps.

**Managed sessions for a coding service.**
The OpenAI Agents SDK in the table runs in the application.
The separate managed Agents API can operate sessions, compaction, and recovery for the application.
Check where workspace files persist and who can retrieve a tool receipt after a restart.
[Chapter 13](ch13.md) uses those checks in a platform decision.

Maintenance note: framework APIs change faster than this book prints.
Version pins live in the lab lockfiles.
This table maps concepts, not versions —
when a name here changes, the concept column still tells you what to search for.

## Appendix F — Further reading

Sources checked on 5 December 2026.

**APIs and runtimes**

- Follow one caller-managed request through tools and caching. [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- Compare a stored response with a durable agent session. [OpenAI conversation state](https://developers.openai.com/api/docs/guides/conversation-state) · [Managed Agents API](https://developers.openai.com/api/docs/guides/agents-api/overview)
- Look up the execution model for the framework labs. [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) · [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- Check what a hook can decide and what happens to a skill supplied by a server. [Hook reference](https://code.claude.com/docs/en/hooks) · [Claude Code v2.1.332 release](https://github.com/anthropics/claude-code/releases/tag/v2.1.332)
- Check the protocol revision before changing an MCP client. [July 2026 specification changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog)

**Engineering studies and methods**

- Follow the original reasoning and acting loop, then compare it with a fixed workflow. [ReAct](https://arxiv.org/abs/2210.03629) · [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- Examine what happens to cache reuse and elapsed time across repeated reductions. [CompactionBench, November 2026 preprint](https://www.microsoft.com/en-us/research/publication/benchmarking-long-horizon-agent-context-compaction-with-compactionbench/)
- Compare direct search with notes that persist across sessions. [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory)
- Inspect the retrieval pipeline and the cost of delegated search. [GraphRAG](https://github.com/microsoft/graphrag) · [Multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)
- Compare first-attempt success with consistency across trials. Read the task definitions and limits of a published benchmark. [Agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) · [METR, November 2026](https://evals.alignment.org/blog/2026-11-20-q4-2026-capability-update/)
- Check the threat model for a permission review. [OWASP on prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) · [The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)

## Appendix G — The open-source stack, by layer

The rest of this book teaches mechanisms and stays away from product names.
This appendix is the exception, because an architect must still choose something at each layer.
It is a map of the layers, not a catalogue.
The layers are stable. The projects in the last column are not.

The examples link to their primary sources, checked on 5 December 2026.
For each layer, identify the limit in your existing system.
Check whether the example meets your requirements for operation, maintenance, and licensing.

### The model layer

| Layer | What you choose | Judge it on | Open options today |
|---|---|---|---|
| Open weights | the model you run yourself | licence, tool-use quality, sizes offered | [gpt-oss](https://github.com/openai/gpt-oss) |
| Serving engine | how weights become an API | throughput, prefix caching, batching | [vLLM](https://github.com/vllm-project/vllm) |
| Local runtime | a model on your own machine | setup cost, quantisation, hardware reach | [llama.cpp](https://github.com/ggml-org/llama.cpp) |
| Gateway | one API in front of many providers | key management, cost control, fallback | [LiteLLM](https://github.com/BerriAI/litellm) |

A gateway is the layer that makes the routing and fallback of [Chapter 12](ch12.md) possible without a rewrite.

### The agent layer

| Layer | What you choose | Judge it on | Open options today |
|---|---|---|---|
| Agent framework | who owns the loop | control over state, resumability, escape cost | [LangGraph](https://github.com/langchain-ai/langgraph) |
| Coding-agent harness | the runtime of [Chapter 7](ch07.md) | permission model, hooks, repository awareness | [OpenHands](https://github.com/OpenHands/OpenHands) |
| Tool protocol | how tools reach the agent | transport, discovery, auth | [Model Context Protocol](https://modelcontextprotocol.io/) |
| Sandbox | the blast radius of [Chapter 4](ch04.md) | isolation strength, start time, filesystem control | [Firecracker](https://github.com/firecracker-microvm/firecracker) |

### The knowledge layer

| Layer | What you choose | Judge it on | Open options today |
|---|---|---|---|
| Vector store | recall over your corpus | filtering, hybrid search, operational cost | [pgvector](https://github.com/pgvector/pgvector) |
| Ingest and parsing | what a document becomes | table and layout fidelity, OCR quality | [Docling](https://github.com/docling-project/docling) |
| Memory layer | what survives a session | write policy, conflict handling, storage | [Letta](https://github.com/letta-ai/letta) |

Choose `pgvector` when the vectors belong beside business data you already run in Postgres.
That decision removes a whole system from the diagram, which is worth more than a benchmark.

### The operations layer

| Layer | What you choose | Judge it on | Open options today |
|---|---|---|---|
| Tracing | whether you can see the loop | span model, transcript replay, retention | [Phoenix](https://github.com/Arize-ai/phoenix) |
| Eval framework | how a change is judged | grader types, CI fit, dataset handling | [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) |
| Guardrails | what a policy can stop | rule expressiveness, latency, PII handling | [Presidio (sensitive-data detection)](https://github.com/data-privacy-stack/presidio) |
| Durable execution | what happens after a crash | retries, resumability, scheduling | [Temporal](https://github.com/temporalio/temporal) |

Wire tracing before you wire features. You cannot debug what you cannot see, and every agent defect is a transcript that nobody has read yet ([Trace 32](ch12.md#trace-32-what-happens-when-a-bad-session-is-traced)).

### You need fewer layers than this table implies

A first production agent often needs four: a hosted model, a tool protocol, tracing, and an eval suite.
Every other layer is a decision you can defer until a real limit forces it.
Adopt a layer when you can name the limit it removes.
That test is the whole of [Chapter 13](ch13.md)'s build-versus-buy argument, applied one row at a time.

*The projects named above were shortlisted from the* Open Source Toolkit for Building AI Agents 2026, *compiled by Avinash Singh (Let's Code), August 2026. The selection there is that author's work; the judgements in this appendix are ours.*
