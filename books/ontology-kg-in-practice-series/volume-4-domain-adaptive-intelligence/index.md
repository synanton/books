# Volume IV — Domain Adaptive Intelligence

**Engineering Domain-Specific Document Intelligence with Specialized Models, Expert Feedback, and Controlled Learning**

## Overview

This volume is the engineering reference for Synanton's domain-adaptive document-intelligence capability: it defines how systems progressively learn to interpret domain-specific documents while keeping source evidence, teacher proposals, human adjudication, dataset versions, evaluation, and model promotion distinct. It covers source preservation, multimodal parsing, ontology and task contracts, schema-guided extraction, SLMs, teacher supervision, programmatic labeling, human review, dataset engineering, synthetic augmentation, PEFT, distillation, evaluation, model governance, inference routing, drift monitoring, and responsible adaptation.

The continuous case study is commercial insurance policy and endorsement processing. The patterns also apply to legal contracts, financial filings, healthcare administration, technical documentation, and procurement.

## Audience and prerequisites

Software engineers, ML engineers, data scientists, solution architects, domain experts, and technical leaders. Readers should understand APIs, JSON, and basic ML concepts.

## How each chapter is organized

Each chapter is written for a reader who may be new to the topic, so the sections follow a consistent learning sequence:

- **Learning objectives and prerequisites** describe the skill and the minimum background needed.
- **Background and source context** explains in plain language why the topic matters and where its ideas come from, citing the relevant research, vendor-reported cases, or standards.
- **Why this matters / conceptual sections** define the problem and key terms before the technical detail.
- **Data trace: input → intermediate → output** shows a concrete synthetic insurance example, including the artifacts and evidence produced at each step.
- **Verification and review** turns the chapter's idea into checks a team can run and evidence it can inspect.
- **Implementation notes** translate the concept into practical engineering rules, failure cases, and reproducibility practices.
- **Common mistakes, exercises, summary, and references** consolidate the lesson and provide an exercise with an observable expected outcome.

The history behind a method is part of understanding its limits. Vendor case studies are labelled as vendor-reported, research papers are scoped to their datasets and settings, and the synthetic examples are teaching artifacts—not evidence of a deployed production system.

## Reference architecture

```text
Immutable source -> multimodal parsing -> ontology + task contract
       |
       +--> specialized SLM inference <--> large-model teacher
                         |
              evidence + semantic validation
                         |
                 accept / human review
                         |
               versioned gold/silver data
                         |
             fine-tune / distill / evaluate
                         |
                 registry + canary
                         |
                  production SLM
```

## Contents

### Part I — Foundations and domain contracts

1. [Domain Adaptive Intelligence: A Systems View](chapters/01-domain-adaptive-intelligence.md)
2. [Documents as Multimodal Evidence](chapters/02-documents-as-multimodal-evidence.md)
3. [Ontology and Task Contracts](chapters/03-ontology-and-task-contracts.md)

### Part II — Document parsing and model specialization

4. [Document Parsing and Normalization Pipeline](chapters/04-parsing-and-normalization-pipeline.md)
5. [Schema-Guided Extraction](chapters/05-schema-guided-extraction.md)
6. [Choosing and Specializing Small Language Models](chapters/06-choosing-specialized-slms.md)
7. [Large Models as Teachers](chapters/07-large-models-as-teachers.md)

### Part III — Supervision, review, and dataset engineering

8. [Programmatic Labeling and Weak Supervision](chapters/08-programmatic-labeling.md)
9. [Human Review and Active Learning](chapters/09-human-review-active-learning.md)
10. [Dataset Engineering, Splits, and Lineage](chapters/10-dataset-engineering-lineage.md)
11. [Synthetic Data and Controlled Augmentation](chapters/11-synthetic-data-augmentation.md)

### Part IV — Adaptation, distillation, and evaluation

12. [Fine-Tuning Methods: Full, Adapter, LoRA, and QLoRA](chapters/12-fine-tuning-methods.md)
13. [Knowledge Distillation and Student Training](chapters/13-knowledge-distillation.md)
14. [Evaluation: From Field Accuracy to Decision Quality](chapters/14-evaluation-and-error-analysis.md)
15. [Model Registry, Provenance, and Release Management](chapters/15-model-registry-release-management.md)

### Part V — Production, governance, and capstone

16. [Inference Routing, Fallback, and Operational Economics](chapters/16-inference-routing-fallback-economics.md)
17. [Drift Detection and Periodic Fine-Tuning](chapters/17-drift-and-periodic-learning.md)
18. [Security, Privacy, and Responsible Domain Adaptation](chapters/18-security-privacy-responsible-adaptation.md)
19. [End-to-End Capstone: An Adaptive Insurance Document Service](chapters/19-adaptive-insurance-capstone.md)

## Reading paths

- **Architects:** Chapters 1–3, 6, and 14–18.
- **ML engineers:** Chapters 6–17, with Chapter 3 for semantic contracts.
- **Document engineers:** Chapters 2–5, 9, 14, and 18.
- **Domain experts:** Chapters 1, 3, 7–11, 14, and 17–18.


## Companion fixtures

The synthetic fixtures include a complete runnable lifecycle check (`run_lifecycle.py`) from SLM extraction through teacher escalation, human adjudication, versioned dataset, fine-tuning candidate, frozen-gold evaluation, and model promotion.


The offline synthetic capstone fixtures for this volume live in [`examples/domain-adaptive-insurance/`](../../../examples/domain-adaptive-insurance/README.md). They cover the `doc-00421` packet, evidence resolution, high-impact conflict routing, silver/gold teacher-review separation, dataset leakage checks, evaluation gates, and registry rollback.

## Editorial and evidence notes

Research findings are not generalized beyond their reported datasets and settings. Vendor cases are identified as vendor-reported. Schemas are conceptual teaching examples unless explicitly identified as normative standards. This volume does not claim the capstone is deployed or that benchmark results transfer unchanged to another domain.

All examples are synthetic. Revalidate model licenses, data rights, provider terms, security requirements, and library APIs before implementation.
