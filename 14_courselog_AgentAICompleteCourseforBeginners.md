# LangChain vs LangGraph

**Outline**
1. LangChain Overview
2. Why LangGraph?
3. What is LangGraph?
4. LangChain vs LangGraph (When to Use What?)

---

## 1. LangChain Overview

### What is LangChain
An open-source library that simplifies building LLM-based applications. It provides **modular building blocks** that you compose into workflows.

### Core components
| Component | What it does |
|---|---|
| **Models** | Unified interface to many LLM providers (swap OpenAI ↔ Anthropic ↔ local with minimal code change) |
| **Prompts** | Reusable templates that inject variables into the text sent to the model |
| **Retrievers** | Fetch relevant documents from a vector store (the "R" in RAG) |
| **Output parsers** | Turn raw model text into structured data (JSON, objects) |
| **Chains** | Link components into a pipeline: output of one step feeds the next |

> Chains are LangChain's biggest offering: `prompt → model → parser` is the basic pattern.

### What you can build
1. Simple conversational workflows: chatbots, text summarizers
2. Multistep workflows (e.g., summarize → translate → classify)
3. RAG applications (retrieve documents, then answer using them)
4. Basic-level agents (LLM picks a tool to call)

### Checkpoints
- [ ] Can I name the 3 things LangChain standardizes? (models, prompts, retrieval)
- [ ] Can I explain what a chain is in one sentence? *(A fixed sequence of steps where each output feeds the next.)*
- [ ] Can I write a minimal `prompt | model | parser` chain?

---

## 2. Why LangGraph?

Chains are **linear and fixed**: step A → B → C. Real agent workflows need more:

- **Branching**: choose a path based on an LLM result ("if question is about billing → billing handler")
- **Loops**: retry or refine until a condition is met (write → critique → rewrite)
- **Shared memory**: later steps need the results of earlier ones
- **Pausing**: wait for human approval, then resume
- **Multiple agents**: several specialists coordinating

A straight-line chain can't express these cleanly; you end up hacking control flow around it.

### Checkpoint
- [ ] Can I name 2 workflows that a linear chain handles badly? *(e.g., retry-until-valid, human approval step.)*

---

## 3. What is LangGraph?

A library (from the LangChain team) for building **stateful, graph-based** agent workflows.

### Key concepts
| Concept | Meaning |
|---|---|
| **State** | Shared data object passed through the graph; each node reads it and returns updates |
| **Node** | A function that does work (call an LLM, call a tool, transform data) |
| **Edge** | A fixed connection: "after node A, go to node B" |
| **Conditional edge** | A routing function that picks the next node based on state |
| **Cycle** | An edge leading back to an earlier node, enabling loops and retries |
| **Persistence (checkpointer)** | Saves state after each step, enabling memory, resume, and time-travel debugging |
| **Human-in-the-loop** | Pause at a node, wait for input or approval, then continue |

### Mental model
```
START → [agent node] → (conditional edge) ─┬→ [tool node] ─┐
              ↑                            └→ END          │
              └────────────────────────────────────────────┘
```
The agent decides: call a tool (loop back) or finish.

### Checkpoints
- [ ] Can I explain the difference between an edge and a conditional edge?
- [ ] Can I explain why state is the heart of LangGraph?
- [ ] Can I sketch a graph with one loop (agent ⇄ tools)?

---

## 4. LangChain vs LangGraph (When to Use What?)

| | LangChain | LangGraph |
|---|---|---|
| Flow shape | Linear chain | Graph (branches + loops) |
| State | Passed implicitly step to step | Explicit, shared, persistent |
| Control flow | Mostly fixed in advance | Decided at runtime |
| Best for | Simple, predictable pipelines | Complex, long-running, agentic workflows |
| Complexity | Low | Higher (more setup, more power) |

### Rule of thumb
- **Use LangChain** when the steps are known up front: chatbot, summarizer, simple RAG.
- **Use LangGraph** when the LLM decides the path, you need loops, memory across runs, human approval, or multiple agents.
- They are **not rivals**: LangGraph builds on LangChain's components (models, prompts, tools), and you can use LangChain pieces inside LangGraph nodes.

### Checkpoints
- [ ] Given a use case, can I justify my choice in one sentence?
- [ ] Can I name the 3 triggers that push me to LangGraph? *(loops, persistent state/human approval, multi-agent.)*

---

## Quick Self-Test
1. Why can't a chain implement "retry until the output passes validation"?
2. What does a checkpointer give you that plain chains lack?
3. A support bot routes to billing or tech-support handlers by intent. Chain or graph? Why?
