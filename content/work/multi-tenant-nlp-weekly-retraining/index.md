---
title: "Teaching a multi-tenant NLP platform to retrain itself every week"
description: "As the sole ML engineer at an ASX-listed facilities-management SaaS, I turned three research models into a platform that retrained itself every week on SageMaker, with tenant-grouped classifiers and beam search inside the TensorFlow graph."
date: 2026-12-05
weight: 50
hideMeta: true
ShowToc: false
ShowBreadCrumbs: false
results:
  - "3 NLP services retrained weekly, no manual steps"
  - "Autocomplete 2–4 s → 30–90 ms per sentence (design doc)"
stack:
  - "Python"
  - "TensorFlow"
  - "Amazon SageMaker"
  - "ECS Fargate"
  - "EventBridge"
  - "CloudFormation"
cover:
  image: "og.png"
  alt: "Teaching a multi-tenant NLP platform to retrain itself every week"
  relative: true
  hidden: true
---

In facilities management, almost every job starts as a few lines of free text. A help-desk worker or property manager types something like "the tap in the bathroom is leaking". Then they have to pick a job template from more than a thousand and choose a supplier to send. Doing that by hand all day is slow and inconsistent.

Suggestions only help under three conditions. They have to appear while the person is still typing. They must only ever offer a customer its own templates and suppliers, never another customer's. And they have to keep up with the data, because every week brings new words, new templates and sometimes new tenants that a model trained once has never seen.

From 2019 to 2022 I was the sole ML engineer at an ASX-listed facilities-management SaaS with customers in Australia and Europe. I owned the three ML features behind that work-order form (autocomplete, job-template suggestion and supplier recommendation) and the platform that retrained them every week. This is the story of turning research models into that platform, and of the numbers I never measured.

{{< stats >}}
{{< stat num="3" label="NLP services retrained every week on the full history, with no manual steps" >}}
{{< stat num="7.2 MB" label="production ML repository, down from 1,223 MB after moving 179 model binaries to S3" >}}
{{< stat num="30–90 ms" label="per autocomplete sentence, down from 2–4 s; measured in development (design doc)" >}}
{{< /stats >}}

{{< fig n="1" src="fig-1-platform.svg" wide="true"
    title="The weekly retraining loop and the serving path"
    lead="A simplified view of the platform this story is about."
    alt="Left, top to bottom: a weekly EventBridge schedule starts an ECS Fargate task that extracts the full history from the Australian and European PostgreSQL databases, cleans it, groups tenants and tokenises it, and writes training data to S3 with a sentinel object last. One trigger starts one SageMaker GPU training job, which writes a model artifact holding weights, tokenizer and encoders. A Lambda then updates the SageMaker endpoint. Right, top to bottom: the SaaS app calls API Gateway routes for sentence, template and supplier, which call one CPU endpoint per model."
    note="Each of the three services ran this loop every week. Nothing in it needed a person, which mattered when the ML team was one person." >}}

## Weights in git, a frozen vocabulary and the wrong region's credentials

The first-generation models were mine. I wrote a next-word LSTM for autocomplete and LSTM classifiers for templates and suppliers in 2019 and 2020, along with the first SageMaker serving containers and retraining Lambdas. In December 2020 I took ownership of the production ML code. It worked, but it was fragile, and some of that fragility came from my own first design.

The repository weighed 1.22 GB, because model weights were committed to git and copied into every Docker image. Retraining only fine-tuned the existing models on the last week of data, using a tokenizer frozen in 2019, so new words and new tenants were never learned. Libraries were unpinned, and when h5py 3 arrived the images could no longer read the old weight files. A single data upload could start several training jobs at once.

The worst problem was invisible. Supplier suggestions looked off, so I exported the raw Australian and European extracts to S3 and compared them side by side. The Australian connection had been reading the European database's host and credentials. The models had only ever seen one region's data.

I chose to stabilise before redesigning anything, in small pull requests that each fixed one thing. I merged 62 in four months, about 30 of them in two days. I fixed the region bug in all three extraction pipelines and added row counts per region to the logs, so every run proved the fix still held. I pinned TensorFlow, Keras and h5py across 9 images. I moved model loading out of the script's `__main__` block, which gunicorn (the web server inside each endpoint) never runs. And in March 2021 I moved 179 model binaries out of git into S3, which took the repository from 1,223 MB to 7.2 MB and left the images holding only code.

## Retrain on everything, every week, and ship the vocabulary with the model

Stability was not enough. A model that only fine-tunes on a frozen vocabulary drifts further from its users every week, because the words it cannot read are exactly the new ones. I replaced incremental fine-tuning with a full retrain from scratch every week, on the complete Australian and European history. Fine-tuning was cheaper per run, but it could never learn a new word or a new tenant. The extra GPU time was the price, and I kept it in check by scaling training up in stages and stopping earlier on very large datasets.

The second decision was where the vocabulary lived. The tokenizer had lived apart from the weights, frozen and baked into the images, and nothing guaranteed that training and serving used the same vocabulary. I moved the tokenizer, the label encoders and the training history into each model artifact. An endpoint update now swapped weights and vocabulary together, or not at all. Looking back, most of the "the model got worse" bugs I chased were this kind of vocabulary skew, not modelling problems.

{{< fig n="2" src="fig-2-retrain.svg" wide="true"
    title="From fine-tuning a frozen model to retraining from scratch"
    lead="What changed in the retraining loop between late 2020 and 2021."
    alt="Before, in late 2020: weights in git and baked into images, a tokenizer frozen since 2019, fine-tuning on last week's data only, and every uploaded file starting training; new words and tenants were never learned and the repository was 1,223 MB. After: weights in S3 as versioned artifacts, tokenizer and encoders inside each artifact, retraining from scratch on the full history, and one sentinel object starting one training job; the repository was 7.2 MB after 179 binaries moved."
    note="Each artifact carries its own vocabulary, so a weekly endpoint update can never pair new weights with an old tokenizer." >}}

The pipeline itself is a chain of events. Every week an EventBridge schedule (AWS's cron service) starts an ECS Fargate task, a container that runs without a server to manage. It streams both regional PostgreSQL databases, cleans and tokenises the text, and writes training data to S3. The last thing it writes is a sentinel object, and only that object fires the Lambda that starts a SageMaker training job on a GPU. That is how one refresh became exactly one training job. When the job finishes, a second Lambda creates or updates the endpoint, a CPU instance running nginx, gunicorn and Flask behind API Gateway. I defined it in CloudFormation across both regions.

I considered running an orchestrator such as Airflow or Step Functions and decided against it. For a team of one, a chain of serverless pieces meant nothing to keep running between weekly runs. The trade-off was that a run's state lived implicitly in S3 events, which made it harder to inspect or retry.

## Fifteen models that could never meet a new customer

Template and supplier suggestion had a harder shape. There were more than a thousand classes, dozens of tenants, and class sizes that ranged from over 50,000 examples to fewer than ten. My first production design was a set of 15 LSTMs, a mix of per-tenant models and size buckets, each around 40 MB and fine-tuned one epoch a week. A tenant that joined later had no model at all.

When a data engineer changed the extraction SQL to retrain on the whole dataset, in February 2021, that design fell over. The supplier pipeline had already run out of memory once, which I fixed by storing token sequences as 16-bit integers with the vocabulary capped at 32,767. The bigger problem was structural. A single shared model underfit thousands of classes. And oversampling (repeating examples of rare classes so the model does not ignore them) across the full dataset needed more than 50 GB of RAM, according to my design doc.

I rejected both obvious answers. One global model underfit and would not fit in memory. One model per tenant meant dozens of 40 MB models and nothing for small or new tenants. In March 2021 I cut the 15 models to 2 tiers by volume, dropped templates with fewer than 100 examples, and returned the top four suggestions instead of one. I also injected the tenant, community and job condition into the input text as tokens, so one LSTM could condition on context without a multi-input network.

In August 2021, after a teammate's memory investigation, I replaced the tiers with groups by tenant size: under 1,000 samples, up to 10,000, up to 50,000, and a dedicated model for each tenant above that. Every model stayed at or below 300 classes, training loaded one group at a time, and the 50 GB requirement disappeared. I rebuilt the supplier model on the same design in two days and deleted 2,340 lines of dead code along the way. For oversampling, I benchmarked SMOTE, ADASYN, SVMSMOTE and plain random oversampling. I chose random oversampling, because SMOTE invents examples by interpolating between existing ones, and an average of two token IDs is not a word.

{{< fig n="3" src="fig-3-grouping.svg" wide="true"
    title="Grouping tenants by size, then masking at serving time"
    lead="Training shares statistical strength; serving enforces each tenant's boundaries."
    alt="Training: work orders from all tenants in Australia and Europe, with over 1,000 template classes, are split by tenant size into a group model for tenants under 1k samples, one for 1k to 10k, one for 10k to 50k, and a dedicated model for each tenant above 50k. Every model holds at most 300 classes, so oversampling no longer needs more than 50 GB of RAM. Serving: a request with tenant and text goes to the tenant's group model, which ranks all its classes; a tenant mask keeps only that tenant's own IDs; the response is the top 4 with confidences. Unknown tenants fall back to a default model."
    note="Grouping by size was cheaper than one model per tenant and avoided the underfitting of one model for everyone; the mask made sharing safe." >}}

Sharing a model across tenants raised the question that mattered most to customers: could one of them see another's suppliers? A group model ranks every class it was trained on, including other tenants' templates. So at serving time the endpoint walks the ranked output and keeps only the IDs that belong to the requesting tenant, then returns the top four with confidences. Unknown tenants fall back to a default model and are flagged in the response. The first version had a subtle bug: after masking, the headline suggestion could disagree with the first item of the list. I fixed it by deriving both from the filtered list.

## Teaching autocomplete to finish a sentence

The first autocomplete model predicted one next word from the previous three. To build a suggestion, Python called the model once per word, in a loop. Each call took 200–300 ms, so a full suggestion took 2–4 seconds, which is far too slow to show while someone types. It also lost the thread after five or six words and had no idea when a sentence should end.

I fixed the foundations first: full-history retraining, the tokenizer inside the artifact, a bigger LSTM and better English filtering. Then I added an end-of-sentence token so the model learned when to stop. I also explored self-attention and a GPT-2 fine-tuning scaffold, but neither went to production.

The real change, in July 2021, was to treat autocomplete as translation: the prefix someone has typed goes in, the rest of the sentence comes out. Every historical sentence was split at every word, and each split became a training pair. Chaining a next-word model N times needs N calls and sees only a short window. A sequence-to-sequence model writes the whole remainder in one pass, conditioned on the full prefix, and learns where sentences end. The cost was many more training pairs and a bigger model. For the model I adapted the standard GRU encoder-decoder with Bahdanau attention, which lets the decoder look back at every word of the prefix at each step. My parts were the prefix-to-suffix framing, the data pipeline and the decoding. The pipeline kept a sentence only if it had 6 to 20 words and every word was frequent and in a 370,103-word dictionary, which removed names, phone numbers and broken text.

{{< fig n="4" src="fig-4-autocomplete.svg" wide="true"
    title="Autocomplete, from chaining words to completing sentences"
    lead="The prefix-to-suffix framing, the model, and five generations in under three years."
    alt="Top: the sentence 'the tap in the bathroom is leaking' is split into prefix and suffix training pairs: 'the tap' to 'in the bathroom is leaking [END]', 'the tap in the' to 'bathroom is leaking [END]', and 'the tap in the bathroom' to 'is leaking [END]'. Middle: a GRU encoder reads the prefix, a decoder with attention writes word by word, and the output is the rest of the sentence, stopping at [END]. Bottom: a timeline of five generations: next-word LSTM in 2019 to 2020, a bigger LSTM with full retraining in February to March 2021, learning when to stop in May 2021, sequence-to-sequence with attention released in August 2021, and in-graph beam search shipped in November to December 2021."
    note="Each new generation kept the API the product already used and shipped through the same weekly pipeline." >}}

I prototyped in a separate research repository, using Colab notebooks and a small Flask app, and ported finished models straight into the SageMaker containers. The sequence-to-sequence model reached the production code the same day I finished it. Across the git history I traced eight changes that went from research to production the same or the next day. The new model was released in August 2021.

## Decoding belongs inside the graph

Speed came from where the decoding ran. The new model was exported as a SavedModel whose decoding loop ran inside a compiled TensorFlow graph, so Python no longer sat between steps. But it decoded greedily, picking the single most likely word at each step, and a greedy choice early on can lead to a poor sentence. What a user wants is the best complete sentence. Beam search gets closer to that by keeping the four most probable partial sentences at each step instead of one.

The obvious way to write beam search is a Python loop around the model, which would have brought back the per-step overhead I had just removed. So I wrote it in TensorFlow graph operations instead. At each step it expands each of the four beams by its four most likely next words, keeps the best four, and gathers the decoder state of each survivor. Back-pointers stored in tensor arrays record which beam each word came from. The loop runs for at most 20 words, and the whole thing is exported in the same SavedModel signature as greedy and temperature-sampling decoders. I returned all three on purpose. Beam search gives the most probable but often generic sentence, sampling adds variety, and greedy is a cheap baseline.

{{< fig n="5" src="fig-5-decoding.svg" wide="true"
    title="Decoding in a Python loop versus inside the TensorFlow graph"
    lead="The same question, answered with one call instead of one call per word."
    alt="Before: Python calls the model once per word, call after call, at 200 to 300 ms per call, so one sentence takes 2 to 4 seconds. After: one SavedModel call encodes the prefix, then loops inside the graph for up to 20 words, expanding 4 beams by 4 next words and keeping the best 4 with their decoder states, then walks back-pointers to rebuild each finished sentence. It returns ranked sentences with confidences, plus greedy and temperature-sampled options. Per word step 1 to 3 ms; one sentence 30 to 90 ms in the worst case, measured in development and recorded in the design doc."
    note="With decoding in the graph, the endpoint is stateless and a CPU instance is enough: one request, one call, ranked answers." >}}

My first version had a bug that only showed up in the output. Some suggestions spliced together words from different beams, because the reconstruction did not follow each finished beam's chain of back-pointers all the way back. I fixed it the day after. Moving decoding into the graph took each step from 200–300 ms to 1–3 ms and a full sentence from 2–4 seconds to 30–90 ms in the worst case, measured in development and recorded in the design doc. Beam search reached the production code in November 2021 and went live after it was merged in December. Two days after I finished it, I reused the same decoder in a form auto-fill prototype.

## A validation score that flattered me

Not everything I shipped could be trusted as much as it looked. In both classifier redesigns, oversampling ran during preprocessing, before training split off its validation data. Copies of the same rows ended up on both sides of the split. The validation accuracy in my research notebooks looked excellent, and it was optimistic. I never had an honest held-out number for those models.

The bigger gap was impact. I had no telemetry on whether people accepted a suggested template or overrode it, or how many keystrokes autocomplete saved. There was no drift monitoring beyond logs, no evaluation gate before the weekly endpoint update, and no canary. I can say how fast the suggestions were and how the platform kept them current. I cannot say how often they were right in production, because I never measured it.

## Looking back

The model was rarely the hard part. The hardest problems sat around it: a vocabulary that drifted from its weights, a credential that pointed at the wrong region, a training set too big to oversample, and a trigger that fired too often. Fixing those is what made weekly retraining safe to leave alone. Two design ideas held up well. Grouping tenants by size and isolating them at serving time was cheaper than a model per tenant and safer than one shared model. And putting decoding inside the graph turned seconds into milliseconds without new hardware.

There are things I would do differently. I would split the data by time before any resampling, keep an untouched hold-out, and gate every weekly deployment on it, per tenant. I would log acceptance and override rates from the first day, because they are the only real answer to "did it help?". And I would make the orchestration explicit, with SageMaker Pipelines or Step Functions, so each run's state, retries and lineage are visible, plus drift monitoring and a canary before an endpoint changes.

{{< endnote >}}
**My role.** Sole ML engineer. I designed and built the ML platform end to end: the models, data extraction, SageMaker training and serving containers, retraining orchestration, CloudFormation, Jenkins pipelines and releases. DevOps engineers ran CI and releases with me and sized the infrastructure. A data engineer's SQL change and a teammate's memory investigation triggered two of the classification redesigns. The autocomplete model adapts the standard Bahdanau encoder-decoder; the prefix-to-suffix framing, the in-graph beam search and the data pipeline were mine.

**About the numbers.** Autocomplete latencies were measured in development and recorded in my design doc; they are not production monitoring. The 300-class cap and the 50 GB memory figure also come from the design doc. Repository size, binary and pull-request counts, model counts and research-to-production timings come from git. No production accuracy, acceptance rate or business metric is quoted, because none was recorded.
{{< /endnote >}}
