# Commodity ETFs: Long Overnight, Short Daytime (`overnight-long-day-short-commodity-wu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Overnight and Daytime Returns in Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing? (Zhefan Wu, Eugene Pinsky, 2026). https://doi.org/10.3390/commodities5040026
- Found by: openalex (`doi:10.3390/commodities5040026#commodity-etfs-long-overnight-short-daytime`); text used: full text (https://www.mdpi.com/2813-2432/5/4/26/pdf), read in memory, references and proofs removed (12,500 characters)
- One of several strategies in this paper: Commodity ETFs: Long Overnight, Short Daytime: The paper's Long/Short pair on DBA, DBB, DBC, DBE, DBO, DBP, GLD, SLV and USO: long each fund from close to open and short it from open to close every session, with no signal. Intraday rebalancing at the open and close.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and test Long/Short (long overnight, short daytime) on all nine funds, and it can be traded at the open and close with intraday data. It shares its overnight leg with the overnight-only entry, but the daytime short adds a separate source of return and offsets much of the all-day commodity exposure, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, ETF Universe and Selection Criteria); our own choice: Equal 1/9 weights across the nine funds; the paper evaluates each fund separately.
- Rule 2: found in the paper (Section 3.2, Data Source, Sample and Data Quality); our own choice: Decision one minute before the close so that the order fills at the close.
- Rule 3: found in the paper (Section 5.3, Terminal Wealth Before Costs)
- Rule 4: found in the paper (Section 1, Introduction)

## Notes from extraction to coding
Use rebalance I with two decision times per session: "close-1" (return +1/9 for each fund; fills at the close) and "close" (return -1/9 for each fund; fills at the next session's open). Both return full target weights every time, never "no change", so drifted positions are reset. Tell the two calls apart by the decision time. Use times relative to the close so early-close days work. If a fund has no usable price at a decision, give it weight 0 and keep the others at 1/9 (do not redistribute). At the start of the backtest the first position is whichever leg comes first; no warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overnight-long-day-short-commodity-wu-2026 --match yes` (or `--match no --note "..."`)
