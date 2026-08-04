# QSS-1 Batch 3 — Amendment 05 (session consolidation, 2026-07-27)
Status: DRAFT pending Owner signature; on signature this file births
to qss1/ root as canon and the registration acts in A5-9 execute.
Authority chain: qss1_handoff_v6_2026-07-26.md (23422 B /
a72a0e01, narrative state) + measurements taken at rest on Drive
2026-07-27 (which override v6 for file contents per the Owner's
standing instruction) -> this amendment. Every pin below was
MEASURED this session, not transcribed.

## A5-0 · Purpose and finding of record
v6 §7 recorded six items of outstanding governance debt. This
amendment closes five of them and records four findings surfaced
while closing them. Nothing here creates law not already signed
except the acts explicitly reserved to the Owner at A5-9.

## A5-1 · Code pins — VERIFIED AT REST 2026-07-27
Nine code pins, 9/9 size and 9/9 sha256 against v6 §1, measured on
Drive at qss1/ root:

    b3_adapter.py            23847  bd627ddf882bb15e
    test_b3_adapter.py       44343  3dab66050e666c2b
    fetch_binance_vision.py  11450  59a47fba766b59b8
    b3_eval.py                4939  1c017fa089566ee0
    test_b3_eval.py           6152  ce1b44dfce14e411
    universe.py              24099  a0fde18f0a8673c3
    data_layer.py            13787  ad5998a4baa11f70
    b3_oi.py                 17213  8ae0388343b713aa
    test_b3_oi.py            22858  13631ec63deb3daa

Suite state at the same commit, three self-runner suites in fresh
interpreters, returncode 0 each, zero [FAIL] lines:

    test_b3_adapter.py  47/47
    test_b3_eval.py     10/10
    test_b3_oi.py       37/37

Environment baseline under which the above passed, recorded because
Pass A's byte-reproducibility was proven under an environment never
written down: python 3.12.13, pandas 2.2.2, numpy 2.0.2,
pyarrow 18.1.0, requests 2.32.4.

Data and governance pins measured at rest the same day:

    b3_membership.parquet     5921  a4e7b47f779771fd
    FROZEN_MANIFEST.sha256     589  52d24384baf7e706
    qss1_mistakes_register.md 6636  2b0eb82ec2ba179b
    qss1_assumptions_register 2071  dd61cec7503c9636
    qss1_look_register.md      807  06a56d147b10446d
    qss1_hypothesis_ledger.md 17505 5cf778a9c54ec5dd

## A5-2 · Pass A artifact reconciliation — the 199/198 question
FINDING, resolved. v6 §1 records "3,899 setups over 199 spells".
The artifact b31_setups_pre_oi.parquet (289752 B / 1ea56b283350,
pin re-verified) contains 3899 rows across 147 distinct symbols and
**198** distinct (symbol, spell) groups, not 199.

Cause, measured not inferred: passA_admitted_manifest.csv (19141 B /
5aebf678d2d2992b) lists 199 admitted frames spanning 148 symbols.
Set-differencing admitted against setups yields exactly one pair
with zero setups — **NPXSUSDT spell 0** — and **zero** pairs present
in setups but absent from the manifest. NPXSUSDT is single-spell, so
one cause explains both 148->147 symbols and 199->198 spells.

Recorded for canon, both figures distinct:
  - 199 admitted spell frames = the DOMAIN PROCESSED
  - 198 spell frames carrying >=1 setup
  - NPXSUSDT spell 0 = the admitted frame that produced none
  - 0 setups-without-admission = no provenance fault

v6 §1's phrase "over 199 spells" denotes the domain, not the count
carrying setups. No spell was lost. Runners iterating per
(symbol, spell) over the setup artifact will see 198 groups; this is
correct and is not a defect.

## A5-3 · B3-1 reported diagnostics — PRE-DECLARATION ADOPTED
The pre-declaration drafted 2026-07-25 (1730 B / bdb07c323629bf60)
is adopted verbatim and is reproduced in full below. It was
recovered from the session record and its byte-exactness confirmed
by hash match, which is itself the provenance proof: a 1730-byte
reconstruction cannot reach a specific sha256 by accident.

<<PREDECL-BEGIN>>
B3-1 REPORTED DIAGNOSTICS - PRE-DECLARATION (Owner, 2026-07-25)
Declared BEFORE any r_net exists. Both are "always reported, never
gated" per §5; neither alters a pass criterion, the ambiguity zone,
or any gate. Recorded now because once results exist the choice
cannot be made cleanly.

D-A  VETO-OPERATIVE SPLIT. Report pooled expectancy separately for
     setups with non-NaN oi_change (veto operative) and with NaN
     oi_change (veto inoperative; setup passed on absence of
     evidence). §6 disclosure 3 already requires the non-NaN
     FRACTION; this requires the EXPECTANCY on each side.
     Rationale: where OI is absent, B3-1 tests compression
     momentum WITHOUT the veto, not v3.2.0. If the two sides
     differ materially the veto is load-bearing; if they do not,
     it is decoration. Both findings are informative and neither
     is recoverable from veto counts.

D-B  LIQUIDITY TERCILE SPLIT. Report pooled expectancy by tercile
     of trailing 20-bar median USD volume (volume x close on the
     4h bar) at the setup bar, terciles computed over the pooled
     B3-1 setup set. This is NOT a cost diagnostic: cost drag was
     measured 2026-07-25 at a FLAT 0.030R across all three
     terciles (r_pct 5.91 / 5.92 / 6.16 percent), and the
     universe entry floor of $25M trailing-90d median daily quote
     volume means the thin tercile is ~$1.1M per 4h bar, not
     microcap. The declared question is whether EDGE itself
     varies with liquidity - untested, and not answerable from
     the pooled figure.

Neither diagnostic gates. A PASS is not withheld, nor a FAIL
overturned, on either. Gates are never loosened to manufacture
sample size, and this pre-declaration does not tighten them.
<<PREDECL-END>>

Adopted BEFORE Pass B, deliberately earlier than the "before any
r_net" condition the text itself states. Pass B's deliverable is the
OI coverage table, which is D-A's split denominator; signing after
seeing coverage would restore a degree of freedom the
pre-declaration exists to remove.

## A5-4 · D-2 executed — quarantine and rebuild
D-2 (QUARANTINE AND REBUILD) executed 2026-07-27. Ten legacy
data_cache/oi_*.parquet moved to quarantine/ under naming
convention B, <stem>_QUARANTINE_2026-07-27.parquet, following the
b3_membership_MATRIX_2026-07-12.parquet precedent.

Method: copy, verify destination at rest against the manifest,
delete source only after 10/10 verified. Not shutil.move — a rename
that half-completes on the Drive FUSE mount leaves an ambiguous
state with no surviving proof of the original bytes.

Gate values: the 2026-07-26 session-record hashes and the 2026-07-27
at-rest census were compared and diverged on ZERO of ten, so the
move gated on a single agreed manifest and the lossless claim
extends to "unchanged since 2026-07-26", not merely "unchanged
across the move".

Result, all predicted before the write and met exactly:
    data_cache/ top-level   172 -> 162 files
    data_cache/ bytes       114564615 -> 110025438
    data_cache/ oi_*        10 -> 0
    quarantine/             1 -> 11 files
    quarantine/ bytes       264878 -> 4804055
    daily/                  580 -> 580 (untouched)
    byte conservation across both directories: delta 0
    file-count conservation: 173 -> 173

Why convention B is load-bearing, verified against frozen source
rather than argued: oi_features.py:76 constructs
`Path(cache_dir) / f"oi_{sym}.parquet"` — an EXACT name, not a glob.
Under convention A a mis-passed cache_dir=quarantine/ would match
and load unverified bytes silently. Under B no constructed name can
ever match, so the failure mode becomes a clean absence.

Repository audit at the same time: oi_features.py:76 and b3_oi.py:389
are the ONLY two sites in the repository that construct an
oi_<SYM>.parquet path, and the repository contains no glob call for
parquet files anywhere. b3_oi.py contains no path literal, verifying
M-012 against the file rather than against documentation.

## A5-5 · Disclosures added to the §6 set
The following are ADOPTED as disclosure items, to be reported with
the B3-1 verdict. Their operative text is as recorded in v6 §6;
this section registers their adoption, and the Owner should confirm
each against v6 §6 before signature.

  1. E-2 admitted as the ninth disclosure.
  2. HOT-window inertia.
  3. Criterion (iii) weakness under the observed concentration.
  4. A-C7 L1 independence.

Adopted BEFORE Pass C for the same reason as A5-3: a disclosure set
finalised after r_net exists is not a disclosure set.

## A5-6 · Provenance event #3 — recorded, not adopted
Two artifacts appeared in the assistant's sandbox on 2026-07-27 at
03:01 UTC with no accountable provenance, inside a six-hour window
in which the assistant performed no work. Both were analogues of
artifacts then being composed.

    qss1_delivery_ledger_DRAFT.md   7178 B  c844b6892cc1a581
    qss1_cell_spell_resolve.py      7246 B  190597d6de2a1d65

Both were renamed *_QUARANTINE_unattributed_2026-07-27T0301Z.* and
never adopted, following the precedent of the two 2026-07-24 events.

A Colab VM-caching / Drive-FUSE-sync mechanism was proposed and
TESTED FROM INSIDE THE AFFECTED CONTAINER: /content absent,
/content/drive absent, google.colab not importable, zero Google
credentials, drive.google.com egress-blocked (HTTP 403). The
mechanism is physically unavailable and is recorded here as
DISPROVEN so that it is not re-proposed. Provenance is UNKNOWN.

Standing rule reaffirmed: any sandbox artifact whose creation is not
in the visible transcript is unattributed regardless of cause, and
is not adopted or reviewed.

## A5-7 · Law-citation standard
Owner ruling 2026-07-27: all references to laws and mistakes use the
hyphenated register form (M-006, A-05). The bare form is ambiguous
and this is now confirmed from the register itself, which records
"(chat label M-018)" against M-017, "(chat label M-019)" against
M-018, and "(chat label M-020)" against M-019 — chat labels ran one
ahead of register numbers through that stretch. The register header
additionally records "Inherits M1-M8+M10 (M11)" and a renumbering
was subsequently ratified.

## A5-8 · Non-effects (for the record)
Nothing here modifies frozen v3.2.0 code, the v3_2_0_frozen/
archive, the in-sample six, the registered spike whitelist, or any
threshold. FROZEN_MANIFEST.sha256 was placed at qss1/ ROOT and NOT
inside v3_2_0_frozen/, because M-011's converted law is "6.1
immutable-archive law now governs; no further writes ever" — the
intuitive placement beside the frozen seven is the registered
breach. No threshold gains a config surface. Pass A is not re-run
and its artifact is unmodified.

## A5-9 · Sign-off and registration acts
Owner signature line: OWNER  date: 2026-07-27

On signature, in order, each byte-verified: (1) this file births to
/qss1/qss1_b3_amendment_05.md; (2) the A5-3 pre-declaration is
thereby adopted and D-A/D-B become reportable-not-gating for B3-1;
(3) a delivery-ledger entry for A-05 is recorded in
qss1_delivery_ledger.md — an act that is executable only because
that file was born earlier the same day, and which A-04 could not
perform; (4) the queue advances to Pass B, opened with a
single-symbol pilot to MEASURE acquisition throughput rather than
estimate it.

STRUCK BY OWNER 2026-07-27 before signature: the former act (3),
"the M-023 append to qss1_mistakes_register.md executes", is struck
because that append executed under its own ruling earlier the same
day (register 6636 -> 7531 B, sha c1c8fca6188adc5d, verified at
rest). Subsequent acts renumbered; no other act is altered.

**Deliberately not closed here.** v6 §7's sixth item — whether the
hypothesis ledger's delivery section gains a forward pointer to the
new delivery ledger — remains open. It is an append to a canon file
and requires its own ruling.
