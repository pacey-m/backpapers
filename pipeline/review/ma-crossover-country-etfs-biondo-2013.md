# 7-Day Momentum Long/Short on UK, Italian, German and US Equity Indexes (`ma-crossover-country-etfs-biondo-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are Random Trading Strategies More Successful than Technical Ones? (Alessio Emanuele Biondo, Alessandro Pluchino, Andrea Rapisarda, Dirk Helbing, 2013). https://doi.org/10.1371/journal.pone.0068344
- Found by: openalex (`doi:10.1371/journal.pone.0068344`); text used: full text (https://arxiv.org/html/1303.4351), read in memory, references and proofs removed (8,285 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its technical rules on daily index closes, so they can be tested with free data. The first technical rule defined in full is a 7-day momentum rule (not a 50/200 moving-average crossover), and it can be applied to all four of the paper's markets with index signals and country ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Detrended Analysis of the Index Time Series); our own choice: ETF proxies for trading; FTSE MIB and ^GDAXI as the signal indexes
- Rule 2: found in the paper (Section 3, Momentum (MOM) Strategy)
- Rule 3: found in the paper (Section 3, Momentum (MOM) Strategy); our own choice: Flat when momentum is exactly zero
- Rule 4: found in the paper (Section 4, Results of Empirically Based Simulations); our own choice: Execution at the next session's close
- Rule 5: our own choice: Equal 25% weights, no volatility scaling, unused capital in cash

## Notes from extraction to coding
Compute each signal on that index's own non-missing closes up to the decision date: drop NaNs, then use s.iloc[-1] - s.iloc[-8]. Do not forward-fill before counting the seven observations. If the engine has forward-filled a local holiday, the repeated value can be left as it is. If an index has fewer than 8 observations, or its ETF has no price, give that market weight 0. Return the full target weights every day. Index tickers must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-crossover-country-etfs-biondo-2013 --match yes` (or `--match no --note "..."`)
