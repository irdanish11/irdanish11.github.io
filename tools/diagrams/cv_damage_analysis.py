"""Figures for content/work/cv-damage-analysis-modernisation/.

Run from the site root:  python3 -I tools/diagrams/cv_damage_analysis.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import SVG  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "content" / "work" / "cv-damage-analysis-modernisation"

GREY = "#4b5563"
INK = "#111827"
BLUE = "#1d4ed8"
RED = "#b91c1c"


def fig1_pipeline():
    s = SVG(960, 790, "From vehicle photos to a repair decision",
            "Vehicle photos go to the image-quality service, which types, checks and enhances them. The "
            "orchestrator then calls the outline model first, then parts, damage, and view and body type in "
            "parallel. Damage is mapped onto parts, and repair-versus-replace rules turn the result into a "
            "repair decision and cost estimate.")
    cx, w = 480, 540
    s.box(cx - w / 2, 20, w, 64, "Vehicle photos", "from insurers and repair workshops")
    s.arrow([(cx, 84), (cx, 122)])
    s.box(cx - w / 2, 124, w, 64, "Image-quality service", "image type · blur, light, zoom checks · enhancement")
    s.arrow([(cx, 188), (cx, 226)], kind="accent")
    s.box(cx - w / 2, 228, w, 72, "Orchestrator", "dependency graph · partial results · error map", kind="accent")
    s.arrow([(cx, 300), (cx, 338)], kind="accent")
    s.box(cx - 180, 340, 360, 64, "Outline", "the car's contour, found first")
    s.line([(cx, 404), (cx, 430)], kind="accent")
    s.line([(185, 430), (775, 430)], kind="accent")
    for x in (185, 480, 775):
        s.arrow([(x, 430), (x, 456)], kind="accent")
    s.box(40, 458, 290, 76, "Parts", "89 part classes")
    s.box(350, 458, 260, 76, "Damage ensemble", "4 damage types")
    s.box(630, 458, 290, 76, "View & body type", "8 views")
    for x in (185, 480, 775):
        s.line([(x, 534), (x, 560)])
    s.line([(185, 560), (775, 560)])
    s.arrow([(cx, 560), (cx, 598)])
    s.box(cx - w / 2, 600, w, 64, "Damage-to-part mapping", "mask overlap · impossible pairs removed")
    s.arrow([(cx, 664), (cx, 702)])
    s.box(cx - w / 2, 704, w, 64, "Repair-vs-replace rules", "per-part decision and cost estimate")
    return s


def fig2_untangle():
    s = SVG(960, 580, "From an umbrella repo to independently released services",
            "Before: one umbrella repository pulled the model APIs in as git submodules, alongside a Flask "
            "orchestrator, and releases meant moving submodule pointers. After: five services, each in its own "
            "repository with its own pipeline that builds a Docker image, pushes it to a registry and deploys a "
            "Helm release to GPU Kubernetes on two regional release lines. Timeline: first service on FastAPI "
            "in March 2024, submodules removed 17 April 2024, code split into its own repositories January to "
            "March 2025, last service migrated in April 2025.")
    s.heading(40, 36, "Before · an umbrella repository of git submodules")
    s.box(40, 58, 880, 96, "Umbrella repo (Flask, synchronous)",
          "damage · parts · outline, view, body type and other model APIs · Flask orchestrator\n"
          "one release meant moving submodule pointers in several repositories", kind="bad")

    s.heading(40, 206, "After · one repository, one pipeline, one release line per service")
    names = [("Image quality", "9 image types"), ("Parts", "89 part classes"),
             ("Damage", "4 damage types"), ("Outline & view", "+ body type"),
             ("Orchestrator", "dependency graph")]
    bw, gap = 160, 20
    for i, (t, sub) in enumerate(names):
        x = 40 + i * (bw + gap)
        s.box(x, 228, bw, 72, t, sub, kind="accent", size=18)
        s.arrow([(x + bw / 2, 300), (x + bw / 2, 336)], kind="accent")
    s.box(40, 338, 880, 76, "Its own pipeline",
          "Docker image → registry → Helm release on GPU Kubernetes (AKS) · two regional release lines")

    # timeline
    s.line([(110, 500), (850, 500)], kind="muted", width=2)
    marks = [(150, "Mar 2024", ["first service", "on FastAPI"]),
             (376, "17 Apr 2024", ["submodules removed:", "one plain repository"]),
             (602, "Jan–Mar 2025", ["code split into", "its own repositories"]),
             (810, "Apr 2025", ["last service migrated;", "a pipeline per service"])]
    for x, date, lines in marks:
        s.dot(x, 500)
        s.text(x, 482, date, size=16, color=INK, weight=700, anchor="middle")
        for i, ln in enumerate(lines):
            s.text(x, 528 + i * 20, ln, size=15, color=GREY, anchor="middle")
    return s


def fig3_orchestrator():
    s = SVG(960, 650, "The orchestrator's dependency graph, with one service failing",
            "Step 1: the outline model runs first and fails fast, because parts and damage need the car's contour. "
            "Step 2: parts, damage, view and body type run in parallel. In this example the damage service times "
            "out. Step 3, for full-view photos only: tyre damage and missing parts run in parallel, because parts "
            "and view succeeded. Step 4: damage-to-part mapping is skipped because there is no damage result. "
            "The response still carries every successful result, plus an error map that records the damage failure.")
    gx = 200  # graph starts right of the step gutter
    steps = [(60, "Step 1", "first"), (180, "Step 2", "in parallel"),
             (310, "Step 3", "full view only"), (440, "Step 4", "mapping"), (580, "Response", "always")]
    for y, a, b in steps:
        s.text(40, y, a, size=16, color=INK, weight=700)
        s.text(40, y + 22, b, size=15, color=GREY)

    s.box(380, 22, 360, 70, "Outline", "fails fast: the others need it", kind="accent")
    s.line([(560, 92), (560, 114)], kind="accent")
    bw, gap = 165, 20
    centres = [gx + bw / 2 + i * (bw + gap) for i in range(4)]
    s.line([(centres[0], 114), (centres[3], 114)], kind="accent")
    for c in centres:
        s.arrow([(c, 114), (c, 140)], kind="accent")
    s.box(gx, 142, bw, 70, "Parts", "89 classes", size=18)
    s.box(gx + (bw + gap), 142, bw, 70, "Damage", "timed out", kind="bad", size=18)
    s.box(gx + 2 * (bw + gap), 142, bw, 70, "View", "8 views", size=18)
    s.box(gx + 3 * (bw + gap), 142, bw, 70, "Body type", size=18)

    # parts and view feed the secondary services
    s.line([(centres[0], 212), (centres[0], 242)])
    s.line([(centres[2], 212), (centres[2], 242)])
    s.line([(centres[0], 242), (700, 242)])
    s.arrow([(420, 242), (420, 270)])
    s.arrow([(700, 242), (700, 270)])
    s.box(300, 272, 240, 70, "Tyre damage", size=18)
    s.box(580, 272, 240, 70, "Missing parts", size=18)

    s.line([(420, 342), (420, 370)], kind="muted", dashed=True)
    s.line([(700, 342), (700, 370)], kind="muted", dashed=True)
    s.line([(420, 370), (700, 370)], kind="muted", dashed=True)
    s.arrow([(560, 370), (560, 400)], kind="muted", dashed=True)
    s.box(330, 402, 460, 70, "Map damage onto parts", "skipped: no damage result", kind="muted", size=18)
    s.arrow([(560, 472), (560, 510)], kind="accent")
    s.box(gx, 512, 720, 104, "Response: partial results + error map",
          "outline, parts, view, body type, tyre damage, missing parts\n"
          "errors.damage records which call failed and why", kind="accent")
    return s


def fig4_gpu_serving():
    s = SVG(960, 660, "One container, one process per damage model, one shared ensemble",
            "Top: nginx and a master API sit in front of four child processes, one per damage model family "
            "(crack, dent, disjoint, scratch). The master waits for every child's health check before taking "
            "traffic, calls them in parallel, and still returns the other damage types if one fails. Bottom: "
            "crack, dent and disjoint are 12-line subclasses of one base ensemble that combines Mask2Former and "
            "YOLOv8-seg and keeps a contour only when the two models' mean confidence clears a per-damage threshold.")
    s.heading(40, 36, "Serving · one image, an isolated process per damage model")
    s.box(230, 58, 500, 80, "nginx → master API", "waits for every child's /health before taking traffic",
          kind="accent")
    s.line([(480, 138), (480, 164)], kind="accent")
    bw, gap = 205, 20
    centres = [40 + bw / 2 + i * (bw + gap) for i in range(4)]
    s.line([(centres[0], 164), (centres[3], 164)], kind="accent")
    for c in centres:
        s.arrow([(c, 164), (c, 190)], kind="accent")
    for i, name in enumerate(["Crack", "Dent", "Disjoint", "Scratch"]):
        s.box(40 + i * (bw + gap), 192, bw, 70, name, "isolated process")
    s.text(40, 296, "If one model runs out of memory or fails, the problem stays in its process: the master",
           size=15, color=GREY)
    s.text(40, 320, "returns the other damage types and names the one that failed.", size=15, color=GREY)

    s.line([(40, 352), (920, 352)], kind="muted", width=1)

    s.heading(40, 392, "Ensembling · one base class, a short subclass per damage type")
    s.box(180, 414, 600, 92, "Base ensemble (Mask2Former + YOLOv8-seg)",
          "keep the overlap of both models' masks\nkeep a contour if mean confidence ≥ damage threshold",
          kind="accent")
    s.line([(480, 506), (480, 530)], kind="accent")
    sw, sg = 260, 50
    sc = [40 + sw / 2 + i * (sw + sg) for i in range(3)]
    s.line([(sc[0], 530), (sc[2], 530)], kind="accent")
    for c in sc:
        s.arrow([(c, 530), (c, 556)], kind="accent")
    for i, name in enumerate(["Crack", "Dent", "Disjoint"]):
        s.box(40 + i * (sw + sg), 558, sw, 70, name, "a 12-line subclass", kind="good")
    return s


def fig5_data_quality():
    s = SVG(960, 640, "The annotation data-quality loop",
            "The current models pre-label new images through the orchestrator, exported as LabelMe files. "
            "Annotators correct the labels. Seven automated sanity checks fix or flag mistakes, stripping 424 "
            "invalid part-and-damage label combinations automatically. Correction scoring compares each model's "
            "pre-label with the corrected label using IoU. The CV team trains the next models using the corrected labels, "
            "and the new weights are released through the same services, closing the loop.")
    cx, w = 440, 560
    x0 = cx - w / 2
    s.box(x0, 20, w, 70, "Pre-label with the current models", "via the orchestrator · exported as LabelMe files",
          kind="accent")
    s.arrow([(cx, 90), (cx, 124)])
    s.box(x0, 126, w, 64, "Annotators correct the labels", "edit polygons instead of drawing them all")
    s.arrow([(cx, 190), (cx, 224)])
    s.box(x0, 226, w, 92, "Sanity checks",
          "7 automated checks · fixes or flags each problem\n424 invalid part-damage labels stripped",
          kind="accent")
    s.arrow([(cx, 318), (cx, 352)])
    s.box(x0, 354, w, 92, "Correction scoring",
          "IoU of each pre-label vs its corrected label\nhow much fixing each model's output needs",
          kind="accent")
    s.arrow([(cx, 446), (cx, 480)])
    s.box(x0, 482, w, 64, "CV team trains the next models", "using the corrected labels")
    s.arrow([(cx, 546), (cx, 576)])
    s.box(x0, 578, w, 50, "New weights released through the services", size=17)
    # loop back
    s.line([(x0 + w, 603), (870, 603), (870, 55)], kind="accent")
    s.arrow([(870, 55), (x0 + w + 2, 55)], kind="accent")
    s.text(882, 334, "loop", size=15, color="#2563eb")
    return s


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("fig-1-pipeline.svg", fig1_pipeline),
                     ("fig-2-untangle.svg", fig2_untangle),
                     ("fig-3-orchestrator.svg", fig3_orchestrator),
                     ("fig-4-gpu-serving.svg", fig4_gpu_serving),
                     ("fig-5-data-quality.svg", fig5_data_quality)]:
        fn().save(OUT / name)
        print("wrote", OUT / name)
