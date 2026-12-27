# Intraday Noise-Area Momentum on the Nasdaq 100 and S&P 500 (`noise-area-momentum-badr-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Do Profitable Backtests Survive? Evidence from 325 Futures Strategy Variants Across Ten Markets (Khaled Badr, 2026). https://doi.org/10.5281/zenodo.25633414
- Found by: openalex (`doi:10.5281/zenodo.25633414`); text used: open-access PDF (https://zenodo.org/records/25633415/files/do-profitable-backtests-survive.pdf), read in memory, references and proofs removed (3,019 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper evaluates many common intraday futures rules and names those that passed its historical checks. Noise-area momentum on the Nasdaq 100 and S&P 500 can be tested with intraday ETF bars. The paper keeps its exact rules private, so we use the standard published form of the idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times are "10:00", "10:30", ..., "15:30" and "close-1". On early-close days, times at or after the close do not occur, and "close-1" still flattens. If a scheduled time coincides with or follows close-1 on such a day, the flat instruction takes priority. Sessions without a bar ending at time k (half days) are skipped when collecting the 14 values for sigma_k. Return 'no change' for an ETF whose target sign equals its current sign. If today's 09:30 bar or the bar ending at k is missing, or cumulative volume is zero, target flat for that ETF. All comparisons are strict.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review noise-area-momentum-badr-2026 --match yes` (or `--match no --note "..."`)
