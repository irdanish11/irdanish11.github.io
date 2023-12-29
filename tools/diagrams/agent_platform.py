"""Figures for content/work/agent-platform/.

Run from the site root:  python3 -I tools/diagrams/agent_platform.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import SVG  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "content" / "work" / "agent-platform"


def fig1_feature_map():
    s = SVG(960, 612, "What a business can build on the platform",
            "A tenant's agent sits at the centre. Around it: tools through MCP connectors, knowledge bases, "
            "specialist agents, chat and voice channels, a catalogue of models from four providers, and versions "
            "that move from draft to published. Underneath, every tenant gets isolated data and authorization, "
            "credits reserved before they are spent, human hand-off and grounding checks.")
    top = [(30, "Tools through MCP", "~20 SaaS apps via connectors\nfresh credentials every call"),
           (345, "Knowledge bases", "Cosmos DB vector search\nQdrant for graph RAG"),
           (660, "Specialist agents", "a supervisor hands them work\nand pays for what they use")]
    bottom = [(30, "Chat and voice", "web chat · phone and web calls\nCRM-triggered outbound calls"),
              (345, "Models", "4 LLM providers, one catalogue\npriced per model · prompt caching"),
              (660, "Versions", "draft → validated → published\nrestore any version as a draft")]
    for x, title, sub in top:
        s.box(x, 20, 270, 104, title, sub)
    for x, title, sub in bottom:
        s.box(x, 384, 270, 104, title, sub)
    s.box(330, 212, 300, 84, "A tenant's agent", "instructions · model · memory", kind="accent")
    for (x0, y0), (x1, y1) in [((400, 212), (170, 127)), ((480, 212), (480, 127)), ((560, 212), (790, 127)),
                               ((400, 296), (170, 381)), ((480, 296), (480, 381)), ((560, 296), (790, 381))]:
        s.arrow([(x0, y0), (x1, y1)], kind="accent")
    s.box(30, 516, 900, 76, "Underneath, for every tenant",
          "isolated data and authorization · credits reserved before spend · human hand-off · grounding checks",
          kind="store")
    return s


def fig2_engine_swap():
    s = SVG(960, 496, "Swapping the agent runtime behind a seam",
            "Managers keep their public API. An agent-backend seam chooses a runtime per tenant: the old "
            "managed runtime or the new self-hosted LangGraph runtime. A golden-master harness replays the same "
            "scenarios on both and diffs the results.")
    cx, w = 480, 460
    s.box(cx - w / 2, 20, w, 76, "Agent & chat managers", "public API unchanged for the UI and platform")
    s.arrow([(cx, 96), (cx, 136)])
    s.box(cx - w / 2, 138, w, 76, "Agent-backend seam", "runtime chosen per tenant", kind="accent")
    s.line([(cx, 214), (cx, 240)])
    s.arrow([(cx, 240), (275, 240), (275, 270)], kind="muted", dashed=True)
    s.arrow([(cx, 240), (685, 240), (685, 270)], kind="accent")
    s.box(105, 272, 340, 84, "Managed agent runtime", "Azure AI Foundry Agents · the old path", kind="muted")
    s.box(515, 272, 340, 84, "Self-hosted LangGraph", "own memory, tools, streaming, cost", kind="accent")
    s.arrow([(275, 356), (275, 394)], kind="muted", dashed=True)
    s.arrow([(685, 356), (685, 394)], kind="muted", dashed=True)
    s.box(105, 396, 750, 80, "Golden-master harness",
          "replays the same scenarios on both runtimes · diffs responses and stored documents")
    return s


def fig3_connector_credentials():
    s = SVG(960, 352, "Fresh credentials on every tool call",
            "A tenant connects an app with OAuth in the platform. The connector catalogue keeps the tokens "
            "encrypted and refreshes them ten minutes before they expire. On each turn the agent runtime pulls "
            "fresh headers, through a single-flight cache that holds them for at most 300 seconds, and calls the "
            "provider's MCP server with them. The runtime never stores a long-lived secret.")
    s.box(30, 30, 270, 104, "Tenant connects an app", "OAuth 2 with PKCE\nin the platform UI")
    s.arrow([(300, 82), (342, 82)])
    s.box(345, 30, 270, 104, "Connector catalogue", "system of record · encrypted tokens\nrefreshed 10 min before expiry",
          kind="store")
    s.arrow([(615, 82), (657, 82)], kind="accent")
    s.box(660, 30, 270, 104, "Agent runtime", "fresh headers on every turn\nsingle-flight cache ≤ 300 s",
          kind="accent")
    s.arrow([(795, 134), (795, 196)], kind="accent")
    s.box(660, 198, 270, 84, "Provider's MCP server", "the agent's tool calls")
    s.text(30, 222, "No long-lived secret is stored in the agent runtime.", size=15, color="#4b5563")
    s.text(30, 248, "Secrets are redacted from every API response.", size=15, color="#4b5563")
    s.text(30, 274, "Token refresh happens in one place, not in every agent.", size=15, color="#4b5563")
    s.text(30, 326, "The same contract serves chat, voice calls and background automations.",
           size=15, color="#1d4ed8", weight=600)
    return s


def fig4_billing():
    s = SVG(960, 500, "Billing a multi-agent turn correctly",
            "Left: a supervisor agent calls specialist agents that run on different models; each node is priced at "
            "its own model's rate and rolled up to the parent turn. Right: credits are reserved "
            "before the turn runs and settled or released afterwards, with ETag-guarded updates.")
    s.heading(40, 36, "Price every node at its own rate")
    s.box(150, 58, 220, 56, "User turn", size=17)
    s.arrow([(260, 114), (260, 150)])
    s.box(130, 152, 260, 72, "Supervisor agent", "model A", kind="accent")
    s.line([(260, 224), (260, 252)])
    s.line([(105, 252), (435, 252)])
    for x in (105, 270, 435):
        s.arrow([(x, 252), (x, 284)])
    s.box(30, 286, 150, 72, "Specialist", "model B", size=17)
    s.box(195, 286, 150, 72, "Specialist", "model C", size=17)
    s.box(360, 286, 150, 72, "Knowledge", "model A", size=17)
    s.text(40, 398, "Cost rolls up from every node to the parent turn.", size=15, color="#4b5563")
    s.text(40, 424, "A turn that uses three models is billed for", size=15, color="#4b5563")
    s.text(40, 450, "exactly what each model used.", size=15, color="#1d4ed8", weight=600)

    s.line([(548, 24), (548, 470)], kind="muted", width=1)

    s.heading(580, 36, "Reserve before you spend")
    s.box(600, 58, 320, 72, "Reserve", "hold credits against the balance", kind="accent")
    s.arrow([(760, 130), (760, 166)], kind="accent")
    s.box(600, 168, 320, 56, "Run the turn", size=17)
    s.arrow([(760, 224), (760, 260)], kind="accent")
    s.box(600, 262, 320, 72, "Settle or release", "charge actual use, free the rest", kind="accent")
    s.text(580, 398, "Each step is an ETag-guarded update, so bursts", size=15, color="#4b5563")
    s.text(580, 424, "of 2, 4 and 14 concurrent turns on one balance", size=15, color="#4b5563")
    s.text(580, 450, "each admit exactly one.", size=15, color="#1d4ed8", weight=600)
    return s


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("fig-1-feature-map.svg", fig1_feature_map),
                     ("fig-2-engine-swap.svg", fig2_engine_swap),
                     ("fig-3-connector-credentials.svg", fig3_connector_credentials),
                     ("fig-4-billing.svg", fig4_billing)]:
        fn().save(OUT / name)
        print("wrote", OUT / name)
