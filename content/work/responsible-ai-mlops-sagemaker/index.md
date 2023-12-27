---
title: "Responsible-AI MLOps on SageMaker for a police safeguarding model"
description: "A SageMaker platform that trains, promotes, serves and monitors a police safeguarding model, with bias and SHAP-drift monitoring and one-step rollback."
date: 2026-12-05
weight: 10
hideMeta: true
ShowToc: true
results:
  - "4 monitors: data quality, model quality, SHAP drift, bias"
  - "Promotion across 4 AWS accounts with one-step rollback"
stack:
  - "Amazon SageMaker"
  - "Clarify"
  - "Step Functions"
  - "ECS Fargate"
  - "Terraform"
cover:
  image: "og.png"
  alt: "Responsible-AI MLOps on SageMaker for a police safeguarding model"
  relative: true
  hidden: true
---
**Role:** architect of the ML platform and hands-on author of its MLOps layer · **When:** Oct 2022 – Apr 2025 · **Tracks:** MLOps, Responsible AI

## Context

A UK responsible-AI company builds a risk-scoring product that helps police safeguarding teams prioritise child-exploitation cases. The product is public: a GOV.UK case study states that its risk algorithms run on AWS SageMaker under a monitoring and governance framework for accuracy and fairness drift. This page describes the platform I built for that framework, with no data, features or operational details.

## Problem

In late 2022 the model (a classical classifier with SHAP explanations, built by the data-science team) was trained in notebooks. It was served by an endpoint that accepted one JSON row at a time. There was:
- no monitoring of data quality, model quality, explanation drift or bias;
- no safe way to promote a model across the product's four AWS accounts, and no fast way back;
- one Terraform state per account mixing frontend, backend, ETL and data-science resources.

For a model used in child safeguarding, "we retrained it and it seems fine" is not acceptable. Every change needs a gate, an audit trail and a rollback.

## Approach

1. **One inference container for every consumer.** I rewrote the inference handlers to accept JSON, JSON Lines and CSV, in single and batch mode, with SHAP output. The same container now served the application, batch scoring and the monitoring jobs. Packaging the feature scaler inside the model artefact removed a train/serve skew. A positive-class scoring bug was fixed along the way.
2. **A containerised training pipeline with a gate.** Twelve container images run as ECS Fargate tasks, chained by Step Functions task tokens: dataset → preprocessing → multi-algorithm hyperparameter search → evaluation → a minimum-AUC check → model registry. The check is a smoke test; quality thresholds are set by the data-science team.
3. **Nightly scoring on per-run endpoints.** Each run creates the endpoint, attaches monitoring, scores, stops monitoring and deletes the endpoint, including on failure. The per-run pattern existed before me. I re-architected it, made teardown failure-safe and right-sized the instance (ml.m5.xlarge → ml.t2.medium).
4. **A four-monitor governance suite** on SageMaker Model Monitor and Clarify:
   - data quality;
   - model quality, against ground truth uploaded hourly;
   - SHAP feature-attribution drift;
   - bias on protected attributes.

   Monitoring an endpoint that exists only during the nightly run took care: inference IDs on every record, ground truth on an hourly cadence, and schedules created and torn down on hour boundaries. Explainability jobs were sized by volume (from a fixed 8 instances to 1 per 20,000 samples).
5. **Cross-account promotion with rollback.**
   - Artefacts move staging → production through S3 replication. A Lambda waits out a 120-second buffer, verifies the manifest, backs up the current model and registers the new one.
   - A rollback Step Function restores the previous model in one step.
   - A parameter-store switch (NEW/OLD) reverts the whole platform to the legacy model **without a deploy**.
6. **Fail loudly, clean up always.** Import-safe task wrappers, Retry/Catch handlers that delete endpoints and monitoring schedules, and SNS alerts to the data-science channel.
7. **Infrastructure as code across four accounts** in Terraform. ML infrastructure was later carved into its own state (moving 294–309 resources per environment without recreating any). In 2025, orchestration moved to Airflow-launched ECS tasks to match the team that operated it.

## Architecture (generic)

```mermaid
flowchart TB
    subgraph Train["Training (staging account)"]
        SF1["Step Functions"] --> T1["Fargate: dataset"] --> T2["Fargate: preprocess"] --> T3["Fargate: HPO"] --> T4["Fargate: evaluate"]
        T4 --> GATE{"min-AUC<br/>smoke gate"}
        GATE -->|pass| REG[("Model registry")]
    end
    subgraph Promote["Promotion"]
        REG --> CP["Copy-artifact Lambda"] --> REP["S3 cross-account replication"]
        REP --> PUSH["Push-artifact Lambda<br/>120 s buffer · verify manifest · backup · register"]
        RB["Rollback Step Function"] -.-> PUSH
    end
    subgraph Score["Nightly scoring (production account)"]
        EB["EventBridge schedule"] --> SF2["Step Functions"]
        SF2 --> EP["Create per-run endpoint<br/>(100% data capture)"]
        EP --> MON["Model Monitor + Clarify<br/>data quality · model quality ·<br/>SHAP drift · bias"]
        EP --> BS["Batch scoring"]
        BS --> TD["Stop monitors → delete endpoint"]
        SF2 -->|"Catch"| FH["Teardown + SNS alert"]
        SW["Parameter store switch<br/>NEW / OLD model"] -.-> EP
    end
    PUSH --> EP
```

## My role

- Architect of the ML platform and author of its MLOps layer: the inference handlers, the pipeline containers and orchestration, the 4-monitor suite (~1.8k lines of Python, all mine), the promotion and rollback Lambdas, the switch, failure handling and the Terraform.
- Not mine: the model and its features (data-science team), the monitoring dashboards (data-science team), and the original replication Terraform (co-built with a platform colleague; the Lambda code is mine).

## Results

| Result | Value | Evidence |
|---|---|---|
| Platform shape | 12 container images; 4 AWS accounts; promotion with one-step rollback and a no-deploy kill switch | Code and Terraform |
| Governance | 4 monitors: data quality, model quality, SHAP attribution drift, bias on protected attributes | Code; ran in production (owner-confirmed) |
| Environments | Ran in dev, QA, staging and production | Deploy configuration |
| Right-sizing | Nightly endpoint ml.m5.xlarge → ml.t2.medium; explainability compute from a fixed 8 instances to 1 per 20k samples | Configuration |
| Public context | A GOV.UK case study describes the product's SageMaker algorithms and its accuracy and fairness drift framework | Public source |

No volumes, live AUC or cost figures are quoted: they were not recorded in a form I can verify.

## Stack

Amazon SageMaker (training, HPO, Model Registry, endpoints, Model Monitor, Clarify) · Step Functions (task tokens) · ECS Fargate · Lambda · EventBridge · S3 cross-account replication · SSM Parameter Store · SNS · CodePipeline / CodeBuild · Airflow (2025) · Terraform · Python / boto3

## Lessons

- **Responsible AI is an engineering artefact.** Bias and drift monitors, gates and rollback are code; the thresholds are a governance decision. Keep the two separate and visible.
- **Ephemeral endpoints save money but complicate monitoring.** Align schedules, ground truth and teardown deliberately, or the monitors watch nothing.
- **Give operators a way back that needs no deploy.** The NEW/OLD switch turned a model incident into a config change.
- **One container, many consumers** removes a whole class of train/serve and app/batch mismatches.
- **Choose the orchestrator by who runs it.** I moved this pipeline to Step Functions, and later to Airflow-launched tasks when the operating team changed. Both moves were right for their time.
