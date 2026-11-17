# Observability - LangSmith

## LangChain, LangGraph, LangSmith: How They Relate

| Tool | Role | Analogy |
|---|---|---|
| **LangChain** | Building blocks for each step (models, prompts, retrievers, tools) | The parts |
| **LangGraph** | Orchestration: wires steps into a workflow | The blueprint / engine |
| **LangSmith** | Observability: traces, debugs, and evaluates what ran | The dashboard / flight recorder |

They stack, not compete: build with LangChain, orchestrate with LangGraph, observe with LangSmith.

- [ ] Can I explain each tool's role in one sentence?

---

## LangGraph: Event-Driven Flowchart Engine for LLMs

You define **steps (nodes)** and **how they're connected (edges)**; the graph runs the flow.

**Use it when you need:**
| Need | Example |
|---|---|
| Conditional paths | Route to billing vs tech support by intent |
| Loops | Write → critique → rewrite until good |
| HITL (human-in-the-loop) | Pause for approval before sending an email |
| Multi-agent coordination | Planner agent hands tasks to specialist agents |
| Async / event-driven execution | Resume when a webhook or user reply arrives |

- [ ] Can I match each need to a graph feature (conditional edge, cycle, interrupt)?

---

## Should We Still Use LangChain?

**Yes.** LangGraph handles *workflow orchestration*; LangChain provides the *building blocks inside each node* (model calls, prompt templates, tools, retrievers).

> Nuance: LangGraph depends on LangChain's core package but can run without the higher-level chains. Use what each node needs.

- [ ] Can I name what lives in a node (LangChain) vs between nodes (LangGraph)?

---

## LangSmith: Why Observability?

LLM apps are non-deterministic and multi-step. When output is wrong, you need to see **which step** failed and **why**.

**What LangSmith gives you:**
- **Tracing**: every LLM call, tool call, and node, with inputs, outputs, latency, and token cost
- **Debugging**: open a failed run, inspect the exact prompt and response at each step
- **Evaluation**: run datasets against your app to score quality and catch regressions
- **Monitoring**: track errors, latency, and cost in production

**Minimal setup** (env vars; no code change for LangChain/LangGraph):
```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY=<your-key>   # keep in env/secret manager, never in code
export LANGSMITH_PROJECT=my-agent     # groups traces
```
Run the app, then open the project in the LangSmith UI to see the trace tree.

### Checkpoints
- [ ] Traces appear in LangSmith after one run
- [ ] I can find the slowest step and the most expensive step in a trace
- [ ] I can open a wrong answer and locate the step that caused it

---

## Self-Test
1. Which tool would you reach for when an agent gives a wrong answer and you don't know which step failed?
2. Why is a loop or HITL step a sign you need LangGraph rather than a plain chain?


LLM Workflows:
one or multiple LLM calls
step by step process using which we can build complex LLM applications
each step in a workflow performs distinct task - prompting, reasoning, tool calling, memory access, decision making
can be linear, parrlel, branched, looped, retries, multi-agent communication, tool augmented reasoning
common workflows(prompt chaining. linear):  In(Topic) > LLM call 1(Draft) > Gate(is it 5000 words?) > (Exit) > LLM call 2(review) > LLM call 3(write) > out

common workflows(routing): In > LLM call Router > LLM call 1 / LLM call 2 / LLM call 3 > Out

workflows(parallization): In > LLM call 1 / LLM call 2 / LLM call 3 > Aggregator > Out



