# Entity Resolution and the Identity Problem

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain why entity resolution is a core context problem rather than a data-cleaning detail;
- compare deterministic matching, fuzzy matching, and probabilistic/ML-assisted resolution;
- design canonical IDs, aliases, survivorship rules, confidence scores, and human review;
- describe cross-system identity maps and their role in permission-safe retrieval.

Prerequisites are Chapters 1–5 and basic database concepts. No machine-learning background is required.

## Why identity makes or breaks context

Almost every enterprise answer depends on knowing whether two records refer to the same thing. If CRM Account `C-1042` and ERP Customer `000991` are the same company, revenue and support tickets must join correctly. If two people share a name or two products share a model number, merging them corrupts history, permissions, and decisions.

Entity resolution (ER), also called identity resolution or deduplication, is the process of deciding when records refer to the same real-world entity and assigning a shared canonical identity while preserving source IDs and evidence.

![Figure 18.1 — Entity resolution and canonical identity flow](../../shared/diagrams/build/v3-entity-resolution.svg)

*Figure 18.1. Source records are normalized, matched, clustered, scored, optionally reviewed, and linked to a canonical entity ID with provenance. Source: `shared/diagrams/v3-entity-resolution.dot`.*

## Core concepts

| Concept | Newbie explanation |
|---|---|
| Source record | A row/document/object in one system with its own key |
| Identifier | A value used to match, such as tax ID, email, SKU, or account number |
| Candidate pair/block | Records that might refer to the same entity |
| Match decision | same, different, or uncertain/possible |
| Cluster / golden record | A set of source records belonging to one entity |
| Canonical entity ID | Stable internal ID shared across systems |
| Alias/crosswalk | Map from source key to canonical ID and back |
| Survivorship | Rules choosing which source value to display when records differ |
| Confidence | Score or label indicating certainty of a match |
| Human review | Steward adjudication of uncertain or high-impact matches |

Main verbs: normalize, block, match, cluster, review, merge/split, assign canonical ID, and propagate. Provenance must record which records, method/version, score, reviewer, and date supported each canonical mapping.

## Matching approaches

### Deterministic matching

Rules on exact identifiers: tax ID, CRM/ERP cross-reference, email plus domain, SKU, account number. Deterministic rules are explainable and often high precision when identifiers are governed. They fail when identifiers are missing, formatted differently, or reused.

### Fuzzy and normalization rules

Normalize names, addresses, punctuation, legal suffixes, and transliterations; use edit distance, token similarity, phonetic codes, or address parsing. Fuzzy matching increases recall but creates false positives, especially for common names or similar product names. Thresholds should be reviewed by domain.

### Probabilistic and ML-assisted matching

Train or configure models over pairs of records using features such as name similarity, address, shared identifiers, co-occurrence, and graph structure. These methods can improve recall at scale but require evaluation, drift monitoring, and explainability. High-risk merges (customer master, permissions, legal entities) should still require human review.

### Graph-based evidence

Use existing relationships as signals: same invoice, same support ticket domain, same shipment address. Graph evidence can raise confidence but can also propagate errors if an earlier merge was wrong. Track resolution versions so downstream graph projections can be rebuilt.

## Canonical IDs and crosswalk design

A practical crosswalk contains:

- `canonical_id` (stable internal identifier);
- `source_system`, `source_key`, and optional `source_version`;
- match method/rule/model version and score;
- status (`active`, `proposed`, `rejected`, `merged`, `split`);
- reviewer and reviewed_at when applicable;
- validity window for temporal membership.

Never overwrite the source key with the canonical ID. Keep both so evidence can be traced back to the originating system. On merge, preserve the retired canonical ID as an alias so old references resolve safely; on split, record how links are redistributed.

## Survivorship and conflicting attributes

Matching answers "who is the same"; survivorship answers "which value do we show?" For Northstar, Finance may be authoritative for billing address while Sales is authoritative for account owner. Rules should be explicit per attribute and per use case:

- source priority by domain;
- most recent verified value;
- majority vote across sources;
- manual override with expiry;
- display all values with source and freshness rather than forcing one.

Survivorship affects metrics and permissions; it should be versioned and tested.

## Permissions and identity

Entity resolution intersects security. Merging records can inadvertently expose one domain's restricted attributes to another domain's users. Keep attribute-level permissions tied to source records, and filter after identity resolution. Also avoid leaking the existence of restricted entities through merge suggestions or counts.

For agents, retrieval must use the caller's identity, map it to authorized source records, and then resolve to canonical entities. Do not run resolution with an administrator service account and return all merged attributes.

## Worked use case

Northstar has three customer sources: CRM (Sales-owned), ERP (Finance-owned), and support portal (Support-owned). CRM `C-1042` and ERP `000991` share tax ID and normalized legal name, so deterministic matching assigns a canonical ID `ENT-500`. A support record `S-77` matches by email domain and invoice reference but has low confidence; it enters a review queue. Sales can see CRM account owner; Finance can see credit limit; Support cannot see credit limit even for the same canonical entity. A future merge of `ENT-500` with another entity keeps aliases and records reviewer approval.

**Newbie lesson:** canonical identity is maintained data with provenance, not a one-time deduplication script.

## Practical verification and review

Run the companion identity lab and then test four cases on your own data:

1. **Exact match:** same tax ID / canonical key maps correctly.
2. **Fuzzy candidate:** near-match enters review rather than auto-merging.
3. **Merge/split:** merged ID preserves alias; split restores distinct links.
4. **Permission boundary:** two callers retrieve different attributes of the same entity without leakage.

Expected outcome: a written match decision, score, and reviewer trail for every non-deterministic merge; no silent overwrite of source keys.

## Common mistakes and trade-offs

- **Auto-merging on name alone.** False merges corrupt permissions and history.
- **No alias history.** Old links break after merges.
- **Ignoring evaluation.** Track precision/recall and false-merge cost; different domains tolerate different error rates.
- **Centralizing survivorship without domain ownership.** Finance and Sales may disagree; make authority explicit.
- **Merging before permission filtering.** Use least-privilege data handling in review tools.
- **Never reopening matches.** Entities change; support periodic review and split.

## Exercises with expected outcomes

1. Design a crosswalk record schema for Northstar and include match method, score, status, reviewer, and validity. **Expected:** supports deterministic and reviewed fuzzy matches and preserves source keys.
2. Given three customer records, decide which merge deterministically, which need review, and which are distinct. **Expected:** decisions cite identifiers or ambiguity, with confidence rationale.
3. Test a restricted attribute through a canonical entity lookup. **Expected:** unauthorized caller cannot see protected field or infer it from merge metadata.

## Summary

Entity resolution assigns canonical identity across heterogeneous sources while preserving source records, evidence, and review history. Deterministic, fuzzy, probabilistic, and graph-based methods have different precision/recall and governance profiles. Canonical IDs, aliases, survivorship, and permissions must be designed together. For newcomers, the essential idea is simple: decide carefully when two records are the same, write down why, and never lose the source identity.

## References

- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/` identity fixtures and tests.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, https://www.w3.org/TR/skos-reference/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
