# Cross-Sectional Same-Weekday Seasonality in Futures (`weekday-seas-futures-long-2020`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Seasonality in the Cross-Section of Cryptocurrency Returns (Huaigang Long, Adam Zaremba, Ender Demir, Jan Jakub Szczygielski, Mikhail Vasenin, 2020). https://doi.org/10.1016/j.frl.2020.101566
- Found by: openalex (`doi:10.1016/j.frl.2020.101566#same-weekday-seasonality-across-futures-markets`); text used: full text (https://repository.up.ac.za/bitstreams/43ef1895-818c-44bb-9c3c-848aa9f670f5/download), read in memory, references and proofs removed (672 characters)
- One of several strategies in this paper: Same-weekday seasonality across futures markets: Each day, rank futures (ES=F, NQ=F, RTY=F, ZN=F, ZB=F, CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F) by their average return on the target weekday over the past 20 weeks. Go long the top fifth and short the bottom fifth in equal weights, rebalancing daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's same-weekday seasonality sort uses only daily closing prices. Applying it unchanged to a cross-section of futures can be tested with the engine's futures data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, SEAS definition); our own choice: The futures universe replaces the paper's cryptocurrencies.
- Rule 2: found in the paper (Abstract); our own choice: Deciding two weekdays ahead of the target day, forced by the engine's execution delay.
- Rule 3: found in the paper (Section 2, Data and Variables, equation (1)); our own choice: Skipping missing dates and requiring at least 15 of 20 returns.
- Rule 4: found in the paper (Section 2, Data and Variables); our own choice: The paper's minimum of 20 assets is applied to futures.
- Rule 5: found in the paper (Section 3.1, Time-Series Tests); our own choice: Rounding N/5 to the nearest integer.
- Rule 6: found in the paper (Table 2 caption)

## Notes from extraction to coding
Compute h from the decision date d alone, for example d + 2 pandas BDay offsets; do not use future index values. All dates h-7k are on or before d. Look up each by exact calendar date in the return series and skip missing dates. Each return is log(P_s / P_prev), where P_prev is the previous available close of that future. If back-adjusted prices are non-positive, treat that return as missing. Break ties deterministically by the order of the universe list. Return a full target weight vector every session, with zeros for unselected futures, and all zeros if fewer than 20 futures are valid.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekday-seas-futures-long-2020 --match yes` (or `--match no --note "..."`)
