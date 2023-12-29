---
title: "Building a multi-tenant AI agent platform"
description: "The features I designed and built for a platform where businesses create their own chat and voice agents: an agent runtime we owned, MCP tool connectors, knowledge bases, teams of agents, voice calling, and billing that charges every model and every agent correctly."
date: 2026-12-05
weight: 20
hideMeta: true
ShowToc: false
ShowBreadCrumbs: false
aliases:
  - /work/agent-platform-performance/
results:
  - "MCP tools, knowledge bases, agent teams and voice"
  - "4 LLM providers, billed per model and per agent"
stack:
  - "Python"
  - "FastAPI"
  - "LangGraph"
  - "MCP"
  - "OAuth 2.0"
  - "Cosmos DB"
  - "Qdrant"
  - "Redis"
cover:
  image: "og.png"
  alt: "Building a multi-tenant AI agent platform"
  relative: true
  hidden: true
---

A business that builds an AI agent wants more than a chatbot. It wants the agent to act in the apps it already uses, like its CRM and its helpdesk. It wants answers grounded in its own documents, and hard questions handed to agents that specialise in them. It wants customers to reach the agent by phone as well as chat, and it wants to change the agent without breaking the live one. Underneath all of that, every conversation has to be billed fairly, and no tenant may ever see another's data.

I was the lead architect and lead backend engineer of a platform built to do exactly that: a multi-tenant, no-code builder where businesses create chat and voice agents for their own customers. I led a backend of about 110 API routes and was its release manager. This is the story of the features we built, the problem each one solved, and how they fit together.

{{< stats >}}
{{< stat num="~20" label="SaaS apps in the MCP connector catalogue I designed" >}}
{{< stat num="4" label="LLM providers behind one model catalogue" >}}
{{< stat num="~110" label="API routes in the backend I led" >}}
{{< /stats >}}

{{< fig n="1" src="fig-1-feature-map.svg" wide="true"
    title="What a business can build on the platform"
    lead="Each feature in this story is one of the boxes around the agent."
    alt="A tenant's agent sits at the centre. Around it: tools through MCP connectors, knowledge bases, specialist agents, chat and voice channels, a catalogue of models from four providers, and versions from draft to published. Underneath: isolated data and authorization, credits reserved before spend, human hand-off and grounding checks."
    note="Other teams built the web app, the platform gateway, and the connector catalogue and versioning from my designs." >}}

## An agent runtime we owned

The first version of the platform ran its agents on a managed service, Azure AI Foundry Agents. That was quick to start with, but the service owned the conversation loop. We couldn't control how memory was kept, how tools were called or how replies streamed, and the business wanted models from several providers and its own retrieval. Most of the features below needed a runtime we controlled.

So I moved the agents onto a self-hosted runtime built on LangGraph, an open-source framework for stateful agents, without stopping the live product. I lifted every call to the managed service out of the large manager classes into a single backend seam, and put the new runtime behind the same interface. A per-tenant switch decided which runtime served each tenant, so we could move tenants one at a time and roll any of them back. A golden-master harness replayed the same scenarios on both runtimes and diffed the results, so we knew the new one behaved like the old.

{{< fig n="2" src="fig-2-engine-swap.svg" wide="true"
    title="Swapping the agent runtime behind a seam"
    lead="The managers kept their public API; only the engine underneath changed."
    alt="Managers call an agent-backend seam that chooses a runtime per tenant: the old managed runtime or the new self-hosted LangGraph runtime. A golden-master harness replays the same scenarios on both and diffs the results."
    note="The UI and the platform services that call this API never had to change." >}}

Owning the runtime meant building what the managed service had done for us, and then more:

- **Memory.** I wrote a checkpointer that keeps each conversation's state in our own database, so an agent remembers the conversation on any server that picks it up.
- **One turn at a time.** A per-thread lock stops two requests from running the same conversation at once. If a worker crashes while holding the lock, the next request can safely take it over.
- **Long conversations.** Once a conversation passes 500,000 tokens, it is compacted, so the agent keeps the thread of the conversation without overflowing the model's context. Each tenant can set its own limit.
- **Pausing for a person.** An agent can stop mid-conversation and hand over to a human, then carry on from the same point.

LangGraph became the default for new tenants, and once every tenant had moved over, we deleted the old runtime.

## Tools: letting agents act in a business's own apps

An agent that can only talk is of limited use. Businesses wanted their agents to look up a customer in the CRM, open a ticket or book an appointment. Each of the roughly 20 SaaS apps on their list had its own flavour of OAuth. And the same connection had to work in a chat, during a phone call and in a background automation, without the agent runtime holding long-lived secrets.

I designed the connector catalogue to solve this, and the platform team built it in .NET. A tenant connects an app once, with OAuth 2 and PKCE, and where a provider supports it, the catalogue registers itself as a client automatically. The tokens are stored encrypted and refreshed ten minutes before they expire. The key decision was the contract between the catalogue and the agents: the runtime never keeps credentials. On every turn it pulls fresh headers for each tool and calls the provider's MCP server with them.

{{< fig n="3" src="fig-3-connector-credentials.svg" wide="true"
    title="Fresh credentials on every tool call"
    lead="The catalogue owns the tokens; the agent runtime only borrows them for one turn."
    alt="A tenant connects an app with OAuth in the platform. The connector catalogue keeps the tokens encrypted and refreshes them ten minutes before expiry. On each turn the agent runtime pulls fresh headers through a single-flight cache that holds them for at most 300 seconds, and calls the provider's MCP server with them."
    note="Because the runtime pulls credentials rather than storing them, a token refresh happens in one place instead of in every agent." >}}

I built the runtime's side of that contract. It registers each tenant's MCP servers and fetches their headers through a cache that holds them for at most 300 seconds. The cache is single-flight, so a burst of turns triggers one fetch rather than one each. It also strips secrets out of every API response, so a token can never leak back to the browser. A second cache, for the tools' schemas, took building an agent's tool list from 1.77 seconds per turn to 3 milliseconds for an agent with 23 tools.

## Knowledge bases: answers from the business's own documents

Businesses wanted their agents to answer from their own policies, price lists and FAQs, not from the model's general knowledge. I built the knowledge bases on the vector search built into Cosmos DB, the database the platform already used. Some questions can't be answered from a single passage, because the answer depends on how people, products and policies in the documents relate to each other. For those, we added Qdrant as a second vector store, for graph RAG: retrieval that follows the links between facts rather than matching one passage at a time.

Three problems shaped the design. When a business updates its documents, the agent shouldn't go blind while the index rebuilds, so rebuilds are blue/green: the new index is built beside the old one and swapped in when it is ready. Embedding documents costs money, so the platform checks a tenant's storage quota before it embeds anything, not after. And storage is billed by use, with a cost model that came within 0.2% of the size the database itself reports.

## Teams of agents

One agent can't be an expert in everything. A business might want a billing specialist, a technical specialist and a general front desk. I designed multi-agent orchestration so that a tenant's default agent acts as a supervisor. Each specialist agent the tenant publishes becomes a tool the supervisor can call, and several can run in parallel. To help the supervisor choose, an LLM writes a short routing summary of what each specialist is for. In our tests, questions routed through a supervisor that needed a knowledge base used it in 4 of 4 cases, up from 0 of 4.

## Models and billing

Tenants can choose models from four providers: OpenAI, Anthropic, xAI and Gemini. I built one model catalogue that holds every model and its price.

Billing across four providers raised a fairness problem: a token from one model can cost many times a token from another. I designed cost-normalised metering. Every model's usage is converted into output-token equivalents using its price ratios, so credits track real cost whichever model a tenant picks. I also turned on prompt caching for OpenAI, Anthropic and Gemini, and billed it at its real cost. From the second turn of a conversation, about 8,000 tokens per turn are served from the cache.

Credits are reserved before a turn runs, then settled for what the turn actually used, or released. Before this, credits were checked and then spent in two steps, so several turns arriving together could each see the full balance and all go through.

{{< fig n="4" src="fig-4-billing.svg" wide="true"
    title="Billing a multi-agent turn correctly"
    lead="Price every agent in the tree at its own rate, and reserve credits before spending them."
    alt="Left: a supervisor agent calls specialist agents that run on different models; each is priced at its own model's rate and rolled up to the parent turn. Right: credits are reserved before the turn runs and settled or released afterwards, with ETag-guarded updates."
    note="In a concurrency test, bursts of 2, 4 and 14 simultaneous turns competing for the same credits each admitted exactly one." >}}

## Voice agents

Many customers would rather call than type. I architected the voice side of the platform on a hosted voice-AI provider; a teammate implemented much of that integration. Each tenant gets its own voice workspace and phone numbers through a SIP trunk. During a call, a voice agent can use the same MCP tools as a chat agent, with credentials fetched for each call. The provider's webhooks are signed and verified, and each one is processed exactly once. Calls are paid for in the same credits as chat, with a soft zone that starts at 90% of a tenant's balance.

I also built CRM-triggered calling end to end. When a new lead appears in the CRM, the platform calls it within the business's calling hours, then writes the call's outcome back to the CRM. The CRM's webhook subscription is renewed under a lease, so only one server renews it. Each lead is claimed exactly once, so no customer gets two calls.

To give the platform control of its phone traffic, I designed and built a SIP proxy between the phone trunk and the voice provider. It can be restarted without dropping calls: in a test, a call survived a restart with 7 seconds of proxy downtime. It also fixes a problem where calls dropped after exactly 32 seconds behind a cloud NAT. End-to-end tests with SIPp, a SIP traffic tool, found five bugs.

## Safe to change, safe to trust

Businesses change their agents all the time, and a bad edit shouldn't reach customers. I designed agent versioning: each version is an immutable snapshot that moves from Draft to Validated to Published, can be published from a set date, and can be restored as a new draft. The platform team built it.

Agents also had to be trustworthy. Some tool calls reported success while their output contained an error, so I added detection for failures hidden inside "successful" runs and inside successful HTTP responses. After an agent told a user it had created a CRM record that didn't exist, I added a grounding check. It flags any ID in a reply that never appeared in a tool's output.

Tenant isolation got the same care. I moved tenant authorization into a single middleware that every route passes through, so a new route can't forget the check. That change closed three cross-tenant authorization bypasses.

## Keeping it fast as it grew

Features only matter if the platform stays quick while customers use them. Before changing performance, I built a load-test harness: it replays a pinned profile of 14,360 requests, and only compares runs that measured the same thing. It became our release gate, and it caught a schema mismatch that would have broken requests for existing tenants.

With that in place, three changes did most of the work:
- The backend was written as async code, but called its database through a blocking client. Moving 318 blocking calls to the async client took event-loop lag from 1,975 ms to 2 ms in load tests.
- Conversations had been stored as one document rewritten on every turn. I redesigned storage as an append log, so a turn costs the same whatever the conversation's length.
- With the tool-schema cache and leaner streaming, time to first token roughly halved.

## Looking back

The most useful decisions were contracts, not code. Owning the runtime is what made models from several providers, compaction, caching and fair billing possible. Pulling credentials instead of storing them let one connector work in chat, voice and automations. Pricing each agent at its own rate is what made teams of agents safe to bill.

There are things I would do differently. Background jobs ran as in-process async tasks, which are lost if a server dies mid-task; a durable queue should have come earlier. So should a proper test suite: we leaned on golden masters and verification scripts for longer than we should have.

{{< endnote >}}
**My role.** Lead architect and lead backend engineer, and release manager. I designed the connector catalogue and agent versioning; the platform team implemented them in .NET, and I built the agent runtime's side. I architected the voice platform; a teammate implemented much of the voice-provider integration. The web frontend, external HTTP tools and parts of the analytics were built by teammates.

**About the numbers.** Latency figures come from load tests on a shared development environment with live LLMs. They show the direction and size of each change, not production service levels. Billing, storage and test figures were measured directly.
{{< /endnote >}}
