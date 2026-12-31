# 7-Day Momentum Long/Short on US, UK, German and Italian Equities (`ma-crossover-country-etfs-biondo-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are Random Trading Strategies More Successful than Technical Ones? (Alessio Emanuele Biondo, Alessandro Pluchino, Andrea Rapisarda, Dirk Helbing, 2013). https://doi.org/10.1371/journal.pone.0068344
- Found by: openalex (`doi:10.1371/journal.pone.0068344#7-day-momentum-on-cross-asset-futures`); text used: full text (https://arxiv.org/html/1303.4351), read in memory, references and proofs removed (8,285 characters)
- One of several strategies in this paper: 7-day momentum on cross-asset futures: The paper's momentum rule applied outside equities: each day, go long a future if its 7-day return is positive and short if negative, equal-weighted across ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F and 6J=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a 7-day momentum rule (the sign of the index's change over the last 7 days predicts the next day's direction), which daily ETF closes can compute. The authors apply it to four stock indexes, so this entry keeps those markets rather than the futures basket in the earlier description.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Detrended Analysis of the Index Time Series); our own choice: ETF proxies for the four indexes
- Rule 2: found in the paper (Section 3, Momentum (MOM) Strategy)
- Rule 3: found in the paper (Section 3, Momentum (MOM) Strategy); our own choice: No position when momentum is exactly zero; long/short positions as the expression of the forecast
- Rule 4: our own choice: Equal absolute weight of 0.25 per market
- Rule 5: found in the paper (Section 4, Results of Empirically Based Simulations)

## Notes from extraction to coding
Use closes[-1] - closes[-8] for each ETF (7 sessions back). Return target weights on every daily call. If an ETF lacks 8 valid closes, give it weight 0. Do not redistribute the weight of a zero-signal market to the others.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-crossover-country-etfs-biondo-2013 --match yes` (or `--match no --note "..."`)
