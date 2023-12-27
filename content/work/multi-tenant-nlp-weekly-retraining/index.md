---
title: "Multi-tenant NLP on SageMaker with weekly retraining and in-graph beam search"
description: "As sole ML engineer: multi-tenant NLP on AWS SageMaker with weekly automated retraining, tenant-isolated classifiers and seq2seq autocomplete with in-graph beam search."
date: 2026-12-05
weight: 50
hideMeta: true
ShowToc: true
results:
  - "5 ML products live; 3 retrained weekly, no manual steps"
  - "Autocomplete 2–4 s → 30–90 ms per sentence (design doc)"
stack:
  - "TensorFlow"
  - "Amazon SageMaker"
  - "ECS Fargate"
  - "EventBridge"
  - "CloudFormation"
cover:
  image: "og.png"
  alt: "Multi-tenant NLP on SageMaker with weekly retraining and in-graph beam search"
  relative: true
  hidden: true
---
**Role:** sole ML engineer · **When:** 2019 – 2022 (platform hardening and redesigns Dec 2020 – Feb 2022) · **Tracks:** ML Engineering, MLOps

## Context

An ASX-listed SaaS company sells facilities-management software across Australia and Europe. Staff type free-text work orders all day. Three ML features help them: **autocomplete** for the description, **job-template suggestion** (over 1,000 classes), and **supplier recommendation**. The platform serves hundreds of tenants in two AWS regions, with data that changes every week.

## Problem

When I took over production in December 2020, the ML stack worked but was fragile:
- **Weights lived in git and inside images:** a 1.22 GB repository.
- **Retraining only fine-tuned** on a vocabulary frozen in 2019, so new words and new tenants were never learned.
- **The Australian extraction job read the European credentials,** so models trained on one region's data only.
- **Data uploads fired several training jobs at once.** Unpinned libraries broke training without warning.
- **Template and supplier models were a zoo of 15 per-tenant models** that could not learn new tenants. One shared model underfit. Training on all data with oversampling needed more than 50 GB of RAM.
- **Autocomplete called the model once per word from a Python loop:** 2–4 seconds per sentence, with no clean stop.

## Approach

1. **A weekly, event-driven retraining pipeline** per model, defined in CloudFormation across both regions:
   - An EventBridge schedule starts an ECS Fargate extraction that streams both regional PostgreSQL databases to S3.
   - A sentinel object (and an S3 prefix filter) means each refresh starts exactly one training job.
   - A Lambda launches SageMaker GPU training; a second Lambda creates or updates the serving endpoint.
2. **Self-contained model artefacts.** Weights, tokenizer, encoders and training history ship together. Training is full-history every week, which removed train/serve vocabulary skew and let new tenants appear automatically.
3. **Stabilise first.**
   - Merged 62 PRs in four months (about 30 in two days).
   - Moved 179 model binaries out of git into S3 artefacts (1,223 MB → 7.2 MB).
   - Pinned TensorFlow, Keras and h5py across 9 images.
   - Fixed the cross-region credential bug and added per-region row-count logs to prove the fix.
4. **Tenant-size grouping for classification.** I replaced the 15-model zoo with 2 volume tiers, then with tenant-size groups: 1k / 10k / 50k samples plus dedicated models for the largest tenants.
   - Every model is capped at ≤300 classes, which removed the >50 GB RAM requirement.
   - At serving time the router picks the tenant's group model and **masks the softmax** so each customer only sees its own templates and suppliers (top-4 with confidences).
5. **Autocomplete as sequence generation.**
   - Every prefix of every historical sentence became a training pair, so the model learns to finish sentences rather than chain words. I adapted a standard GRU encoder-decoder with Bahdanau attention.
   - I wrote **beam search (width 4) in TensorFlow graph ops**: tensor arrays for back-pointers, per-beam state gathering and shape-invariant loops. It is exported in the SavedModel signature next to greedy and temperature decoders, so serving makes one call with no Python decode loop.
6. **Research to production in a day.** An R&D repo (Colab + Flask) fed the SageMaker containers directly. Eight traced changes reached production the same or the next day.

## Architecture (generic)

```mermaid
flowchart LR
    EB["EventBridge<br/>weekly schedule"] --> FG["ECS Fargate<br/>SQL extract (AU + EU Postgres)<br/>clean · group tenants · tokenise"]
    FG --> S3[("S3<br/>training data + sentinel")]
    S3 -->|"prefix filter:<br/>one trigger per refresh"| L1["Lambda: start training"]
    L1 --> TR["SageMaker training<br/>(GPU)"]
    TR --> ART[("model.tar.gz<br/>weights + tokenizer + encoders")]
    ART --> L2["Lambda: create / update endpoint"]
    L2 --> EP["SageMaker endpoint<br/>nginx → gunicorn → Flask<br/>(BYO container)"]
    APP["SaaS app"] --> APIGW["API Gateway<br/>/sentence /template /supplier"] --> EP
    EP --> RT{"Tenant router"}
    RT --> G1["Group model 1k"]
    RT --> G2["Group model 10k"]
    RT --> G3["Group model 50k"]
    RT --> GD["Dedicated models"]
```

```mermaid
flowchart LR
    P["Typed prefix"] --> ENC["GRU encoder"] --> DEC["Attention decoder"]
    DEC --> BS["In-graph beam search (w = 4)<br/>back-pointers in tensor arrays"]
    BS --> OUT["Ranked completions + confidences<br/>(+ greedy and temperature variants)"]
```

## My role

- The only ML engineer. I designed and built the ML platform end to end: models, data extraction, SageMaker training and serving containers, retraining orchestration, CloudFormation, Jenkins pipelines and releases.
- Worked with DevOps engineers (CI, releases, instance sizing) and a data/product stakeholder. A data engineer's SQL change and a memory investigation triggered the classification redesigns.

## Results

| Result | Value | Evidence |
|---|---|---|
| Live ML products | 5 (autocomplete, template classification, supplier recommendation, duplicate detection, conversational assistant) | Owner-confirmed |
| Retraining | 3 services retrained weekly on full AU + EU history, no manual steps | Pipeline config |
| Repo hygiene | 1,223 MB → 7.2 MB; 179 binaries moved to S3; 9 images pinned | Git |
| Stabilisation | 62 PRs merged in 4 months | Git |
| Classification design | 15 models → 2 tiers → tenant-size groups; ≤300 classes per model; >50 GB RAM need removed | Code + design doc |
| Autocomplete latency | Per call 200–300 ms → 1–3 ms; per sentence 2–4 s → 30–90 ms (worst case) | Design-doc measurement in development |
| Delivery speed | Research → production same or next day in 8 traced cases | Git |

No production accuracy, acceptance rate or business metric is quoted: none were recorded.

## Stack

Python · TensorFlow 2 / Keras (`tf.function`, `tf.TensorArray`, SavedModel, TextVectorization) · Amazon SageMaker (training, BYO containers, endpoints) · ECS Fargate · EventBridge · S3 · Lambda · API Gateway · CloudFormation · ECR · Jenkins · Docker · nginx · gunicorn · Flask · PostgreSQL · imbalanced-learn · scikit-learn

## Lessons

- **Ship the tokenizer with the model.** Most "the model got worse" bugs were vocabulary skew, not modelling.
- **Group tenants by size, then isolate at serving time.** It is cheaper than per-tenant models and safer than one shared model.
- **Put decoding in the graph.** Moving beam search out of Python removed seconds of latency and made the endpoint stateless.
- **Validate honestly.** Oversampling before the train/validation split made accuracy look better than it was. Today I would use a time-based hold-out.
- **Measure impact, not only latency.** There were no acceptance-rate or usage metrics, and no drift monitoring. Those are the first things I would add now.
