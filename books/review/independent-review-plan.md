# Independent Review and Correction Plan

**Status:** open — publication architecture frozen after PR #35–#40  
**Phase:** independent review and targeted correction (not another broad migration)  
**Scope:** five publications — Volumes I–IV and **LLMs as a Rail Yard — Explained Visually** — plus shared contracts, examples, publisher tooling, and release assets  
**Architecture baseline:** PR #40 applies the five-publication ownership map, reader journeys, shared-contract alignment, and 20-asset release manifest/validator. The publication architecture is now frozen.

## Freeze rule

Do not start another broad content migration or re-home whole chapters. This phase accepts only targeted, evidence-backed corrections:

- factual, citation, terminology, link, rendering, or boundary fixes;
- review findings with a named scope, source, and affected publications;
- tests/validation updates that protect an existing contract;
- corrections to README/publication metadata so it matches the actual build and release state.

Changes to shared identity, terminology/evidence, coordinate, or ownership contracts require the shared-contract change procedure and publisher tests. Chapter renames or new publications are out of scope for this phase.

## Three review tracks

### Track 1 — Technical and evidence review

**Question:** Are the technical claims, evidence boundaries, and examples defensible and internally consistent?

Review focus:

- Verify claim labels (`Implemented/test-backed`, `Recorded result`, `Reproduced result`, `Contract-only`, `Design-only`, `Tested`, `Documented`, `Planned`) match the cited evidence and scope.
- Check recorded experiments and artifacts against their pinned revisions/manifests; never present a recorded result as independently reproduced.
- Check cross-volume technical consistency: evidence coordinates, candidate/accepted assertion lifecycle, ontology/graph construction boundaries, teacher/HITL/rights, retrieval/authorization, agent/governance boundaries, and model-internals vs domain-adaptation ownership.
- Verify identity/scenario references against the shared identity registry; check examples remain synthetic/rights-safe and do not imply a deployed integrated pipeline.
- Spot-check external citations, source catalog entries, and claim-register coverage.

Exit evidence: reviewer name/date, scope, list of checked claims/chapters, corrections applied, residual risks, and sign-off or explicit exceptions.

### Track 2 — Editorial, reader-path, and copy review

**Question:** Can a reader move through the set without unexplained prerequisites, contradictory terminology, or avoidable repetition?

Review focus:

- Test the four representative journeys in [`../ontology-kg-in-practice-series/series-plan.md`](../ontology-kg-in-practice-series/series-plan.md#series-map-reader-facing) against the actual generated editions, not only Markdown links.
- Check chapter openings, prerequisites, learning objectives, transitions, summaries, exercises, and glossary/terminology consistency against [`chapter-ownership-matrix.md`](../migration/chapter-ownership-matrix.md).
- Review titles, heading hierarchy, tables, equations, captions, footnotes, references, appendices, and TOC/navigation.
- Inspect generated PDF and EPUB in at least two readers; check page breaks, figure/table rendering, equations, links, accessibility/alt text, and copy-editing quality.
- Confirm no duplicated generic model-internals tutorial leaked back into Volumes I–IV; confirm companion remains independently readable.

Exit evidence: reviewer name/date, journey/edition checklist, visual-inspection notes (reader/OS/viewer), corrections applied, and residual copy/design issues.

### Track 3 — Publication, CI, and release review

**Question:** Does the reviewed source produce the exact expected release assets reproducibly, with no publication-boundary leaks?

Review focus:

- Run `python3 -m unittest discover -s publishers/tests -v`, schema validation, Volume IV audits, and `python3 publishers/build_books.py` on the review commit.
- Verify the clean build produces exactly **20 assets** (4 volumes + 1 companion × PDF/EPUB/HTML/Markdown) and that `publishers/validate_release_manifest.py` passes against both `dist/build-report.json` and a release-assets copy.
- Verify `.github/workflows/build-books.yml` and `.github/workflows/release-books.yml` include all five publications in their verification/asset assembly and use the same release-manifest validator.
- Check `README.md`, `PUBLICATION.md`, `series-plan.md`, and release metadata against current build counts/status; update stale statements.
- Check release artifacts and tracked publication inputs for private paths, credentials, internal product strategy/roadmaps, or unpublished artifacts; preserve intentional recorded experiment provenance.
- Record whether CI run ID/commit and release tag/asset list match the reviewed commit.

Exit evidence: CI run URL/commit, build/test/audit results, asset count/hash check, README/docs diff, boundary-scan result, and release approval/exception record.

## Review status tracker

| Track | Status | Reviewer | Commit/release | Findings / exit evidence |
|---|---|---|---|---|
| Technical and evidence review | Open | TBD | — | Independent technical reviewer required |
| Editorial, reader-path, and copy review | Open | TBD | — | Reader/editor review + visual PDF/EPUB inspection required |
| Publication, CI, and release review | Open — automated checks passing on PR #40/review branch; independent sign-off pending | TBD | See latest CI run / build report | Automated 43-test/audit/20-asset gates pass; human release sign-off required |

## Correction workflow

1. Open a focused issue/PR for each finding; reference the track, publication/section, source evidence, and desired correction.
2. Keep corrections small and scoped; do not combine unrelated migrations or architecture changes.
3. Update tests/contracts/provenance when a correction changes a protected invariant or recorded artifact.
4. Re-run publisher tests, schema/evidence/consistency audits, full build, and release-manifest validation.
5. Record the correction in the review log/PR and obtain the relevant track reviewer's sign-off.

## Acceptance criteria for moving beyond review

- All three tracks have a named reviewer and completed exit evidence, or explicitly documented accepted exceptions.
- No unresolved high-severity technical/evidence, publication-boundary, or release-blocking finding remains.
- CI build passes for the reviewed commit; generated release assets match the 20-asset manifest; README/publication docs reflect the reviewed state.
- Independent review has approved the publication scope; automated checks remain a gate, not a substitute for human technical/editorial judgment.
