---
title: "Rebuilding a GPU computer-vision pipeline without stopping releases"
description: "How I moved a chain of damage-analysis models from synchronous Flask to async FastAPI, broke a git-submodule umbrella into independently released services, and made the pipeline return partial results instead of failing."
date: 2026-12-05
weight: 40
hideMeta: true
ShowToc: false
ShowBreadCrumbs: false
results:
  - "10+ APIs moved from Flask to async FastAPI"
  - "New damage type = a 12-line subclass"
stack:
  - "FastAPI"
  - "PyTorch"
  - "Detectron2"
  - "Docker (CUDA)"
  - "AKS"
  - "Helm"
cover:
  image: "og.png"
  alt: "Modernising a computer-vision damage-analysis platform"
  relative: true
  hidden: true
---

When a car is damaged, an insurer or a repair workshop takes photos and wants an answer: which parts are damaged, how badly, and whether each one should be repaired or replaced. Behind that answer sits not one model but a chain of them. If a photo is unusable, the chain has to say so before anything else runs. If one model fails, the whole assessment can go with it. And the chain never stood still: the computer-vision team kept producing better models, and two regional deployments expected releases the whole time.

From September 2023 to October 2026 I owned the serving, orchestration, MLOps and releases of that chain at an insurance and automotive AI company, on a platform that turns vehicle photos into a damage-and-repair assessment. The models were trained by a dedicated CV team; my job was to make them run reliably in production, together. This is the story of rebuilding the platform underneath them while the releases kept going out.

{{< stats >}}
{{< stat num="10+" label="APIs moved from synchronous Flask to async FastAPI, across 8 repositories" >}}
{{< stat num="7" label="model endpoints in 3 services, run as one dependency graph" >}}
{{< stat num="12 lines" label="to add a new damage type to the shared ensemble" >}}
{{< /stats >}}

{{< fig n="1" src="fig-1-pipeline.svg" wide="true"
    title="From vehicle photos to a repair decision"
    lead="A simplified view of the model chain this story is about."
    alt="Vehicle photos from insurers and repair workshops go to the image-quality service, which types, checks and enhances them. The orchestrator then runs the outline model first, followed by parts (89 part classes), the damage ensemble (4 damage types) and view and body type (8 views) in parallel. Damage is mapped onto parts by mask overlap with impossible pairs removed, and repair-versus-replace rules produce a per-part decision and cost estimate."
    note="Every request crosses every stage, so a slow or failing model anywhere in the chain is felt by the whole assessment." >}}

## One umbrella repo, and every release moved everything

Every model API I inherited was a synchronous Flask app running under uWSGI and started by bash scripts. They were held together by an "umbrella" repository that pulled each model API in as a git submodule (a pointer from one repository to a commit in another), tracked by branch, plus a Flask orchestrator that fanned each request out to the models.

The costs showed up in three places. Releasing meant moving submodule pointers across repositories: in my first six months I made at least nine commits that did nothing but keep those pointers aligned. One deployable unit coupled every model, so no model could be released or scaled on its own. And the synchronous workers blocked on GPU inference and on the HTTP calls between services, so a worker waiting on a slow model could do nothing else.

I did not start by rewriting. For the first few months I made the old stack hold up: async improvements to the old orchestrator, blob listing taken out of the request path, and timing for each phase of a request. One fix showed how fragile the setup was. Logs were going missing or appearing twice, because uWSGI forks its workers after the code is imported and the log exporter's background thread does not survive the fork. The fix was one logger per process. Release 3.0 shipped on that stack in February 2024.

## No big bang: one service at a time, behind the same contracts

The obvious alternative was a clean rewrite, built alongside the old platform and switched over in one go. I rejected it because nothing would ship until everything did, and both regions were taking releases throughout. Instead each service moved on its own, behind the same request and response contracts, so its callers never knew which framework answered them.

I chose FastAPI over an async flavour of Flask such as Quart for Pydantic validation at the boundary and OpenAPI documentation for free. Every service ended up with the same shape: Pydantic v2 contracts, Gunicorn running Uvicorn workers behind nginx, and model inference in a thread pool, so the event loop (the single thread that juggles all of a service's open requests) stays free while the GPU works.

The image-quality service went first, in early 2024. Parts followed in November, the damage models and the orchestrator in early 2025, and the annotation tooling last, in April 2025. In all, 10+ APIs across 8 repositories moved from Flask and uWSGI to async FastAPI.

Not every move was invisible. After the disjoint-panel model moved, its results no longer matched the CV team's reference outputs. The new pipeline resized images, applied thresholds, aggregated scores and masked its input differently. I generalised the shared pipeline until the results were back in line. The lesson was that in a computer-vision service, preprocessing is part of the model. Change the framework without carrying the preprocessing over exactly, and you have changed the model.

## Untangling the umbrella, in two moves

The first step, in April 2024, was the smaller one: I removed the git submodules and committed every model API's code directly into the umbrella repository. Builds no longer depended on token-authenticated pointers into other repositories, and the pointer-juggling commits stopped. But it was still one repository and one deployable unit, and that kept the coupling: no model could be released or scaled on its own.

The second step came once the services were on FastAPI. Between January and March 2025 I moved the damage code into its own repository, created a new repository for the orchestrator, and cut the umbrella down to a single service for outline, view, body type, missing parts and tyre damage.

Each service then got its own pipeline in Azure DevOps: build a Docker image, push it to a container registry, and deploy a Helm release (a versioned package of Kubernetes settings) to GPU nodes on AKS, Azure's managed Kubernetes. I wrote the first of these pipelines for 6+ services between December 2024 and April 2025, each with its own version and its own release branches for the two regions, and later moved them to a new cluster and a self-hosted build agent pool. By the end there were no git submodules left, and each service released on its own schedule: parts went from 3.0 to 4.8, damage from 2.0 to 4.8, image quality from 0.3 to 2.5, and the repair rules from 2.5 to 3.4.

{{< fig n="2" src="fig-2-untangle.svg" wide="true"
    title="From an umbrella repo to independently released services"
    lead="Two moves: first remove the submodules, then give each service its own repository and pipeline."
    alt="Before: one umbrella repository pulled in the damage, parts, outline, view, body-type and other model APIs as git submodules, alongside a Flask orchestrator; one release meant moving submodule pointers in several repositories. After: five services (image quality, parts, damage, outline and view, orchestrator), each with its own pipeline that builds a Docker image, pushes it to a registry and deploys a Helm release to GPU Kubernetes on two regional release lines. Timeline: first service on FastAPI in March 2024, submodules removed on 17 April 2024, code split into its own repositories from January to March 2025, last service migrated and a pipeline per service by April 2025."
    note="No step needed every service to move at once, which is why releases to both regions never had to pause." >}}

## Return what you have, and say what failed

Before the orchestrator sees a photo, the image-quality service decides whether it is worth analysing. Over the releases I shipped, its image-type classes grew from 2 to 9. It checks blur, brightness and resolution, enhances borderline photos, validates the zoom against 24 reference templates, and flags photos taken of a screen.

The heart of the rebuild was a new orchestrator, which takes a vetted photo and runs the models in the right order. I wrote it as a small dependency graph over seven model endpoints in three services. The outline model runs first, on its own, because the parts and damage models use the car's contour to restrict their inference, which cuts false positives from other cars in the background. Then parts, damage, view and body type run in parallel. Then, for full-view photos only, and only if parts and view succeeded, tyre damage and missing parts run in parallel too.

The simplest design would have failed the whole request whenever any model failed. I chose partial results instead, because in a seven-model pipeline something is always slow, restarting or failing. Every call is validated against its own response contract; a failure is recorded in a per-service error map, and the successful results are returned anyway. The outline is the one exception and fails fast, because every step after it depends on it. Downstream steps check what they have: if the damage result is missing, the damage-to-part mapping is skipped rather than crashing.

{{< fig n="3" src="fig-3-orchestrator.svg" wide="true"
    title="The orchestrator's dependency graph, with one service failing"
    lead="What happens when the damage service times out in the middle of a request."
    alt="Step 1: the outline model runs first and fails fast, because the other models need the car's contour. Step 2: parts (89 classes), damage, view (8 views) and body type run in parallel; in this example damage times out. Step 3, for full-view photos only: tyre damage and missing parts run in parallel, because parts and view succeeded. Step 4: mapping damage onto parts is skipped because there is no damage result. The response carries outline, parts, view, body type, tyre damage and missing parts, and an error map entry records which call failed and why."
    note="One failing model costs one part of the answer, not the whole assessment, and the error map tells the caller exactly which part is missing." >}}

The mapping from damage to parts is geometry, not a model, and I ported it into the new orchestrator. Every part and every damage becomes a filled mask, and for each pair the code measures how much of the damage lies on the part and how much of the part is damaged. It uses mask overlap rather than bounding-box overlap because scratches and cracks are thin, and a box drawn around a thin diagonal scratch covers far more of the car than the scratch does. A configuration table then removes physically impossible pairs, such as a dent on glass, a lamp or a tyre, before the repair rules decide what to do with each of the 89 part classes.

One bug showed how much the contracts between services mattered. The image-quality service sometimes enlarged a photo with super-resolution but reported the photo's original size. The orchestrator trusted that size, cropped too much, and returned annotated images that looked zoomed in. I traced it across both services and fixed it by passing the enhanced image's real dimensions along the contract, so the next service never had to guess.

## Four damage models, one container, no shared fate

The damage service was the hardest to serve. It ran four families of models, for cracks, dents, disjoint panels and scratches, several of them ensembles of two segmentation models, all on GPU. The first FastAPI version ran all four in one process, one after another. That was simple, but one model's memory problem became every model's problem, and the four ran in sequence.

I split the service into a master API and four child processes, one per damage family, all in one container image under a process supervisor. nginx sits in front; the master calls the children in parallel over local HTTP and merges their results, with an error message for any damage type that failed. Keeping them in one image meant the damage service still shipped and versioned as one unit, while each model's memory stayed inside its own process.

That created a new failure. The master started quickly, but the children had heavy models to load, so for a while the master could accept requests with nothing ready behind it. I made its startup wait: it polls each child's health endpoint every second, for up to 90 seconds, before it reports itself ready.

Three of the damage types, crack, dent and disjoint, use the same kind of ensemble: a Mask2Former model and a YOLOv8 segmentation model, trained by the CV team, whose masks are combined. Each damage type had carried its own copy of the ensemble code. I replaced the copies with one base class, so each damage type became a 12-line subclass that names its models and settings. In June 2025 I also changed how the ensemble decides what to keep. Previously the final score was the pixel-wise maximum of the two models' confidence maps, and every overlapping contour was returned. Afterwards, the mean confidence of each model inside a contour was averaged, and the contour was kept only if that cleared a threshold set per damage type. Malformed polygons were logged and dropped instead of failing the whole request.

{{< fig n="4" src="fig-4-gpu-serving.svg" wide="true"
    title="One container, one process per damage model, one shared ensemble"
    lead="Isolation for the failures; a base class for the common change."
    alt="Top: nginx and a master API sit in front of four child processes, one each for crack, dent, disjoint and scratch, each an isolated process. The master waits for every child's health check before taking traffic; if one model fails, the problem stays in its process and the master returns the other damage types and names the one that failed. Bottom: a base ensemble combining Mask2Former and YOLOv8-seg keeps the overlap of both models' masks and keeps a contour only if mean confidence clears the damage threshold; crack, dent and disjoint are each a 12-line subclass of it."
    note="Adding a damage type that fits the ensemble became a 12-line subclass instead of another copy of the ensemble code." >}}

## Builds that compile the same way every time

GPU images were their own source of trouble. Mask2Former depends on a compiled CUDA extension, custom GPU code that has to be built against the exact CUDA and PyTorch versions in the image, and Detectron2 has to be built from source with pinned build tools. CUDA versions and compiled extensions had drifted from service to service. I standardised the GPU images on CUDA 12.6 and Python 3.11, and prebuilt the extension into wheels (Python's format for packaged binaries) that are baked into the image, so the damage service stopped compiling it at build or start-up. I never measured the build-time saving, so I can't quote one.

Release management was the other half of keeping production steady. Each release got its own versioned folder of model weights, each service checked at start-up that its weights existed, and every response carried the API version that produced it. Fixes reached both regional release lines through tags and hotfix branches. In October 2026, for example, a bug in the orchestrator's final categorisation step was fixed, shipped in version 4.1.1 and back-ported to the production line through a hotfix branch on the same day.

## Better labels in, better models out

The models could only be as good as their labels, drawn by people as polygons on photos. I took over the annotation tooling in November 2023 and owned it from then on. It does three jobs. It pre-labels new images by sending them through the orchestrator and converting the predicted polygons for parts, damage and the car's outline into LabelMe files, so annotators correct labels instead of drawing every one from scratch. It runs sanity checks over a folder of finished labels. And it scores how much correction each model's pre-labels needed.

The sanity checks were the part I changed most. I rewrote the existing checks as configuration-driven classes and added new ones: for image data embedded in label files, for damage names written in full instead of shorthand, for polygons with fewer than three points, and for 424 invalid part-and-damage label combinations, which are now stripped automatically. Seven automated checks in all either fix a problem or flag it, and each run ends with corrected files and an issue log. The correction score compares each model's pre-label with the annotator's final polygon using IoU (intersection over union, a 0-to-1 measure of how much two shapes overlap), so the CV team could see, model by model, how much human fixing its output needed.

{{< fig n="5" src="fig-5-data-quality.svg" wide="true"
    title="The annotation data-quality loop"
    lead="Current models pre-label; checks and scores keep the labels honest."
    alt="The current models pre-label new images through the orchestrator, exported as LabelMe files. Annotators correct the labels, editing polygons instead of drawing them all. Seven automated sanity checks fix or flag each problem, stripping 424 invalid part-damage labels. Correction scoring compares each pre-label with its corrected label using IoU, showing how much fixing each model's output needs. The CV team trains the next models using the corrected labels, and new weights are released through the services, which loop back to pre-labelling."
    note="The pre-labels came from the same orchestrator the product used, so annotators always started from the current models' output." >}}

## Looking back

The modernisation was less one migration than a series of small ones, each of which left production working. Unchanged contracts let services move one at a time. The split gave each service its own release line. Partial results meant a failing model cost one part of the answer instead of the whole assessment. And process isolation and a shared ensemble class kept the common changes, a new model or a new damage type, small and local. None of it required releases to stop.

The thing I would most like to redo is the measurement. I never recorded a before-and-after benchmark of Flask against FastAPI. A load-test comparison was run while the damage service was being split into processes, but its results lived behind an external link and never made it into the repository. So the performance benefit of the whole migration is a claim, not a number, and the next migration I run starts with a pinned load profile. I would also add automated tests earlier, since the orchestrator relied on a manual end-to-end harness and promotion from development to QA to release branches. And I would add retries, back-off and circuit breakers to the calls between services.

{{< endnote >}}
**My role.** Owner of serving, orchestration, MLOps and releases for the platform, and sole or primary owner of most of its services. I created the orchestrator and wrote the first Azure DevOps-to-AKS pipelines for these services. The models and their training data were the CV team's: I productionised, served, integrated and ensembled them, and did not train them. Some pipeline YAML was written by a DevOps engineer, and the pipelines reuse a shared template I did not author. The original pre-labelling conversion and correction-scoring algorithm were a teammate's; I refactored, extended and productionised them. Later performance work on the orchestrator and model-level speed-ups were teammates' and are not described here.

**About the numbers.** Counts of APIs, repositories, submodules, endpoints, classes and release versions come from git history, tags and code. The 12-line subclass, the 90-second health wait and the CUDA and Python versions are as written in the code and configuration. The 424 label combinations are the list the sanity check strips automatically. No latency, throughput or volume figures are quoted, because none were recorded.
{{< /endnote >}}
