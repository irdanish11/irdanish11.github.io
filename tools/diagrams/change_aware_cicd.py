"""Figures for content/work/change-aware-cicd-keyless-oidc/.

Run from the site root:  python3 -I tools/diagrams/change_aware_cicd.py
"""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import SVG  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "content" / "work" / "change-aware-cicd-keyless-oidc"


def fig1_overview():
    s = SVG(960, 640, "How code and people reach the AWS accounts, without long-lived keys",
            "Left: engineers sign in through SSO permission sets with 8-hour sessions whose policy denies "
            "creating IAM users and access keys. Right: a merge to an environment branch runs the build engine, "
            "which reads buildconfig.yml, builds the changed entries and deploys through a GitHub OIDC role with "
            "1-hour sessions, trusted for one repo and environment. Both reach the product accounts, where "
            "Terraform owns the shape and the engine owns only code versions.")
    lx, rx, w = 40, 520, 400
    s.heading(lx, 30, "People")
    s.heading(rx, 30, "Code")
    s.box(lx, 50, w, 70, "Engineers", "sign in through SSO")
    s.box(rx, 50, w, 70, "Merge to an environment branch", "monorepo with a buildconfig.yml")
    s.arrow([(lx + w / 2, 120), (lx + w / 2, 158)])
    s.arrow([(rx + w / 2, 120), (rx + w / 2, 158)], kind="accent")
    s.box(lx, 160, w, 96, "SSO permission sets", "8-hour sessions\ndeny creating IAM users and keys", kind="accent")
    s.box(rx, 160, w, 96, "Build engine", "reads the config, builds what changed\ntags :sha7 · pushes to ECR", kind="accent")
    s.arrow([(rx + w / 2, 256), (rx + w / 2, 294)], kind="accent")
    s.box(rx, 296, w, 96, "GitHub OIDC deploy role", "1-hour sessions\ntrusted for one repo + environment", kind="accent")
    s.arrow([(lx + w / 2, 256), (lx + w / 2, 428)])
    s.arrow([(rx + w / 2, 392), (rx + w / 2, 428)], kind="accent")
    s.box(lx, 430, 880, 84, "Product AWS accounts",
          "dev · qa · staging · prod  ·  ECR · Lambda versions behind env aliases · ECS · CloudFront")
    s.arrow([(480, 556), (480, 516)], kind="muted", dashed=True, label="owns the shape", label_at=(492, 544))
    s.box(lx, 558, 880, 66, "Terraform", "accounts · roles · functions · aliases · pipelines (the engine owns only code versions)")
    return s


def fig2_merge_gap():
    s = SVG(960, 560, "Why merged pull requests deployed nothing, and the fix",
            "Before: the pipeline diffed the merge commit it was building; a merge commit's own diff lists no files, "
            "so nothing was rebuilt and the merge deployed nothing. After: the engine lists the merge's parents, "
            "diffs each one, takes the union of changed folders and rebuilds only the matching config entries; "
            "a one-component change in an ML monorepo rebuilds 1 of 12 images.")
    lx, rx, w = 40, 520, 400
    s.heading(lx, 30, "Before · diff the commit being built")
    s.heading(rx, 30, "After · diff every merge parent")
    s.box(lx, 50, w, 66, "Merge commit", "built by the pipeline")
    s.box(rx, 50, w, 66, "Merge commit", "built by the pipeline")
    s.arrow([(lx + w / 2, 116), (lx + w / 2, 154)], kind="bad")
    s.arrow([(rx + w / 2, 116), (rx + w / 2, 154)], kind="accent")
    s.box(lx, 156, w, 76, "Diff the merge commit", "its own diff lists no files", kind="bad")
    s.box(rx, 156, w, 76, "List its merge parents", "git log --merges --ancestry-path", kind="accent")
    s.arrow([(lx + w / 2, 232), (lx + w / 2, 270)], kind="bad")
    s.arrow([(rx + w / 2, 232), (rx + w / 2, 270)], kind="accent")
    s.box(lx, 272, w, 76, "Nothing rebuilt", "the merge deploys nothing, silently", kind="bad")
    s.box(rx, 272, w, 76, "Diff each parent", "union of the changed folders", kind="accent")
    s.arrow([(rx + w / 2, 348), (rx + w / 2, 386)], kind="accent")
    s.box(rx, 388, w, 76, "Rebuild matching entries", "only config entries whose folder changed", kind="good")
    s.text(lx, 400, "No error and no failed build:", size=15, color="#4b5563")
    s.text(lx, 424, "the pipeline went green and shipped", size=15, color="#4b5563")
    s.text(lx, 448, "the previous images.", size=15, color="#4b5563")
    s.text(rx, 500, "In change-aware mode, a one-component change", size=15, color="#4b5563")
    s.text(rx, 524, "in an ML monorepo rebuilds 1 of 12 images.", size=15, color="#1d4ed8", weight=600)
    return s


def _x(date, x0=120, x1=880, start=dt.date(2023, 3, 1), end=dt.date(2024, 12, 31)):
    return x0 + (date - start).days / (end - start).days * (x1 - x0)


def fig3_adoption():
    s = SVG(960, 600, "One engine, fourteen copies",
            "A step chart of repositories running the engine, from the first in March 2023 to the fourteenth in "
            "December 2024, across six product lines. Below, three outcomes: 19 engineers onboarded services "
            "through 91 config-only commits; from v3 the default build frequency was always, so entries rebuilt on "
            "every run unless set otherwise; and because the engine was copied rather than packaged, the 14 copies "
            "drifted into 13 different files.")
    adoptions = [dt.date(2023, 3, 16), dt.date(2023, 4, 19), dt.date(2023, 5, 19), dt.date(2023, 6, 1),
                 dt.date(2023, 6, 15), dt.date(2023, 8, 10), dt.date(2023, 8, 11), dt.date(2023, 11, 14),
                 dt.date(2024, 2, 13), dt.date(2024, 8, 8), dt.date(2024, 9, 4), dt.date(2024, 9, 4),
                 dt.date(2024, 11, 22), dt.date(2024, 12, 19)]
    s.heading(40, 30, "Repositories running the engine")
    top, bot = 70, 330
    unit = (bot - top) / 14
    # gridlines and y labels
    for n in (0, 7, 14):
        y = bot - n * unit
        s.line([(120, y), (880, y)], kind="muted", width=1)
        s.text(104, y + 5, str(n), size=15, color="#6b7280", anchor="end")
    # step line
    pts = [(120, bot)]
    n = 0
    for d in adoptions:
        x = _x(d)
        pts.append((x, bot - n * unit))
        n += 1
        pts.append((x, bot - n * unit))
    pts.append((880, bot - n * unit))
    s.line(pts, kind="accent", width=2.5)
    for i, d in enumerate(adoptions, start=1):
        s.dot(_x(d), bot - i * unit, r=5)
    s.text(860, bot - 14 * unit - 16, "14 repos · 6 product lines", size=17, color="#1d4ed8", weight=700,
           anchor="end")
    # x axis labels
    for d, label in [(dt.date(2023, 3, 1), "Mar 2023"), (dt.date(2024, 1, 1), "Jan 2024"),
                     (dt.date(2024, 12, 31), "Dec 2024")]:
        x = _x(d)
        s.line([(x, bot), (x, bot + 8)], kind="muted", width=1)
        s.text(x, bot + 30, label, size=15, color="#4b5563", anchor="middle")

    y, h, w = 410, 150, 280
    s.box(40, y, w, h, "Self-service", "19 engineers\n91 config-only commits\nno pipeline code touched",
          kind="good")
    s.box(340, y, w, h, "Default: always", "from v3, every entry\nrebuilt on every run\nunless set otherwise",
          kind="bad")
    s.box(640, y, w, h, "Copied, not packaged", "14 copies drifted into\n13 different files\nby the end",
          kind="bad")
    return s


def fig4_keyless():
    s = SVG(960, 640, "Keyless access for people and for pipelines",
            "Left: an engineer signs in through IAM Identity Center and gets an 8-hour session; the permission-set "
            "policy explicitly denies creating IAM users and access keys. Right: a GitHub job running in an "
            "environment such as prod-region must pass GitHub's branch policy (prod deploys only from main or "
            "releases), then AWS STS checks that the token's repo and environment both match the trust policy "
            "before issuing a 1-hour deploy-role session. Both paths end in the product account.")
    lx, rx, w = 40, 520, 400
    s.heading(lx, 30, "People")
    s.heading(rx, 30, "Pipelines")
    s.box(lx, 50, w, 66, "Engineer", "no IAM user, no access key")
    s.box(rx, 50, w, 66, "GitHub Actions job", "runs in environment prod-<region>")
    s.arrow([(lx + w / 2, 116), (lx + w / 2, 154)], kind="accent")
    s.arrow([(rx + w / 2, 116), (rx + w / 2, 154)], kind="accent")
    s.box(lx, 156, w, 76, "IAM Identity Center (SSO)", "8-hour session", kind="accent")
    s.box(rx, 156, w, 76, "Gate 1 · GitHub branch policy", "prod only from main or releases/*")
    s.arrow([(lx + w / 2, 232), (lx + w / 2, 270)], kind="accent")
    s.arrow([(rx + w / 2, 232), (rx + w / 2, 270)], kind="accent", label="OIDC token", label_at=(rx + w / 2 + 12, 256))
    s.box(lx, 272, w, 96, "Permission-set policy", "explicit deny: iam:CreateUser,\niam:CreateAccessKey",
          kind="accent")
    s.box(rx, 272, w, 96, "Gate 2 · AWS trust policy", "token's repo AND environment\nmust both match")
    s.arrow([(rx + w / 2, 368), (rx + w / 2, 406)], kind="accent")
    s.box(rx, 408, w, 76, "Deploy role", "1-hour session · 5 deploy policies", kind="accent")
    s.arrow([(lx + w / 2, 368), (lx + w / 2, 520)], kind="accent")
    s.arrow([(rx + w / 2, 484), (rx + w / 2, 520)], kind="accent")
    s.box(lx, 522, 880, 66, "Product account", "Terraform writes the roles, the GitHub environments and their variables")
    s.text(lx, 622, "The deny lives in the permission set's policy, not in an organisation-wide SCP.",
           size=15, color="#4b5563")
    return s


def fig5_rollout():
    s = SVG(960, 700, "Build once, deploy per environment, then pilot and roll out",
            "Top: a GitHub Actions pipeline builds images once on a self-hosted runner, where they stay in the "
            "Docker daemon, pushes them to each environment's registry, then either publishes a Lambda version and "
            "moves the environment alias or redeploys ECS, CodeDeploy or CloudFront. After a Lambda deploy, a "
            "migration gate waits for the update, invokes the migration function through the alias and fails the "
            "pipeline on error. Bottom: timeline from runners on 30 July 2025, pilot live 11 August, old build spec "
            "deleted 2 September, a data-science service in January 2026, to the SaaS backend and frontend in "
            "April 2026.")
    cx, w = 480, 520
    s.box(cx - w / 2, 20, w, 76, "Build once", "self-hosted runner · images stay in the Docker daemon",
          kind="accent")
    s.arrow([(cx, 96), (cx, 134)], kind="accent")
    s.box(cx - w / 2, 136, w, 76, "Push per environment", "tag and push to that environment's registry",
          kind="accent")
    s.line([(cx, 212), (cx, 236)], kind="accent")
    s.line([(260, 236), (700, 236)], kind="accent")
    s.arrow([(260, 236), (260, 262)], kind="accent")
    s.arrow([(700, 236), (700, 262)], kind="accent")
    s.box(40, 264, 440, 76, "Lambda", "publish a version · move the env alias", kind="accent")
    s.box(520, 264, 400, 76, "Other targets", "ECS · CodeDeploy · S3 + CloudFront")
    s.arrow([(260, 340), (260, 378)], kind="accent")
    s.box(40, 380, 440, 96, "Migration gate", "wait for the update · invoke via alias\nfail the pipeline on error",
          kind="good")
    # timeline
    s.line([(110, 580), (850, 580)], kind="muted", width=2)
    marks = [(130, "30 Jul 2025", ["self-hosted", "runners up"]),
             (305, "11 Aug", ["pilot live,", "12 days later"]),
             (480, "2 Sep", ["old build spec", "deleted"]),
             (655, "Jan 2026", ["data-science", "service"]),
             (830, "Apr 2026", ["SaaS backend", "and frontend"])]
    for x, date, lines in marks:
        s.dot(x, 580)
        s.text(x, 562, date, size=16, color="#111827", weight=700, anchor="middle")
        for i, ln in enumerate(lines):
            s.text(x, 608 + i * 20, ln, size=15, color="#4b5563", anchor="middle")
    s.heading(40, 530, "Roll-out")
    return s


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("fig-1-overview.svg", fig1_overview),
                     ("fig-2-merge-gap.svg", fig2_merge_gap),
                     ("fig-3-adoption.svg", fig3_adoption),
                     ("fig-4-keyless.svg", fig4_keyless),
                     ("fig-5-rollout.svg", fig5_rollout)]:
        fn().save(OUT / name)
        print("wrote", OUT / name)
