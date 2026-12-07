# Futures price collector (archived, on hold)

**Status:** on hold since 2026-12-06 (owner's decision: may subscribe to a paid data feed such as Databento instead). Nothing here is used by the engine, the pipeline or any workflow. Futures strategies are still not supported by the engine (CLAUDE.md).

**The idea:** Yahoo Finance serves every futures contract month for free while it trades, but deletes it after expiry. A daily collector would keep our own copy from the start date onwards. A futures strategy added later would then use:
1. bought history (Databento) up to the purchase date;
2. our collected data from then on;
3. the live ledger from the day the strategy is registered.

`futures.py` is a working collector (tested 2026-12-06 on ES, CL and KC). Run `python futures.py --out <folder>`. The output is raw Yahoo data, so it belongs in the private data vault (`backpapers-data`), never in this public repo.

## Instruments (41 markets)

| Group | Root | Market | Exchange | Months tracked | Contracts ahead |
|---|---|---|---|---|---|
| Equity index | ES | E-mini S&P 500 | CME | H M U Z | 4 |
| | NQ | E-mini Nasdaq-100 | CME | H M U Z | 4 |
| | RTY | E-mini Russell 2000 | CME | H M U Z | 4 |
| | YM | E-mini Dow | CBOT | H M U Z | 4 |
| US rates | ZT | 2-year T-note | CBOT | H M U Z | 3 |
| | ZF | 5-year T-note | CBOT | H M U Z | 3 |
| | ZN | 10-year T-note | CBOT | H M U Z | 3 |
| | ZB | 30-year T-bond | CBOT | H M U Z | 3 |
| | UB | Ultra T-bond | CBOT | H M U Z | 3 |
| | SR3 | 3-month SOFR | CME | H M U Z | 12 |
| Energy | CL | WTI crude oil | NYMEX | all | 24 |
| | BZ | Brent crude oil | NYMEX | all | 12 |
| | NG | Henry Hub natural gas | NYMEX | all | 24 |
| | RB | RBOB gasoline | NYMEX | all | 12 |
| | HO | NY Harbor ULSD (heating oil) | NYMEX | all | 12 |
| Metals | GC | Gold | COMEX | G J M Q V Z | 6 |
| | SI | Silver | COMEX | H K N U Z | 5 |
| | HG | Copper | COMEX | H K N U Z | 5 |
| | PL | Platinum | NYMEX | F J N V | 4 |
| | PA | Palladium | NYMEX | H M U Z | 4 |
| Grains | ZC | Corn | CBOT | H K N U Z | 5 |
| | ZS | Soybeans | CBOT | F H K N Q U X | 7 |
| | ZW | Chicago SRW wheat | CBOT | H K N U Z | 5 |
| | KE | KC HRW wheat | CBOT | H K N U Z | 5 |
| | ZM | Soybean meal | CBOT | F H K N Q U V Z | 8 |
| | ZL | Soybean oil | CBOT | F H K N Q U V Z | 8 |
| Livestock | LE | Live cattle | CME | G J M Q V Z | 6 |
| | HE | Lean hogs | CME | G J K M N Q V Z | 8 |
| | GF | Feeder cattle | CME | F H J K Q U V X | 8 |
| Softs | KC | Coffee C | ICE US | H K N U Z | 5 |
| | SB | Sugar No. 11 | ICE US | H K N V | 4 |
| | CC | Cocoa | ICE US | H K N U Z | 5 |
| | CT | Cotton No. 2 | ICE US | H K N V Z | 5 |
| Currencies | 6E | Euro | CME | H M U Z | 3 |
| | 6J | Japanese yen | CME | H M U Z | 3 |
| | 6B | British pound | CME | H M U Z | 3 |
| | 6A | Australian dollar | CME | H M U Z | 3 |
| | 6C | Canadian dollar | CME | H M U Z | 3 |
| | 6S | Swiss franc | CME | H M U Z | 3 |
| | 6N | New Zealand dollar | CME | H M U Z | 3 |
| | 6M | Mexican peso | CME | H M U Z | 3 |

Month codes: F Jan, G Feb, H Mar, J Apr, K May, M Jun, N Jul, Q Aug, U Sep, V Oct, X Nov, Z Dec. "Contracts ahead" is how many contract months from the current month onwards are tracked (24 for crude oil and natural gas, for the term structure and carry).

Buying the same markets from Databento:
- CME, CBOT, NYMEX and COMEX are one dataset, `GLBX.MDP3`. Use parent symbols (`ES.FUT`, `CL.FUT`, ...) to get every contract month.
- ICE softs (KC, SB, CC, CT) are a separate ICE dataset; check it is covered by the plan.
- Schemas: `ohlcv-1d` (daily bars), `definition` (expiry dates, multipliers) and `statistics` (settlement prices, open interest); `ohlcv-1m` for intraday.
- Start date: the backtest starts in 2018 (CLAUDE.md rule 1), but signals need warm-up data before it, often 12 months and sometimes 3 to 5 years. Buy from 2010-06 (where `GLBX.MDP3` starts), or at least from 2015.

## What was learned about Yahoo (tested 2026-12-06)

- **Symbols:** root + month code + 2-digit year + exchange suffix, for example `ESH27.CME`, `ZNH27.CBT`, `CLF27.NYM`, `GCG27.CMX`, `KCH27.NYB`. The continuous front month is `ES=F`, but it jumps at each roll, so it is not used.
- **Not on Yahoo:** VIX futures (CFE). Expired contracts return HTTP 404 (for example `ESU25.CME`), which is why collecting has to start before a contract expires.
- **`range=max` returns weekly bars** for a long history. Always ask for explicit `period1`/`period2` with `interval=1d`: then even 2000 to today comes back daily. `futures.py` checks `dataGranularity` on every answer.
- **Daily bars** are stamped at midnight New York time of the trade date. A session opens at 18:00 New York the evening before, so the Sunday-evening session is Monday's bar. A bar is final once the next session opens (18:00 New York). Run the collector after 23:00 UTC.
- **History since listing:** a contract still trading comes with its full daily history. On 2026-12-06 that reached back to 2018 for long-dated crude oil (CLF27), so the first run alone stores years of data for each live contract.
- **1-minute bars:** only the last 30 days, at most 7 days per request (HTTP 422 beyond). Overnight Globex bars are included.
- **Data quality:**
  - The latest daily bar's volume sometimes repeats the previous day's (ES, 2026-12-04), so the collector re-reads the last 10 days and lets corrections replace older values.
  - Yahoo's daily "close" may be the last trade rather than the exchange settlement. This is unverified: compare it with Databento's `statistics` settlements over the overlap before splicing.
  - Deferred contracts often have days without trades (missing rows or empty prices).

## Resuming

1. Copy `futures.py` into the vault (`backpapers-data/vault/`), store under `data/futures/yahoo/`.
2. Add a step `python -m vault futures` (or `python vault/futures.py --out data/futures/yahoo`) to the vault's daily `collect` workflow, which runs at 23:15 UTC.
3. Expected size:
   - daily bars: a few MB a year;
   - 1-minute bars for two contracts per market: roughly 700 MB of CSV a year, much smaller packed in git. Use `--no-minutes` if only daily strategies are planned.
4. The 1-minute bars before the start date are lost after 30 days. Contracts that expire before the first run are lost too. Everything else is captured by the first run.
