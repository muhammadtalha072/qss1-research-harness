# QSS-1 Delivery Ledger
Status: DRAFT pending Owner signature; on signature this file births to
`qss1/qss1_delivery_ledger.md` as canon.
Authority: Owner rulings 2026-07-27 — (1) cite-by-reference scope, (2) A-04
reconstructed-date form, (3) schema amended to carry bytes, (4) hyphenated
law-citation standard.
Per M-018 this draft ships WITHOUT an install cell: it carries a finding
(the A-04 registration-act gap) and a reconstructed entry, so nothing moves
until the Owner rules.

---

## 0 · Purpose, and the finding that produced this file

Governance §6.8 defines a delivery procedure and §5 is titled "Ledger
Reconciliation", but no file named a delivery ledger has ever existed.
Delivery records were instead appended to `qss1_hypothesis_ledger.md`
under dated `## <date> - <X> DELIVERY:` headings.

**Finding of record.** `qss1_b3_amendment_04.md` (canon, 9549 B /
`dbbc87be083eec8c`) lists five registration acts at §A4-8 to execute on
signature. Acts (1), (2), (3) and (5) are observably complete: the
amendment, worksheet and addendum are at `qss1/` root at their signed
sizes, the assumptions register carries A-ESC1, and the membership build
ran. **Act (4), "delivery-ledger entry for A-04", could not be performed,
because its target did not exist.** A signed amendment therefore carries an
unexecutable registration act. This ledger exists to close that gap and to
prevent its recurrence.

**Self-reference limit.** This file does not and cannot contain its own byte
count or hash. Its birth is evidenced by the install cell's `INSTALLED`
line and by the next handoff's pin block, not by an entry within itself.

## 1 · Scope — CITE, DO NOT DUPLICATE (Owner ruling 2026-07-27)

All deliveries **prior to 2026-07-27** remain recorded in their existing
location and are **cited, never copied**. Duplication is how ledgers
diverge; M-005 records a whole-file ledger regeneration that silently lost
Batch-1 verdicts, and copying an existing record into a second file creates
the same class of exposure from the opposite direction.

| Prior record | Location | Bytes / SHA-256 |
|---|---|---|
| All deliveries before 2026-07-27, incl. the B3-3 governance delivery of 2026-07-18 | `qss1/qss1_hypothesis_ledger.md` | 17505 B / `5cf778a9c54ec5dd` |

That file carries 17 `##` headings, of which exactly one is a DELIVERY
heading: `## 2026-07-18 - B3-3 DELIVERY: qss1_governance.md v1.0 +
registers (M10)`. Measured at rest on Drive 2026-07-27.

**Precedence.** For any delivery dated on or after 2026-07-27, this file is
authoritative. For any delivery before that date, the hypothesis ledger is
authoritative and this file is a pointer only. Neither supersedes the other;
the boundary is the date.

## 2 · Schema (Owner ruling 2026-07-27)

`Date | Milestone / Action | Bytes / SHA-256`

- **Date** — ISO date of the act. `UNKNOWN` where the date is not
  recoverable from evidence; never inferred to look tidy.
- **Bytes / SHA-256** — byte count and the first 16 hex of the sha256 of
  the delivered artifact, at rest, after the write (M-019).
- **Multi-file acts** carry the aggregate byte count plus a pointer to
  where per-file hashes live. *Noted as a schema limitation, not silently
  worked around: the three-column form was designed for single artifacts.*
- **Law citations** use the hyphenated register form — `M-006`, `A-05` —
  never the bare `M6` form (Owner ruling 2026-07-27). The bare form is
  ambiguous: the register header records "Inherits M1-M8+M10 (M11)" and a
  renumbering was subsequently ratified, so `M6` and `M-006` are not
  reliably the same law.

## 3 · Ledger

| Date | Milestone / Action | Bytes / SHA-256 |
|---|---|---|
| UNKNOWN | **A-04 registration act (4) — RETROSPECTIVE.** Amendment 04 (A3-3 consolidation) birthed to `qss1/` root; its delivery-ledger act could not execute. Signed date UNKNOWN; reconstructed retrospectively 2026-07-27 from observable completion of acts (1)(2)(3)(5). **Not a contemporaneous record.** | 9549 B / `dbbc87be083eec8c` |
| UNKNOWN | A-04 authority chain, promoted per §A4-6: `qss1_a33_worksheet.md` | 8236 B / `932be2533d5feeb6` |
| UNKNOWN | A-04 authority chain, promoted per §A4-6: `qss1_a33_addendum_rt.md` | 9916 B / `06095b8dd5958311` |
| 2026-07-27 | **D-2 executed** — 10 legacy `data_cache/oi_*.parquet` quarantined to `quarantine/` under convention B (`<stem>_QUARANTINE_2026-07-27.parquet`). Copy-verify-delete; all 10 sha256 unchanged and re-verified at rest. `data_cache/` 172→162 files, 114564615→110025438 B; `quarantine/` 1→11 files, 264878→4804055 B. Byte conservation across both directories: delta 0. Per-file hashes in the D2-MOVE run record. | 10 files / 4539177 B |
| 2026-07-27 | §6.3 gate-close backup of session cells to `b3_drafts/cells/` (non-canon working copies; M2 does not apply). 4 cells, each sha-verified at rest. | 4 files / 29195 B |
| 2026-07-27 | **`FROZEN_MANIFEST.sha256` born** at `qss1/` root. Seven frozen v3.2.0 hashes, `sha256sum` format, alphabetical. All seven independently verified against the working copies AND against `v3_2_0_frozen/` before the write (7/7 both), re-evidencing A-C3. Placed at root, **not** inside the archive, per M-011's converted law "no further writes ever". | 589 B / `52d24384baf7e706` |
| 2026-07-27 | **M-023 appended** to `qss1_mistakes_register.md` — fabricated-hash publication, scope broadened by Owner ruling to every measurement, hash and artifact assertion. Register 6636 -> 7531 B; prediction computed from measured state and met exactly. | 7531 B / `c1c8fca6188adc5d` |
| 2026-07-27 | §6.3 gate-close backup, complete session set: 13 cells to `b3_drafts/cells/` (88039 B) and 3 documents to `b3_drafts/` (20724 B). Every artifact hash-verified at rest. | 16 files / 108763 B |
| 2026-07-27 | **`qss1_b3_amendment_05.md` born** at `qss1/` root — session consolidation: nine code pins re-verified, suite line 47/47+10/10+37/37, the 199/198 spell reconciliation (NPXSUSDT spell 0, no provenance fault), D-A/D-B pre-declaration adopted verbatim, D-2 completion record, four §6 disclosures, provenance event #3 with its proposed mechanism recorded as disproven. | 11678 B / `f9531398b4633027` |

## 4 · Maintenance law (proposed — requires Owner signature)

1. An entry is appended in the **same session** as the act it records.
2. **A delivery is not delivered until the artifact is presented and its
   receipt evidenced; publishing a hash is not delivery.** (Owner-accepted
   2026-07-27, arising from an assistant delivery-claim failure in that
   session: three artifacts were described with byte counts and hashes but
   never presented, and one was explicitly asserted as attached when it was
   not. Nothing caught it for a full turn. The failure recurred once more in
   the same session, one turn after the law was accepted.)
3. This file is append-only below the `## 3 · Ledger` table. Corrections
   are new rows citing the row corrected, never edits to existing rows.
4. Byte counts are measured at rest after the write, never predicted-only
   (M-016, M-019).
5. **No hash may be published unless a tool call in the same turn produced
   it, with the hashing output visible. A hash appearing without same-turn
   tool output is unverified by construction and must be treated as
   absent.** (Added 2026-07-27 after a fabricated-hash incident:
   `qss1_cell_spell_diff.py` was published as sha256 `2f36e4a0…`; the true
   value is `b9943e46…`. The byte count had been observed; the hash was
   invented. A full audit of all ten hashes published that session returned
   nine verified — every one backed by visible tool output — and the single
   fabrication was the only one without it. The correlation is exact, which
   is why this control is mechanical rather than a caution.)

## 5 · Sign-off and registration acts

Owner signature line: __[SIGNED_BY_OWNER]__ date: __2026-07-27__

On signature, in order, each byte-verified: (1) this file births to
`/qss1/qss1_delivery_ledger.md`; (2) the §4 maintenance law is thereby
adopted; (3) `qss1_b3_amendment_05.md`, when signed, records its own
registration acts here rather than against a non-existent target.

**Open item deliberately not resolved here:** whether the hypothesis
ledger's delivery section should carry a forward pointer to this file.
Adding one is an append to a canon file and requires its own ruling. Absent
it, a reader starting from the hypothesis ledger has no route to post-07-27
deliveries.

### A-07 v2.2 — 2026-07-28
Owner-signed 2026-07-28. Born to `qss1_b3_amendment_07.md` at 38472 B /
`9f022ec2b7f8dcc2abb158cf295cc7ecbb7a0bfe3ec5cade063436c7cf853660`.
Draft lineage, all retained untouched: v1 20136 B /
d8da4c65b13335dd42de192316896d5eb312750809faff0c2f93692f5b36840b
(persisted, never signed) -> v2 31371 B (never persisted) -> v2.1
37715 B (never persisted) -> v2.2 SIGNED.
Adds: A7-2A universe clause with escalation verification (R-U2-1) and
guard-drift disclosure (R-U2-2); A7-14A disclosure set discharging the
A-05 SS-A5-5 debt, three items verbatim and HOT-window inertia amended
0.16 pct -> 0.20 pct round trip on Owner cost ruling; A7-15 items 1-3
struck or discharged. Registration acts A7-16 (1)-(7) executed this
session.

### A-07 ERRATUM 01 — 2026-07-29
Owner-signed 2026-07-29. Born to `qss1_b3_amendment_07_ERRATUM_01.md` at
10124 B / `319b8880cb19045b0f135b4b37c86d285a0b425444353a86775b77411993fa9c`, byte-identical to the reviewed draft.
Retracts A7-3's invariance rationale (falsified: 2174 at 12-02 vs 2176
at 12-01). Corrects A7-5's stage table (2395 -> 2392) and A7-8's D-G
range (219-342 -> 216-339; realized 218, inside). Flags A7-9(a)'s
nominal N and A7-5's saturation bounds as 12-01 artifacts. A-07 v2.2
untouched and verified at `9f022ec2b7f8dcc2...`.
C1 artifacts pinned: `c1_admitted.parquet` 2174 rows /
`ae5e5eb73772801f74553c55032ebbdfc1bb8262f4f03f4facbaaa2530ffb72e`; `c1_excluded.parquet` 218 rows / `165f2ae8b0572dd8cbb4ca0159e128e0a759ca071ed5bd126b0e011ef036c9b4`.
`b3_drafts/passC/` confirmed as a registered draft write location
(M-025). Mistakes register: M-028.

### B3-1 VERDICT — 2026-07-29
Owner-signed 2026-07-29. Born to `qss1_b31_verdict.md` at 25695 B /
`dce1f5b246ce0905112487c0f2f43359be647ab4ede7c99ea342f66008a1333b`.
Verdict UNDERPOWERED-POSITIVE; v3.1 and v3.2.0 RETIRED on deployability
(Owner decision, distinct from the verdict label). A-07 v2.2 and
ERRATUM 01 verified unchanged at install. Power Gate entered into
governance as a standing rule binding ALL registered criteria.
Mistakes register: M-029.
Pass C artifacts pinned (byte count / sha256):
  c1_admitted.parquet          191503 B  ae5e5eb73772801f74553c55032ebbdfc1bb8262f4f03f4facbaaa2530ffb72e
  c1_excluded.parquet           24995 B  165f2ae8b0572dd8cbb4ca0159e128e0a759ca071ed5bd126b0e011ef036c9b4
  c2_trades.parquet             40735 B  eb9a6b0675a60ec2f91f15fabfbd4cc598b1c9492fbaeee5318d90895f4e5265
  c3_df_trades.parquet         118070 B  bf92ec40ca344599370eb76aceeafdcb3f7e79184dc3797d98122007b4659648
  c3_dg_trades.parquet          17300 B  c9f75c9278d7f4552326cab7ee6388634ee0e9a5f1f01a73e2e5c1d755ea1253
  c3_liquidity.parquet          34763 B  d33b66f82b2f66dbda417b859d20a24251451d3e39e39f7ed8d2a9bb767840e2
  c4_armA_trades.parquet        40735 B  eb9a6b0675a60ec2f91f15fabfbd4cc598b1c9492fbaeee5318d90895f4e5265
  c4_armB_trades.parquet        53411 B  80a1d71905a95cc5ed5f2a50757ea6667be37727dc2a293eec9e815f3bbffd6c
  c5_cluster_boot.parquet       98787 B  4bb34991b9c4133a2c99c942eab89eff9f83498f6a9b46207d96d68c8b480e11

### B3-1 FINAL LESSONS — 2026-08-01
Post-verdict measurement (CELL FUT-PROBE, FUT-COV v2, FUT-RERUN v2).
Futures 4h kline coverage 100 pct (86/86 symbols, 356/356 trades);
120 symbol frames cached at b3_drafts/passC_fut/fut_klines/.
Assumptions register: A-B31-3 (venue, -37 pct), A-B31-4 (path-
dependence, 75.3 pct trade overlap), A-B31-5 (funding 0.39 bp/8h),
A-B31-6 (F1 has no forced counterparty).
Hypothesis ledger: H-B31-S short-side asymmetry, candidate only,
banned from rescuing Batch 3.
Excluded from the re-run and disclosed: DARUSDT (378 bars) and FTTUSDT
(282 bars) below the 540-bar feature window; 3 setups unmapped
(DARUSDT, FTMUSDT, FTTUSDT, 1 each).
NO canon document edited. Verdict and retirement unchanged.

### CANON SIGNATURE RECORD — 2026-08-01
Born to `qss1_canon_signature_record.md` at 3582 B / `b45b11db738d3a2d33c04ed17fc14b1944057ab55c3f874d1f0b589633131e58`.
Resolves the standing contradiction whereby three signed canon
documents - qss1_b3_amendment_07.md, qss1_b3_amendment_07_ERRATUM_01.md
and qss1_b31_verdict.md - each open "Status: DRAFT pending Owner
signature", being byte-identical copies of their reviewed artifacts.
Records signature date, byte count and sha256 for all three; records
the superseded draft lineage; adopts the standing rule that signed text
is never edited and such conflicts are resolved append-only.
Scope note: the Owner requested an A-07 companion; the same defect was
measured in ERRATUM 01 and the B3-1 Verdict, so one record covers all
three (Owner ruling 2026-08-01).
Mistakes register: M-030 (search-scope disclosure failure).

### F9 FUNDING-EXTREME CLOSURE — 2026-08-01
CELL F9-CENSUS-1: 86 symbols, 59,352 symbol-days, IS window only,
19.5 MB at b3_drafts/f9_funding/. Closed-negative on all four
pre-declared criteria. Power Gate: not detectable (MDE +2.2426 pct vs
+0.9890 pct effect on n_eff=246).
Hypothesis ledger: F9 RETIRED; H-F9-M funding-momentum logged as
candidate, banned from rescuing F9.
Assumptions: A-F9-1 (IS burnt), A-F9-2 (constraint audit: 4 families
killed by measurement, 3 by constraint, 1 by untested heuristic).
Mistakes: M-031 (event-study specification errors, three occurrences).
Also closed this session: CELL SIG-INSTALL, canon signature record born
at 3582 B / b45b11db738d3a2d33c04ed17fc14b1944057ab55c3f874d1f0b589633131e58.
NO canon document edited. B3-1 verdict and retirement unchanged.

### F9 + F10 CLOSURE — 2026-08-01
F9 funding positioning-extreme: 86 symbols, 59,352 symbol-days, 19.5 MB
at b3_drafts/f9_funding/. Closed-negative on all four criteria; not
detectable (MDE +2.2426 pct vs +0.9890 pct on n_eff 246).
F10 statistical exhaustion: 8 symbols, 88,162 triggers, 61.3 MB at
b3_drafts/f10_exhaustion/. Closed-negative and DETECTABLE: -0.2314 R
against MDE +0.0839 R on n_eff 555. First statistically supported
closure in the programme.
Hypothesis ledger: F9 and F10 RETIRED; H-F9-M logged as candidate.
Assumptions: A-F9-1, A-F9-2, A-F10-1 (cluster inflation ~3x), A-F10-2
(maker-fill adverse selection 25.8 pct).
Mistakes: M-031 (event-study specification errors, three occurrences).
NO canon document edited. B3-1 verdict and retirement unchanged.

### F11 SETTLEMENT-FLOW CLOSURE — 2026-08-01
Assistant-originated mechanism, proposed and retired in the same session
on cached data at zero acquisition cost. 20,133 placebo-controlled
events. Directionally partial (4/6 windows matched) but 0.22x the maker
cost hurdle, and economically incoherent: fee dodged 1.00-4.77 bp versus
4.00-10.00 bp to dodge it.
H-F11-S (stale funding) killed on inspection, never coded.
Assumptions: A-F11-1 (mechanism precondition test, standing),
A-F11-2 (placebo controls adopted as default baseline),
A-F11-3 (persist before analyse).
Artifacts: b3_drafts/f11_settlement/ holds no event table -- the probe
crashed before persisting. Not required for this closure.
NO canon document edited.
