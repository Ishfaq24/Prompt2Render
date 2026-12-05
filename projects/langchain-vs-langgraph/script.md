---
title: "LangChain vs LangGraph: The Detailed Difference"
topic: agent framework versus stateful graph orchestration
aspect: 9:16
language: en
---

## Voiceover

LangChain and LangGraph are closely related, but they solve different layers of the agent problem. LangChain gives you the building blocks and high-level agent experience: models, prompts, tools, retrieval, messages, and a ready-made agent loop. It is a great starting point when an agent can reason, call a tool, observe the result, and continue.

LangGraph is for when control flow becomes part of the product. You define nodes, the shared state, and the edges between steps. That makes branches, loops, parallel work, retries, and multi-agent handoffs explicit instead of hidden inside one loop.

The crucial detail: they are not rivals. LangChain agents use LangGraph primitives underneath. Start with LangChain for a standard RAG or tool-calling agent. Reach directly for LangGraph when you need durable execution, checkpoints, human approval, careful recovery, or a workflow whose next action depends on state.

Think of LangChain as the convenient agent toolkit, and LangGraph as the workflow engine and runtime. In many production systems, you use both: LangChain inside the nodes, LangGraph around the nodes.
