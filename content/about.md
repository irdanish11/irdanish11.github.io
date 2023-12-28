---
title: "About"
description: "Irfan Danish: AI engineer who builds machine-learning and LLM systems end to end, from training models to running agent platforms in production."
ShowToc: false
ShowReadingTime: false
ShowBreadCrumbs: false
---

I'm an AI engineer based in Islamabad, Pakistan. For more than seven years I've built machine-learning systems end to end: designing and training the models, getting them into production, and keeping them fast, correct and affordable once they're there. Since 2019 I've done that remotely, with teams in the UK, Australia, the UAE and the US.

I started on the modelling side: cleaning messy data, training models and staring at validation curves until they behaved. Then I followed those models into production, because a model that scores well offline is only the start of the job. Making it answer in milliseconds, retrain itself every week, survive a bad deploy and cost less next quarter turned out to be just as interesting. Most recently I've been building agentic AI, where the model is no longer the whole product: agents call tools, hand work to each other and talk to customers, and every one of those steps has to be fast, correct and billed right.

## What I work on

- **Agentic AI and LLM systems.** Multi-tenant agent platforms built on LangGraph and the Model Context Protocol (MCP): multi-agent orchestration, voice agents, and the unglamorous parts that make them hold up under load, like streaming latency, token metering, billing correctness and load-tested performance. → [Making an AI agent platform fast, correct and billable](/work/agent-platform-performance/)
- **Applied machine learning.** NLP and computer vision, from cleaning messy data to training and evaluating the model: sequence-to-sequence models with attention and beam search, Siamese networks with triplet loss, multi-tenant classifiers, and video models for fall detection and surveillance. → [Beam search inside a TensorFlow graph](/writing/beam-search-inside-tensorflow-graph/) · [Sentence prediction with an LSTM](/writing/sentence-prediction-word-level-lstm/)
- **ML platforms.** Training-to-serving platforms on AWS SageMaker, with model registries, promotion gates, rollback, and bias and drift monitoring. GPU model serving on AWS and Azure. → [Responsible-AI MLOps on SageMaker](/work/responsible-ai-mlops-sagemaker/)
- **Cloud and delivery.** Terraform at multi-account scale, CI/CD that whole engineering teams adopt, and keyless access with SSO and GitHub OIDC. → [A build engine a whole company adopted](/work/change-aware-cicd-keyless-oidc/)

## How I got here

**Electronics first (2015–2019).** I studied electronics engineering at COMSATS University Islamabad. I started at the hardware level: microcontroller firmware for an ultrasonic collision-warning system, and Verilog on an FPGA. That's still how I think about deployment: latency, memory and what the hardware is actually doing.

**The final-year project that changed my direction (2018–2019).** Early 2018 was when I was introduced to deep learning. My supervisor was immersed in deep-learning research, and I began working alongside him on it as a side project. I started with images: image processing, then computer vision, then neural networks. Then a different question took hold: could the same ideas understand language, and could they understand Urdu? My first attempt was a simple sequence-to-sequence chatbot adapted from an open-source project, mostly to learn how these models behave. Then came Batooni, my final-year project: an Urdu-language assistant that sent questions about the weather, the time, poetry and everyday topics to the right tool, and handed everything else to a seq2seq model with attention. By the end it was running as a web app and an API on AWS, and it set the direction for everything that followed. → [batooni-seq2seq](https://github.com/irdanish11/batooni-seq2seq)

**Freelancing, then an agency (2019–2023).** My first Upwork contract was in January 2019. Personally I completed 53 jobs, with 42 client reviews: computer vision, video analytics, medical imaging and research reproductions. In 2020 I founded QARD, a small AI agency on Upwork that ran 55 contracts with a team of up to seven. I also wrote a reinforcement-learning course for an e-learning company. → [djscc-for-wireless-image-transmission](https://github.com/irdanish11/djscc-for-wireless-image-transmission)

**The only ML engineer (2019–2022).** At Urbanise, a facilities-management SaaS, I was the sole machine-learning engineer. I took five NLP products to production on AWS SageMaker and built the pipeline that retrained the core models every week without anyone touching it. I also moved sentence completion into the TensorFlow graph, beam search included, which took it from seconds to tens of milliseconds in development. → [Teaching a multi-tenant NLP platform to retrain itself](/work/multi-tenant-nlp-weekly-retraining/) · [Beam search inside a TensorFlow graph](/writing/beam-search-inside-tensorflow-graph/)

**A master's alongside (2020–2023).** I completed an MS in Data Science at FAST-NUCES, Islamabad. Highlights include a GraphSAGE recommender with a depth ablation, and streaming pipelines with Kafka and Spark. → [graph-recommend](https://github.com/irdanish11/graph-recommend)

**Leading MLOps (2022–2026).** At Trilateral Research, a responsible-AI company in the UK, I led MLOps and cloud platforms. That included a SageMaker platform with bias and drift monitoring for a police safeguarding model, a build engine that 19 engineers adopted across 14 repositories, keyless access for people and pipelines in place of stored AWS keys, and mentoring data scientists and engineers on getting their work into production.

**LLM agent platforms.** Most recently I've worked on multi-tenant platforms for LLM agents: moving an agent runtime onto LangGraph, making a Python backend truly asynchronous, and getting the billing and tenant isolation right. → [Making an AI agent platform fast, correct and billable](/work/agent-platform-performance/)

## How I work

- **Measure before changing anything.** A pinned load profile or a reproducible test turns "it feels faster" into a number I can defend, and I say how every number was measured.
- **Own it end to end.** I'd rather run a system than hand it over. The interesting problems are usually in production, not in the training script.
- **Make the safe path the easy one.** Tools spread when using them is simpler than not using them. One YAML file to onboard a service beats a policy document.
- **Write it down.** Design docs and decision logs, so that the next person, often me six months later, knows why something is the way it is.
- **Be candid about what went wrong.** Every case study on this site includes a mistake or a limitation. That's usually where the lesson is.

## Beyond the day job

I write about the engineering behind the systems I've built, in the [case studies](/work/) and the [writing](/writing/) section. I keep my own tools in the open too, such as [parchix](https://github.com/irdanish11/parchix), the scripts that set up my Arch Linux workstations for development and ML. I speak English and Urdu.

## Contact

Email [irdanish11@gmail.com](mailto:irdanish11@gmail.com), or find me on [LinkedIn](https://www.linkedin.com/in/irdanish/) and [GitHub](https://github.com/irdanish11).
