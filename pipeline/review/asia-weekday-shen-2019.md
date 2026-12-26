# Asian Equity Weekday Effect: Long Friday, Short Monday (`asia-weekday-shen-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Timing in CPF Investment Funds in Singapore: Do They Outperform Non-CPF Funds? (Xiaoyi Shen, Albert K. C. Tsui, Zhaoyong Zhang, 2019). https://doi.org/10.3390/risks7040106
- Found by: openalex (`doi:10.3390/risks7040106#asian-equity-weekday-effect-long-friday-short-monday`); text used: open-access PDF (https://www.mdpi.com/2227-9091/7/4/106/pdf?version=1571981457), read in memory, references and proofs removed (6,602 characters)
- One of several strategies in this paper: Asian equity weekday effect (long Friday, short Monday): Following the paper's finding of positive Friday and negative Monday excess returns in Japan, Asia ex-Japan and Greater China, hold EWJ, AAXJ, MCHI, EWH and EWT long for the Friday close-to-close return and short for the Monday return, flat otherwise. Daily decisions, timed so the next-close execution captures those sessions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports positive Friday and negative Monday excess returns for the Japan, Asia ex-Japan and Greater China indexes, and this can be traded with daily closes of liquid US-listed country and regional ETFs. It is a calendar signal, distinct from the volatility-timing idea behind the paper's main analysis.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute NYSE holidays by rule inside the code (Good Friday from the Gregorian Easter algorithm) using only pandas and the standard date arithmetic. Do not infer the next sessions from future data. s is the second NYSE session strictly after the decision date t; only its weekday matters. Return explicit zero weights (not 'no change') on flat days so that positions are closed. Ad hoc closures (for example 2018-12-05 and 2025-01-09) need no special handling. If an ETF has no price on the decision date, give it zero weight and leave the others at 20%.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review asia-weekday-shen-2019 --match yes` (or `--match no --note "..."`)
