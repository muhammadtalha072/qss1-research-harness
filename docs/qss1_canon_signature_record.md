# QSS-1 — CANON SIGNATURE RECORD
Status: **CANON on birth.** This file is itself the record; it carries no
draft state.

**Purpose.** Three documents born to canon on 2026-07-28 and 2026-07-29
each open with the line *"Status: DRAFT pending Owner signature."* All
three are Owner-signed canon. This file resolves that contradiction
without editing any of them.

**Why the contradiction exists, recorded rather than hidden.** Each
document was installed by a **byte-identical copy** of the artifact the
Owner reviewed and signed, so that the hash the Owner signed is the hash
at rest in canon. Editing the status line at install would have broken
that identity and made the signed hash unverifiable. Byte-integrity was
prioritised over cosmetic accuracy. This file is the append-only
consequence of that choice, per R-A7-7: **signed text is never edited.**

---

## Signature register

| document | bytes | sha256 | signed | status |
|---|---|---|---|---|
| `qss1_b3_amendment_07.md` (A-07 v2.2) | 38472 | `9f022ec2b7f8dcc2abb158cf295cc7ecbb7a0bfe3ec5cade063436c7cf853660` | 2026-07-28 | **SIGNED CANON** |
| `qss1_b3_amendment_07_ERRATUM_01.md` | 10124 | `319b8880cb19045b0f135b4b37c86d285a0b425444353a86775b77411993fa9c` | 2026-07-29 | **SIGNED CANON** |
| `qss1_b31_verdict.md` (B3-1 Verdict) | 25695 | `dce1f5b246ce0905112487c0f2f43359be647ab4ede7c99ea342f66008a1333b` | 2026-07-29 | **SIGNED CANON** |

**Reading rule.** Where any of the three documents above says *"Status:
DRAFT pending Owner signature"*, that line is a **residue of the signed
artifact's own text** and does not describe the file's standing. The
table above governs. A document listed as SIGNED CANON is canon; its
registration acts have executed and are recorded in
`qss1_delivery_ledger.md`.

## Superseded drafts — not canon, retained untouched

| file | bytes | sha256 prefix | standing |
|---|---|---|---|
| `b3_drafts/qss1_b3_amendment_07_v1_UNSIGNED_SUPERSEDED.md` | 20136 | `d8da4c65b13335dd` | A-07 v1. Persisted to Drive, **never signed**. Superseded by v2.2. |
| `b3_drafts/qss1_b3_amendment_07_v2_2_DRAFT.md` | 38472 | `9f022ec2b7f8dcc2` | Byte-identical to signed canon; the reviewed artifact. |
| `b3_drafts/qss1_b3_amendment_07_ERRATUM_01_DRAFT.md` | 10124 | `319b8880cb19045b` | Byte-identical to signed canon; the reviewed artifact. |
| `b3_drafts/qss1_b31_verdict_DRAFT.md` | 25695 | `dce1f5b246ce0905` | Byte-identical to signed canon; the reviewed artifact. |
| `qss1_b3_amendment_07_v2` (31371 B) | — | `a00a956f8dd17f9d` | Drafted 2026-07-28, **never persisted, never signed**. |
| `qss1_b3_amendment_07_v2_1` (37715 B) | — | `09cd64574c1d8f6e` | Drafted 2026-07-28, **never persisted, never signed**. |

A-06 (`qss1_b3_amendment_06.md`) was drafted and **never signed**; it is
superseded clause by clause by A-07 §A7-1 and carries a supersession
marker in `b3_drafts/`.

## Standing rule adopted here

> **Signed text is never edited.** Where a signed artifact's own text
> conflicts with its standing, the conflict is resolved by an
> append-only record such as this one, never by amending the signed
> file. Any future canon birth that installs a reviewed artifact
> byte-identically adds its row to the signature register above in the
> same session it is born.

## Not changed by this file

Nothing here modifies any signed document, any register, any frozen
module, the `v3_2_0_frozen/` archive, or any artifact pin. It creates no
rule beyond the standing rule stated above, reverses no ruling, and
alters no verdict. The three documents' contents are exactly as signed.
