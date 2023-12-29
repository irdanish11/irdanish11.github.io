---
title: "About"
description: "Irfan Danish: ML and AI platform engineer who builds machine-learning and LLM systems, and the infrastructure that trains, deploys and runs them in production."
ShowToc: false
ShowReadingTime: false
ShowBreadCrumbs: false
---

I'm an ML and AI platform engineer based in Islamabad, Pakistan. For more than seven years I've built machine-learning systems end to end: designing and training the models, getting them into production, and keeping them fast, correct and affordable once they're there. Since 2019 I've done that remotely, with teams in the UK, Australia, the UAE and the US.

I started on the modelling side: cleaning messy data, training models and staring at validation curves until they behaved. Then I followed those models into production, because a model that scores well offline is only the start of the job. Making it answer in milliseconds, retrain itself every week, survive a bad deploy and cost less next quarter turned out to be just as interesting. Most recently I've been building agentic AI, where the model is no longer the whole product: agents call tools, hand work to each other and talk to customers, and every one of those steps has to be fast, correct and billed right.

## What I work on

- **Agentic AI and LLM systems.** Multi-tenant agent platforms built on LangGraph and the Model Context Protocol (MCP): multi-agent orchestration, voice agents, and the unglamorous parts that make them hold up under load, like streaming latency, token metering, billing correctness and load-tested performance. → [Making an AI agent platform fast, correct and billable](/work/agent-platform-performance/)
- **Applied machine learning.** NLP and computer vision, from cleaning messy data to training and evaluating the model: sequence-to-sequence models with attention and beam search, Siamese networks with triplet loss, multi-tenant classifiers, and video models for fall detection and surveillance. → [Beam search inside a TensorFlow graph](/writing/beam-search-inside-tensorflow-graph/) · [Sentence prediction with an LSTM](/writing/sentence-prediction-word-level-lstm/)
- **ML platforms.** Training-to-serving platforms on AWS SageMaker, with model registries, promotion gates, rollback, and bias and drift monitoring. GPU model serving on AWS and Azure. → [Responsible-AI MLOps on SageMaker](/work/responsible-ai-mlops-sagemaker/)
- **Cloud and delivery.** Terraform at multi-account scale, CI/CD that whole engineering teams adopt, and keyless access with SSO and GitHub OIDC. → [A build engine a whole company adopted](/work/change-aware-cicd-keyless-oidc/)

## How I got here

**Where it started: circuits, and a lot of code (2015–2019).** I went to COMSATS University Islamabad to study electronics, but I was already writing software before I got there, and I had no plans to stop. So I did both. My first big program at university was an airport database system in C, which I designed for a team of five: passenger and staff records kept in binary files, with search, edit and delete. The next semester I rebuilt it in Java as a desktop app with a Swing interface, added tickets, security and catering, and shipped it with its own Windows installer.

The hardware grew alongside it, each project a step up from the last. A laser burglar alarm built from a light sensor, a single transistor and a buzzer, with mirrors to carry the beam around a house. A digital voltmeter on an Arduino that read voltages well beyond the board's 5 V limit through a voltage divider. A PWM generator on an FPGA: eleven Verilog modules that took a single push button, cleaned up its noisy signal and stepped the duty cycle through five levels, from 0 to 100%. An ultrasonic collision-warning system that measured the gap to an obstacle, slowed the motor with PWM as it closed in, and stopped it with an alarm before impact. And a controller that measured a tank's water level without touching the water, and switched a 220 V pump on and off at the right levels.

The last two years taught me to think in signals and systems. I wrote ladder logic for PLC-controlled processes, from a beverage packaging line to a water tank, modelled FM transmission and feedback control in MATLAB, simulated dipole and microstrip antennas in HFSS, and wrote real-time C firmware for PIC18 microcontrollers. Python arrived in 2018, and by that autumn I was doing my signal-processing labs in it: reading audio files, designing digital filters, resampling and taking signals apart with the FFT. In that world nothing hides behind an abstraction: if the code is slow or the memory runs out, you see it straight away. I still carry that habit into every deployment.

**The final-year project that changed my direction (2018–2019).** Early 2018 was when I was introduced to deep learning. My supervisor was working on deep-learning research at the time, and I joined him on it as a side project. I started with images: image processing, then computer vision, then neural networks. Then a different question took hold: could the same ideas understand language, and could they understand Urdu?

My first attempt was a simple sequence-to-sequence chatbot adapted from an open-source project, mostly to learn how these models behave. Then came Batooni, my final-year project: an Urdu-language assistant that sent questions about the weather, the time, poetry and everyday topics to the right tool, and handed everything else to a seq2seq model with attention. By the end it was running as a web app and an API on AWS, and it set the direction for everything that followed. → [batooni-seq2seq](https://github.com/irdanish11/batooni-seq2seq)

**Learning in front of real clients (2019–2023).** While I was still finishing Batooni, I took my first Upwork contract, in January 2019. The work arrived from every direction: video analytics, medical imaging, computer vision, reproductions of research papers. Every project was a new domain with a deadline attached, which is a fast way to learn. As the work grew, I founded QARD in September 2019, a small AI agency on Upwork. Over those years I completed 53 jobs myself, with 42 client reviews, and the agency delivered 55 contracts with a team of up to seven. Along the way I also wrote a reinforcement-learning course for an e-learning company. → [djscc-for-wireless-image-transmission](https://github.com/irdanish11/djscc-for-wireless-image-transmission)

**The only ML engineer in the room (2019–2022).** One of my Upwork clients, Urbanise, a facilities-management SaaS, offered me a full-time role. I was their only machine-learning engineer, so every model was mine, from the first experiment to keeping it alive in production. Over three years I took five NLP products to production on AWS SageMaker, and built the pipeline that retrained the core models every week without anyone touching it. Then I went after speed: moving sentence completion into the TensorFlow graph, beam search and all, so suggestions that had taken seconds came back in tens of milliseconds in development. → [Teaching a multi-tenant NLP platform to retrain itself](/work/multi-tenant-nlp-weekly-retraining/) · [Beam search inside a TensorFlow graph](/writing/beam-search-inside-tensorflow-graph/)

**Back to the theory (2020–2023).** Alongside work, I went back for an MS in Data Science at FAST-NUCES, Islamabad. It gave me room to go deeper than day-to-day work allowed: I built a GraphSAGE recommender and measured what happens to it as the network gets deeper, and I built streaming pipelines with Kafka and Spark. My thesis took graphs into video. I added a human-pose stream, a graph network over the skeleton, to a transformer that works out who is doing what to which object, frame by frame. I defended it in May 2023; on the Action Genome benchmark the thesis reports +6.2 Recall@20 on scene-graph classification over STTran's published results. → [stsgg](https://github.com/irdanish11/stsgg) · [graph-recommend](https://github.com/irdanish11/graph-recommend)

**Building the platform for everyone else (2022 onwards).** From late 2022 I've worked as an independent consultant for international clients, and my job shifted from building models to building the ground other people's models stood on. For a company building responsible AI, I led MLOps and cloud platforms: a SageMaker platform that trained, promoted and monitored a high-stakes model for bias and drift; a build engine that spread to 14 repositories and 19 engineers because it made shipping easier, not because anyone mandated it; and keyless access, so that neither people nor pipelines needed long-lived AWS keys. I also mentored data scientists and engineers on getting their work into production.

**Agents, and everything they need (most recently).** Most recently, for another client, I've worked on the newest kind of system I've built: platforms where businesses create their own LLM agents. The model turned out to be the easy part. The work was in moving the agent runtime onto LangGraph, turning a Python backend that only looked asynchronous into one that really was, and making sure every multi-agent turn was billed correctly and never crossed from one tenant to another. → [Making an AI agent platform fast, correct and billable](/work/agent-platform-performance/)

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
