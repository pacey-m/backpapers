# January Effect: Long IWM / Short SPY in January Only (`january-iwm-minus-spy-luu-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonality Effect on the Vietnamese Stock Exchange (Chung Tien Luu, Cuong Hung Pham, Long Pham, 2016). https://doi.org/10.5430/ijfr.v7n3p28
- Found by: openalex (`doi:10.5430/ijfr.v7n3p28#january-effect-on-small-caps`); text used: open-access PDF (https://www.sciedupress.com/journal/index.php/ijfr/article/download/9547/5785), read in memory
- One of several strategies in this paper: January effect on small caps: Long IWM versus short SPY (equal weights) in January only, flat the rest of the year; monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's January-effect test can be traded as a January-only long small-cap / short large-cap ETF spread. This differs from the paper's main weekday/turn-of-month entries and from the existing futures-based January entries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Flat except between the last December session and the last January session. On the last session of December set IWM +0.5 and SPY -0.5; on the last session of January set both to 0. Only the month of the decision date matters (December decision = enter, January decision = exit). Both tickers have full history since 2015.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-iwm-minus-spy-luu-2016 --match yes` (or `--match no --note "..."`)
