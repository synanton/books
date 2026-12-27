# Shared Identity Registry

**Status:** frozen for migration (registry version 1.0.0)  
**Machine-readable companion:** [`identity-registry.json`](identity-registry.json)

This registry establishes one identity scheme for the synthetic insurance examples across the series. It resolves conflicts by **registering aliases and historical references**, not by silently renumbering existing material.

## Scheme

A canonical reference has the form:

```text
<scenario_id>:<entity_type>:<local_id>
```

- **Scenario ID:** `scn-<volume>-<slug>-v<major>` (for example `scn-v4-northstar-v1`).
- **Entity types:** `policy`, `document`, `claim`, `assertion`.
- **Local IDs:** remain valid in each volume's native schemas and records. Use the qualified form whenever a reference crosses volumes, scenarios, or ambiguity is possible.
- **Revision:** separate from identity. `POL-001` revision `r1` and `POL-001` revision `r2` are versions of the same logical document; when a reference must identify exact source bytes, use `<scenario_id>:document:<document_id>@<revision>`. Different source bytes never overwrite an existing revision.
- **Aliases:** display labels, filenames, RDF IRI local names, group keys (`policy-PL-2048`), and historical draft identifiers are aliases or historical references, not new canonical identities.
- **No silent reuse:** a retired or conflicting literal stays listed in `historical_references` with its resolution and disposition.

## Canonical scenarios

| Canonical scenario | Volume / use | Aliases | Policies | Documents |
|---|---|---|---|---|
| `scn-v1-home-v1` | Volume I generic demo | `examples/generic-insurance` | `SYN-HOME-001` | `synthetic-policy-v1` (`source/policy.txt`) |
| `scn-v2-home-flood-v1` | Volume II developer guide | `synthetic-home-flood-v1` | `POL-001` | `POL-001` (`policy-001.pdf` r1, `policy-002.pdf` r2), `POL-001-SCHEDULE`, `POL-001-END-01`, `POL-001-EXCL-01`, `POL-001-CLAIMS-GUIDE-01` |
| `scn-v2-alder-farms-parallel-v1` | Volume II Ch21 design illustration | — | `P-204` | none (text passage only) |
| `scn-v4-northstar-v1` | Volume IV Northstar packet set | `northstar-insurance-synthetic`, `synthetic-insurance-packet-set` | `PL-2048`, `PL-2049` | `doc-00421` (PL-2048 packet), `doc-00422` (PL-2048 endorsement), `doc-00423` (PL-2049 2027 packet) |
| `scn-v4-fg-graphfirst-v1` | Field-guide legacy research source | `scenario-0042`, `PHI` | — | `synthetic-policy-0042` (local endorsement label E-17) |
| `scn-example-graphfirst-v1` | Volume IV Ch11 graph-first corpus illustration | — | `SYN-EXAMPLE-001` | none (illustrative scenario record) |
| `scn-v2-iki-warehouse-v1` | Volume II Ch22 design-only business-scenario variant | IKI commercial property water-damage case | `P-100` | `P-100` v3, `S-100` v2, `E-17`, `FNOL-900`, `ENG-44`, `EMAIL-31`; claim `C-900` |

`scn-v4-fg-graphfirst-v1` remains a **legacy research source** and is not a public canonical example. `scn-v2-iki-warehouse-v1` is a labelled **design-only business-scenario variant** in Volume II Ch22; out-of-scope product strategy and roadmap material is not published here. It is distinct from the canonical `scn-v2-home-flood-v1` (`POL-001`) tutorial fixture; use qualified references wherever local labels collide (`E-17`).

## Resolved conflicts and historical aliases

| Historical literal / conflict | Context | Canonical resolution | Disposition |
|---|---|---|---|
| `doc-00422` carrying `PL-2049` | Volume IV Ch13 draft | `scn-v4-northstar-v1:document:doc-00423` | Corrected in Ch13; `doc-00422` is the PL-2048 endorsement |
| `doc-00423` as PL-2048 endorsement | Volume IV Ch10 draft | `scn-v4-northstar-v1:document:doc-00423` (PL-2049 2027 packet) | Corrected in Ch10 family/policy cluster |
| `doc-00424` | Volume IV Ch10 draft | `scn-v4-northstar-v1:document:doc-00423` | Retired draft alias; not used in published examples |
| `E-17` | Field-guide and IKI/Volume II source | Two distinct documents: `scn-v4-fg-graphfirst-v1:document:E-17` and `scn-v2-iki-warehouse-v1:document:E-17` | Namespace collision; qualified references required (Volume II Ch22 uses `scn-v2-iki-warehouse-v1:document:E-17@issued-after-inception`) |
| `policy-PL-2048` / `policy:PL-2048` | Volume IV grouping keys/subjects | `scn-v4-northstar-v1:policy:PL-2048` | Alias, not a separate policy |

## Document identity rules

- Volume IV schemas constrain `documentId` to `^doc-[0-9]+$`; existing V4 canonical documents follow `doc-<5 digits>`.
- Volume II uses local document IDs such as `POL-001-END-01` under `scn-v2-home-flood-v1`; the commercial-property business-scenario variant uses registered `P-100`, `S-100`, `E-17`, `FNOL-900`, `ENG-44`, and `EMAIL-31` under `scn-v2-iki-warehouse-v1`.
- Volume I uses `synthetic-policy-v1`; this remains its local document ID under `scn-v1-home-v1`.
- Future document IDs must be allocated in the registry before use; never derive a new document identity from a filename or display label.
- `doc-00431`–`doc-00434`, `doc-00499`, and `doc-00500` are Volume IV evaluation/rejection fixtures and are deliberately **not** assigned to a canonical scenario policy unless a future change registers them.

## Claim identity

The Volume II Ch22 design-only business-scenario variant has canonical claim `C-900` under `scn-v2-iki-warehouse-v1`; `FNOL-900` is a first-notice document, not a claim. The canonical `scn-v2-home-flood-v1` and Volume IV examples do not currently allocate claim IDs. Allocate claims as `<scenario_id>:claim:<local_id>` and record them here. Do not confuse a claim with an assertion, candidate field, or document ID.

## Assertions, policies, and derived keys

- **Policy ID** is the policy number scoped to its scenario; `policy-PL-2048`, `policy:PL-2048`, and RDF IRI local names are derived aliases.
- **Candidate assertion** and **accepted assertion** identities are separate; see [`terminology-and-evidence-contract.md`](terminology-and-evidence-contract.md). A candidate ID never becomes an accepted assertion by reuse.
- **Dataset group keys**, model versions, evaluation-report IDs, and release IDs are versioned artifact identifiers; they are not policy, document, or claim IDs.

## Change procedure

1. Add or update an entry in `identity-registry.json`; preserve previous entries in `historical_references`.
2. Update this human-readable table and any chapter references in the same change.
3. Never reuse a retired identifier for a different object.
4. Run `python3 -m unittest discover -s publishers/tests -v` and the publication build/audit commands.
