---
title: "A build engine a whole company adopted, and deploys that hold no AWS keys"
description: "How one config-driven build engine spread to 14 repos and 19 engineers at a UK responsible-AI company, and how I then moved people to SSO and pipelines to GitHub OIDC so that nobody needed a long-lived AWS key."
date: 2026-12-05
weight: 30
hideMeta: true
ShowToc: false
ShowBreadCrumbs: false
results:
  - "Adopted by 14 repos, 6 product lines and 19 engineers"
  - "GitHub OIDC across 10 repos × 7 account-environments, no stored keys"
stack:
  - "Bash"
  - "GitHub Actions"
  - "OIDC"
  - "IAM Identity Center"
  - "AWS CodePipeline"
  - "Terraform"
  - "Docker"
cover:
  image: "og.png"
  alt: "A change-aware CI/CD engine and keyless delivery that a whole company adopted"
  relative: true
  hidden: true
---

A small engineering team that ships AI products depends on how cheaply it can release. If adding one function means editing someone else's Bash script, people stop adding functions, or they queue up behind the one person who understands the script. If a merged pull request can go green and ship nothing, nobody trusts the pipeline. And if the way to let a pipeline deploy is to hand it a long-lived cloud key, every repository becomes a place where that key can leak.

At a UK responsible-AI company, I owned the MLOps and DevOps platform for several AI products on AWS, each with its own dev, QA, staging and production accounts. Most repositories were monorepos holding many Lambda functions and container images: APIs, data jobs and ML pipelines. This is the story of a config-driven build engine I wrote that the whole engineering organisation ended up using, and of the keyless access I then built for the people and the pipelines that deploy to those accounts.

{{< stats >}}
{{< stat num="14 repos" label="across 6 product lines ran the build engine" >}}
{{< stat num="19 engineers" label="onboarded services through 91 config-only commits" >}}
{{< stat num="10 × 7" label="repos × AWS account-environments on GitHub OIDC, no stored keys" >}}
{{< /stats >}}

{{< fig n="1" src="fig-1-overview.svg" wide="true"
    title="How code and people reach the AWS accounts"
    lead="A simplified view of the end state this story is about."
    alt="Two columns. People: engineers sign in through SSO permission sets with 8-hour sessions whose policy denies creating IAM users and access keys. Code: a merge to an environment branch runs the build engine, which reads buildconfig.yml, builds what changed, tags images with the commit SHA and pushes them to ECR, then deploys through a GitHub OIDC role with 1-hour sessions trusted for one repo and environment. Both reach the product AWS accounts (dev, QA, staging, prod), whose shape is owned by Terraform; the engine owns only code versions."
    note="Terraform defines what exists; the engine only moves code versions; and neither people nor pipelines hold a long-lived key." >}}

## Every repo had its own pipeline, and every pipeline rebuilt everything

In early 2023 each repository deployed through its own hand-written CodeBuild script. Mine were no better than anyone else's: the first one I wrote for an ML monorepo, in January 2023, was 66 lines of hard-coded steps. None of these scripts read a config file or looked at what had changed. Every build rebuilt every image, and adding a Lambda meant editing Bash and retesting the pipeline. One frontend was deployed by killing the process on its server and rebuilding in place.

I wanted one deployer that any team could drive from a file in its own repository. The obvious candidates were SAM, the Serverless Framework and CDK, and I decided against all three. Terraform already owned our functions, aliases, IAM and pipelines, and putting image tags into Terraform would have tied every code release to an infrastructure apply. So I drew a line: Terraform owns the shape of things, and the engine owns only code versions. The engine itself is Bash with yq and jq, which needs nothing extra on the build host.

The first version went into a data-engineering monorepo in March 2023, at 139 lines. It read a `buildconfig.yml`, built each listed image, tagged it with the short commit SHA and `latest`, and pushed it to ECR. For Lambda images it then published a new function version and moved an alias named after the environment. Each release is immutable and the alias says which one is live, so rolling back means moving the alias back. One image could also feed many functions, each with its own handler: fewer builds, at the cost of a bigger blast radius per image.

## A merge that deployed nothing, and said nothing

The first real bug was the kind that does not fail. Our pipelines built the commit at the tip of the environment branch, and the engine asked git which files that commit had changed. For a pull-request merge, the answer is none, because a merge commit's own diff is empty. So a merged pull request ran the pipeline, rebuilt nothing, went green and left the old images in place.

I could have gone back to rebuilding everything on every merge. Instead I made the engine look through the merge. It lists the merge's parents with `git log --merges --ancestry-path`, diffs each one, and takes the union of the changed folders; any config entry whose source folder is in that set gets rebuilt. There is no local CodeBuild, so I tested it in the pipeline itself: first against hard-coded commits for the all-changed, one-changed and none-changed cases, then with deliberate one-line commits. The fix shipped in May 2023.

{{< fig n="2" src="fig-2-merge-gap.svg" wide="true"
    title="Why merged pull requests deployed nothing, and the fix"
    lead="The pipeline was asking the one commit that never lists any files."
    alt="Before: the pipeline diffs the merge commit it is building; a merge commit's own diff lists no files, so nothing is rebuilt and the merge deploys nothing, with no error. After: the engine lists the merge's parents with git log --merges --ancestry-path, diffs each parent, takes the union of changed folders and rebuilds only the config entries whose folder changed. In change-aware mode, a one-component change in an ML monorepo rebuilds 1 of 12 images."
    note="Looking through the merge to its parents closed a gap that never produced an error, only stale deployments." >}}

In change-aware mode the effect is easy to see: in an ML monorepo with 12 images, a change to one component rebuilds one image. The check has limits, too. It diffs each parent commit on its own rather than the whole pull-request range, and it matches folders by substring, so a sibling folder with a shared prefix can trigger an extra build.

## Teammates shipped by editing YAML, not Bash

Over the next few months the config grew into a small schema. In June 2023 each entry became a list item declaring its image, its source folder, the functions it fed, the environments it was allowed to reach and its build arguments, filled in from environment values at build time. An entry could stop at "image only" for ECS, SageMaker and EC2 services that pull their own images. Multi-architecture builds became an opt-in flag per image, so arm64 was possible without forcing anyone onto it. Later came a build-frequency setting and pre-build commands for copying shared code into a Docker build context. The script grew from 139 lines to 378 in its largest variant.

I added the engine to each new repository myself and wired its pipeline in Terraform, so each of the 14 adoptions, across six product lines, began with my commit. After that, the work belonged to the teams. Nineteen engineers made 91 commits that touched only `buildconfig.yml`: Stripe payment Lambdas, Fargate scrapers, a database-migration Lambda that used the pre-build hook. None of them had to open the pipeline script. On one SaaS backend, 1,099 merges over 39 months each triggered an automated dev deploy, roughly 28 a month.

Not every roll-out went cleanly. When I added the engine to one data-engineering repository, I put the script at the repo root and left the path the pipeline expected empty, so its first build found no image. A teammate copied the script into place that week and I removed the duplicate. Separately, a jq quirk treated a boolean `false` as missing, so switching off alias moves did nothing until I changed the engine to read the raw value.

## The default I chose quietly switched off the main feature

The build-frequency setting I added in July 2023 had three values: always, never, or anything else, meaning "build only when changed". An entry that left it out was treated as always. That was a trade of speed for reliability, since rebuilding too much is safer than missing an image. But defaults are policy. No repository's config ever set the value that turns change-only builds back on, so in every copy from that version onwards, change-awareness was effectively off. Only a few of the earliest copies kept strict change-only behaviour.

The second mistake was how the engine spread. I copied the script into each repository rather than packaging it, because copying was the easy path. Copies drift. By the end, the latest versions in the 14 repositories were 13 different files.

And I never measured build times. There were no CodeBuild duration figures from before or after, so I can say the engine rebuilt fewer images when change-awareness was on, but not how many minutes that saved. That is why this page makes no build-time claim.

{{< fig n="3" src="fig-3-adoption.svg" wide="true"
    title="One engine, fourteen copies"
    lead="Adoption grew steadily; so did the cost of copying instead of packaging."
    alt="A step chart of repositories running the engine, rising from 1 in March 2023 to 14 in December 2024, across six product lines. Below it, three cards: Self-service, 19 engineers made 91 config-only commits without touching pipeline code; Default always, from v3 every entry was rebuilt on every run unless set otherwise; Copied, not packaged, the 14 copies drifted into 13 different files."
    note="The adoption was real, but two of my own choices, an \"always\" default and copy-paste distribution, limited what it delivered." >}}

## No long-lived keys, for people or for pipelines

The second half of the story starts with people. Human access had run through IAM users and groups managed in Terraform, set up by colleagues in 2022. In March 2025 I moved it onto IAM Identity Center (AWS's single sign-on): two permission sets, full and read-only, with 8-hour sessions. Each account gets its own customer-managed policy behind them, and the full-access policy explicitly denies creating IAM users and access keys, along with 74 actions that would change the network. I chose this over AWS's managed administrator policy because that one has no such deny. The price was about 790 lines of policy to maintain.

The deny has a limit, and I should be plain about it. It lives in the permission set's policy, not in an organisation-wide SCP (a service control policy, which even an account's administrators cannot override). The full-access policy still grants broad IAM rights, so a determined holder could edit the deny away. It is a guardrail against mistakes, not a hard boundary.

Then the pipelines. Our existing pipelines ran inside AWS, on CodePipeline and CodeBuild with service roles, so they had never needed stored keys. In mid-2025 the company began moving its code to GitHub, and the usual way to let a GitHub workflow deploy to AWS is an access key in a repository secret. My own policy now blocked creating one. The point of OIDC (a way for a pipeline to prove its identity to AWS with a short-lived token instead of a stored key) was to make the move without introducing keys at all.

GitHub gives each job a signed token that says which repository and environment it is running in. I wrote Terraform for an OIDC provider and a deploy role in each account that accepts a token only when both the repository and the GitHub environment match, such as production in a given region, and grants a session of at most one hour. I scoped trust to the environment rather than the branch, which gives two gates: GitHub's environment rules allow production deploys only from `main` or a release branch, and then AWS checks the token. Terraform also creates the GitHub environments and writes their variables (account, region, role, registry), so one workflow file deploys to dev, staging and production with no account-specific values in it.

{{< fig n="4" src="fig-4-keyless.svg" wide="true"
    title="Keyless access for people and for pipelines"
    lead="Short sessions everywhere; nothing long-lived to leak."
    alt="People: an engineer with no IAM user or access key signs in through IAM Identity Center, gets an 8-hour session, and acts under a permission-set policy that explicitly denies iam:CreateUser and iam:CreateAccessKey. Pipelines: a GitHub Actions job running in an environment such as prod-region must first pass GitHub's branch policy, which allows production only from main or releases branches; its OIDC token then passes the AWS trust policy only if both repo and environment match, and it receives a deploy role with a 1-hour session and 5 deploy policies. Both reach the product account, where Terraform writes the roles, the GitHub environments and their variables. The deny lives in the permission set's policy, not an organisation-wide SCP."
    note="Scoping trust to repo and environment made GitHub's environment rules the first gate and AWS the second." >}}

One trade-off I accepted knowingly: a single shared deploy role per account with five capability policies (ECR, Lambda, CloudFront, EC2 and ECS), rather than a role per repository. It was simpler to manage, but every repository wired to an account gets the same deploy rights there. By July 2026 the trust policies covered 10 repositories across 7 account-environments, with no AWS key stored in GitHub for any of them. Alongside them, I codified an account baseline applied by a single account-vending Terraform root: EBS encryption by default, IMDSv2 required on EC2, public-access blocks for S3 and for EBS snapshots, and a password policy. Each control sits behind a flag, so older accounts could adopt them one at a time.

## Pilot one product, then move the rest

I did not move every product at once. Platform first: the self-hosted GitHub runners on 30 July 2025, the OIDC provider and deploy role on 7 August, and the GitHub environments the day after. Then one small product went first as the pilot. Its production workflow went live on 11 August, 12 days after the first runner commit. I deleted its old CodeBuild build spec only on 2 September, after a full version-and-alias deploy had gone through the new pipeline.

The workflows reuse the engine. I ported it into a script library for GitHub Actions that keeps the same `buildconfig.yml` contract, so teams kept their manifests. A pipeline builds each image once and then pushes it to each environment's registry, so every environment in a run gets the same image. Build and push run on the self-hosted runners, where images stay in the Docker daemon between jobs instead of being saved to a tarball, uploaded and loaded again. The runners are scheduled for weekday office hours, 50 of the 168 hours in a week as configured. Deploy jobs, which only call AWS APIs, run on GitHub's hosted runners.

After the pilot came a GPU data-science service in January 2026, then the main SaaS backend and frontend in April. The backend pipeline gained a migration gate. Once the new Lambda version is published and the alias moved, the pipeline invokes the database-migration function through the same alias, so the migration runs on exactly the code just released, and fails if the function returns an error. My first version could race the code update; in July 2026 I added a wait for the function update to finish before the invoke. The frontend build ran out of memory on standard hosted runners, which took 16 GB runners and an 8 GB Node heap to fix.

{{< fig n="5" src="fig-5-rollout.svg" wide="true"
    title="Build once, deploy per environment, then pilot and roll out"
    lead="The pipeline shape every migrated product shared, and the order they moved in."
    alt="Top: a GitHub Actions pipeline builds once on a self-hosted runner, where images stay in the Docker daemon, then pushes to each environment's registry. It then either publishes a Lambda version and moves the environment alias, or redeploys other targets (ECS, CodeDeploy, S3 plus CloudFront). After a Lambda deploy, a migration gate waits for the update, invokes the migration function through the alias and fails the pipeline on error. Bottom: roll-out timeline. Self-hosted runners 30 July 2025; pilot live 11 August, 12 days later; old build spec deleted 2 September; data-science service January 2026; SaaS backend and frontend April 2026."
    note="The old pipeline was removed only after the new one had shipped a full version-and-alias release." >}}

The migration was narrower than "the company moved to GitHub Actions", and I should say so. Moving the source code to GitHub was a company decision; my part was the CI/CD and IAM side, including the four deploy workflows. One product's three application repositories were repointed to GitHub as a source but kept their CodePipeline pipelines, as a stepping stone rather than a rewrite. As of July 2026 the SaaS workflows covered dev and staging, with no production job yet. And the port lost two things the original engine had: change detection and multi-architecture builds.

## Looking back

Both halves came down to one idea: make the safe path the easy one. The engine spread because onboarding a service meant editing one YAML file, not because anyone mandated it, and 19 engineers used it without needing to understand its internals. Keyless access worked the same way. Once Terraform wrote the roles, environments and variables, a repository got keyless deploys by being added to a list. Scoping trust to repo and environment also made us define our environments properly, which in turn made production gating simple.

There is a lot I would do differently. I would package the engine once, as a versioned action with a changelog, instead of copying it into 14 repositories. I would make change-only builds the explicit default, with a forced full build as the escape hatch, and diff the whole pull-request range rather than each merge parent. I would record build durations and image counts from day one, so that a claim about speed could rest on measurements rather than structure. On the identity side, I would put the key-creation deny into an organisation-level SCP and give production its own role per repository. And I would treat keyless as half the job: removing long-lived keys is easy to measure, but every other credential needs a secrets manager from day one too.

{{< endnote >}}
**My role.** I wrote every version of the build engine and made the commit that added it to each of the 14 repositories. Teammates onboarded their own services through config, and made 15 small commits to copies of the script, one of which turned off multi-architecture builds in one repo. I owned the keyless-identity work, the account baseline, the runners, the GitHub Actions script library and the four deploy workflows. The company decided to move its source code to GitHub, and a colleague separately added CI-only GitHub Actions to another product. The application code these pipelines ship belongs to the product teams.

**About the numbers.** Adoption, commit and repository counts come from git history; the OIDC coverage comes from the Terraform configuration. The 1-of-12 figure is structural: it follows from the build config and the diff, not from a timed run. The dev-deploy rate is a proxy, counted from merges that each triggered a deploy. Runner hours are the configured schedule. Build times, CI minutes saved and the number of keys retired were never measured, so none are claimed here.
{{< /endnote >}}
