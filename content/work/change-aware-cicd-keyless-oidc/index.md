---
title: "A change-aware CI/CD engine and keyless delivery that a whole company adopted"
description: "A config-driven, change-aware build engine adopted across a company, plus keyless SSO and GitHub OIDC delivery on AWS."
date: 2026-12-05
weight: 30
hideMeta: true
ShowToc: true
results:
  - "Adopted by 14 repos, 6 product lines, 19 engineers"
  - "10 repos × 7 environments deploy with no stored AWS keys"
stack:
  - "GitHub Actions"
  - "OIDC"
  - "AWS CodePipeline"
  - "Terraform"
  - "Docker"
cover:
  image: "og.png"
  alt: "A change-aware CI/CD engine and keyless delivery that a whole company adopted"
  relative: true
  hidden: true
---
**Role:** author and owner · **When:** build engine Mar 2023 – Dec 2024; keyless identity Dec 2022 – Jul 2026; GitHub Actions + OIDC migration Aug 2025 – Jul 2026 · **Tracks:** DevOps / Platform, MLOps

## Problem

A small engineering organisation shipped several AI products on AWS, each with separate dev, QA, staging and production accounts. Most repos were monorepos holding many Lambda functions and container images (APIs, data jobs, ML pipelines).

- **Builds were hand-written per repo.** Every pipeline rebuilt every image. Adding a Lambda meant editing Bash. Some frontends were deployed by stopping a process and rebuilding on the server.
- **Merged pull requests deployed nothing, silently.** The pipeline diffed the build commit to find changes, and a merge commit's own diff is empty.
- **Later, the company moved to GitHub** while its own security baseline forbade long-lived AWS access keys. CI needed to deploy to many accounts without storing a single key.

## Approach

### Part 1: one config-driven build engine
- One Bash + yq/jq deployer, driven by a `buildconfig.yml` in each repo. Each entry declares an image or function, its Dockerfile, the environments it may deploy to, build frequency, pre-build commands, build arguments (via envsubst) and target platforms.
- **Change detection across every merge parent**, not only the merge commit. This closed the silent "merge deployed nothing" gap.
- Build → tag with the short SHA and `latest` → push to ECR → either publish a new Lambda version and move the environment alias, or stop at "image only" for ECS, SageMaker and EC2 consumers.
- **Clear ownership split:** Terraform owns functions, aliases, IAM and pipelines; the engine owns only code versions (Terraform ignores image and version drift). Rollback is moving an alias back.

### Part 2: keyless access for people and pipelines
- **People:** IAM Identity Center permission sets with 8-hour sessions whose policies explicitly deny creating IAM users and access keys.
- **Pipelines:** a GitHub OIDC provider and deploy roles trusted only for a named repo **and** a named GitHub environment, with 1-hour sessions. GitHub environments (`<env>-<region>`) and their variables are written by Terraform. Production is limited to the main and release branches.
- **An account security baseline** applied by one account-vending root: default EBS encryption, IMDSv2 required, S3 and snapshot public-access blocks, a password policy.
- **The engine ported to GitHub Actions** as a reusable script library: build once, push per environment, Lambda alias / ECS / CodeDeploy / CloudFront deploys, and a post-deploy database-migration gate that fails the pipeline if the migration Lambda errors.
- Scheduled self-hosted runners (on 50 of 168 hours a week) keep images in the Docker daemon between build and push jobs.
- **Roll-out:** pilot on one product (12 days from first runner commit to first production workflow), then the data-science pipelines, then the main SaaS backend and frontend.

## Architecture (generic)

```mermaid
flowchart LR
    subgraph Repo["Monorepo"]
        CFG["buildconfig.yml<br/>(entries: image/function, envs,<br/>frequency, platforms, args)"]
        SRC["Service folders"]
    end
    G["Merge to env branch"] --> CD["Change detection<br/>diff build commit + every merge parent"]
    CFG --> CD
    CD -->|changed entries only*| B["docker buildx<br/>(multi-arch optional)"]
    B --> ECR[("ECR<br/>:sha7, :latest")]
    ECR --> L["Lambda: publish version<br/>→ move env alias"]
    ECR --> IO["Image only<br/>(ECS / SageMaker / EC2 pick up)"]
    TF["Terraform<br/>functions · aliases · IAM · pipelines"] -.->|owns shape| L
```
\* when the entry's build frequency is "on change" (see caveats).

```mermaid
flowchart LR
    GH["GitHub Actions job<br/>environment: prod-eu-west-2"] -->|"OIDC token<br/>sub = repo:org/app:environment:prod-eu-west-2"| STS["AWS STS"]
    STS -->|"trust policy matches<br/>repo AND environment"| ROLE["Deploy role (1 h)"]
    ROLE --> DEP["Build once → push per env →<br/>Lambda alias / ECS / CloudFront"]
    DEP --> MIG["Post-deploy migration gate"]
    HUM["Engineers"] -->|"SSO, 8 h"| PS["Permission sets<br/>deny IAM-user and access-key creation"]
```

## My role

- Sole author of every version of the build engine, and of the commit that brought it into each adopting repo.
- Owner of the keyless-identity work, the account baseline and the CI/CD + IAM side of the GitHub migration (the organisation-wide source move was a company decision).
- Teammates onboarded their own services by editing config. That was the point.

## Results

| Result | Value | How measured |
|---|---|---|
| Adoption | 14 repos across 6 product lines | Git: engine present in each |
| Self-service | 19 teammates onboarded services through 91 config-only commits | Git |
| Change-aware builds | A one-component change rebuilt 1 of 12 images in an ML monorepo | Structural (build config + diff) |
| Deploy cadence | ≈28 automated dev deploys a month on one SaaS backend (1,099 merges over 39 months, each triggering a deploy) | Git (proxy) |
| Keyless CI | 10 repos × 7 account-environments deploy with no stored AWS keys | Terraform + workflow config |
| Runner hours | Self-hosted runners scheduled on 50 of 168 hours a week (~70% fewer than always-on) | Configured schedule |

**Honest caveats.** Build wall-clock times were never benchmarked, so this page makes no build-time claim. From the third version, the default build frequency was "always", so change-only builds had to be switched on per entry. Copies of the engine drifted into 13 variants. The GitHub Actions port dropped change detection and multi-arch builds. Some application repos stayed on the old pipelines, and some new workflows covered dev and staging only.

## Stack

Bash · yq / jq / envsubst · Docker buildx + QEMU · AWS CodeBuild / CodePipeline · ECR · Lambda versions and aliases · GitHub Actions · GitHub OIDC · IAM Identity Center · Terraform (+ GitHub provider) · EC2 self-hosted runners · CodeDeploy · CloudFront

## Lessons

- **Make the right thing the easy thing.** Adoption came from "edit one YAML file", not from a mandate.
- **Package, don't copy.** Copied scripts drift. Next time the engine ships as a versioned action or package with a changelog.
- **Defaults are policy.** A default of "always rebuild" quietly turned off the main benefit. Pick defaults deliberately and document them.
- **Measure what you will want to claim.** Record build durations from day one; structural proxies are weaker evidence.
- **Keyless forces good environment design.** Scoping a role to repo **and** environment made us define environments properly, which also made production gating simple.
- **Pilot, then roll out.** One small product first surfaced runner and permission issues cheaply.
