# Next revision of the Agentic Engineering Worksheet

Keep the 14 chapters and the 35 numbered traces.
Build the revision around one question a reader can answer with evidence: **What happened on this run, and how do I know?**
First correct the teaching and grading of conversation state, fix the candidate edition, and make the first lab easier to find and start.
Then use recent work on managed agents, memory, and evaluation to improve the exercises that already teach those topics.

## What the reader has today

The book serves engineers who build agents and engineers who operate coding agents.
It teaches both jobs through Trace 2, where a user asks for a failing test to be fixed.
The Builder explains and builds the loop.
The Operator uses a transcript to diagnose a failure.
The Architect chooses a design and states what evidence would change the decision.
Keep the actor-first traces, failure symptoms, plain Python examples, optional framework comparisons, offline labs, and separate self-test edition.
[Book overview](../README.md) · [Trace index](../TRACES.md) · [Writing contract](../STYLE.md) · [Exam structure](../exams/README.md)

The baseline for this plan is repository commit `4a6a867`, one dependency update after tag `v1.3.1`.
It has five parts, seven appendices, 12 implemented labs, and three exams with practicals.
The August fact ledger has September additions.
These already cover verifier limits, harness overhead, evidence of completion, rollback, and the cost of human review.
Use these passages as the starting point for worked examples.
[Original design decisions](worksheet-plan.md) · [Fact ledger](research-notes.md)

### Four places where a reader can get stuck

| When | Evidence in the current book | First edit |
|---|---|---|
| Starting a first lab | Chapter 1 assigns Lab 3. The lab index starts with Lab 1. The root README gives a test command but leaves the explanation of the expected failures to the lab README. | In the Chapter 1 roadmap and root README, point the Builder to Lab 3 by name. Explain what the first failed test means and where to edit. |
| Explaining a second API call | Figure 1.1, Q 1.3, the Chapter 2 opening and its stack comparison describe caller-managed history as universal. L1 question E1.A3 and its key reward the same claim. | Label the endpoint in each example. Show the two possible second requests side by side. Change the question and its key together. |
| Testing oneself | The current candidate-strip function retains the Chapter 14 blocks headed **Model artifact.** and **Model answer.** The local candidate PDF shows them on pages 114–115. The strict book checker passes. | Register both markers and test the actual capstone text. Each prompt must survive in both editions, with its worked response visible only in the full edition. |
| Choosing the final exercise | The lab index lists Lab 12 as planned for Chapter 14 and gives its stack as “your choice.” Chapter 13 already assigns the plain Python release gate. Chapter 14 has two separate design capstones. | Correct the index. Distinguish the runnable release gate from the two written design tasks wherever the reader chooses an assessment. |

The local PDFs date from August and predate the September text.
In that full PDF, page 8 shows the numbered steps of Trace 2 and page 9 shows Figure 1.2.
The figure numbers messages and the prose numbers actions.
For example, prose step 4 is a permission check, while diagram arrow 4 sends the validated call to Tools.
That difference also exists in the current source.
Revise the caption to say what the arrow numbers identify, and inspect the spread in both rebuilt editions.
[Chapter 1](../chapters/ch01.md) · [Candidate stripping](../build/strip.py) · [Lab index](../labs/README.md) · [Lab 12](../labs/lab12-capstone/README.md)

## Developments worth teaching

Research cutoff: 5 December 2026.
Each entry below changes a reader decision or supplies a way to test it.
Record the release date, verification date, supported configuration, status, and primary link in the fact ledger when drafting.

| Evidence | What it changes in the worksheet |
|---|---|
| OpenAI's Responses API can use a prior response ID or a stored conversation. Earlier input in a response chain still contributes to input billing. [Conversation state](https://developers.openai.com/api/docs/guides/conversation-state) | Correct an existing error in Chapters 1, 2, and 5. Ask separately what crosses the wire, what supplies the model's context, and what the provider bills. |
| OpenAI launched its managed Agents API in public beta on 10 September. The service can manage sessions, compaction, and recovery while the application supplies tools and selects an execution environment. [Launch](https://openai.com/index/introducing-the-agents-api/) · [Service guide](https://developers.openai.com/api/docs/guides/agents-api/overview) | In Chapters 7, 12, and 13, assign an owner to retained state, workspace files, tool effects, and recovery. Distinguish the hosted API from the OpenAI Agents SDK used in Lab 6. |
| A November CompactionBench preprint studies repeated compaction in long coding sessions. In the authors' Copilot data, 7.8% of sessions triggered compaction and those sessions accounted for 44.2% of token consumption. [Microsoft Research](https://www.microsoft.com/en-us/research/publication/benchmarking-long-horizon-agent-context-compaction-with-compactionbench/) | Chapter 3 already describes lost facts and cache misses. Extend Lab 4 with two compactions and a later task that needs an early fact. In Chapter 12, measure the pause as well as the tokens saved. The published percentages describe one service's workload. |
| On 6 November, Anthropic described experiments with persistent notes and background consolidation. A wiki helped some tasks that combined several documents. A single-document lookup showed no clear gain in one comparison. [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory) | In Chapters 5 and 6, give the reader the same question with and without a stored note. Include a changed source. Score whether the answer uses the current evidence and what each method costs. |
| METR's 20 November evaluation found that its older task suite had saturated. Its newer tasks use multiple score thresholds, and its report explains limits of the human baselines and task coverage. [METR capability update](https://evals.alignment.org/blog/2026-11-20-q4-2026-capability-update/) | In Chapters 9, 10, and 14, have the reader choose a task, name its success condition, and test the published claim on a local workload. Explain that a human task-time estimate and an agent's elapsed runtime measure different things. |
| The July MCP release already removed the initialization handshake from the protocol core. In November the maintainers described their release process, and Claude Code v2.1.332 added beta support for skills supplied by an MCP server. [July specification changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog) · [November release process](https://blog.modelcontextprotocol.io/posts/mcp-release-cycle/) · [Claude Code release](https://github.com/anthropics/claude-code/releases/tag/v2.1.332) | Keep Trace 11's July flow. In Trace 20, use one dated example to ask who supplied a skill and what authority it has when loaded. Label the client feature as beta and keep the core MCP exercise on the published specification. |

## The reader's route through the revision

Put a three-row route in the existing Chapter 1 roadmap, the one chapter section allowed to point forward.
Give each reader a first task and an observable result.
Keep Appendix C as the full route and scoring reference.
Use the chapter numbers and lab names together since their numbering follows different orders.

| Reader | First useful session | Evidence to take away |
|---|---|---|
| Builder, with basic Python | Read Traces 1 and 2. Open Lab 3, run the starter tests, then follow one tool call. Next use Chapter 2 with Lab 1 to see the provider request. | Point to the call, the matching result, and the stop reason. Explain which component runs the tool. |
| Operator, with a working loop | Start from a familiar failure in Appendix A. Follow its trace, then use Lab 5 to diagnose a broken loop and Lab 8 to catch a regression. | Cite the first event that explains the failure. Show a check that distinguishes the good run from the broken one. |
| Architect, with experience shipping a service | Use the Appendix D decision for Chapter 13. Run Lab 12, then write one Chapter 14 capstone before reading its model answer. | Give a ship or hold decision, the evidence for it, the person who owns it, and a condition that would reverse it. |

Use an existing Lab 3 example for the first transcript excerpt.
The fixture reads `notes.txt`, then calls the calculator for `6 * 7`.
Show the call ID beside its matching tool result.
Ask the reader to point to the first row that proves the calculation ran.
Later, Lab 8 can ask what evidence survives when a tool fails, and Lab 12 can ask whether the change may ship.
Each exercise still carries all the material needed to do it on its own.
[Lab 3 fixture](../labs/lab03-tool-loop/tests/test_lab.py) · [Lab 8](../labs/lab08-write-eval/README.md) · [Lab 12](../labs/lab12-capstone/README.md)

### A sample edit for the first two chapters

Chapter 2 currently says, “Each call is stateless, because the provider keeps no conversation between calls.”
Give the reader a tool result to follow across the boundary.
The proposed teaching copy reads as follows.

> The file tool returns the text of a test failure.
> The model needs that text on its next call.
> With caller-managed history, the harness sends the earlier messages and the new tool result.
> With a stored response, the harness sends the previous response ID and the new tool result.
> The provider uses the ID to retrieve the earlier context.

Then ask, “Which request contains the earlier messages, and which request refers to them?”
Give the billing consequence in Chapter 2 after the reader can answer the question.
Apply the same edit to dense trace steps elsewhere: name the actor, give it one action, and place the evidence next to that action.
Use the book's limits of 20 words for an instruction and 25 for a description.
Keep a term stable when a reader moves from prose to a figure or test.
[Current Chapter 2](../chapters/ch02.md) · [Responses conversation state](https://developers.openai.com/api/docs/guides/conversation-state)

## Chapter-by-chapter decisions

The first drafting pass covers Chapters 1–2 and the assessments they affect.
The second covers the chapters with new evidence.
Fit new examples into existing traces, questions, and labs.
Use the chapter word budgets in the writing contract and fund additions with the named cuts.

### Parts A and B · Foundations and capabilities

| Chapter | Keep and change | Add, cut, or move |
|---|---|---|
| 1 · Agent loop | Keep the failing-test master trace. In step 7, assign repetition and stop checks to the harness. The model proposes the next action. Label Trace 1 as a single request with caller-managed history. | Add the reading routes and the short Lab 3 excerpt. Shorten the part descriptions and repeated descriptions of harness ownership. Define “transcript” before asking the reader to inspect one. |
| 2 · Model API | Keep the stop reason, structured output, streaming, and cache traces. In the stack box, show the second request for manual replay beside a Responses request with a prior response ID. | Replace the universal history claim and the matching red flag. Give the same tool result in both cases. Move changing limits and price multipliers to the dated Appendix A table. |
| 3 · Context | Keep Trace 8 and its cache-miss diagnosis. Give the reader a short before-and-after excerpt with an acceptance criterion, a completed action, and a large tool result. | Ask which information must survive two reductions and how to recover the supporting evidence. Replace a second prose explanation of lost facts with the excerpt and its token counts. |
| 4 · Tools and MCP | Keep the three code-reading exercises, retry behavior, and Trace 11. Label the request fields by protocol revision. | Put legacy initialization and current per-request discovery in one small comparison. Cut repeated accounts of the handshake. Use Q 1.5's unused-tool example to distinguish a registered tool from a schema actually loaded into context. |
| 5 · Memory and state | Keep the recall and write traces and Lab 7's real restart check. In the opening, identify session-end consolidation as the design in Trace 13. | Show one record at three points: a checkpoint for this run, a note for future runs, and a corrected source. Ask which survives restart and which needs review. Condense repeated “the model forgot” explanations. |
| 6 · Retrieval | Keep ingest, query, and agent-driven search. Use the same versioned document for a specific identifier lookup and for a question that joins two sources. | Give the source passage, retrieved text, and answer together. Ask whether retrieval missed or the model misused the evidence. Qualify the claim that putting the corpus in context removes recall failures. Shorten the graph taxonomy to make room. |

### Parts C and D · Coding agents and production systems

| Chapter | Keep and change | Add, cut, or move |
|---|---|---|
| 7 · Coding-agent harness | Keep Traces 17–20. Make the order of policy checks and the source of instructions explicit for the named harness version. | In Trace 20, compare a local skill with one supplied by a server. Show the source and the approval decision. Cut the count of hook events and move the full list of modes to the dated reference. Recheck behavior against the [permissions guide](https://code.claude.com/docs/en/permissions). |
| 8 · Operating coding agents | Keep spec-first work, isolated worktrees, and CI review. Trace 21 already teaches evidence and rollback. | Show one interrupted change with an accepted test, an unfinished test, and a handoff note. Ask what the next engineer can trust. Merge duplicated advice on drawing an orchestration with a short brief here. Chapter 9 owns the design choices. |
| 9 · Orchestration | Keep fan-out, handoffs, shared writes, and the verifier cap. Use Lab 6 for the handoff contract. | Replace repeated topology descriptions with a worked choice between one worker and several on the same task. Give elapsed time, cost, and reviewer effort. Require a reason to stop delegating when the verifier is slow. |
| 10 · Evals | Keep the good and broken agents, calibrated judge, and regression gate. Rework Q 10.4 to compare first-attempt success, any success in repeated trials, and success on every trial. | Use a small grid of recorded outcomes that the reader can score by hand. Replace the claim that code graders are free of bias with an example of a deterministic check that rewards the wrong outcome. [Repeated-trial metrics](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) |
| 11 · Safety and guardrails | Keep the permission and containment traces. Connect stored notes and remote skills to the distinction between reading instructions and granting authority. | Use a benign fixture where a proposed change needs separate approval. Show what the reviewer sees and which event records the decision. Shorten the repeated threat definition and reuse the existing Lab 11 checks for permitted work. |
| 12 · Production operations | Keep failover, tracing, and model upgrades. Extend Trace 31 with a lost acknowledgement after a tool commits a change. | Ask which record proves the change occurred before resuming. In Trace 32, put cold-cache cost, time waiting for compaction, and cost per solved task next to the run. Replace repeated cost advice with one worked comparison. Label all illustrative rates. |

### Part E and reference material · Judgment and lookup

| Chapter | Keep and change | Add, cut, or move |
|---|---|---|
| 13 · Architecture and adoption | Keep the release decision in Trace 34, incident review in Trace 35, and Lab 12. Rework the blanket advice to buy a harness into a decision for a named team. | Compare managed and self-operated recovery for the same service. Ask who owns tool effects, which evidence the team can export, what review costs, and when the team would switch. Cut the repeated assertion that the harness is a commodity. |
| 14 · Frontier and capstones | Keep the two capstones and the five bets as dated judgments. Make long-horizon autonomy a decision about which milestone the engineer can verify. | Give one benchmark claim, its task population, and a counterexample from a different workload. Ask what would change the rollout decision. Compress the naming ladder and replace predictions with a date and a condition for reconsideration. |

| Appendix | Revision |
|---|---|
| A · Quick reference | Refresh the August price and context snapshot from the provider, with exact models, units, date, and source. Keep one worked cost calculation. Label the reliability table's assumption of equally reliable, independent steps, all required. Mark rounded values below 1% explicitly. [Pricing source](https://platform.claude.com/docs/en/about-claude/pricing) |
| B · Glossary | Give “turn,” “request,” “session,” “checkpoint,” and “memory” one definition each. Use those terms in figures, exercises, and keys. |
| C · Rubric | Keep the worked answer and the tier rubric. Order the recommended labs by their teaching chapter on each route. Distinguish a core route from harder practice, including the L2 labs currently listed on the Builder route. |
| D · Architect's lens | Keep the decision and reversal condition for each bet. Let Chapter 13 own the managed-harness case. Remove the repeated verdict about buying a harness. |
| E · Framework comparison | Show where session state lives and who operates recovery in each stack. Keep SDK and hosted-service labels distinct. Consolidate repeated API and class names here. |
| F · Further reading | Replace “search the title” directions with direct primary links and a short reason to read each source. Include the date for changing documents. Retire links with no surviving claim. |
| G · Open-source stack | Keep the layer map and attribution. Recheck representative projects and their links. Remove stale examples, and add a project only when it illustrates a choice the reader must make. |

Defer a new framework survey, model leaderboard, or dedicated chapter on voice, UI design, or model training.
Readers can complete the revised exercises with the existing Python stack.
Revisit a deferred topic when there is a distinct reader task and room to teach and assess it.

## Labs, exams, and editions

- **Entry and setup.** Add the repository checkout, Python and `uv` prerequisites, expected first failure, and first editable file to the entry route.
  Distinguish the initial dependency download from running a prepared lab offline.
  In the lab index, align the title, level, stack, and chapter with the actual callout and README.
- **Labs 1–5.** Keep Lab 1's Anthropic and OpenAI Chat Completions fixtures as examples of caller-managed history.
  Teach the stored-response example on paper.
  Keep the Lab 2 and 3 interfaces stable.
  Extend Lab 4's fixed fixture to check both the budget and access to a needed fact after a second reduction.
  Point Lab 5's diagnosis back to a specific call and result.
- **Labs 6–10.** Keep Lab 6's handoff and Lab 7's thread-isolation and restart tests.
  Use a short written interpretation beside each.
  In Lab 8, use a fixed set of trial outcomes to score repeatability.
  Keep its good-versus-broken check.
  Use Lab 9 to distinguish policy from written guidance, and use Lab 10's existing cost-per-solve calculation in Chapter 12.
- **Labs 11–12.** Keep permitted and denied examples in Lab 11 and the good and regressing candidates in Lab 12.
  Update starter instructions, reference solutions, tests, and stated test counts together for any changed exercise.
  Check the copies of the eval and gate used by the later practicals before changing a shared interface.
- **Exams.** In L1 E1.A3, name the API contract or accept both correctly explained contracts.
  In L2 E2.A3, specify the wire format that requires grouped tool results.
  In L3 E3.A2, ask what would make a benchmark result apply to the proposed rollout.
  Exchange prompts within the existing 100 points, time limits, and pass bars.
  Update the point-by-point keys in the same change.
- **Formats.** The root README offers web, full PDF, and candidate PDF entry points.
  The online book index lists chapters and appendices.
  Check that a reader can reach the repository lab and the right assessment from each format.
  Coordinate website navigation with its publisher if the page template needs a change.
  Verify the full edition retains both model responses and the candidate retains both prompts and their boundaries.
  Update the marker list in `STYLE.md`, the implementation in `build/strip.py`, and its check in `build/check_book.py`.
  [Online book index](https://ssudake.com/books/agentic-engineering/) · [Exam files](../exams/) · [Build rules](../CONTRIBUTING.md)

## Draft order and acceptance

| Order | Work to deliver | Evidence needed to close it |
|---|---|---|
| 1 · Correct the existing edition | Fix the two capstone leaks, the Lab 12 index entry, and the history claim across Chapters 1, 2, 5, and L1. Update the existing ledger with primary sources. | Render both capstones in both editions. A grader can score a correct response to E1.A3 under either stated contract. The lab index and Chapter 13 agree on Lab 12. |
| 2 · Test a short reader route | Draft the Chapter 1 roadmap, Trace 2 excerpt, Chapter 2 comparison, and README setup. Reconcile the route with Appendix C. | Starting at the cover or web index, a new Builder can find Lab 3, explain the expected red test, and identify a tool result in the excerpt without coaching. |
| 3 · Draft and exercise the new material | Work in order from context and memory, to recovery and permissions, to evaluation and rollout. Update each affected fixture, question, and key with its chapter. | The new examples distinguish loss of context from loss of state, a resumed run from a repeated effect, and one successful attempt from reliable performance. Each claim has a source or is labeled as a worked example. |
| 4 · Edit for reading and release | Cut the identified repetition. Refresh Appendices A–G. Build both editions from the revision and compare the rendered pages with the web version. | Check links, caption placement, 7-point minimum diagram labels on A4, and narrow-screen reading. Confirm that text or shape identifies each role in grayscale. Run `make check`, `python3 build/check_book.py --strict`, `make pdf`, `make pdf-candidate`, and `make check-labs`. Inspect the results of the lab and exam solutions offline. |

Before release, try the same tasks with a Builder, an Operator, and an Architect.
Include a reader who uses English as an additional language.
For the Builder, observe the first lab start.
For the Operator, ask for the first event that explains a failed run.
For the Architect, ask for a release decision and the evidence that would reverse it.
Record time to find the material, wrong turns, terms the reader had to look up, and whether the answer cites the right evidence.
Use a first read of the present edition as the baseline.
Revise any passage where a reader needs coaching, then try it with a fresh reader.
These are proposed reader checks for the revision.
