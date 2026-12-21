# January Effect: Prior-Year Losers Minus Winners in S&P 500 Stocks (`january-loser-winner-ls-sp500-latif-2012`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Market Efficiency, Market Anomalies, Causes, Evidences, and Some Behavioral Aspects of Market Anomalies (Madiha Latif, Shanza Arshad, Mariam Fatima, Samia Farooq, 2012). https://www.researchgate.net/profile/Madiha_Latif2/publication/261174543_Market_Efficiency_Market_Anomalies_Causes_Evidences_and_Some_Behavioral_Aspects_of_Market_Anomalies/links/00b495336ce78844f9000000.pdf?disableCoverPage=true
- Found by: openalex (`title:market efficiency market anomalies causes evidences and some behavioral aspects of market anomalies#january-effect-in-s-p-500-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: January effect in S&P 500 stocks: SP500 universe, monthly: at the end of December go long the 20% worst performers of the prior 12 months and short the best 20%, hold through January, then go flat.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the January effect as a calendar anomaly. It can be tested with a long-short loser-minus-winner rule held through January on point-in-time S&P 500 members, with the specifics filled in from standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end rebalancing. In December, build the target weights. In January, hold them (return no change). At the January month-end, return all zeros. In all other months return zeros. Exclude stocks with NaN prices over the lookback window. Use close(t)/close(t-252)-1 as the 12-month return, with no skip month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-loser-winner-ls-sp500-latif-2012 --match yes` (or `--match no --note "..."`)
