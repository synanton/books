# Publication and licensing policy

This repository is a technical book-production workspace. Making the repository public is a separate publication decision; public visibility does not itself grant permission to reuse third-party material.

## Current publication status

- The four volumes and the **LLMs as a Rail Yard — Explained Visually** companion are technical drafts. Independent human editorial and technical approval remains pending and is organized into the three review tracks in [`books/review/independent-review-plan.md`](books/review/independent-review-plan.md); the publication architecture is frozen while targeted review corrections proceed.
- The Markdown chapters/manuscripts, source catalog, claim register, examples, diagrams, provenance records, and publishing tools are the authoritative working sources.
- Files under `dist/` and `books/ontology-kg-in-practice-series/shared/diagrams/build/` are generated build outputs. They must be rebuilt from the source tree, are excluded from Git, and are not edited manually.
- A successful automated build establishes that the documented structural and format checks passed. It does not establish factual correctness, legal clearance, editorial approval, or permission to redistribute cited material.
- This repository currently has no root-level `LICENSE`. Do not infer an open-source or open-content license from public visibility.

## Before changing repository visibility

Complete and record a human publication review:

1. **Authorship and ownership**
   - Confirm that original chapters, examples, diagrams, code, and other contributions may be published by this repository owner.
   - Confirm contributor permissions and preserve required attribution.
2. **Third-party material**
   - Review every source, quotation, adapted figure, image, dataset, code sample, and copied or modified excerpt.
   - Record the applicable license or permission, attribution requirements, and redistribution restrictions.
   - Link to sources where possible; do not assume that citation alone grants redistribution rights.
3. **Data and privacy**
   - Search the current tree and relevant Git history for credentials, tokens, private URLs, personal data, confidential project details, and accidentally committed files.
   - Review repository-status snapshots and case studies for information that is approved for public disclosure.
4. **Licensing decision**
   - Choose an explicit license for original code and, separately if needed, original book content.
   - Do not apply a blanket license to third-party material. State clearly which files or materials are excluded and retain their original rights.
   - Add the selected license files and notices only after the rights review is complete.
5. **Generated editions**
   - Rebuild all four volumes and the companion from the reviewed source tree.
   - Inspect the resulting PDF and EPUB visually, and verify metadata, links, citations, and attribution in the generated editions. For the companion, also review the preserved experiment provenance/source revision in `PROVENANCE.json` and its `rights` metadata.
6. **Final approval**
   - Record the reviewer, date, scope, unresolved exceptions, and publication decision before enabling public distribution.

## Automated build behavior

The existing GitHub Actions workflow in `.github/workflows/build-books.yml` runs the Northstar labs, Domain Adaptive Intelligence lifecycle/fixture checks, audits Volume IV evidence consistency, and builds all four volumes plus the standalone companion on relevant pull requests and pushes to `main`, and can also be started manually.

The workflow:

- installs the documented Pandoc, Graphviz, XeLaTeX, and Poppler toolchain;
- runs `python publishers/build_books.py`, including manuscript, link, diagram, and output-format validation;
- runs `python3 publishers/validate_release_manifest.py --build-report dist/build-report.json --require-files` against the source-controlled `publishers/release-manifest.json` (exactly 20 expected assets across 5 publications);
- uploads the generated Markdown, HTML, EPUB, PDF, diagrams, `dist/release-manifest.json`, and build reports as a workflow artifact;
- retains each artifact for 30 days.

Generated editions, rendered diagram derivatives, and build reports are deliberately **not committed to the source branch** (see `.gitignore`). This keeps Markdown, Graphviz `.dot` sources, companion experiments/provenance, and other source assets authoritative, avoids bot-generated commit loops, and makes each artifact traceable to the workflow run and source commit. The existing `.github/workflows/release-books.yml` workflow rebuilds all four volumes and the companion when a `vMAJOR.MINOR.PATCH` tag (for example, `v0.1.0`) is pushed, then attaches the 20 PDF, EPUB, HTML, and Markdown editions to a GitHub Release with the same short version as its release title. The release version is passed to the publisher and displayed on each volume's first page alongside the build date; the companion preserves its source edition metadata and is listed with the release version in the build report/release manifest. Manual dispatch retains the explicit `release_version` input for rebuilding an existing release. It removes non-publication assets from an existing release so obsolete optional assets do not remain alongside the current editions. A successful build does not itself constitute editorial, legal, or publication approval.

## Suggested branch protection

After Actions is enabled, configure `main` to require pull requests and the **Build books** status check. Also consider requiring the branch to be up to date before merge and disallowing force pushes and branch deletion. Select the exact check name shown by the first successful workflow run.
