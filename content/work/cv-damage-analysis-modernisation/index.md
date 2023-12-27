---
title: "Modernising a computer-vision damage-analysis platform"
description: "Moving a multi-model GPU computer-vision pipeline from synchronous Flask to async FastAPI services with a dependency-graph orchestrator, without stopping releases."
date: 2026-12-05
weight: 40
hideMeta: true
ShowToc: true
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
**Role:** owner of serving, orchestration, MLOps and releases · **When:** Sep 2023 – Oct 2026 · **Tracks:** MLOps, Backend, ML Engineering

## Context

An insurance and automotive AI company analyses vehicle photos for insurers and repair workshops. One request runs a chain of computer-vision models:
1. Check and classify each image.
2. Find the car's outline, parts, view and body type.
3. Segment four damage types plus tyres.
4. Map damage onto parts.
5. Decide repair vs replace and estimate the repair cost.

Releases ship separately to two regional deployments. The models are trained by a dedicated CV team. My job was to make them run reliably in production, together.

## Problem

The inherited stack was a set of synchronous Flask/uWSGI APIs tied together by a git-submodule "umbrella" repo.
- **Releases were coupled:** one model change meant releasing everything.
- **Synchronous serving** blocked on GPU work and on calls between services.
- **Hard to evolve:** adding a damage type or a better model meant touching shared code in several places.
- **Builds were brittle:** CUDA versions and compiled extensions differed per service.

All of this had to change **while both regions kept shipping releases**.

## Approach

1. **Service by service, Flask → async FastAPI.** Each service moved to FastAPI with Pydantic v2, served by gunicorn with Uvicorn workers behind nginx. Model inference runs in a thread pool so the event loop stays free for I/O. There was no big-bang cut-over: each service switched when ready.
2. **Break the umbrella.** I replaced the submodule repo with independently versioned services. Each has its own Azure DevOps pipeline (Docker → container registry → Helm → AKS) and its own regional release branches.
3. **An orchestrator with a dependency graph.** A new orchestration service fans out across seven model endpoints in three services:
   - the outline first;
   - then parts, damage, view and body type concurrently;
   - then the stages that depend on them.

   It returns **partial results with a per-service error map** instead of failing the whole request, and maps damage masks onto 89 part classes geometrically.
4. **GPU serving built for change.** The damage service runs nginx, a master API and four health-gated child model processes, so one model's memory problem doesn't take the others down. A shared ensemble base class fuses model outputs; adding a new damage type became a 12-line subclass.
5. **Reproducible builds.** I standardised the base images (CUDA 12.6, Python 3.11) and built prebuilt wheels for a compiled CUDA extension, so images stopped compiling it on every build.
6. **Data quality for the CV team.** Annotation tooling pre-labels images with current models, runs seven sanity checks (it auto-removed 424 invalid label combinations), and scores annotator corrections by IoU against model output.
7. **Release management.** Versioned weight stores, tags and hotfixes on both regional lines.

## Architecture (generic)

```mermaid
flowchart LR
    CL["Client app"] --> GW["API gateway"]
    GW --> IQA["Image-quality service<br/>type · blur/brightness · enhance · zoom checks"]
    IQA --> OR["Orchestrator (async FastAPI)<br/>dependency graph · partial results ·<br/>per-service error map"]
    OR --> O["Outline model"]
    O --> FAN{{"concurrent fan-out"}}
    FAN --> PA["Parts segmentation"]
    FAN --> DA["Damage ensemble<br/>(4 types)"]
    FAN --> VW["View / body type"]
    PA --> MAP["Mask-based damage → part mapping<br/>(89 part classes)"]
    DA --> MAP
    VW --> MAP
    MAP --> RR["Repair-vs-replace rules +<br/>cost estimation"]
    subgraph Serving["Each model service on GPU AKS (own Helm release, own pipeline)"]
        NG["nginx"] --> MA["master API"] --> CP1["child model process"] & CP2["child model process"] & CP3["…"]
    end
```

## My role

- Owner of integration, serving, orchestration, MLOps and releases. Sole or primary owner of most of the services. Creator of the orchestrator and of the first Azure DevOps → AKS pipelines for these services.
- **Not mine:** model training and datasets (the CV team); some pipeline YAML (a DevOps engineer); later performance work on the orchestrator and some model-level speed-ups (teammates).

## Results

| Result | Value | Evidence |
|---|---|---|
| Migration | 10+ APIs across 8 repositories moved from Flask/uWSGI to async FastAPI | Git |
| Decoupling | Submodule umbrella replaced; 0 git submodules left; each service released independently | Git |
| Orchestration | 7 model endpoints across 3 services in one dependency graph; partial results on failure | Code |
| Extensibility | New damage type = a 12-line subclass of the ensemble base | Code |
| Coverage growth | Part classes 52 → 89; image-quality classes 2 → 9 | Code |
| Releases owned | Parts 3.0 → 4.8 · Damage 2.0 → 4.8 · Image quality 0.3 → 2.5 · Repair rules 2.5 → 3.4 | Tags |
| Data quality | 7 automated annotation checks; 424 invalid label combinations removed | Code + run output |
| Models served | 10+ CV models (Mask2Former, PointRend, YOLOv8-seg, MaskDINO, EfficientNetV2 and others), trained by the CV team | Code |

No latency, throughput or volume figures are quoted. A Flask-vs-FastAPI benchmark was not recorded, which is the main thing I would do differently.

## Stack

Python · FastAPI · Pydantic v2 · gunicorn / Uvicorn · nginx · PyTorch · Detectron2 · Mask2Former · MaskDINO · YOLOv8 · OpenCV · Shapely · Docker (CUDA 12.6) · Azure Container Registry · Helm · AKS (GPU) · Azure DevOps · Application Insights · Azure SQL

## Lessons

- **Migrate one service at a time behind stable contracts.** Releases never stopped, because no step required all services to move together.
- **Partial results beat all-or-nothing.** In a seven-model pipeline something is always slow or failing. Returning what succeeded, with an error map, kept the product usable.
- **Isolate GPU models in health-gated processes.** Memory problems stay local, and health checks gate traffic.
- **Make the common change cheap.** The ensemble base class turned "add a damage type" from a cross-cutting edit into a small subclass.
- **Benchmark before you migrate.** The modernisation was right, but without a recorded before/after benchmark its performance benefit is a claim, not a number. The next migration starts with a pinned load profile.
