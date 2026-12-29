# Five-ETF Dual-Momentum Rotation (Top Two, 6-9 Months) (`five-etf-dual-momentum-elangovan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Predictable but Not Tradeable: A Pre-Registered Test of Retail Trading Strategies on US Stocks, Futures and Options, 2016–2026 (Shanmugam Elangovan, 2026). https://doi.org/10.5281/zenodo.25451118
- Found by: openalex (`doi:10.5281/zenodo.25451118`); text used: full text (https://zenodo.org/records/25451119/files/Predictable_but_Not_Tradeable.pdf), read in memory, references and proofs removed (948 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's one strategy that passed all its pre-registered checks on 2017-2026 is a monthly five-ETF dual-momentum rotation, which uses only daily ETF closes. The earlier entry was wrong: it holds two ETFs rather than one, ranks on 6-9-month returns rather than 12-month, and uses T-bill ETF BIL both as the hurdle and as the safe holding.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.02, annual return: 0.11, annual vol: None
- Where: Section 5, 'The one pass' paragraph: first of the two reported periods, 2017-2021 (11.0% a year, Sharpe 1.02, worst drawdown -18.7%). For 2022-2026 the paper reports 15.1% a year and Sharpe 1.14. The 2008-2016 check failed and no figures are given for it.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, 'The one pass, and why it does not stand'); our own choice: Deciding on the last session of the month.
- Rule 2: found in the paper (Section 5, 'The one pass, and why it does not stand'); our own choice: Averaging the 6, 7, 8 and 9-month returns, with no skipped month.
- Rule 3: found in the paper (Section 5, 'The one pass, and why it does not stand')
- Rule 4: found in the paper (Section 5, 'The one pass, and why it does not stand'); our own choice: Comparing each ETF's score with BIL's score over the same horizons.

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month within the history window; the decision date is itself the current month-end. At least 10 month-end closes are needed for every ETF and BIL; until then return all-zero weights. Break ties in score by the order SPY, QQQ, GLD, IEF, DBC. BIL's weight is 0, 0.5 or 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review five-etf-dual-momentum-elangovan-2026 --match yes` (or `--match no --note "..."`)
