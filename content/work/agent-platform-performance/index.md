---
title: "Making an AI agent platform fast, correct and billable"
description: "How we moved a multi-tenant agent builder onto its own LangGraph runtime, removed every blocking database call from its request path, and found a billing bug that undercharged multi-agent turns by 41×."
date: 2026-12-05
weight: 20
hideMeta: true
ShowToc: false
ShowBreadCrumbs: false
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
  alt: "Making an AI agent platform fast, correct and billable"
  relative: true
  hidden: true
---

When a business builds an AI agent on a no-code platform, it is trusting that platform with three things. The agent has to answer quickly, because a reply that takes seconds to start feels broken. Every turn has to be billed correctly, or either the customer or the platform quietly loses money. And one tenant's conversations must never be visible to another, because if that fails nothing else matters.

I was the lead architect and lead backend engineer of such a platform: a multi-tenant builder where businesses create chat and voice agents for their own customers. Agents call tools through the Model Context Protocol (MCP, a standard way to plug tools into a language model), search knowledge bases, hand work to other agents and spend prepaid credits. In the summer of 2026 the platform had grown faster than its foundations. This is the story of the four months we spent making it fast, correct and billable, and of the bug I introduced along the way.

{{< stats >}}
{{< stat num="318 → 0" label="blocking database calls on the request path" >}}
{{< stat num="1,975 → 2 ms" label="event-loop lag, p50, in load tests" >}}
{{< stat num="41×" label="under-billing of multi-agent turns, found and fixed" >}}
{{< /stats >}}

{{< fig n="1" src="fig-1-request-flow.svg" wide="true"
    title="How one conversation turn flows through the platform"
    lead="A simplified view of the backend this story is about."
    alt="Client apps call the API and middleware, which uses Redis for rate limits and caches. Managers read and write Cosmos DB. The LangGraph agent runtime streams the reply and calls LLM providers, tools, and knowledge or sub-agents."
    note="Every turn crosses each layer: authentication and tenant checks, the managers that load and save conversation state, and the agent runtime that talks to models and tools." >}}

## A platform that outgrew its foundations

The backend was a Python FastAPI service with about 110 routes. It had been built quickly. For its first eight months it had no automated tests. Its agent logic sat inside manager classes of around 2,000 lines each, hard-wired to a managed agent service, Azure AI Foundry Agents. That service ran the conversation loop for us, which was convenient at first. But it limited how much we could control memory, tool calls, streaming and cost, and the business wanted to offer models from several providers and to own its retrieval.

By mid-2026 four cracks were visible. The runtime belonged to someone else. The API was written as async code but called a synchronous database client, so one slow query could stall every request in the process. Conversations were stored in a way that made each new message more expensive to save than the last. And billing and authorization had gaps that only showed up under concurrency or in multi-agent conversations.

Any one of these could have been patched on its own. Fixing all four on a live product, with customers building agents every day, needed a different starting point.

## First, make performance measurable

Before changing anything, I wanted two things I could trust: a list of what was wrong, and a way to prove that a change made things better rather than just different.

The list came from a tech-debt audit of the codebase, which ended at 164 findings ranked by risk. The proof came from a load-test harness I wrote for the service. It replays a pinned profile of 14,360 requests across 101 combinations of endpoint and concurrency, and stamps each run with a hash of its profile, so two runs are only compared when they measured the same thing. That sounds like a detail, but it is what turns "it feels faster" into a number you can defend.

The harness became our release gate. As it matured, a full run dropped from 98 minutes to 20. It paid for itself before the runtime migration shipped: it caught a schema mismatch that would have broken requests for existing tenants, before any customer saw it.

## Changing the engine while it was running

The riskiest piece of work was replacing the agent runtime itself. Existing tenants had agents running on the managed service, so a big-bang switch was out of the question.

I started by building proofs of concept in June and writing a plan around three seams: one for the agent runtime, one for the model provider, and one for the vector store. The first seam mattered most. I lifted every call to the managed service out of the manager classes into a single backend object, one method at a time. Behind the same interface I built a self-hosted runtime on LangGraph, an open-source framework for stateful agents. A per-tenant setting decided which runtime served each tenant.

To know that the new runtime behaved like the old one, I built a golden-master harness. It replays the same HTTP scenarios against a real tenant, snapshots the responses and the stored documents, masks fields that change on every run (IDs, timestamps), and diffs the rest. After each method moved behind the seam, the diffs had to come back clean.

{{< fig n="2" src="fig-2-engine-swap.svg" wide="true"
    title="Swapping the agent runtime behind a seam"
    lead="The managers kept their public API; only the engine underneath changed."
    alt="Managers call an agent-backend seam that chooses a runtime per tenant: the old managed runtime or the new self-hosted LangGraph runtime. A golden-master harness replays the same scenarios on both and diffs the results. Timeline: proof of concept 18 June 2026, LangGraph default 6 August, old runtime removed 7 September."
    note="The UI and the platform services that call this API never had to change. The per-tenant switch meant any problem could be rolled back for one tenant at a time." >}}

Owning the runtime meant owning what the managed service had done for us. LangGraph keeps conversation state in checkpoints, so I wrote a checkpointer that stores them in our existing document database, keeping only the latest checkpoint for each thread. Two requests on the same conversation must never run at once, so I added a per-thread lock with a takeover rule for locks abandoned by a crashed worker. I built the new runtime in vertical slices: plain chat first, then checkpoints, token accounting, streaming, MCP tools, retrieval, multi-agent conversations and attachments.

LangGraph became the default for new tenants on 6 August 2026, about five weeks after the plan. On 7 September we deleted the managed-runtime code: 1,825 lines across 39 files, with 94 routes verified on the new path.

Not everything carried over cleanly. One check that looked for failed tool calls read fields that only the old runtime filled in, so for a while some tool failures went unnoticed. We found out when an agent reported creating a record that did not exist. I fixed the detector and added a grounding check that flags any ID in a reply that never appeared in a tool's output.

## One blocking call, and every request waits

Python's async model runs many requests on a single thread, called the event loop. While one request waits for the network, the loop runs the others. That only works if nothing blocks the loop. Our handlers were declared `async`, but they called the database through its synchronous client. Every query froze the whole process until it returned.

The baseline load test made this plain: throughput stayed flat however many clients we added, and trivial endpoints had 2.5-second tail latencies. A static audit script found 318 blocking call sites on the request path.

I migrated them in three vertical slices, so that no request ever mixed a synchronous read and an asynchronous write of the same document. Along the way I moved I/O out of constructors, replaced a thread lock that was being held across an `await` with an async lock, and fixed a client that had been bound to the wrong event loop. Five defects only appeared at runtime, which is why every slice was smoke-tested against a live environment before the next one started.

{{< fig n="3" src="fig-3-event-loop.svg" wide="true"
    title="Blocking versus awaited calls on one event loop"
    lead="Why a single synchronous database call made every request slow."
    alt="Before: each request's synchronous database call blocks the single event loop, so requests run one after another; event-loop lag p50 was 1,975 ms in load tests. After: calls are awaited, the loop switches between requests while they wait, and lag p50 fell to 2 ms."
    note="Measured with the load-test harness on a shared development environment with live LLMs: event-loop lag p50 fell from 1,975 ms to 2 ms, and median read throughput at 32 clients rose from 4.6 to 34 requests per second." >}}

The speed-up also exposed a bug I had created. Once requests could interleave at every `await`, two turns could read a tenant's token counter, each add its own usage, and write it back, so one write silently overwrote the other. A test with 14 concurrent turns recorded 15,460 of 21,644 tokens. The fix was optimistic concurrency: every update carries the document's ETag (a version tag the database checks on write) and retries if someone else got there first. After the fix the same test recorded 21,644 of 21,644.

The lesson stuck with me. Removing accidental serialisation will surface every race it was hiding. Plan the concurrency control in the same change as the async migration, not after it.

## A conversation is a log, not a document

The next problem was quieter. Each conversation was stored as a single document that embedded every turn, and every new message rewrote the whole document. In Cosmos DB, cost is measured in request units (RU), and a write costs more the larger the document is. Writing one turn cost about 49 RU when a thread had 10 runs and about 924 RU at 300 runs. Each run added roughly 2.9 KB, so a long conversation would eventually hit the database's 2 MB limit for a single item and could not be saved at all.

No customer had hit that wall yet: the longest thread in our QA environment held 43 runs, about 6% of the way there. But the curve pointed only one way, and an agent that stops saving its own conversation is much harder to fix than one that hasn't started.

{{< fig n="4" src="fig-4-append-log.svg" wide="true"
    title="From one growing document to an append log"
    lead="Each turn now writes one small record instead of rewriting the conversation."
    alt="Before: a single thread document holds every run and is rewritten each turn; write cost grew from 49 to 924 request units and long threads headed for the 2 MB item limit. After: a small thread header plus one record per turn, partitioned by thread; each turn costs a flat 21 request units."
    note="Run records are partitioned by thread rather than by agent, because a busy agent could otherwise outgrow the 20 GB limit of a single partition." >}}

I redesigned storage as an append log: a small header document for each thread, plus one record per turn. The run record is written first because it is also the billing record, and the header is updated second. A turn now costs a flat 21 RU whatever the conversation's length, and reading a page of history fell from 146 RU to about 3.3. One of my early RU measurements turned out to be wrong, and I documented the correction rather than quietly replacing the number. I wrote idempotent backfills that migrated about 4,400 existing runs across three environments, and reconciled the counts after each one.

## Billing the whole tree

Multi-agent conversations are where the platform earns its keep: a supervisor agent hands parts of a request to specialist agents, which often run on different models. They were also where our billing was wrong. Every node in the tree was priced at the supervisor's model rate. One test turn billed 221 credits when the correct figure was 9,064, an undercharge of 41×. Looking further, I found 200 stored runs that had all recorded zero credits.

I changed the pricing so that each model is billed at its own catalogue rate, with model IDs reported by providers resolved to the catalogue. Each sub-agent's cost is attributed to it and rolled up to the parent turn.

{{< fig n="5" src="fig-5-billing.svg" wide="true"
    title="Billing a multi-agent turn correctly"
    lead="Price every node of the agent tree, and reserve credits before spending them."
    alt="Left: a supervisor agent calls specialist agents that run on different models; each node is priced at its own model's rate and rolled up to the parent turn. Right: credits are reserved before the turn runs and settled or released afterwards, with ETag-guarded updates."
    note="The reservation path shipped behind a feature flag, with a concurrency test that fires bursts of turns at a single balance." >}}

The second billing problem was a race. Credits were checked and then spent in two separate steps, so several turns arriving together could each see the full balance and all proceed. I replaced check-then-spend with reserve, run, then settle or release, each step an ETag-guarded update against the balance minus what was already reserved, with reservations that expire after five minutes. In the concurrency test, bursts of 2, 4 and 14 simultaneous turns competing for the same credits each admit exactly one.

## Taking out the fixed costs

With correctness in place, I went after the latency every turn paid before the model even started answering.

Building the tool schemas for an agent with 23 MCP tools took 1.77 seconds per turn. A three-tier cache brought that to 3 milliseconds. Streamed replies were sent as hundreds of tiny server-sent events, so I coalesced them: a 400-word reply went from about 500 frames to about 100. A JSON parser that re-scanned the stream from the start on every chunk took 17.5 seconds on a 27.6 KB stream; a linear-time version took 12 milliseconds. Caching the signing keys and user details took the authentication middleware from about 277 milliseconds per request to 17.

Together, these changes roughly halved time to first token in load tests. For a plain agent the p50 went from 1.73 seconds to 0.88, and supervisor turns from 6.46 seconds to 3.04. Along the way I moved tenant authorization into a single middleware, so a new route cannot forget to check it. That change closed three cross-tenant authorization bypasses.

## Looking back

Fast, correct and billable turned out to be one problem, not three. The async migration made the platform fast, and that same change exposed the race that made billing wrong. The storage redesign made writes cheap, and it also gave billing a clean record to settle against. None of it would have been safe without the two tools built first: a load test whose numbers we could trust, and golden masters that proved the new runtime behaved like the old one.

There are things I would do differently. Background jobs ran as in-process async tasks, which are lost if a pod dies mid-task. A durable queue should have come earlier. So should a proper test suite: we leaned on golden masters and around sixty verification scripts for longer than we should have. And I would write the concurrency test before an async migration, not after it surprises you.

{{< endnote >}}
**My role.** Lead architect and lead backend engineer: about three-quarters of the commits and most of the current code, and release manager. The web frontend, the platform gateway and the implementation of the connector catalogue were built by other teams, the connector catalogue from my designs. External HTTP tools and parts of the analytics were built by teammates.

**About the numbers.** Latency, lag and throughput figures come from load tests on a shared development environment with live LLMs. They show the direction and size of each change, not production service levels. RU costs, the billing example and migration counts were measured directly.
{{< /endnote >}}
