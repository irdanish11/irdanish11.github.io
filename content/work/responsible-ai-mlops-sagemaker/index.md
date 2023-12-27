---
title: "Responsible-AI MLOps for a police safeguarding model: gated, monitored, reversible"
description: "How I took a public-sector safeguarding model from notebooks to a governed SageMaker platform: a registry gate, bias and SHAP-drift monitoring on an endpoint that lives for one night, and promotion across AWS accounts with one-step rollback."
date: 2026-12-05
weight: 10
hideMeta: true
ShowToc: false
ShowBreadCrumbs: false
results:
  - "4 monitors, including bias and SHAP drift, run in production"
  - "Cross-account promotion with one-step rollback and a no-deploy switch"
stack:
  - "Amazon SageMaker"
  - "Clarify"
  - "Step Functions"
  - "ECS Fargate"
  - "Lambda"
  - "Terraform"
cover:
  image: "og.png"
  alt: "Responsible-AI MLOps on SageMaker for a police safeguarding model"
  relative: true
  hidden: true
---

Some models can be quietly wrong and nobody is much worse off. A risk score that helps police safeguarding teams decide which child-exploitation cases to look at first is not one of them. If its inputs drift, its accuracy slips or it starts to treat groups of people differently, the people who rely on it need to know. And the people who run it need a fast way to undo a bad change. A public GOV.UK case study describes this product's risk algorithms as running on AWS SageMaker under a monitoring and governance framework for accuracy and fairness drift.

When I joined a UK responsible-AI company in October 2022, that framework did not yet exist as code. The model, built by the data-science team, was trained in notebooks. Its endpoint accepted one JSON row at a time. Nothing watched its data, quality, explanations or bias, and there was no safe way to move a new version between the product's AWS accounts, or back again.

I was the architect of the ML platform that trains, promotes, serves and monitors that model, and I wrote most of its MLOps layer myself; the model, its features and its dashboards stayed with the data-science team. This page is about the platform only, and says nothing about the data, the features or the police work beyond the public case study.

{{< stats >}}
{{< stat num="4" label="monitors: data quality, model quality, SHAP drift and bias" >}}
{{< stat num="12" label="container images in the training and scoring pipeline" >}}
{{< stat num="4" label="AWS accounts running the platform, dev to production" >}}
{{< /stats >}}

{{< fig n="1" src="fig-1-platform.svg" wide="true"
    title="The governed ML platform, end to end"
    lead="A simplified view of what this story builds, from training to the nightly run."
    alt="In the staging account, a training pipeline of 12 containers on ECS Fargate feeds a minimum-AUC registry gate and the model registry. Cross-account promotion carries an approved model into the production account, with a one-step rollback beside it. There a nightly scoring run creates an endpoint, uses it and deletes it, guided by a NEW/OLD switch that can revert to the legacy model without a deploy. The run returns scores with SHAP values to the application and feeds four monitors: data quality, model quality, SHAP drift and bias."
    note="Every model change passes a gate, crosses accounts only through a verified copy, and can be undone in one step; every nightly run is watched by four monitors." >}}

## A model nobody could watch

The first problem was mundane, and it blocked everything else. SageMaker Model Monitor, the AWS service I wanted for drift and quality checks, sends its own batches to the model, in CSV or JSON Lines. Our endpoint understood a single JSON row and nothing else, so neither the monitors nor batch scoring could call it.

I could have stood up a second endpoint just for monitoring. I rejected that, because two containers serving one model is how the scores the application sees and the scores the monitors check drift apart. Instead I rewrote the inference handlers so that one container accepted JSON, JSON Lines and CSV, a single row or a batch. Each score came back with its SHAP values: a per-feature breakdown of why the model scored a case the way it did. The application, batch scoring and the monitoring jobs all used that one container, and I wrote the inference contract down in a README so the next change had something to be checked against.

Two bugs came out along the way. Preprocessing scaled the features before training, but the endpoint received raw ones: a train/serve skew, where the model sees different inputs in production from the ones it learned on. I packaged the scaler inside the model artefact, so the model carried its own preprocessing wherever it went. And batch requests had been returning the probability of the wrong class. The fix was a single index.

## Monitoring an endpoint that lives for one night

Scoring was a nightly batch, so the endpoint was created for each run and deleted afterwards. That pattern was already in place when I arrived, and it kept the model from costing money while it sat idle. It also clashed with Model Monitor, which assumes an endpoint that stays up. Monitoring schedules run hourly, their executions only start near the top of the hour, and SageMaker will not delete an endpoint that still has an active schedule.

The easy alternative was an always-on endpoint: simple to monitor, but paying around the clock to serve one batch a night. I kept the per-run endpoint and choreographed the monitors around it. Each run creates the endpoint with data capture on for every request, then starts the schedules. Every record it scores carries an inference ID, so captured predictions can later be joined to ground truth, which is uploaded every hour. After scoring, the run waits for the hour boundary, waits for each monitoring execution to start (giving up after 20 minutes) and to finish, deletes the schedules, and only then deletes the endpoint.

{{< fig n="2" src="fig-2-nightly-run.svg" wide="true"
    title="One night in the life of a per-run endpoint"
    lead="The monitors had to be fitted around an endpoint that is deleted after every run."
    alt="The nightly run creates the endpoint with data capture on every request, starts the four hourly monitors, scores in batches with an inference ID on every record, waits for the hour boundary so each monitor run starts and finishes, then deletes the schedules and the endpoint. Ground truth is uploaded every hour and joined by inference ID. If any step fails, a catch handler deletes the endpoint and its schedules and alerts the data-science team."
    note="Steps 4 and 5 are the price of not paying for an always-on endpoint: monitoring and per-run serving had to be designed together." >}}

On top of that choreography sat four monitors, about 1,800 lines of Python that I wrote. The first checks data quality against a baseline built from the training data. The second checks model quality by comparing predictions with ground truth. The third watches for drift in SHAP attributions, an early sign that the model is leaning on different inputs, before any labels arrive to confirm it. The fourth uses SageMaker Clarify to measure bias on protected attributes, which are set in configuration rather than in code. Bias checks before and after training could also be run by hand on a day's data.

## The day a contract change broke production

I first wired monitoring into the nightly job inside the application's own repository, next to the code that created and deleted the endpoint. It had a rough start. In December 2022 the monitoring hooks in that path were switched off as a safety measure while the teardown conflict was being fixed. The integration was merged again in January 2023 and rolled back two days later. Anyone reading that repository's history alone would conclude that monitoring never ran.

On 20 January 2023 something worse happened. A change I was making across two repositories, the model's new response format (a score plus its SHAP values) and a move in where feature scaling happened, reached production with its two halves out of step, and production predictions broke. I had already reverted the monitoring wiring; I then rolled the caller back with hotfix pull requests, and predictions were restored the same day.

I took two lessons from that day. The inference contract needed a version, so that a new response format could not surprise an old caller. And monitoring did not belong in the scoring path of the application, where its problems became the application's problems. So I split the monitoring code into start and stop entry points driven by configuration, and moved it into the ML pipeline. From 2023 the nightly scoring workflow itself started the monitors after creating the endpoint and stopped them before deleting it, as Figure 2 shows. That is how monitoring ran in production, even though the application repository shows it switched off. The monitoring code later became one of the pipeline's container images.

## A gate that only stops broken models

Training ran by executing a notebook headlessly on a notebook instance that switched itself off in its last cell. That made every retrain hard to reproduce, with no clean path between accounts. In 2023 I broke the workflow into container images on ECS Fargate (serverless containers), chained by AWS Step Functions: build the dataset, preprocess, run a hyperparameter search across several algorithms, evaluate, then gate. Counting the Lambda images for endpoints and promotion, the pipeline came to 12 images.

The obvious alternative was SageMaker Pipelines end to end. I chose Step Functions because the stages were already Docker images with their own dependencies, and the scoring step was allowed up to 12 hours. Each stage runs with a task token, a handle the workflow hands to the container so that the container itself reports success or failure. SageMaker kept what it does well: the hyperparameter search, the model registry, endpoints and monitoring. Evaluation still uses a small SageMaker Pipeline to apply the gate and register the model.

The gate registers a new model only if its ROC-AUC is at least 0.30. That number looks alarming until you know what it is for. It is a smoke check that stops a broken model from reaching the registry, not a quality bar. The data-science team owned the quality thresholds and the training report. I built the mechanism; they decided what good enough meant, and keeping that line visible mattered more than a stricter-looking number.

{{< fig n="3" src="fig-3-training-gate.svg" wide="true"
    title="Twelve containers and a gate that only stops broken models"
    lead="Step Functions runs each stage as a container and waits for it to report back."
    alt="Step Functions starts each training stage as a container on ECS Fargate and waits on its task token: build dataset, preprocess, hyperparameter search, evaluate. The gate registers the model only if ROC-AUC is at least 0.30, a smoke check; quality thresholds belong to the data-science team. A model that fails the gate is not registered and the registry is unchanged. Import-safe wrappers make even a container that crashes on start report failure."
    note="The gate is engineering; the threshold that defines a good model is governance, and it stayed with the data-science team." >}}

I also wanted failures to be loud and tidy. A container that crashed while importing its code never called back, and the workflow would wait on its token until it timed out, so I wrapped every task so that even an import error reports failure. Lambda steps retry, and every branch of the scoring workflow has a catch handler that deletes the endpoint and any monitoring schedules, then fails the run and alerts the data-science team. Without that, an endpoint left behind by a failed night would simply have kept costing money. Later I packaged the workflows as a reusable Terraform module, so each new deployment got its own copy rather than a hand-edited one.

## Staging never writes into production

Training ran in the lower accounts, and production was only ever meant to receive finished models. The quick way to promote would have been a role that let staging write straight into production. I rejected it: it gives a less-protected account power over the most protected one, and it leaves nothing for production to check.

Instead, production pulls. In staging, a copy Lambda finds the latest approved model, checks that every artefact and monitoring baseline exists, and writes them with a manifest. S3 replication carries them across to a production bucket. When the manifest lands, a push Lambda in production waits 120 seconds for replication to finish, verifies every file, backs up the live model and only then registers the new one. A rollback workflow restores the backup and removes the newest model in one step. A platform colleague and I built the replication in Terraform together; the Lambda code is mine.

{{< fig n="4" src="fig-4-promotion.svg" wide="true"
    title="Promotion from staging to production, and the ways back"
    lead="Production verifies and backs up before it registers anything."
    alt="In the staging account, a copy Lambda takes the latest approved model from the registry, checks its artefacts, and writes them with a manifest to a staging bucket. S3 replication carries them to a production bucket. In the production account the manifest triggers a push Lambda, which waits 120 seconds for replication, verifies every file, backs up the live model and registers the new one. A rollback workflow restores the backup in one step, and a NEW/OLD switch reverts scaling, monitoring, capture and shipping to the legacy model without a deploy."
    note="Two ways back: the rollback workflow for a bad new model, and the NEW/OLD switch for a bad platform change." >}}

The January incident shaped the last piece. Rolling back then had meant pull requests and deploys. In July 2023 I added a NEW/OLD switch: a single parameter, read at run time, that decides whether the platform scales features for the legacy model, whether monitoring and data capture run, and what gets shipped. Flipping it reverts the whole platform to the legacy model without a deploy, which turns a model incident into a configuration change. The platform reached production the same month, with the training infrastructure removed from the production account.

## Paying for the night, then handing the job back to Airflow

With the platform in place, I went after its running costs, and the per-run endpoint was the obvious first target. I re-architected it and right-sized the instance from ml.m5.xlarge to ml.t2.medium. The explainability jobs had requested a fixed eight instances however much data there was, so I sized them by volume: one instance per 20,000 samples. My first version could ask for zero instances on a small day; the fix, a minimum of one, followed two days later. Right-sizing went both ways. Some pipeline tasks were too small, and I raised them from 256 CPU units and 512 MB to 1,024 CPU units and up to 4,096 MB.

The infrastructure needed the same care. Each account had one Terraform state holding the frontend, backend, data pipelines and data-science resources together, so any ML change risked the rest. From December 2023 I carved the ML infrastructure into its own state with dry-run-first scripts, moving 294 to 309 resource addresses per environment without recreating any. A colleague prepared the production move lists using that tooling.

In 2025 I moved orchestration off Step Functions, back to Airflow. The data-engineering team already ran its pipelines on Airflow, and the ML job depended on what those pipelines produced. Giving the Airflow host scoped permission to launch the ML tasks on ECS put scoring next to the data that fed it, and removed a duplicate layer of Step Functions and scheduler plumbing. Around the same time the data-science team simplified serving to batch scoring inside the container, which retired my endpoint Lambdas. I reviewed and approved that change.

{{< fig n="5" src="fig-5-orchestration.svg" wide="true"
    title="Who runs the nightly job: three homes in three years"
    lead="The orchestrator followed the team that operated it, and sizing followed the workload."
    alt="Late 2022, before: an Airflow job in the application repository created an ml.m5.xlarge endpoint and there was no model monitoring. 2023: Step Functions and ECS Fargate, an ml.t2.medium endpoint, four monitors and catch-and-teardown failure handling. 2025: Airflow, already used by the data-engineering team, launches the ML tasks on ECS with scoped permissions, and the data-science team moved scoring inside the container. Right-sizing went both ways: the nightly endpoint went from ml.m5.xlarge to ml.t2.medium, explainability jobs from a fixed 8 instances to 1 per 20,000 samples, and some pipeline tasks from 256 CPU and 512 MB up to 1,024 CPU and 4,096 MB."
    note="Moving to Step Functions and later back to Airflow were both right for their time: the first made every failure path explicit, the second matched who ran the system." >}}

## Looking back

The main thing I learned is that responsible AI, in practice, is an engineering artefact. Fairness and explainability only became real when they were monitors that ran every night, a gate that every model passed, a verified path into production and a way back that needed no deploy. The thresholds that define a good or a fair model are a different thing: a governance decision, owned by the people accountable for the model. The platform worked best when it kept the two separate and visible. The cheapest way to serve the model, an endpoint that lives for one night, also made monitoring the hardest part, and the two had to be designed together.

There are things I would do differently. I would version the inference contract from day one, with contract tests in CI, so that January's incident could not have happened that way. I would use the model registry's approval status rather than approving every model that passed the smoke gate. With scoring firmly nightly, I would look at batch transform with batch-mode monitoring rather than choreographing schedules around a live endpoint. I would add Terraform checks to CI; our applies were manual. And I would record the numbers as we went: nightly volumes, run times, alert counts and real costs. Without them, this page can describe what the platform did but cannot say how much it saved.

{{< endnote >}}
**My role.** Architect of the ML platform and author of its MLOps layer: the inference handlers, the four-monitor suite (about 1,800 lines of Python, all mine), the pipeline containers and orchestration, the promotion, backup and rollback Lambdas, the NEW/OLD switch, the failure handling, the Terraform and the state-split tooling. Not mine: the model, its features, its hyperparameter design and training report, and the monitoring dashboards, all built by the data-science team; the cross-account replication Terraform, co-built with a platform colleague; the production state-move lists, prepared by a colleague with my tooling; and the 2025 move to in-container scoring, which the data-science team made and I reviewed. The per-run endpoint pattern pre-dates me; I re-architected and right-sized it.

**About the numbers.** Counts (4 monitors, 12 container images, 4 AWS accounts, about 1,800 lines of monitoring code) come from the code, git history and Terraform. Instance types, the 120-second buffer, the 0.30 gate and the explainability sizing are configuration values. That monitoring ran in production is my own account: the application repository shows its first integration switched off, and the monitoring then ran from the ML pipeline. No volumes, live accuracy, alert counts or cost savings are given, because they were not recorded in a form I can verify.
{{< /endnote >}}
