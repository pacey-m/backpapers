# Sentiment-Gated Technical Trend Rule on the S&P 500 (`sentiment-gated-ta-trend-spy-smith-2016`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Sentiment and the Effectiveness of Technical Analysis: Evidence from the Hedge Fund Industry (David M. Smith, Na Wang, Ying Wang, Edward J. Zychowicz, 2016). https://doi.org/10.1017/s0022109016000843
- Found by: openalex (`doi:10.1017/s0022109016000843`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a sentiment-conditioned technical trend rule that can be approximated with daily SPY closes and a VIX-based sentiment proxy. The strategy is derived from the abstract alone, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need 250 sessions of VIX history and 100 of SPY; return all-zero weights until both are available. Use the history window up to and including the decision date. Weight on ^VIX must be exactly 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sentiment-gated-ta-trend-spy-smith-2016 --match yes` (or `--match no --note "..."`)
