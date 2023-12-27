"""Figures for content/work/multi-tenant-nlp-weekly-retraining/.

Run from the site root:  python3 -I tools/diagrams/multi_tenant_nlp.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import SVG  # noqa: E402

OUT = (pathlib.Path(__file__).resolve().parents[2] / "content" / "work"
       / "multi-tenant-nlp-weekly-retraining")

GREY, DARK, BLUE, RED = "#4b5563", "#111827", "#1d4ed8", "#b91c1c"


def fig1_platform():
    s = SVG(960, 560, "The weekly retraining loop and the serving path",
            "Left, top to bottom: an EventBridge schedule starts an ECS Fargate task every week, which extracts the "
            "full history from the Australian and European PostgreSQL databases, cleans it, groups tenants and "
            "tokenises it, then writes training data to S3 with a sentinel object last. The sentinel triggers one "
            "Lambda, which starts one SageMaker GPU training job. The job writes a model artifact containing weights, "
            "tokenizer and encoders. A second Lambda creates or updates the SageMaker endpoint. Right, top to bottom: "
            "the SaaS app calls API Gateway routes for sentence, template and supplier, which call the endpoints.")
    lx, rx, w = 40, 520, 400
    lc, rc = lx + w / 2, rx + w / 2
    s.heading(lx, 30, "Retraining · every week")
    s.heading(rx, 30, "Serving · every request")
    # left column: weekly training loop
    s.box(lx, 50, w, 70, "EventBridge schedule", "starts the run once a week")
    s.arrow([(lc, 120), (lc, 158)])
    s.box(lx, 160, w, 96, "ECS Fargate extract", "AU + EU PostgreSQL · full history\nclean · group tenants · tokenise")
    s.arrow([(lc, 256), (lc, 294)])
    s.box(lx, 296, w, 76, "S3 training data", "sentinel object written last", kind="store")
    s.arrow([(lc, 372), (lc, 418)], kind="accent")
    s.text(lc + 12, 401, "one trigger, one job", size=14, color="#2563eb")
    s.box(lx, 420, w, 76, "SageMaker training", "GPU · retrained from scratch", kind="accent")
    # hand-off to the artifact
    s.arrow([(lx + w, 458), (rx - 2, 458)], kind="accent")
    # right column: serving path
    s.box(rx, 50, w, 70, "SaaS app", "work-order form")
    s.arrow([(rc, 120), (rc, 158)])
    s.box(rx, 160, w, 96, "API Gateway", "/sentence · /template · /supplier")
    s.arrow([(rc, 256), (rc, 294)])
    s.box(rx, 296, w, 76, "SageMaker endpoints", "one per model · CPU")
    s.box(rx, 420, w, 76, "Model artifact", "weights + tokenizer + encoders", kind="store")
    s.arrow([(rc, 420), (rc, 374)], kind="accent")
    s.text(rc + 12, 403, "Lambda updates the endpoint", size=14, color="#2563eb")
    s.text(480, 538, "Autocomplete, template suggestion and supplier recommendation each ran this loop.",
           size=15, color=GREY, anchor="middle")
    return s


def fig2_retrain():
    s = SVG(960, 420, "From fine-tuning a frozen model to retraining from scratch",
            "Before, in late 2020: weights were committed to git and baked into images, the tokenizer was frozen "
            "since 2019, retraining fine-tuned on last week's data only, and every uploaded file triggered training; "
            "the repository was 1,223 MB. After: weights live in S3 as versioned artifacts, the tokenizer and "
            "encoders ship inside each artifact, models retrain from scratch on the full history, and one sentinel "
            "object starts one training job; the repository fell to 7.2 MB after 179 binaries moved to S3.")
    lx, rx, w = 30, 520, 410
    s.heading(lx, 30, "Before · late 2020")
    s.heading(rx, 30, "After · 2021")
    before = ["Weights in git, baked into images",
              "Tokenizer frozen since 2019",
              "Fine-tunes on last week's data",
              "Every uploaded file starts training"]
    after = ["Weights in S3 as versioned artifacts",
             "Tokenizer and encoders in each artifact",
             "Retrains from scratch on full history",
             "One sentinel object, one training job"]
    for i, (b, a) in enumerate(zip(before, after)):
        y = 54 + i * 66
        s.box(lx, y, w, 46, b, kind="bad", size=16)
        s.box(rx, y, w, 46, a, kind="good", size=16)
    s.arrow([(lx + w + 14, 176), (rx - 16, 176)], kind="accent")
    s.text(lx, 340, "New words and new tenants were never learned.", size=15, color=GREY)
    s.text(lx, 370, "Repository: 1,223 MB", size=17, color=RED, weight=700)
    s.text(rx, 340, "Weights and vocabulary always change together.", size=15, color=GREY)
    s.text(rx, 370, "Repository: 7.2 MB (179 binaries moved)", size=17, color=BLUE, weight=700)
    return s


def fig3_grouping():
    s = SVG(960, 560, "Grouping tenants by size, then masking at serving time",
            "Training: work orders from all tenants in Australia and Europe, over 1,000 template classes, are split "
            "by tenant size into a group model for tenants under 1k samples, one for 1k to 10k, one for 10k to 50k, "
            "and a dedicated model for each tenant above 50k. Every model holds at most 300 classes, so oversampling "
            "no longer needs more than 50 GB of RAM. Serving: a request with tenant and text goes to the tenant's "
            "group model, which ranks all its classes; a mask keeps only the tenant's own IDs; the response is the "
            "top 4 with confidences.")
    s.heading(40, 30, "Training · every week")
    s.box(230, 48, 500, 72, "All tenants' work orders", "AU + EU · over 1,000 template classes")
    s.line([(480, 120), (480, 144)])
    xs = [40, 268, 496, 724]
    s.line([(xs[0] + 98, 144), (xs[3] + 98, 144)])
    groups = [("Group 1k", "under 1k samples"), ("Group 10k", "1k–10k samples"),
              ("Group 50k", "10k–50k samples"), ("Dedicated", "one per tenant > 50k")]
    for x, (t, sub) in zip(xs, groups):
        s.arrow([(x + 98, 144), (x + 98, 170)])
        s.box(x, 172, 196, 76, t, sub, size=18)
    s.text(40, 284, "Every model stays at ≤300 classes, so oversampling no longer needs >50 GB of RAM.",
           size=15, color=BLUE, weight=600)
    s.line([(40, 314), (920, 314)], kind="muted", width=1)
    s.heading(40, 350, "Serving · every request")
    steps = [("Request", "tenant + text", "default"), ("Group model", "ranks all its classes", "accent"),
             ("Tenant mask", "own IDs only", "accent"), ("Top-4", "with confidences", "default")]
    for i, (t, sub, kind) in enumerate(steps):
        x = xs[i]
        s.box(x, 372, 196, 76, t, sub, kind=kind, size=18)
        if i < 3:
            s.arrow([(x + 198, 410), (xs[i + 1] - 2, 410)], kind="accent")
    s.text(40, 490, "The group model can rank other tenants' templates highly; the mask drops them",
           size=15, color=GREY)
    s.text(40, 516, "before anything leaves the endpoint. Unknown tenants fall back to a default model.",
           size=15, color=GREY)
    return s


def fig4_autocomplete():
    s = SVG(960, 570, "Autocomplete, from chaining words to completing sentences",
            "Top: each historical sentence, for example 'the tap in the bathroom is leaking', is split at every word "
            "into prefix and suffix training pairs, such as 'the tap' to 'in the bathroom is leaking [END]'. Middle: "
            "a GRU encoder reads the prefix, and a GRU decoder with attention writes the rest of the sentence until "
            "it emits [END]. Bottom: a timeline of five generations, from a next-word LSTM in 2019 to 2020 to "
            "in-graph beam search shipped at the end of 2021.")
    s.heading(40, 30, "One sentence becomes many training pairs")
    s.rect(40, 48, 880, 180)
    s.text(340, 78, "prefix", size=14, color="#6b7280", anchor="end")
    s.text(420, 78, "what the model learns to write", size=14, color="#6b7280")
    pairs = [("the tap", "in the bathroom is leaking [END]"),
             ("the tap in the", "bathroom is leaking [END]"),
             ("the tap in the bathroom", "is leaking [END]")]
    for i, (p, q) in enumerate(pairs):
        y = 118 + i * 42
        s.text(340, y, p, size=17, color=BLUE, weight=600, anchor="end")
        s.arrow([(356, y - 6), (404, y - 6)])
        s.text(420, y, q, size=17, color=DARK)

    s.heading(40, 272, "The model: an adapted encoder-decoder with attention")
    s.box(40, 292, 250, 76, "GRU encoder", "reads the prefix")
    s.arrow([(292, 330), (353, 330)])
    s.box(355, 292, 250, 76, "Decoder + attention", "writes word by word", kind="accent")
    s.arrow([(607, 330), (668, 330)])
    s.box(670, 292, 250, 76, "Rest of sentence", "stops at [END]")

    # timeline
    s.heading(40, 424, "Five generations")
    s.line([(110, 490), (850, 490)], kind="muted", width=2)
    marks = [(130, "2019–20", ["next-word LSTM,", "one word per call"]),
             (305, "Feb–Mar 2021", ["bigger LSTM,", "full retrain"]),
             (480, "May 2021", ["learns when", "to stop"]),
             (655, "Aug 2021", ["seq2seq with", "attention released"]),
             (830, "Nov–Dec 2021", ["in-graph beam", "search shipped"])]
    for x, date, lines in marks:
        s.dot(x, 490)
        s.text(x, 472, date, size=16, color=DARK, weight=700, anchor="middle")
        for i, ln in enumerate(lines):
            s.text(x, 520 + i * 20, ln, size=15, color=GREY, anchor="middle")
    return s


def fig5_decoding():
    s = SVG(960, 560, "Decoding in a Python loop versus inside the TensorFlow graph",
            "Before: Python calls the model once per word, call after call, at 200 to 300 ms per call, so a "
            "sentence took 2 to 4 seconds. After: one call to the exported SavedModel encodes the prefix, then "
            "loops inside the graph, expanding each of 4 beams, keeping the best 4 and gathering their GRU states, "
            "for up to 20 words, then follows back-pointers to rebuild each finished sentence and returns ranked "
            "sentences with confidences, plus greedy and temperature-sampled variants. Measured in development and "
            "recorded in the design doc: 1 to 3 ms per word step and 30 to 90 ms per sentence in the worst case.")
    s.heading(40, 30, "Before · Python calls the model once per word")
    for i, label in enumerate(["call 1", "call 2", "call 3", "call 4"]):
        s.box(40 + i * 150, 50, 130, 46, label, kind="bad", size=16)
    s.text(650, 80, "… until the sentence is long enough", size=15, color=RED)
    s.text(40, 130, "Each call: 200–300 ms. One sentence: 2–4 s.", size=17, color=RED, weight=700)

    s.heading(40, 186, "After · one call; decoding runs inside the graph")
    s.rect(40, 204, 880, 236, kind="ghost", rx=14)
    s.text(60, 232, "one SavedModel call", size=14, color="#3b82f6")
    s.box(70, 250, 220, 84, "Encode prefix", "GRU encoder")
    s.arrow([(292, 292), (338, 292)], kind="accent")
    s.box(340, 250, 290, 84, "Expand and prune", "4 beams × 4 next words\nkeep best 4, gather states",
          kind="accent")
    s.arrow([(632, 292), (678, 292)], kind="accent")
    s.box(680, 250, 210, 84, "Walk back", "back-pointers")
    s.line([(485, 334), (485, 372), (390, 372), (390, 336)], kind="accent", head=True)
    s.text(500, 368, "loop up to 20 words", size=14, color="#2563eb")
    s.text(70, 418, "Returns ranked sentences with confidences, plus greedy and temperature-sampled options.",
           size=15, color=GREY)
    s.text(40, 484, "Per word step: 1–3 ms. One sentence: 30–90 ms, worst case.", size=17, color=BLUE, weight=700)
    s.text(40, 512, "Measured in development and recorded in the design doc.", size=15, color=GREY)
    return s


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("fig-1-platform.svg", fig1_platform),
                     ("fig-2-retrain.svg", fig2_retrain),
                     ("fig-3-grouping.svg", fig3_grouping),
                     ("fig-4-autocomplete.svg", fig4_autocomplete),
                     ("fig-5-decoding.svg", fig5_decoding)]:
        fn().save(OUT / name)
        print("wrote", OUT / name)
