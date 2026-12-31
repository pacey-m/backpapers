# Daily MACD Long/Short on US, UK, German and Italian Equities (`macd-equity-biondo-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are Random Trading Strategies More Successful than Technical Ones? (Alessio Emanuele Biondo, Alessandro Pluchino, Andrea Rapisarda, Dirk Helbing, 2013). https://doi.org/10.1371/journal.pone.0068344
- Found by: openalex (`doi:10.1371/journal.pone.0068344#ma-crossover-on-treasury-and-commodity-futures`); text used: full text (https://arxiv.org/html/1303.4351), read in memory, references and proofs removed (8,285 characters)
- One of several strategies in this paper: MA crossover on Treasury and commodity futures: Long/short 50/200-day SMA crossover on ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F, equal-weighted, daily rebalance.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no 50/200-day crossover; its moving-average crossover rule is the MACD (12/26-day EMAs against a 9-day signal line), tested on four stock indexes. It can be tested on ETF proxies for those four markets and is not yet in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, Conclusions and Policy Implications); our own choice: ETF proxies for the four indexes.
- Rule 2: found in the paper (Section 3, Trading strategies description, MACD strategy)
- Rule 3: found in the paper (Section 3, MACD strategy); our own choice: Exact seeding with the first x values in the price window.
- Rule 4: found in the paper (Section 3, MACD strategy)
- Rule 5: found in the paper (Section 3, MACD strategy); our own choice: Mapping forecasts to long or short positions, and no position at exactly zero.
- Rule 6: our own choice: Equal weight of 25% per market.
- Rule 7: found in the paper (Section 4, Results of Empirically Based Simulations)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade Treasury and commodity futures, but the paper tests only four stock indexes. It has no Treasury or commodity version, nor the 50/200 SMA crossover named in the entry's label, and the data doesn't force the swap. Keep MACD 12/26/9, but trade the S&P 500 (e.g. ES=F) or other close equity-index instruments. (the paper: "applied to four very popular financial markets indexes")

## Notes from extraction to coding
Compute the EMAs over the whole price window passed to the function (up to about 700 sessions), so the seed has a negligible effect. Seed each EMA with the simple mean of its first x observations and recurse from there. The signal line is seeded from the first 9 valid MACD values. Drop missing prices per instrument before computing. Require at least 35 valid closes for an instrument, otherwise give it weight 0. Keep the weight at 25% per instrument even if another has no position. Return the full target weights every day; do not use pandas ewm with adjust=True.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-equity-biondo-2013 --match yes` (or `--match no --note "..."`)
