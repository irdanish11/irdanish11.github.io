"""Figures for content/work/responsible-ai-mlops-sagemaker/.

Run from the site root:  python3 -I tools/diagrams/responsible_ai_mlops.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import SVG  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "content" / "work" / "responsible-ai-mlops-sagemaker"

GREY = "#4b5563"
INK = "#111827"
BLUE = "#1d4ed8"
RED = "#b91c1c"


def fig1_platform():
    s = SVG(960, 680, "The governed ML platform, end to end",
            "In the staging account, a training pipeline of 12 containers on ECS Fargate feeds a minimum-AUC "
            "registry gate and the model registry. Cross-account promotion carries an approved model into the "
            "production account, with a one-step rollback beside it. There a nightly scoring run creates an "
            "endpoint, uses it and deletes it, guided by a NEW/OLD switch that can revert to the legacy model "
            "without a deploy. The run returns scores with SHAP values to the application and feeds four "
            "monitors: data quality, model quality, SHAP drift and bias.")
    x, w = 250, 390
    cx = x + w / 2
    s.text(30, 58, "Staging account", size=16, color=INK, weight=700)
    s.box(x, 20, w, 72, "Training pipeline", "12 container stages on ECS Fargate")
    s.arrow([(cx, 92), (cx, 126)])
    s.box(x, 128, w, 72, "Registry gate", "minimum-AUC smoke check", kind="accent")
    s.arrow([(cx, 200), (cx, 234)])
    s.box(x, 236, w, 72, "Model registry", "versioned, approved models", kind="store")

    s.line([(30, 334), (930, 334)], kind="muted", dashed=True, width=1.5)
    s.text(30, 382, "Production account", size=16, color=INK, weight=700)

    s.arrow([(cx, 308), (cx, 354)], kind="accent")
    s.box(x, 356, w, 72, "Cross-account promotion", "replicate · verify · back up · register", kind="accent")
    s.box(690, 356, 240, 72, "Rollback", "one step back")
    s.arrow([(690, 392), (642, 392)], dashed=True)
    s.arrow([(cx, 428), (cx, 462)], kind="accent")
    s.box(x, 464, w, 72, "Nightly scoring run", "endpoint created, used, deleted", kind="accent")
    s.box(690, 464, 240, 72, "NEW / OLD switch", "legacy model, no deploy", kind="store")
    s.arrow([(690, 500), (642, 500)], dashed=True)

    s.line([(cx, 536), (cx, 560)], kind="accent")
    s.line([(230, 560), (670, 560)], kind="accent")
    for bx in (230, 670):
        s.arrow([(bx, 560), (bx, 586)], kind="accent")
    s.box(60, 588, 340, 72, "Scores with SHAP values", "returned to the application")
    s.box(440, 588, 460, 72, "Four monitors", "data quality · model quality · SHAP drift · bias")
    return s


def fig2_nightly_run():
    s = SVG(960, 636, "One night in the life of a per-run endpoint",
            "The nightly run creates the endpoint with data capture on every request, starts the four hourly "
            "monitors, scores in batches with an inference ID on every record, waits for the hour boundary so "
            "each monitor run starts and finishes, then deletes the schedules and the endpoint. Ground truth is "
            "uploaded every hour and joined by inference ID. If any step fails, a catch handler deletes the "
            "endpoint and schedules and sends an alert.")
    x, w, h = 200, 440, 66
    cx = x + w / 2
    steps = [
        ("1 · Create the endpoint", "data capture on every request", "default"),
        ("2 · Start the four monitors", "hourly schedules", "default"),
        ("3 · Score in batches", "an inference ID on every record", "accent"),
        ("4 · Wait for the hour boundary", "each monitor run starts and finishes", "accent"),
        ("5 · Delete schedules, then endpoint", "a live schedule blocks deletion", "default"),
    ]
    ys = [20 + i * (h + 34) for i in range(len(steps))]
    for (title, sub, kind), y in zip(steps, ys):
        s.box(x, y, w, h, title, sub, kind=kind)
    for y in ys[:-1]:
        s.arrow([(cx, y + h), (cx, y + h + 32)], kind="accent")

    s.box(690, ys[3] - 4, 240, 74, "Ground truth", "uploaded every hour", kind="store")
    s.arrow([(690, ys[3] + 33), (642, ys[3] + 33)])
    s.text(810, ys[3] - 22, "joined by inference ID", size=14, color=GREY, anchor="middle")

    # failure path
    fy = ys[-1] + h + 50
    s.line([(40, fy - 22), (920, fy - 22)], kind="muted", width=1)
    s.box(40, fy, 880, 76, "If any step fails",
          "a catch handler deletes the endpoint and its schedules, then alerts the data-science team",
          kind="bad")
    return s


def fig3_training_gate():
    s = SVG(960, 660, "Twelve containers and a gate that only stops broken models",
            "Step Functions starts each training stage as a container on ECS Fargate and waits on its task "
            "token: build dataset, preprocess, hyperparameter search, evaluate. The gate registers the model "
            "only if ROC-AUC is at least 0.30, a smoke check; quality thresholds belong to the data-science "
            "team. A model that fails the gate is not registered and the registry is unchanged. Import-safe wrappers make even a "
            "container that crashes on start report failure.")
    s.box(30, 20, 250, 334, "Step Functions", "starts each container\nand waits on its\ntask token")
    x, w, h = 330, 380, 58
    cx = x + w / 2
    stages = ["Build dataset", "Preprocess", "Hyperparameter search", "Evaluate"]
    ys = [20 + i * (h + 34) for i in range(len(stages))]
    for name, y in zip(stages, ys):
        s.box(x, y, w, h, name, size=18)
        s.arrow([(280, y + h / 2), (328, y + h / 2)])
    for y in ys[:-1]:
        s.arrow([(cx, y + h), (cx, y + h + 32)])
    s.text(x + w + 20, ys[0] + 26, "each stage is a", size=15, color=GREY)
    s.text(x + w + 20, ys[0] + 47, "container on Fargate", size=15, color=GREY)

    gy = ys[-1] + h + 36
    s.arrow([(cx, ys[-1] + h), (cx, gy - 2)], kind="accent")
    s.box(x, gy, w, 78, "Gate: ROC-AUC ≥ 0.30", "smoke check; DS team owns quality", kind="accent")
    s.box(760, gy + 4, 170, 70, "Not registered", "registry unchanged", kind="bad", size=18)
    s.arrow([(x + w, gy + 39), (758, gy + 39)], kind="bad", label="fail", label_at=(735, gy + 30),
            label_anchor="middle")
    ry = gy + 78 + 40
    s.arrow([(cx, gy + 78), (cx, ry - 2)], kind="accent", label="pass", label_at=(cx + 12, gy + 104))
    s.box(x, ry, w, 66, "Model registry", "new version registered", kind="store")
    s.text(30, ry + 108, "Import-safe wrappers: a container that crashes on start still reports failure,",
           size=15, color=GREY)
    s.text(30, ry + 132, "so the workflow never waits forever on a task token.", size=15, color=GREY)
    return s


def fig4_promotion():
    s = SVG(960, 520, "Promotion from staging to production, and the ways back",
            "In the staging account, a copy Lambda takes the latest approved model from the registry, checks its "
            "artefacts, and writes them with a manifest to a staging bucket. S3 replication carries them to a "
            "production bucket. In the production account the manifest triggers a push Lambda, which waits 120 "
            "seconds for replication, verifies every file, backs up the live model and registers the new one. A "
            "rollback workflow restores the backup in one step, and a NEW/OLD switch reverts scaling, "
            "monitoring, capture and shipping to the legacy model without a deploy.")
    s.heading(40, 36, "Staging account")
    s.box(40, 58, 240, 76, "Model registry", "latest approved model", kind="store")
    s.arrow([(280, 96), (328, 96)])
    s.box(330, 58, 300, 76, "Copy Lambda", "checks artefacts, adds a manifest")
    s.arrow([(630, 96), (678, 96)])
    s.box(680, 58, 240, 76, "Staging bucket", "artefacts + manifest", kind="store")

    s.line([(30, 176), (930, 176)], kind="muted", dashed=True, width=1.5)
    s.heading(40, 214, "Production account")

    s.arrow([(800, 134), (800, 246)], kind="accent", label="S3 replication", label_at=(786, 160),
            label_anchor="end")
    s.box(680, 248, 240, 76, "Production bucket", "manifest triggers push", kind="store")
    s.arrow([(680, 286), (632, 286)], kind="accent")
    s.box(330, 236, 300, 100, "Push Lambda", "waits 120 s for replication\nverifies every file\nbacks up, then registers",
          kind="accent")
    s.arrow([(330, 286), (282, 286)], kind="accent")
    s.box(40, 248, 240, 76, "Production model", "used by the nightly run", kind="store")

    s.box(40, 390, 240, 90, "Rollback", "restores the backup\nin one step")
    s.arrow([(160, 390), (160, 326)], dashed=True)
    s.box(330, 390, 590, 90, "NEW / OLD switch (one parameter)",
          "flips scaling, monitoring, capture and shipping\nback to the legacy model, without a deploy", kind="store")
    return s


def fig5_orchestration():
    s = SVG(960, 600, "Who runs the nightly job: three homes in three years",
            "2022, before: an Airflow job in the application repository created an ml.m5.xlarge endpoint and "
            "there was no monitoring. 2023: Step Functions and ECS Fargate, an ml.t2.medium endpoint, four "
            "monitors and catch-and-teardown failure handling. 2025: Airflow, already used by the ETL team, "
            "launches the ML tasks on ECS directly with scoped permissions, and the data-science team moved "
            "scoring inside the container. Right-sizing: explainability jobs went from a fixed 8 instances to "
            "1 per 20,000 samples, and some pipeline tasks were sized up.")
    s.line([(120, 60), (840, 60)], kind="muted", width=2)
    cols = [(170, "Late 2022", "muted", "Airflow, app repo",
             "endpoint: ml.m5.xlarge\nno model monitoring"),
            (480, "2023", "accent", "Step Functions + Fargate",
             "endpoint: ml.t2.medium\nfour monitors\ncatch-and-teardown"),
            (790, "2025", "default", "Airflow launches ECS",
             "next to the ETL that feeds it\nscoped RunTask permissions\nscoring inside the container")]
    for x, date, kind, title, sub in cols:
        s.dot(x, 60, color="#2563eb" if kind == "accent" else "#9ca3af")
        s.text(x, 40, date, size=16, color=INK, weight=700, anchor="middle")
        s.box(x - 135, 90, 270, 130, title, sub, kind=kind, size=18)
    s.arrow([(305, 155), (343, 155)], kind="muted")
    s.arrow([(615, 155), (653, 155)], kind="muted")
    s.text(480, 254, "the per-run endpoint pattern pre-dates me; I re-architected and right-sized it",
           size=15, color=GREY, anchor="middle")

    s.heading(40, 310, "Right-sizing went both ways")
    rows = [("Nightly endpoint", "ml.m5.xlarge", "ml.t2.medium"),
            ("Explainability jobs", "fixed 8 instances", "1 per 20,000 samples (min 1)"),
            ("Some pipeline tasks", "256 CPU / 512 MB", "up to 1024 CPU / 4096 MB")]
    for i, (what, before, after) in enumerate(rows):
        y = 336 + i * 78
        s.text(40, y + 38, what, size=17, color=INK, weight=600)
        s.box(250, y, 260, 58, before, kind="bad", size=17)
        s.arrow([(512, y + 29), (556, y + 29)], kind="accent")
        s.box(560, y, 360, 58, after, kind="good", size=17)
    return s


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("fig-1-platform.svg", fig1_platform),
                     ("fig-2-nightly-run.svg", fig2_nightly_run),
                     ("fig-3-training-gate.svg", fig3_training_gate),
                     ("fig-4-promotion.svg", fig4_promotion),
                     ("fig-5-orchestration.svg", fig5_orchestration)]:
        fn().save(OUT / name)
        print("wrote", OUT / name)
