# Cross-Volume Consistency and Release Validation Report

**Status:** PR #40 editorial/release acceptance gate — technical gate passed; independent human editorial and technical review remains pending  
**Scope:** Volumes I–IV, the standalone **LLMs as a Rail Yard — Explained Visually** companion, shared contracts, and publication pipeline  
**Publication baseline:** `main` after PR #39 (`a1cd754`, including PR #35–#39 migrations and shared contracts)  
**Companion source baseline:** `synanton/ontony` branch `book/llm-explained-visually` at `e0e83197c6e4b021e7d43584d152d813fb4c1b4d` (recorded in `books/companions/llm-explained-visually/PROVENANCE.json`)

## Executive decision

The five-publication set passes the automated technical, editorial-consistency, cross-reference, publication-boundary, and release-manifest gates described below. The remaining acceptance condition is **independent human technical/editorial review and visual inspection of the generated PDF/EPUB editions**, not another broad migration.

## 1. Concept ownership audit

**Artifact:** [`chapter-ownership-matrix.md`](chapter-ownership-matrix.md)

Method: enumerated publication-level responsibilities and concept-level authorities; compared definitions and cross-references across all chapter sets, companion chapters, shared contracts, and migration logs; flagged divergent or duplicated explanations and assigned the authoritative home.

Result: each major concept has one canonical home and secondary mentions stay scoped to reader needs:

| Area | Authoritative home | Check result |
|---|---|---|
| Semantic standards, evidence coordinates, ontology interpretation, validation, graph construction | Volume I Ch1–13 | Companion/Volume II/IV link rather than duplicate; shared coordinate table is source of truth |
| Synanton authority, SCEP/Ontony/GraphLab contracts, HITL/source rights, projections, retrieval, security, evidence ledger, insurance developer guide | Volume II Ch1–22 | No competing normative standards or model-internals tutorial; Volume III/IV boundaries preserved |
| Enterprise context products, context architecture, authorization, governed agent actions | Volume III Ch1–24 | Volume II/IV cross-link for application/model boundaries; product status remains date-scoped |
| Domain-adaptation task/data/model lifecycle, evaluation, registry, routing, drift, security, capstone | Volume IV Ch1–20 | Model mechanics delegated to companion; application acceptance authority delegated to Volume II |
| Tokenization/multimodal representations, Transformer/attention/KV cache, optimization, quantization/pruning, distillation/LoRA/QLoRA mechanics, head specialization, SLM design/evaluation fundamentals | **LLMs as a Rail Yard — Explained Visually** Ch1–21 | Volume I–IV indexes and relevant chapters link to it; no generic model-internals duplication |

### Ownership anomalies found and resolved

1. **Volume I coordinate profile missing from shared contract:** added the explicit Volume I `nfc-lf-v1` profile row (half-open Unicode code points; not UTF-8 bytes/UTF-16 units) and clarified that normalization labels are profile identities, not shared offset units.
2. **`Reproduced result` status missing from shared labels:** added to `shared/evidence-status.md` and `shared/chapter-contract.md`; companion editorial contract now uses the canonical shared labels (`primary research`, `research synthesis`, `recorded result`, `reproduced result`, etc.) while retaining the literature-reported clarification.
3. **Volume II workflow labels could be read as competing statuses:** clarified in Volume II index that `Verified`/`Adapted`/`Proposed` are developer-walkthrough labels that supplement—not replace—the shared evidence labels.
4. **Qwen development vs Qwen QLoRA records risked conflation:** Volume II Ch19 and Volume IV Ch14 now cross-link and explicitly identify them as distinct versioned experiments (development candidate-match v0.8 vs frozen QLoRA v0.1 case study); neither result transfers to the other.
5. **Internal IKI language in public prose:** neutralized to out-of-scope product strategy/roadmap language; detailed internal dispositions remain in `books/migration/volume-2-iki-migration-log.md`.
6. **Local absolute paths in public Volume II references/commands:** removed absolute workspace paths and rewrote verification commands as checkout-relative commands; non-publication source catalog/example verification metadata normalized to workspace-relative names.

## 2. Reader-path audit

**Artifact:** reader-facing series map and representative journeys in [`../ontology-kg-in-practice-series/series-plan.md`](../ontology-kg-in-practice-series/series-plan.md#series-map-reader-facing).

| Journey | Tested path | Result |
|---|---|---|
| Evidence-grounded extraction | Volume I Ch5/7–11 → Volume II Ch3/5–6/22 → Volume IV Ch3/5/14 (+ companion Ch2/12/14/16 optional) | **Pass** — evidence/coordinate/lifecycle terms align; shared contracts linked; prerequisites stated; cross-links resolve |
| Model adaptation and experiment audit | Companion Ch2/8/12–16 → Volume IV Ch6/10/12–16 → Volume II Ch19 | **Pass** — mechanics → adaptation decisions/experiments → application evidence ledger; Qwen dev vs QLoRA records remain distinct recorded results |
| Insurance knowledge application | Volume II Ch1/22 → Volume II Ch7/16–17 → Volume IV Ch20 | **Pass** — canonical `POL-001` fixture and design-only `scn-v2-iki-warehouse-v1` variant are registered/distinct; authority/security/workbench/capstone links resolve |
| Enterprise context and governed agents | Volume III Ch1–4/17–22 → Volume II Ch2/7/16 | **Pass** — enterprise authorization/action ownership in Volume III; Volume II supplies component/HITL/evidence boundary; companion supplies optional model background |

## 3. Shared terminology and identity

- **Identity registry:** `shared/identity-registry.json` is the machine source of truth; `audit_volume4_consistency.py` derives allowed Volume IV docs from it and rejects retired/unregistered IDs. `test_volume2_iki_migration.py` verifies `scn-v2-iki-warehouse-v1` canonical IDs and the `E-17` qualification. Cross-volume scenario IDs in chapter prose were checked against the registry; no unregistered scenario IDs found.
- **Evidence contract:** candidate vs accepted assertion, semantic proposal vs ontology interpretation, validation layers, exact span vs containment, and domain epistemic qualifiers are consistent across shared contracts and volumes; Volume II references the shared qualifier table instead of defining a parallel one.
- **Status vocabulary:** shared labels (`Implemented/test-backed`, `Recorded result`, `Reproduced result`, `Contract-only`, `Design-only`, `Documented`, `Tested`, `Planned`, etc.) are defined once; Volume II developer-walkthrough labels and Volume III product-maturity labels are explicitly scoped extensions/supplements.
- **Recorded vs reproduced:** Volume IV Ch14 Qwen case study is explicitly **Recorded result — not independently reproduced in this book**; Volume II Ch19 preserves recorded evidence without claiming fresh reproduction; companion experiments remain recorded/deterministic results and are not rerun by the publisher build.

## 4. Technical consistency

- **Model internals vs domain adaptation:** companion owns tokenization/attention/KV cache/quantization/LoRA-QLoRA/distillation mechanics; Volume IV owns adaptation decisions, data/evaluation/registry/routing lifecycle; definitions agree and Volume IV links out instead of duplicating fundamentals.
- **Ontology/graph/provenance:** Volume I normative patterns and Volume II Synanton contracts agree on proposal → interpretation → validation → acceptance → projection; no extractor writes accepted canonical graph facts; design-only/implemented boundaries remain explicit.
- **Insurance/claim semantics:** Volume II Ch22 scenario and epistemic states align with shared registry/evidence contract; Volume IV Northstar case study uses its own registered `scn-v4-northstar-v1` fixture rather than conflicting IDs.
- **Agent governance:** Volume III owns enterprise actions/authorization; Volume II Ch7/16 and Volume IV Ch18 consistently state that prompts are not authorization and models/agents cannot implicitly bind, deny, pay, or make regulated decisions.
- **No contradictory experimental claims found:** vendor-reported, research, recorded, and design-only claims stay scoped; Volume I/II/IV Qwen references are distinct or clearly cross-referenced.

## 5. Cross-references and external links

- Internal Markdown link scan across `books/**/*.md`, `README.md`, and `PUBLICATION.md` (excluding generated diagram build outputs): **0 broken local links**.
- All four volume indexes link the companion book and editorial contract; Volume IV Ch6/Ch12/Ch13/Ch14, Volume II Ch19, and Volume I Ch15 link the companion where model-internals delegation matters; cross-volume links to Volume III/IV resolve.
- External HTTP(S) URLs: **83 unique URLs in book manuscripts** (104 including repository docs) extracted; all syntactically well-formed; live availability varies by host (HEAD checks commonly return 403/405/anti-bot responses) and is not used as an offline build gate. Human release review should spot-check changed external references.
- Chapter/section/figure/appendix references: publisher build validates volume chapter numbering/required headings, companion 21-chapter/16-figure inventory, figure captions/assets, and local links.

## 6. Publication quality

- `python3 publishers/build_books.py`: **BUILD PASSED**
  - Volume I: 18 chapters, 40,183 words, 127 PDF pages
  - Volume II: 22 chapters, 52,946 words, 168 PDF pages
  - Volume III: 24 chapters, 55,130 words, 195 PDF pages
  - Volume IV: 21 chapters, 80,609 words, 254 PDF pages
  - LLMs as a Rail Yard — Explained Visually: 21 chapters, 16 figures, 14,560 words, 50 PDF pages
- Publisher validation checks Markdown metadata/links, HTML embedded assets/images, EPUB structure/nav/media, PDF page/text/figure-caption extraction, Graphviz `.dot`↔SVG sync and PDF/PNG rendering, and companion diagrams in Markdown/HTML/EPUB/PDF.
- Limitation: EPUBCheck is not installed; PDF/EPUB validation is structural/technical, not a guarantee of visual perfection. Independent visual inspection and copy-editing remain required.

## 7. Release integrity and reproducibility

**Expected manifest:** [`../../publishers/release-manifest.json`](../../publishers/release-manifest.json) — 5 publications × 4 formats = **exactly 20 expected assets**.  
**Validator:** [`../../publishers/validate_release_manifest.py`](../../publishers/validate_release_manifest.py) — validates expected manifest consistency, build-report structure/counts/hashes/files, and (in release mode) an assets directory against the same manifest/build report, including release-version markers.

- Clean local build produced exactly 20 files and `dist/build-report.json` + `dist/release-manifest.json`; `python3 publishers/validate_release_manifest.py --build-report dist/build-report.json --require-files` passed.
- Build workflow runs the same validator after build and uploads `dist/release-manifest.json`.
- Release workflow assembles the same 20 expected filenames and passes `--assets-dir release-assets --release-version "$RELEASE_TAG"` to the same validator; it rejects missing, extra, empty, size-mismatched, or hash-mismatched release assets.
- `publishers/tests/test_release_manifest.py` verifies the 20-asset expectation, missing/extra asset failures, size/hash mismatch failures, companion inclusion, and workflow wiring. Actual tag publication remains a release-time action; the workflow publishes the validator-approved assets.

## 8. Publication boundaries

- Public manuscripts/companion/editorial/shared/series-plan contain no private IKI product statement, commercial positioning, expansion path, or roadmap material; migration logs record dispositions only.
- Public manuscripts contain no absolute local workspace paths; Volume II verification commands are checkout-relative.
- Source catalog and project-sidebar example verification metadata were normalized to workspace-relative paths; ignored IDE metadata is not part of tracked publication inputs.
- Companion experiments are deliberately preserved recorded artifacts/scripts/corpus/results with pinned revisions; metadata/rights preserved; technical review/copy-editing pending.
- No credentials/secrets found in tracked publication inputs during the boundary scan.

## 9. Acceptance status and next action

| Gate | Status |
|---|---|
| Concept ownership audit | **Pass** — matrix recorded; anomalies resolved |
| Reader-path audit | **Pass** — four representative journeys verified; map added to series plan |
| Shared terminology/identity | **Pass** — shared contracts aligned; tests enforce |
| Technical consistency | **Pass** — ownership/definitions reconciled; no contradictions found |
| Evidence integrity | **Pass** — recorded/reproduced/design/tested labels preserved and clarified |
| Cross-references | **Pass** — 0 broken internal links; external URLs syntax-checked, live checks non-gating |
| Publication quality (automated) | **Pass** — clean full build; structural format validation |
| Release integrity | **Pass** — 20-asset manifest + validator + release workflow wiring tested |
| Publication boundaries | **Pass** — public manuscripts/outputs clean; internal material retained outside publication |
| Independent human editorial/technical review and visual inspection | **Pending** — recommended next milestone |

**Recommended next action:** run targeted editorial corrections and independent technical/reader review against the stable five-publication architecture; avoid another broad migration. Ontony remains implementation/research owner; this repository owns publication text, contracts, and release validation.


## Post-PR #40 extension — Volume IV Chapter 21

**Change under review:** `feat/v4-feedback-driven-adaptation-chapter` adds Chapter 21, **Feedback-Driven Adaptation: Learning from Human and Automated Review**. It is a cross-cutting synthesis of existing Volume IV topics, not a replacement for Chapters 8–10, 12–14, or 17.

- **New chapter:** `volume-4-domain-adaptive-intelligence/chapters/21-feedback-driven-adaptation.md`.
- **Research coverage:** iterative human pre-annotation; DocuSign's vendor-reported teacher–student case; SCORE verifier-guided critique; MultiCritique; SIPF/ORPO; Refine-n-Judge; VDS-TTT; MADP (preprint); and data-centric SLM extraction.
- **Editorial safeguards:** paper results remain scoped to their datasets and tasks; preprints and vendor claims are labelled; one reviewed event may generate multiple derived training views but is not counted as multiple independent annotations; test-time adaptation is presented as experimental, not the recommended production default.
- **Cross-references updated:** Volume IV index, series plan/reader journey, chapter ownership matrix, and source catalog.
- **Validation status:** pending publisher tests, full build, internal-link scan, and independent editorial/technical review for this extension. The PR #40 report above remains the acceptance record for the previous five-publication baseline; it must not be read as a pass for this new chapter.
