---
title: "Making a multi-tenant agent-builder backend fast, correct and billable"
description: "A load-test-driven programme on a multi-tenant LLM agent builder: runtime migration to LangGraph, async I/O, an append-log data model, and billing and tenancy fixes."
date: 2026-12-05
weight: 20
hideMeta: true
ShowToc: true
results:
  - "Event-loop lag 1,975 ms → 2 ms (load tests)"
  - "41× multi-agent under-billing found and fixed"
stack:
  - "Python"
  - "FastAPI"
  - "LangGraph"
  - "MCP"
  - "Cosmos DB"
  - "Redis"
cover:
  image: "og.png"
  alt: "Making a multi-tenant agent-builder backend fast, correct and billable"
  relative: true
  hidden: true
---
**Role:** lead architect and lead backend engineer · **When:** Nov 2025 – Oct 2026 (programme: Jun – Oct 2026) · **Tracks:** AI Engineering, Backend, LLMOps

## Problem

A no-code SaaS lets businesses build chat and voice AI agents for their own customers. Each agent can call tools over MCP, search a knowledge base, delegate to other agents, and spend prepaid credits. Every tenant's data must stay isolated.

The backend (FastAPI, about 110 routes) had grown quickly. Its first eight months had no automated tests. By mid-2026 four problems were visible:

1. **A managed agent runtime** limited how we controlled memory, tools, streaming and cost.
2. **The API was async, but its database SDK was not.** A slow query blocked the event loop for every request.
3. **Conversation storage grew without bound.** Each turn made the next write more expensive, until long threads could not be written at all.
4. **Billing and authorization had gaps.** Multi-agent turns were priced wrongly, credits were checked and then spent in two steps (a race), and a few routes skipped tenant checks.

## Approach

**1. Measure first.** I wrote a tech-debt audit (164 findings) to rank the work. Then I built a reproducible async load-test harness: a pinned 14,360-request profile across 101 endpoint/concurrency levels, comparability hashes so two runs are only compared when their profiles match, and HTML reports. It became a release gate. Its suite time fell from 98 to 20 minutes, and it caught a production-blocking regression before release.

**2. Put a seam under the runtime, then swap it.** I added a backend-agnostic seam with neutral DTOs inside the large manager classes. A self-hosted LangGraph backend went behind it, selectable per tenant. A golden-master harness recorded responses on the old runtime and diffed them against the new one. Timeline: proof of concept 18 Jun 2026 → LangGraph default 6 Aug → managed-service code removed 7 Sep (−1,825 lines). To make memory safe across workers, I wrote a custom checkpointer on the document database and a per-thread distributed run lock.

**3. Make I/O actually async.** I moved every request-path call to the async SDK: 318 blocking call sites down to 0. The change removed accidental serialisation and exposed a lost-update race on token counters. I fixed it with ETag optimistic concurrency in the same programme.

**4. Model conversations as an append log.** I replaced the single growing thread document with per-turn records and paged reads. ~4.4k existing runs were migrated across three environments with no loss.

**5. Bill every node of the agent tree.** A supervisor agent calls specialist agents as tools, often on different models. Turns were priced at the parent's model only. I added per-model pricing and per-sub-agent attribution billed to the parent turn. Then I replaced check-then-act credit gating with an atomic reserve-before-spend reservation on ETags.

**6. Cut fixed latency.** I added a three-tier cache for MCP tool schemas, coalesced SSE deltas, wrote a linear-time streaming JSON parser and removed redundant database round trips. A rotation-aware JWKS cache plus a token-hash-keyed Redis cache took the fixed cost out of every authenticated request.

**7. One choke point for tenant authorization.** Tenant checks moved into a single middleware, so a new route cannot forget them. MCP secrets are redacted at the response boundary.

## Architecture (generic)

```mermaid
flowchart LR
    C["Web app / platform gateway"] --> MW["Middleware<br/>auth → rate limit → tenant authorization"]
    MW --> R["FastAPI routers (~110 routes)"]
    R --> M["Managers"]
    M --> S{{"Agent-backend seam<br/>(per-tenant switch)"}}
    S --> LG["LangGraph runtime<br/>compaction · prompt caching · credit meter"]
    S -.->|"retired Sep 2026"| MS["Managed agent service"]
    LG --> P["LLM providers (4)"]
    LG --> T["Tools: MCP servers · HTTP tools ·<br/>KB retriever · sub-agents as tools"]
    LG --> CR["Credits: reserve → settle"]
    M --> DB[("Document DB<br/>threads · per-turn records · runs ·<br/>checkpoints · vector indexes")]
    MW --> RC[("Redis<br/>rate limits · user-details cache")]
    CR --> DB
```

## My role

- Lead architect and lead backend engineer from day one: about 75% of commits and ~80% of current lines. Release manager. Author of the audit, the load-test harness and every change described above.
- Not mine: the web frontend (a separate team); the platform gateway and connector catalogue implementation (a platform team, from my designs); external HTTP tools and analytics extensions (teammates).

## Results

| Change | Before → after | How measured |
|---|---|---|
| Async SDK migration | Blocking call sites 318 → 0 | Code |
| | Event-loop lag p50 1,975 ms → 2 ms (p95 2,038 → 13 ms) | Load tests |
| | Median read throughput at 32 clients 4.6 → 34 req/s (~7×) | Load tests |
| Lost-update race fix | Tokens recorded 15,460 / 21,644 → 21,644 / 21,644 | Reproduction test |
| Conversation storage | Per-turn write cost grew from ~49 to ~924 RU (unwritable after a few hundred turns) → flat 21.11 RU | Measured RU charges |
| | Thread page read 145.9 → 3.3 RU (~44× cheaper) | Measured RU charges |
| | ~4.4k runs migrated losslessly across 3 environments | Migration counts |
| Multi-agent billing | A test turn priced at 221 credits vs 9,064 correct (41× under-bill) → correct | Reproduction |
| Credit reservation | Concurrent bursts of 2, 4 and 14 requests each admit exactly 1 | Concurrency test |
| MCP tool-schema cache | 1.77 s → 3 ms per turn (23 tools) | Timing |
| Streaming | ~80% fewer SSE frames per reply; parser 17.5 s → 12 ms on a 27.6 KB stream | Timing |
| Time to first token (plain agent, 1 client) | p50 1.73 s → 0.88 s | Load tests (indicative) |
| Auth middleware | ~277 ms → 17 ms per request | Load tests |
| Keepalive timeout fix | 502s 1 / 14,360 → 0 / 14,104 | Load tests |
| Tenant isolation | 3 cross-tenant authorization bypasses closed | Code review + tests |
| Runtime migration | POC → default in under two months; managed runtime removed (−1,825 lines) | Git |

Load-test numbers come from a shared development environment with live LLMs. They show direction and size, not production SLAs.

## Stack

Python 3.12 · FastAPI · LangGraph / LangChain · MCP (langchain-mcp-adapters, FastMCP) · OpenAI, Anthropic, xAI, Gemini · Azure Cosmos DB (incl. vector search) · Redis · Azure Blob · Entra ID / B2C · Application Insights · AKS + Helm · Azure DevOps

## Lessons

- **"Faster" needs a pinned profile.** Without one, a before/after number is an opinion. Comparability hashes stopped us comparing runs that differed in more than the code.
- **Removing accidental serialisation surfaces races.** Plan the concurrency control in the same change as the async migration, not after.
- **In agent systems, cost is a tree.** Price each node at its own model's rate, attribute it to the parent turn, and reserve before spending.
- **Chat history is an append log.** Design writes to be constant-cost and reads to be paged.
- **Characterisation tests make untested code safe to re-platform.** Keep the old path one flag away until the numbers agree.
- **What I'd do differently:** background work ran as in-process async tasks, which are lost if a pod dies mid-task. A durable queue and a proper pytest suite should have come earlier than the verification scripts we relied on.
