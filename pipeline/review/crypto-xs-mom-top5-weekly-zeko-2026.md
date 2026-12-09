# Weekly Top-5 Crypto Cross-Sectional Momentum Rotation (`crypto-xs-mom-top5-weekly-zeko-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Building the Bar Before the Model: A Pre-Registered Evaluation of a Retail Crypto Strategy (Vincent Zeko, 2026). https://doi.org/10.5281/zenodo.24807842
- Found by: openalex (`doi:10.5281/zenodo.24807842#crypto-cross-sectional-momentum-top-5`); text used: open-access PDF (https://zenodo.org/records/24807843/files/Building%20the%20Bar%20Before%20the%20Model%20A%20Pre-Registered%20Evaluation%20of%20a%20Retail%20Crypto%20Strategy.pdf), read in memory
- One of several strategies in this paper: Crypto cross-sectional momentum top-5: Each week, rank a basket of about 26 large crypto coins by trailing 30-day (or 90-day) return and hold the top 5 in equal weight, long-only, rebalanced weekly.
- Model: claude-opus-5-5
- Decision: replicate. The weekly top-5 cross-sectional crypto momentum rotation needs only daily closes of a basket of large coins, which Yahoo provides. It is distinct from the main BTC squeeze-breakout entry: it ranks many coins against each other rather than timing a single coin.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Section 4 reports annual returns only, with no Sharpe ratio. Discovery window: top-5 +1.399/yr vs equal-weight 26 at +1.101 and bottom-5 at +0.749. Confirmation window: +0.527 vs a placebo bar of +0.619. The lookback (30 vs 90 days) behind these figures is not specified.

## Notes from extraction to coding
Universe is all crypto (24/7 calendar). Use a lookback of 30 sessions (calendar days) on the close series. Exclude coins with NaN at t or t-30, which covers coins without enough history or with gaps. Break ties by ticker order to keep the code deterministic. Some tickers may have short or missing Yahoo history (e.g. XEM, XTZ, ICX, DCR). If one is unavailable from 2017-12 or earlier, drop it from the universe rather than delaying the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-xs-mom-top5-weekly-zeko-2026 --match yes` (or `--match no --note "..."`)
