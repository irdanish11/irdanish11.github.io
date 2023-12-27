"""Figures for content/work/agent-platform-performance/.

Run from the site root:  python3 -I tools/diagrams/agent_platform.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import SVG  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "content" / "work" / "agent-platform-performance"


def fig1_request_flow():
    s = SVG(960, 620, "How one conversation turn flows through the platform",
            "Client apps call the API and middleware, which uses Redis for rate limits and caches. "
            "Managers read and write the document database. The LangGraph agent runtime streams the reply "
            "and calls LLM providers, tools and knowledge or sub-agents.")
    cx, w = 480, 380
    s.box(cx - w / 2, 20, w, 66, "Client apps", "web app · platform gateway")
    s.arrow([(cx, 86), (cx, 128)])
    s.box(cx - w / 2, 130, w, 80, "API & middleware", "auth · rate limit · tenant authorization")
    s.box(30, 136, 230, 68, "Redis", "rate limits · auth caches", kind="store")
    s.arrow([(cx - w / 2, 170), (262, 170)])
    s.arrow([(cx, 210), (cx, 252)])
    s.box(cx - w / 2, 254, w, 80, "Agent & chat managers", "~110 FastAPI routes")
    s.box(700, 244, 230, 100, "Cosmos DB", "threads · runs\ncheckpoints · credits", kind="store")
    s.arrow([(cx + w / 2, 294), (698, 294)])
    s.arrow([(cx, 334), (cx, 376)], kind="accent")
    s.box(cx - w / 2, 378, w, 80, "Agent runtime (LangGraph)", "memory · streaming · credit meter", kind="accent")
    s.arrow([(cx + w / 2, 418), (815, 418), (815, 346)], kind="accent", label="checkpoints",
            label_at=(700, 408))
    s.line([(cx, 458), (cx, 490)], kind="accent")
    s.line([(165, 490), (795, 490)], kind="accent")
    for x in (165, 480, 795):
        s.arrow([(x, 490), (x, 518)], kind="accent")
    s.box(30, 520, 270, 80, "LLM providers", "4 providers, one interface")
    s.box(345, 520, 270, 80, "Tools", "MCP servers · HTTP tools")
    s.box(660, 520, 270, 80, "Knowledge & sub-agents", "vector search · agents as tools")
    return s


def fig2_engine_swap():
    s = SVG(960, 610, "Swapping the agent runtime behind a seam",
            "Managers keep their public API. An agent-backend seam chooses a runtime per tenant: the old "
            "managed runtime or the new self-hosted LangGraph runtime. A golden-master harness replays the same "
            "scenarios on both and diffs the results. Timeline: proof of concept 18 June 2026, LangGraph "
            "default 6 August, old runtime removed 7 September.")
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
    # timeline
    s.line([(130, 540), (830, 540)], kind="muted", width=2)
    marks = [(170, "18 Jun 2026", ["proof of concept"]),
             (480, "6 Aug", ["LangGraph becomes the", "default for new tenants"]),
             (790, "7 Sep", ["old runtime removed", "(−1,825 lines)"])]
    for x, date, lines in marks:
        s.dot(x, 540)
        s.text(x, 522, date, size=16, color="#111827", weight=700, anchor="middle")
        for i, ln in enumerate(lines):
            s.text(x, 568 + i * 20, ln, size=15, color="#4b5563", anchor="middle")
    return s


def fig3_event_loop():
    s = SVG(960, 500, "Blocking versus awaited database calls on one event loop",
            "Before: each request's synchronous database call blocks the single event loop, so requests run one "
            "after another; event-loop lag p50 was 1,975 ms in load tests. After: calls are awaited, the loop "
            "switches between requests while they wait, and lag p50 fell to 2 ms.")
    s.heading(40, 36, "Before · synchronous database calls inside async handlers")
    s.text(40, 98, "Event loop", size=16, color="#111827", weight=600)
    for i, label in enumerate(["A · blocked on the database", "B · blocked on the database",
                               "C · blocked on the database"]):
        s.box(180 + i * 250, 68, 240, 46, label, kind="bad", size=15)
    s.text(180, 148, "B and C cannot start until A's call returns. Every request waits for every other.",
           size=15, color="#4b5563")
    s.text(180, 178, "Event-loop lag, p50 (load tests): 1,975 ms", size=17, color="#b91c1c", weight=700)

    s.heading(40, 256, "After · awaited calls; the loop stays free")
    for i, req in enumerate("ABC"):
        y = 286 + i * 50
        s.text(40, y + 26, f"Request {req}", size=16, color="#111827", weight=600)
        x0 = 180 + i * 36
        s.rect(x0, y + 6, 34, 30, kind="good", rx=6)
        s.rect(x0 + 40, y + 6, 330, 30, kind="ghost", rx=6)
        s.text(x0 + 205, y + 27, "awaiting the database", size=14, color="#3b82f6", anchor="middle")
        s.rect(x0 + 376, y + 6, 34, 30, kind="good", rx=6)
    s.text(180, 452, "While one request waits, the loop runs the others.", size=15, color="#4b5563")
    s.text(180, 482, "Event-loop lag, p50 (load tests): 2 ms  ·  reads at 32 clients: ~7× throughput",
           size=17, color="#1d4ed8", weight=700)
    return s


def fig4_append_log():
    s = SVG(960, 500, "From one growing document to an append log",
            "Before: a single thread document holds every run and is rewritten each turn; write cost grew from "
            "49 to 924 request units and long threads approached the 2 MB item limit. After: a small thread header "
            "plus one record per turn, partitioned by thread; each turn costs a flat 21 request units.")
    s.heading(40, 36, "Before · one document per conversation")
    s.rect(40, 58, 400, 300)
    s.text(240, 92, "Thread document", size=19, color="#111827", weight=600, anchor="middle")
    for i, label in enumerate(["run 1", "run 2", "run 3", "⋮", "run N"]):
        y = 112 + i * 46
        if label == "⋮":
            s.text(240, y + 28, label, size=22, color="#9ca3af", anchor="middle")
            continue
        s.rect(64, y, 352, 36, kind="bad", rx=8)
        s.text(240, y + 24, label, size=15, color="#b91c1c", anchor="middle")
    s.text(40, 398, "Rewritten in full on every turn.", size=15, color="#4b5563")
    s.text(40, 424, "Write cost grew from 49 to 924 RU,", size=15, color="#4b5563")
    s.text(40, 450, "and long threads headed for the 2 MB item limit.", size=15, color="#4b5563")

    s.arrow([(458, 208), (508, 208)], kind="accent")

    s.heading(530, 36, "After · an append log")
    s.box(530, 58, 390, 66, "Thread header", "small metadata document")
    for i, label in enumerate(["run record · turn 1", "run record · turn 2", "⋮", "run record · turn N"]):
        y = 148 + i * 52
        if label == "⋮":
            s.text(725, y + 26, label, size=22, color="#9ca3af", anchor="middle")
            continue
        s.box(530, y, 390, 40, label, kind="store", size=15)
    s.text(530, 398, "Each turn appends one small record (partitioned by thread).", size=15, color="#4b5563")
    s.text(530, 424, "Write cost: a flat 21 RU at any length.", size=15, color="#1d4ed8", weight=600)
    s.text(530, 450, "Reading a page of history: 146 → 3.3 RU.", size=15, color="#1d4ed8", weight=600)
    return s


def fig5_billing():
    s = SVG(960, 500, "Billing a multi-agent turn correctly",
            "Left: a supervisor agent calls specialist agents that run on different models; each node is priced at "
            "its own model's rate and rolled up to the parent turn. Before the fix, every node was billed at the "
            "supervisor's rate, so a test turn billed 221 credits instead of 9,064. Right: credits are reserved "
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
    s.text(40, 398, "Cost now rolls up from every node to the parent turn.", size=15, color="#4b5563")
    s.text(40, 424, "Before, all nodes were billed at the supervisor's rate:", size=15, color="#4b5563")
    s.text(40, 450, "a test turn billed 221 credits instead of 9,064 (41×).", size=15, color="#b91c1c", weight=600)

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
    for name, fn in [("fig-1-request-flow.svg", fig1_request_flow),
                     ("fig-2-engine-swap.svg", fig2_engine_swap),
                     ("fig-3-event-loop.svg", fig3_event_loop),
                     ("fig-4-append-log.svg", fig4_append_log),
                     ("fig-5-billing.svg", fig5_billing)]:
        fn().save(OUT / name)
        print("wrote", OUT / name)
