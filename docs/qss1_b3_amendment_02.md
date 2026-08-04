# QSS-1 Batch 3 — Amendment 02
**Status: FROZEN — approved by Talha 2026-07-12; EWYB/LITEB identity-verified per A2-6. No market data touched.**
Scope: identity corrections from the one-time NAME-ONLY symbol audit
(680 symbols, `b3_symbol_audit.csv`, 15,372 B, dual-audited 2026-07-12).
Authority: Amendment 01/A4 (enumeration frozen at code sign-off; identity
corrections permitted pre-market-data, logged as amendment lines).

---

## A2-1 · Legacy `OLD`-suffix alias → exclude (enumerated, not pattern)
Archive-wide sweep found exactly one `*OLD` base:

| symbol | identity | action |
|---|---|---|
| USDSOLD | StableUSD — legacy holder of the USDS ticker, archived under Binance's `OLD` rename convention after Sky reused USDS | → STABLE_FIAT_BASES |

Rule as signed: **explicit enumeration only.** No `*OLD` pattern matching.
Any future `OLD`-suffixed base requires an individual identity check and
its own amendment line.

## A2-2 · Missed stablecoins (R1 materialized) → exclude
| symbol | identity | action |
|---|---|---|
| BFUSD | Binance yield-bearing USD-pegged asset (2024) | → STABLE_FIAT_BASES |
| BKRW | Binance Korean Won stablecoin (2020–21, delisted) | → STABLE_FIAT_BASES |

## A2-3 · NEW exclusion class: tokenized equities / ETFs
Definition: exchange tokens pegged to off-exchange equities or equity ETFs
(ticker + `B` issuance pattern). **Enumerated list only — no `*B` suffix
rule** (protects ARB-class names). 15 members:

| base | underlying | confidence |
|---|---|---|
| AMDB | AMD | high |
| CRCLB | Circle (CRCL) | high |
| INTCB | Intel | high |
| METAB | Meta Platforms | high |
| MSFTB | Microsoft | high |
| MSTRB | MicroStrategy | high |
| MUB | Micron (MU) — completes the semiconductor set | high |
| NVDAB | Nvidia | high |
| PLTRB | Palantir | high |
| QQQB | Invesco QQQ ETF | high |
| SNDKB | SanDisk | high |
| SPCXB | SpaceX (tokenized pre-IPO) | high |
| TSLAB | Tesla | high |
| EWYB | iShares MSCI South Korea ETF (EWY) | confirmed |
| LITEB | Lumentum (LITE) | confirmed |

Strike option resolved: Talha requested identity verification of the two
lower-confidence rows instead; both confirmed (A2-6). All 15 excluded.

**Lookalikes explicitly ruled IN** (established crypto identities, on the
record so this list is never re-litigated): AMB, ARB, BB, CKB, DGB, MOB,
PHB, SHIB, TRB, VIB, YB.

## A2-4 · XAUT ruling → KEEP (Talha, 2026-07-12)
Tether Gold stays in the universe: gold exposure is an intentional asset
class (PAXG in-sample); XAUT is another representation of it, not a
fiat/crypto peg. Logged so the decision is explicit, not implicit.

## A2-5 · Audit completion statement
- Name-only throughout: zero kline, volume, or performance data touched.
- Structure: 680 rows, 680 unique, 0 flag/reason mismatches; in-sample
  six exact; all 50 leveraged bases suffix-valid; included suffix-enders
  exactly {JUP, SYRUP}.
- Frozen-list matches: stable/fiat 22, wrapped/pegged 4 (BETH, BNSOL,
  WBETH, WBTC). Over-enumerated no-ops behaved as designed.
- Unknown-identity smallcaps left IN per narrow scope (flag list only):
  KGST, U, MET, MUBARAK*, NOM, YB, ZBT, OPG, OPN, ROBO, MMT, SOMI, ZKC,
  NIL, MIRA, TOWNS, TREE, TURTLE, SAPIEN, NIGHT, 币安人生.
  (*MUBARAK is a distinct token, unrelated to MUB.)

## Effect on counts (upon approval)
Excluded 82 → **100** (+3 stable/fiat, +15 tokenized equity/ETF).
Included 598 → **580**.

## Implementation upon approval (no earlier)
1. `universe.py`: add {USDSOLD, BFUSD, BKRW} to STABLE_FIAT_BASES; add
   frozen TOKENIZED_EQUITY_BASES (15) + classification branch
   `"tokenized equity/ETF"`.
2. `test_universe.py`: new class test + explicit assertions that the three
   stables classify excluded and that all eleven lookalikes stay included.
3. Re-run suite; hand back re-verified files with new byte counts.
4. Only then: volume fetch (R6).

## A2-6 · Identity verification (2026-07-12, condition of approval)
EWYB and LITEB were verified via listing metadata ONLY — no price, volume,
or performance data was read. Binance's own bStocks launch material lists
EWYB/USDT as the iShares MSCI South Korea ETF token and LITEB/USDT as the
Lumentum token. The same official program enumerates exactly fifteen
bStocks — a 1:1 match with the sweep-derived A2-3 table (including MUB
confirmed as Micron), upgrading every row from name-inference to
CONFIRMED. Rulings: EWYB and LITEB remain excluded. Amendment frozen.
